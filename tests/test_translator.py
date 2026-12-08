"""Pruebas offline de la capa de traducción (nunca llaman a una API real).

No requieren los SDK de los proveedores: las llamadas se simulan.
"""

import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dynare_translate.core import translator as tr  # noqa: E402
from dynare_translate.core.translator import (  # noqa: E402
    extract_dynare_block, extract_explanation, translate,
)

_KEY_VARS = ("DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY")

GOOD_MOD = """\
var y;
varexo e;
parameters rho;
rho = 0.9;
model;
  y = rho*y(-1) + e;
end;
steady_state_model;
  y = 0;
end;
shocks;
  var e; stderr 0.01;
end;
stoch_simul(order=1, irf=20);
"""
GOOD_REPLY = f"```dynare\n{GOOD_MOD}```\n## Explicación por bloque\nUn AR(1)."


@pytest.fixture
def clean_env(monkeypatch):
    """Entorno sin claves ni banderas: simula una máquina local limpia."""
    for var in _KEY_VARS + ("SPACE_ID", "MACROBUILT_ALLOW_SERVER_KEY"):
        monkeypatch.delenv(var, raising=False)
    return monkeypatch


# ---- Extracción de la respuesta ------------------------------------------- #

def test_extract_dynare_block_with_fence():
    text = "Intro\n```dynare\nvar x;\nmodel;\nx=1;\nend;\n```\nfin"
    assert extract_dynare_block(text) == "var x;\nmodel;\nx=1;\nend;"


def test_extract_block_without_fence_returns_text():
    text = "var x; model; x=1; end;"
    assert extract_dynare_block(text) == "var x; model; x=1; end;"


def test_extract_explanation_removes_code():
    text = "Antes\n```dynare\nvar x;\n```\n## Explicación\nDefine x."
    expl = extract_explanation(text)
    assert "var x;" not in expl
    assert "Define x." in expl


# ---- Validación de la entrada ----------------------------------------------- #

def test_translate_empty_input():
    r = translate("")
    assert not r.ok
    assert "vac" in (r.error or "").lower()


def test_translate_rejects_too_long_input(clean_env):
    r = translate("x" * (tr.MAX_INPUT_CHARS + 1), api_key="sk-test-123456")
    assert not r.ok and "muy larga" in r.error


def test_translate_unknown_provider(clean_env):
    r = translate("var x;", provider="gemini", api_key="sk-test-123456")
    assert not r.ok and "no soportado" in r.error


# ---- Resolución de la clave (BYOK) ------------------------------------------ #

def test_translate_without_api_key_degrades(clean_env):
    # Sin clave: error claro, nunca una excepción.
    r = translate("var x; x = 1;")
    assert not r.ok
    assert "API_KEY" in (r.error or "")


def test_user_key_wins_over_server_key(clean_env):
    clean_env.setenv("DEEPSEEK_API_KEY", "sk-server-000000")
    cfg = tr._provider_config("deepseek")
    assert tr._resolve_api_key(cfg, "  sk-user-111111  ") == "sk-user-111111"


def test_local_run_falls_back_to_env_key(clean_env):
    clean_env.setenv("DEEPSEEK_API_KEY", "sk-server-000000")
    cfg = tr._provider_config("deepseek")
    assert tr._resolve_api_key(cfg, None) == "sk-server-000000"


def test_hosted_space_never_uses_server_key(clean_env):
    # En Hugging Face Spaces (SPACE_ID definido) la clave del dueño no se usa.
    clean_env.setenv("SPACE_ID", "usuario/macrobuilt")
    clean_env.setenv("DEEPSEEK_API_KEY", "sk-server-000000")
    cfg = tr._provider_config("deepseek")
    with pytest.raises(RuntimeError) as err:
        tr._resolve_api_key(cfg, None)
    assert "tu propia clave" in str(err.value)
    assert "sk-server" not in str(err.value)


def test_owner_can_opt_in_server_key_on_space(clean_env):
    clean_env.setenv("SPACE_ID", "usuario/macrobuilt")
    clean_env.setenv("MACROBUILT_ALLOW_SERVER_KEY", "1")
    clean_env.setenv("DEEPSEEK_API_KEY", "sk-server-000000")
    cfg = tr._provider_config("deepseek")
    assert tr._resolve_api_key(cfg, None) == "sk-server-000000"


def test_owner_can_forbid_server_key_locally(clean_env):
    clean_env.setenv("MACROBUILT_ALLOW_SERVER_KEY", "0")
    clean_env.setenv("DEEPSEEK_API_KEY", "sk-server-000000")
    with pytest.raises(RuntimeError):
        tr._resolve_api_key(tr._provider_config("deepseek"), None)


@pytest.mark.parametrize("bad", ["sk-1", "sk-abc def123", "sk-ñandú12345"])
def test_malformed_keys_are_rejected(clean_env, bad):
    with pytest.raises(RuntimeError) as err:
        tr._resolve_api_key(tr._provider_config("openai"), bad)
    assert bad not in str(err.value)


def test_model_override(clean_env):
    assert tr._provider_config("openai")["model"] == "gpt-4o-mini"
    assert tr._provider_config("openai", "gpt-5-mini")["model"] == "gpt-5-mini"
    assert tr._provider_config("openai", "   ")["model"] == "gpt-4o-mini"


# ---- Flujo completo con el proveedor simulado ------------------------------- #

def test_translate_passes_user_key_and_model(clean_env):
    seen = {}

    def fake_call(system_prompt, messages, provider=None, api_key=None, model=None):
        seen.update(provider=provider, api_key=api_key, model=model)
        return GOOD_REPLY

    clean_env.setattr(tr, "_call_llm", fake_call)
    r = translate("AR(1) para y", provider="openai", api_key="sk-user-111111",
                  model="gpt-5-mini")
    assert r.ok, r.error
    assert seen == {"provider": "openai", "api_key": "sk-user-111111",
                    "model": "gpt-5-mini"}
    assert (r.provider, r.model) == ("openai", "gpt-5-mini")
    assert "sk-user" not in repr(r)


def test_translate_auto_repair_loop(clean_env):
    replies = iter(["```dynare\nvar y;\nmodel;\nend;\n```", GOOD_REPLY])
    clean_env.setattr(tr, "_call_llm", lambda *a, **k: next(replies))
    r = translate("AR(1) para y", api_key="sk-user-111111")
    assert r.ok and r.repairs == 1 and len(r.attempts) == 2


# ---- Errores del proveedor: mensajes claros y sin la clave ------------------ #

class _FakeAPIError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


@pytest.mark.parametrize("status, expected", [
    (401, "rechazó la clave"),
    (402, "no tiene saldo"),
    (403, "no tiene permiso"),
    (404, "no reconoce el modelo"),
    (429, "limitó las solicitudes"),
    (500, "error interno"),
    (400, "rechazó la solicitud"),
])
def test_api_errors_are_translated_without_leaking_key(status, expected):
    key = "sk-supersecreta-1234567890"
    exc = _FakeAPIError(f"Error code: {status} - bad key {key} / sk-otra-99999", status)
    msg = tr._describe_api_error(exc, tr._provider_config("deepseek"), key)
    assert expected in msg
    assert key not in msg and "sk-otra" not in msg


def test_insufficient_quota_429_means_no_balance():
    exc = _FakeAPIError("You exceeded your current quota (insufficient_quota)", 429)
    msg = tr._describe_api_error(exc, tr._provider_config("openai"), "sk-x-123456")
    assert "no tiene saldo" in msg


def test_timeout_and_connection_errors_by_class_name():
    cfg = tr._provider_config("anthropic")
    timeout = type("APITimeoutError", (Exception,), {})("timed out")
    conn = type("APIConnectionError", (Exception,), {})("conn refused")
    assert "tardó demasiado" in tr._describe_api_error(timeout, cfg, "k")
    assert "No se pudo conectar" in tr._describe_api_error(conn, cfg, "k")


def test_call_llm_wraps_sdk_errors(clean_env):
    """Con un SDK de OpenAI simulado que falla, _call_llm lanza RuntimeError limpio."""
    key = "sk-supersecreta-1234567890"

    class _Completions:
        def create(self, **kwargs):
            assert "max_tokens" in kwargs           # DeepSeek usa max_tokens
            raise _FakeAPIError(f"Incorrect API key provided: {key}", 401)

    class _OpenAI:
        def __init__(self, **kwargs):
            assert kwargs["api_key"] == key and kwargs["timeout"] > 0
            self.chat = types.SimpleNamespace(completions=_Completions())

    clean_env.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=_OpenAI))
    with pytest.raises(RuntimeError) as err:
        tr._call_llm("sys", [{"role": "user", "content": "hola"}],
                     provider="deepseek", api_key=key)
    assert "rechazó la clave" in str(err.value)
    assert key not in str(err.value)
    assert err.value.__cause__ is None and err.value.__suppress_context__


def test_openai_uses_max_completion_tokens(clean_env):
    captured = {}

    class _Completions:
        def create(self, **kwargs):
            captured.update(kwargs)
            msg = types.SimpleNamespace(content="ok")
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

    class _OpenAI:
        def __init__(self, **kwargs):
            self.chat = types.SimpleNamespace(completions=_Completions())

    clean_env.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=_OpenAI))
    out = tr._call_llm("sys", [], provider="openai", api_key="sk-user-111111")
    assert out == "ok"
    assert "max_completion_tokens" in captured and "max_tokens" not in captured
