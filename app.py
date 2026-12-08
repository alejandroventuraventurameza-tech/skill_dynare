"""
app.py — Interfaz Gradio de MacroBuilt (entrypoint para Hugging Face Spaces).

MacroBuilt — Tu laboratorio macroeconómico.
Pestañas: Traducir · Foto de pizarra (OCR PaddleOCR) · Bootcamp interactivo · Verificar.

Cada usuario trae su propia clave de API (BYOK): la app pública nunca usa una
clave del servidor (ver dynare_translate/core/translator.py).
"""

from __future__ import annotations

import os

import gradio as gr

from dynare_translate.core.translator import (
    DEFAULT_PROVIDER, PROVIDERS, server_key_allowed, translate,
)
from dynare_translate.core.verifier import analyze
from dynare_translate.core.ocr import image_to_text
from dynare_translate.core import bootcamp

# --------------------------------------------------------------------------- #
# Marca y estilo
# --------------------------------------------------------------------------- #

THEME = gr.themes.Soft(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.blue,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
    radius_size=gr.themes.sizes.radius_lg,
)

CSS = """
.gradio-container {max-width: 1080px !important; margin: 0 auto !important;}
#mb-hero {border-radius: 18px; box-shadow: 0 10px 30px rgba(79,70,229,.18);}
#mb-hero, #mb-hero div, #mb-hero span {color: #fff !important;}
.mb-chip {background: rgba(255,255,255,.18); padding: 5px 11px; border-radius: 999px;
          font-size: 12.5px; white-space: nowrap;}
.mb-note {color: var(--body-text-color-subdued); font-size: 13px;}
"""

HERO = """
<div id="mb-hero" style="background:linear-gradient(120deg,#4f46e5 0%,#3b82f6 100%);
     padding:30px 34px; color:#fff;">
  <div style="font-size:30px; font-weight:800; letter-spacing:-.5px; display:flex; align-items:center; gap:9px;"><svg width="30" height="30" viewBox="0 0 64 64" aria-hidden="true"><path d="M26 16 H38 M29 16 V27 L18.5 47.5 A3 3 0 0 0 21 52 H43 A3 3 0 0 0 45.5 47.5 L35 27 V16" fill="rgba(255,255,255,0.15)" stroke="#fff" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/><rect x="24" y="42" width="4" height="6" rx="1" fill="#fff"/><rect x="30" y="38" width="4" height="10" rx="1" fill="#fff"/><rect x="36" y="34" width="4" height="14" rx="1" fill="#fde68a"/></svg><span>MacroBuilt</span></div>
  <div style="font-size:17px; font-weight:600; margin-top:2px; opacity:.96;">
     Tu laboratorio macroeconómico</div>
  <div style="font-size:14px; margin-top:10px; opacity:.92; max-width:700px; line-height:1.5;">
     De la pizarra a un modelo que corre: traduce tus ecuaciones a código Dynare
     correcto, verificado y explicado paso a paso. Para estudiantes de macro.</div>
  <div style="margin-top:15px; display:flex; gap:8px; flex-wrap:wrap;">
     <span class="mb-chip">✍️ Pega tus ecuaciones</span>
     <span class="mb-chip">📷 Foto de pizarra</span>
     <span class="mb-chip">🎓 Bootcamp interactivo</span>
     <span class="mb-chip">✅ Verificación instantánea</span>
  </div>
</div>
"""

FOOTER = """
<div style="text-align:center; margin-top:14px;" class="mb-note">
  <b>MacroBuilt</b> · Tu laboratorio macroeconómico · Parte del proyecto abierto
  <a href="https://github.com/alejandroventuraventurameza-tech/skill_dynare" target="_blank">skill_dynare</a><br>
  Verificador determinista open-source · Traducción con tu propia clave (DeepSeek, OpenAI o Anthropic) ·
  OCR con PaddleOCR (PP-OCRv4)
</div>
"""

# --------------------------------------------------------------------------- #
# Ejemplos precargados
# --------------------------------------------------------------------------- #

EXAMPLE_INPUT_RBC = """\
Modelo: RBC básico (economía cerrada, hogar y firma representativos).
Notación: variables en niveles. El capital disponible en t es K(-1).

Variables endógenas: Y (producto), C (consumo), I (inversión), K (capital),
L (trabajo), W (salario real), R (retorno bruto del capital), A (TFP).
Shock: e_a (innovación de productividad).
Parámetros: beta=0.99, alpha=0.33, delta=0.025, sigma=1, phi=1, rho_a=0.95.

Ecuaciones (ya derivadas):
1. Euler del consumo: C^(-sigma) = beta * E[C(+1)^(-sigma) * R(+1)]
2. Oferta de trabajo: W = phi * L / C^(-sigma)
3. Retorno del capital: R = alpha * A * K(-1)^(alpha-1) * L^(1-alpha) + (1-delta)
4. Salario = PMgL: W = (1-alpha) * A * K(-1)^alpha * L^(-alpha)
5. Producción: Y = A * K(-1)^alpha * L^(1-alpha)
6. Vaciado de bienes: Y = C + I
7. Capital: K = (1-delta) * K(-1) + I
8. TFP AR(1): log(A) = rho_a * log(A(-1)) + e_a
"""

_HERE = os.path.dirname(os.path.abspath(__file__))
_GOLDEN_MOD = os.path.join(_HERE, "examples", "01_rbc", "rbc_analytical.mod")
_EXAMPLE_PHOTOS = {
    "manuscrito": os.path.join(_HERE, "assets", "ejemplos", "pizarra_rbc.jpeg"),
    "impreso": os.path.join(_HERE, "assets", "ejemplos", "hoja_demo_rbc.png"),
}

# --------------------------------------------------------------------------- #
# Clave de API del usuario (BYOK)
# --------------------------------------------------------------------------- #

_DEFAULT_PROVIDER = DEFAULT_PROVIDER if DEFAULT_PROVIDER in PROVIDERS else "deepseek"

PROVIDER_CHOICES = [
    ("DeepSeek", "deepseek"),
    ("OpenAI", "openai"),
    ("Anthropic (Claude)", "anthropic"),
]


def _key_help() -> str:
    links = " · ".join(
        f"[{cfg['label']}]({cfg['keys_url']})" for cfg in PROVIDERS.values()
    )
    text = (
        "Cada persona usa **su propia clave**. Se envía solo con tu solicitud, "
        "**no se guarda ni queda registrada**, y el costo va a tu cuenta: con "
        "DeepSeek, la opción más económica, una traducción cuesta del orden de "
        f"un centavo de dólar. Consigue una clave en {links}.\n\n"
        "_El verificador, el bootcamp y el OCR funcionan sin clave._"
    )
    if server_key_allowed():
        text += (" _En local, si dejas el campo vacío se usa la clave de tu "
                 "archivo `.env`._")
    return text


def _model_placeholder(provider: str) -> str:
    cfg = PROVIDERS.get(provider) or PROVIDERS["deepseek"]
    return f"Por defecto: {cfg['model']}"


def on_provider_change(provider: str):
    return gr.update(placeholder=_model_placeholder(provider))


def _load_golden_mod() -> str:
    try:
        with open(_GOLDEN_MOD, "r", encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return "// (ejemplo no disponible)"


# --------------------------------------------------------------------------- #
# Callbacks
# --------------------------------------------------------------------------- #

def do_translate(economic_input: str, learning_mode: bool = False,
                 provider: str = "", api_key: str = "", model: str = ""):
    result = translate(
        economic_input,
        learning_mode=bool(learning_mode),
        provider=provider or None,
        api_key=api_key or None,
        model=model or None,
    )
    if result.error and not result.mod_code:
        return "", f"### ⚠️ No se pudo traducir\n\n{result.error}", ""
    report_md = result.report.to_markdown() if result.report else ""
    if result.repairs:
        report_md = (f"_Auto-reparación aplicada: {result.repairs} iteración(es)._\n\n"
                     + report_md)
    if result.error:
        report_md = f"### ⚠️ La traducción se interrumpió\n\n{result.error}\n\n" + report_md
    if result.model:
        report_md += f"\n\n<sub>Traducido con {result.provider} · {result.model}</sub>"
    return result.mod_code, report_md, result.explanation


def do_verify(mod_text: str):
    if not mod_text or not mod_text.strip():
        return "### ℹ️ Pega un archivo .mod para verificarlo."
    return analyze(mod_text).to_markdown()


def do_ocr(image_path: str):
    if not image_path:
        return "Sube una foto primero."
    try:
        text = image_to_text(image_path)
    except RuntimeError as exc:
        return f"[OCR no disponible] {exc}"
    if not text.strip():
        return ("No se detectó texto. Prueba con una foto más nítida, con buena "
                "luz y las ecuaciones bien marcadas.")
    return text


# ---- Bootcamp interactivo (progresión por fases) ----

def bc_check(idx, code, done):
    done = list(done)
    fb, ok = bootcamp.passed_feedback(idx, code)
    if ok:
        done[int(idx)] = True
    nxt_enabled = done[int(idx)] and int(idx) < bootcamp.N_LESSONS - 1
    return (fb, done, bootcamp.render_progress(int(idx), done),
            gr.update(interactive=nxt_enabled))


def bc_next(idx, done):
    nidx = min(int(idx) + 1, bootcamp.N_LESSONS - 1)
    nxt_enabled = done[nidx] and nidx < bootcamp.N_LESSONS - 1
    return (nidx, bootcamp.intro_at(nidx), bootcamp.starter_at(nidx), "",
            bootcamp.render_progress(nidx, done), gr.update(interactive=nxt_enabled))


def bc_prev(idx, done):
    pidx = max(int(idx) - 1, 0)
    nxt_enabled = done[pidx] and pidx < bootcamp.N_LESSONS - 1
    return (pidx, bootcamp.intro_at(pidx), bootcamp.starter_at(pidx), "",
            bootcamp.render_progress(pidx, done), gr.update(interactive=nxt_enabled))


def bc_solution(idx):
    return bootcamp.solution_at(idx)


# --------------------------------------------------------------------------- #
# UI
# --------------------------------------------------------------------------- #

# Gradio 6 movió `theme` y `css` de gr.Blocks() a launch(); se soportan ambos.
_GRADIO_MAJOR = int(gr.__version__.split(".")[0])
_STYLE = {"theme": THEME, "css": CSS}


def launch_kwargs() -> dict:
    """Argumentos de estilo para demo.launch() (solo en Gradio >= 6)."""
    return dict(_STYLE) if _GRADIO_MAJOR >= 6 else {}


def build_demo() -> gr.Blocks:
    blocks_kwargs = {"title": "MacroBuilt — Tu laboratorio macroeconómico"}
    if _GRADIO_MAJOR < 6:
        blocks_kwargs.update(_STYLE)
    with gr.Blocks(**blocks_kwargs) as demo:
        gr.HTML(HERO)

        # ---- Clave de API del usuario (compartida por las dos traducciones) ----
        with gr.Accordion("🔑 Tu clave de API (solo hace falta para traducir)",
                          open=True):
            gr.Markdown(_key_help(), elem_classes="mb-note")
            with gr.Row():
                provider = gr.Dropdown(PROVIDER_CHOICES, value=_DEFAULT_PROVIDER,
                                       label="Proveedor", scale=1)
                # type="password": además de ocultarla, Gradio guarda este campo
                # como null en el historial de ejecuciones del navegador
                # (verificado con Gradio 6.33), así que la clave nunca queda
                # almacenada en el equipo del usuario.
                api_key = gr.Textbox(
                    label="Tu clave de API", type="password",
                    placeholder="Pega aquí tu clave (sk-…)", scale=2)
                model = gr.Textbox(
                    label="Modelo (opcional)",
                    placeholder=_model_placeholder(_DEFAULT_PROVIDER), scale=1)
            provider.change(on_provider_change, provider, model)
        key_inputs = [provider, api_key, model]

        # ---- Tab 1: Traducir ----
        with gr.Tab("✍️ Traducir"):
            gr.Markdown(
                "Pega las ecuaciones que ya derivaste (FONCs, vaciado de mercado, "
                "leyes de movimiento), tus variables y tu calibración."
            )
            inp = gr.Textbox(label="Descripción económica del modelo",
                             lines=16, value=EXAMPLE_INPUT_RBC)
            learn = gr.Checkbox(
                label="Modo aprendizaje (explicación más didáctica + ejercicios)",
                value=False)
            btn = gr.Button("Traducir a Dynare", variant="primary")
            out_code = gr.Code(label="Archivo .mod", language="python")
            out_report = gr.Markdown()
            out_expl = gr.Markdown()
            btn.click(do_translate, inputs=[inp, learn] + key_inputs,
                      outputs=[out_code, out_report, out_expl])

        # ---- Tab 2: Foto de pizarra ----
        with gr.Tab("📷 Foto de pizarra"):
            gr.Markdown(
                "Sube una **foto de tus ecuaciones** (pizarra o papel). El OCR "
                "(modelos PaddleOCR / PP-OCRv4) las lee y las coloca abajo para que "
                "**las revises y corrijas** antes de traducir.\n\n"
                "_Tip: foto nítida y con buena luz. El OCR a veces confunde "
                "`I`↔`1` o `^`↔`~`; corrígelo en la caja antes de traducir._"
            )
            img = gr.Image(type="filepath", label="Foto de tus ecuaciones")
            gr.Examples(
                examples=[[_EXAMPLE_PHOTOS["manuscrito"]], [_EXAMPLE_PHOTOS["impreso"]]],
                inputs=[img],
                label="¿No tienes una foto a mano? Prueba con una de estas",
            )
            ocr_btn = gr.Button("Leer ecuaciones (OCR)")
            extracted = gr.Textbox(
                label="Texto leído — revísalo y corrígelo antes de traducir",
                lines=10)
            ocr_btn.click(do_ocr, inputs=img, outputs=extracted)
            learn2 = gr.Checkbox(
                label="Modo aprendizaje (explicación más didáctica + ejercicios)",
                value=False)
            trans_btn2 = gr.Button("Traducir lo leído", variant="primary")
            out_code2 = gr.Code(label="Archivo .mod", language="python")
            out_report2 = gr.Markdown()
            out_expl2 = gr.Markdown()
            trans_btn2.click(do_translate, inputs=[extracted, learn2] + key_inputs,
                             outputs=[out_code2, out_report2, out_expl2])

        # ---- Tab 3: Bootcamp interactivo ----
        with gr.Tab("🎓 Bootcamp"):
            gr.Markdown(
                "**Introducción a Dynare.** Avanza lección por lección: lee la "
                "teoría, resuelve el ejercicio y pulsa **Comprobar**. El verificador "
                "te corrige al instante; al aprobar, se **desbloquea** la siguiente."
            )
            idx_state = gr.State(0)
            done_state = gr.State([False] * bootcamp.N_LESSONS)
            progress = gr.HTML(bootcamp.render_progress(0, [False] * bootcamp.N_LESSONS))
            lesson_md = gr.Markdown(bootcamp.intro_at(0))
            lesson_code = gr.Code(label="Tu .mod (edítalo y comprueba)",
                                  language="python", value=bootcamp.starter_at(0))
            with gr.Row():
                check_btn = gr.Button("Comprobar", variant="primary")
                sol_btn = gr.Button("Ver solución")
            feedback = gr.Markdown()
            with gr.Row():
                prev_btn = gr.Button("← Anterior")
                next_btn = gr.Button("Siguiente lección →", interactive=False)

            check_btn.click(bc_check, [idx_state, lesson_code, done_state],
                            [feedback, done_state, progress, next_btn])
            next_btn.click(bc_next, [idx_state, done_state],
                           [idx_state, lesson_md, lesson_code, feedback, progress, next_btn])
            prev_btn.click(bc_prev, [idx_state, done_state],
                           [idx_state, lesson_md, lesson_code, feedback, progress, next_btn])
            sol_btn.click(bc_solution, idx_state, lesson_code)

        # ---- Tab 4: Verificar ----
        with gr.Tab("✅ Verificar (offline)"):
            gr.Markdown(
                "Pega un archivo .mod y el verificador estático te dirá si "
                "compilará y por qué. **No necesita conexión ni API key.**"
            )
            vin = gr.Code(label="Tu archivo .mod", language="python",
                          value=_load_golden_mod())
            vbtn = gr.Button("Verificar", variant="primary")
            vout = gr.Markdown()
            vbtn.click(do_verify, inputs=vin, outputs=vout)

        gr.HTML(FOOTER)
    return demo


if __name__ == "__main__":
    demo = build_demo()
    demo.queue(default_concurrency_limit=4, max_size=64)
    demo.launch(**launch_kwargs())
