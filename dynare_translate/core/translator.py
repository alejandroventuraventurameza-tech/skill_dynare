"""
translator.py — Capa de traducción económica -> Dynare con proveedor LLM configurable.

Modelo de uso: **cada usuario trae su propia clave** (BYOK). La app pública
nunca gasta una clave del servidor: la clave que el usuario pega en la interfaz
se usa solo para su solicitud y no se guarda ni se registra.

Proveedores soportados: DeepSeek (por defecto, el más económico), OpenAI y
Anthropic. DeepSeek y OpenAI usan el SDK de OpenAI (API compatible).

Flujo:
  1. Construye el system prompt desde la base de conocimiento (prompts.py).
  2. Pide al modelo el .mod + explicación pedagógica.
  3. Extrae el bloque ```dynare``` y lo pasa por el verificador estático.
  4. Si hay errores, ejecuta un bucle de AUTO-REPARACIÓN (manda el reporte de
     vuelta al modelo) hasta `max_repairs` veces.
  5. Devuelve un TranslationResult con el .mod, la explicación, el reporte del
     verificador y metadatos.

Toda la dependencia del proveedor vive en `_call_llm`: añadir otro proveedor
(Gemini, un modelo open source) solo requiere extender `PROVIDERS` y esa función.

Variables de entorno (todas opcionales):
  LLM_PROVIDER                  proveedor por defecto (deepseek | openai | anthropic)
  DEEPSEEK_API_KEY, ...         clave del servidor; solo se usa en local, o en un
                                Space si MACROBUILT_ALLOW_SERVER_KEY=1
  MACROBUILT_ALLOW_SERVER_KEY   1/0: permite o prohíbe usar la clave del servidor
                                (por defecto: permitido en local, prohibido en
                                Hugging Face Spaces)
  DYNARE_MODEL                  modelo por defecto para el proveedor elegido
  DYNARE_MAX_TOKENS             tope de tokens de salida por llamada (8192)
  DYNARE_MAX_INPUT_CHARS        tope de caracteres de la entrada (20000)
  DYNARE_LLM_TIMEOUT            segundos de espera por llamada (180)
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from typing import List, Optional

from .prompts import build_system_prompt, build_user_prompt, build_repair_prompt
from .verifier import analyze, Report


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


MAX_TOKENS = _env_int("DYNARE_MAX_TOKENS", 8192)
MAX_INPUT_CHARS = _env_int("DYNARE_MAX_INPUT_CHARS", 20000)
REQUEST_TIMEOUT = _env_int("DYNARE_LLM_TIMEOUT", 180)

DEFAULT_PROVIDER = os.environ.get("LLM_PROVIDER", "deepseek").strip().lower()
# Alias conservado por compatibilidad con código que importaba LLM_PROVIDER.
LLM_PROVIDER = DEFAULT_PROVIDER

PROVIDERS = {
    "deepseek": {
        "label": "DeepSeek",
        "key_env": "DEEPSEEK_API_KEY",
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-flash",
        "kind": "openai",                 # SDK de OpenAI (API compatible)
        "max_tokens_param": "max_tokens",
        "keys_url": "https://platform.deepseek.com/api_keys",
    },
    "openai": {
        "label": "OpenAI",
        "key_env": "OPENAI_API_KEY",
        "base_url": None,
        "model": "gpt-4o-mini",
        "kind": "openai",
        # Los modelos recientes de OpenAI (familia o y GPT-5) rechazan
        # `max_tokens`; `max_completion_tokens` funciona en todos.
        "max_tokens_param": "max_completion_tokens",
        "keys_url": "https://platform.openai.com/api-keys",
    },
    "anthropic": {
        "label": "Anthropic",
        "key_env": "ANTHROPIC_API_KEY",
        "base_url": None,
        "model": "claude-sonnet-5-5",
        "kind": "anthropic",
        "max_tokens_param": "max_tokens",
        "keys_url": "https://console.anthropic.com/settings/keys",
    },
}

# Alias privado conservado por compatibilidad.
_PROVIDERS = PROVIDERS

_TRUE = {"1", "true", "yes", "si", "sí", "on"}
_FALSE = {"0", "false", "no", "off"}


def running_on_hosted_space() -> bool:
    """True si corremos en Hugging Face Spaces (HF define SPACE_ID)."""
    return bool(os.environ.get("SPACE_ID"))


def server_key_allowed() -> bool:
    """¿Se puede usar la clave guardada en el servidor (variables de entorno)?

    Por defecto: sí en local (tu propia máquina), no en un Space público, para
    que nadie gaste la clave del dueño. MACROBUILT_ALLOW_SERVER_KEY lo fuerza.
    """
    flag = os.environ.get("MACROBUILT_ALLOW_SERVER_KEY", "").strip().lower()
    if flag in _TRUE:
        return True
    if flag in _FALSE:
        return False
    return not running_on_hosted_space()


def _provider_config(provider: Optional[str] = None,
                     model: Optional[str] = None) -> dict:
    """Resuelve la configuración del proveedor y el modelo a usar.

    Prioridad del modelo: argumento `model` > DYNARE_MODEL (solo para el
    proveedor por defecto) > modelo por defecto del proveedor.
    """
    name = (provider or DEFAULT_PROVIDER or "deepseek").strip().lower()
    if name not in PROVIDERS:
        raise RuntimeError(
            f"Proveedor LLM no soportado: '{name}'. "
            f"Opciones: {', '.join(PROVIDERS)}."
        )
    cfg = dict(PROVIDERS[name])
    cfg["provider"] = name
    env_model = os.environ.get("DYNARE_MODEL", "").strip()
    if model and model.strip():
        cfg["model"] = model.strip()
    elif env_model and name == DEFAULT_PROVIDER:
        cfg["model"] = env_model
    return cfg


def _check_key_format(key: str, label: str) -> None:
    if len(key) < 8 or any(ch.isspace() for ch in key) or not key.isascii():
        raise RuntimeError(
            f"La clave de {label} no parece válida: cópiala completa, sin "
            "espacios ni saltos de línea."
        )


def _resolve_api_key(cfg: dict, api_key: Optional[str] = None) -> str:
    """Devuelve la clave a usar o lanza RuntimeError con un mensaje claro.

    1. La clave que el usuario escribió en la app (BYOK) siempre tiene prioridad.
    2. Si no hay, y el servidor lo permite, la variable de entorno del proveedor.
    """
    label = cfg["label"]
    key = (api_key or "").strip()
    if key:
        _check_key_format(key, label)
        return key

    if server_key_allowed():
        env_key = os.environ.get(cfg["key_env"], "").strip()
        if env_key:
            return env_key
        raise RuntimeError(
            f"Falta tu clave de API de {label}. Pégala en el campo «Tu clave de "
            f"API» de la app o, si la corres en local, define {cfg['key_env']} "
            "en tu archivo .env (copia .env.example). Consíguela en "
            f"{cfg['keys_url']}"
        )
    raise RuntimeError(
        f"Para traducir necesitas tu propia clave de API de {label}. Pégala en "
        "el campo «Tu clave de API»: se usa solo para esta solicitud y no se "
        f"guarda. Consíguela en {cfg['keys_url']}. El verificador, el bootcamp y "
        "el OCR funcionan sin clave."
    )


_KEY_LIKE = re.compile(r"\b(sk-[A-Za-z0-9_\-]{4,}|[A-Za-z0-9_\-]{32,})\b")


def _sanitize(message: str, api_key: str) -> str:
    """Quita la clave (y cualquier cosa con forma de clave) de un mensaje."""
    text = message or ""
    if api_key:
        text = text.replace(api_key, "***")
    text = _KEY_LIKE.sub("***", text)
    text = " ".join(text.split())
    return text[:300] + ("…" if len(text) > 300 else "")


def _describe_api_error(exc: Exception, cfg: dict, api_key: str) -> str:
    """Traduce un error del SDK a un mensaje en español, sin filtrar la clave."""
    label = cfg["label"]
    status = getattr(exc, "status_code", None)
    name = type(exc).__name__
    detail = _sanitize(str(exc), api_key)
    low = detail.lower()

    if status == 401 or name == "AuthenticationError":
        return (f"{label} rechazó la clave (401). Revisa que la copiaste completa "
                f"y que sigue activa en {cfg['keys_url']}")
    if status == 402 or "insufficient balance" in low or "insufficient_quota" in low:
        return (f"Tu cuenta de {label} no tiene saldo. Recarga créditos en la "
                "consola del proveedor y vuelve a intentarlo.")
    if status == 403 or name == "PermissionDeniedError":
        return (f"Tu clave de {label} no tiene permiso para usar el modelo "
                f"'{cfg['model']}' (403).")
    if status == 404 or name == "NotFoundError":
        return (f"{label} no reconoce el modelo '{cfg['model']}' (404). Borra el "
                "campo «Modelo» para usar el modelo por defecto.")
    if status == 429 or name == "RateLimitError":
        return (f"{label} limitó las solicitudes (429). Espera un minuto; si "
                "persiste, revisa la cuota o el saldo de tu cuenta.")
    if name in ("APITimeoutError", "DeadlineExceededError"):
        return (f"{label} tardó demasiado en responder (más de {REQUEST_TIMEOUT} s). "
                "Intenta de nuevo o acorta la entrada.")
    if name == "APIConnectionError":
        return f"No se pudo conectar con {label}. Revisa tu conexión e intenta de nuevo."
    if isinstance(status, int) and status >= 500:
        return (f"{label} tuvo un error interno ({status}). Intenta de nuevo en "
                "unos minutos.")
    if status == 400 or name == "BadRequestError":
        return f"{label} rechazó la solicitud (400): {detail}"
    if isinstance(exc, UnicodeError):
        return f"La clave de {label} contiene caracteres no válidos."
    return f"Error inesperado al llamar a {label} ({name}): {detail}"


_FENCE = re.compile(r"```(?:dynare|matlab|octave)?\s*\n(.*?)```", re.DOTALL)


@dataclass
class TranslationResult:
    mod_code: str
    explanation: str
    report: Optional[Report]
    repairs: int = 0
    attempts: List[str] = field(default_factory=list)
    error: Optional[str] = None
    provider: Optional[str] = None
    model: Optional[str] = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.report is not None and self.report.ok


def extract_dynare_block(text: str) -> str:
    """Extrae el primer bloque de código de la respuesta del modelo.

    Si no hay bloque con fence, devuelve el texto tal cual (degradación elegante).
    """
    m = _FENCE.search(text)
    return (m.group(1).strip() if m else text.strip())


def extract_explanation(text: str) -> str:
    """Devuelve la parte fuera del bloque de código (la explicación pedagógica)."""
    explanation = _FENCE.sub("", text).strip()
    return explanation if explanation else "(sin explicación adicional)"


# --------------------------------------------------------------------------- #
# Llamada al proveedor LLM (encapsulada para ser inter-IA)
# --------------------------------------------------------------------------- #

def _call_llm(system_prompt: str, messages: List[dict],
              provider: Optional[str] = None,
              api_key: Optional[str] = None,
              model: Optional[str] = None) -> str:
    """Llama al proveedor LLM. Lanza RuntimeError con un mensaje claro si falla.

    Nunca escribe la clave en logs ni en los mensajes de error.
    """
    cfg = _provider_config(provider, model)
    key = _resolve_api_key(cfg, api_key)

    if cfg["kind"] == "openai":
        try:
            from openai import OpenAI  # import perezoso
        except ImportError as exc:
            raise RuntimeError(
                "El paquete 'openai' no está instalado. Ejecuta: "
                "pip install -r requirements.txt"
            ) from exc
        try:
            client = OpenAI(api_key=key, base_url=cfg["base_url"],
                            timeout=REQUEST_TIMEOUT, max_retries=1)
            resp = client.chat.completions.create(
                model=cfg["model"],
                messages=[{"role": "system", "content": system_prompt}] + messages,
                **{cfg["max_tokens_param"]: MAX_TOKENS},
            )
            return resp.choices[0].message.content or ""
        except Exception as exc:  # noqa: BLE001 — se traduce a un mensaje claro
            raise RuntimeError(_describe_api_error(exc, cfg, key)) from None

    # kind == "anthropic"
    try:
        import anthropic  # import perezoso
    except ImportError as exc:
        raise RuntimeError(
            "El paquete 'anthropic' no está instalado. Ejecuta: "
            "pip install -r requirements.txt"
        ) from exc
    try:
        client = anthropic.Anthropic(api_key=key, timeout=REQUEST_TIMEOUT,
                                     max_retries=1)
        resp = client.messages.create(
            model=cfg["model"],
            max_tokens=MAX_TOKENS,
            system=system_prompt,
            messages=messages,
        )
        return "".join(
            block.text for block in resp.content
            if getattr(block, "type", "") == "text"
        )
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(_describe_api_error(exc, cfg, key)) from None


# --------------------------------------------------------------------------- #
# API pública
# --------------------------------------------------------------------------- #

def translate(economic_input: str, max_repairs: int = 2,
              provider: Optional[str] = None,
              learning_mode: bool = False,
              api_key: Optional[str] = None,
              model: Optional[str] = None) -> TranslationResult:
    """Traduce una descripción económica a un .mod verificado.

    Parameters
    ----------
    economic_input : str
        FONCs / ecuaciones / variables / parámetros que entrega el investigador.
    max_repairs : int
        Cuántas veces reintentar la auto-reparación si el verificador halla errores.
    provider : str, optional
        "deepseek", "openai" o "anthropic". Por defecto, LLM_PROVIDER (DeepSeek).
    learning_mode : bool
        Si True, pide explicación más didáctica + ejercicios (modo bootcamp).
    api_key : str, optional
        Clave del usuario (BYOK). Se usa solo para esta llamada; no se guarda.
    model : str, optional
        Modelo del proveedor; vacío = el modelo por defecto.
    """
    if not economic_input or not economic_input.strip():
        return TranslationResult(
            mod_code="", explanation="", report=None,
            error="La entrada económica está vacía.",
        )
    if len(economic_input) > MAX_INPUT_CHARS:
        return TranslationResult(
            mod_code="", explanation="", report=None,
            error=(f"La entrada es muy larga ({len(economic_input):,} caracteres; "
                   f"máximo {MAX_INPUT_CHARS:,}). Deja solo las ecuaciones, las "
                   "variables y la calibración."),
        )

    try:
        cfg = _provider_config(provider, model)
    except RuntimeError as exc:
        return TranslationResult(mod_code="", explanation="", report=None,
                                 error=str(exc))
    meta = {"provider": cfg["provider"], "model": cfg["model"]}

    system_prompt = build_system_prompt()
    messages: List[dict] = [
        {"role": "user",
         "content": build_user_prompt(economic_input, learning_mode=learning_mode)}
    ]

    def call() -> str:
        return _call_llm(system_prompt, messages, provider=cfg["provider"],
                         api_key=api_key, model=cfg["model"])

    attempts: List[str] = []
    try:
        raw = call()
    except RuntimeError as exc:
        return TranslationResult(
            mod_code="", explanation="", report=None, error=str(exc), **meta,
        )

    attempts.append(raw)
    mod_code = extract_dynare_block(raw)
    explanation = extract_explanation(raw)
    report = analyze(mod_code)

    repairs = 0
    while not report.ok and repairs < max_repairs:
        repairs += 1
        messages.append({"role": "assistant", "content": raw})
        messages.append(
            {"role": "user",
             "content": build_repair_prompt(mod_code, report.to_markdown())}
        )
        try:
            raw = call()
        except RuntimeError as exc:
            return TranslationResult(
                mod_code=mod_code, explanation=explanation, report=report,
                repairs=repairs, attempts=attempts, error=str(exc), **meta,
            )
        attempts.append(raw)
        mod_code = extract_dynare_block(raw)
        explanation = extract_explanation(raw) or explanation
        report = analyze(mod_code)

    return TranslationResult(
        mod_code=mod_code, explanation=explanation, report=report,
        repairs=repairs, attempts=attempts, **meta,
    )
