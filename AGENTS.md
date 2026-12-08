# AGENTS.md — Instrucciones para agentes de IA

Guía para cualquier asistente de código (Claude Code, Codex, Gemini, Cursor…)
que trabaje en este repositorio. `CLAUDE.md` importa este archivo: edita solo
este.

---

## Qué es este proyecto

`skill_dynare` busca que una persona **y** una IA puedan programar modelos DSGE
en Dynare correctamente. Los modelos de lenguaje fallan mucho en Dynare (timing
del capital, conteo de ecuaciones, Blanchard–Kahn), así que el repo ataca el
problema desde tres frentes:

1. **Enseñar**: un crash course abierto (`crash_course/`) que lleva un RBC del
   papel al código.
2. **Dar contexto**: una base de conocimiento (`context/`) y una biblioteca de
   `.mod` verificados (`examples/`) que se usan como referencia y few-shot.
3. **Verificar**: MacroBuilt (`app.py` + `dynare_translate/`), que traduce un
   modelo derivado a mano a un `.mod` y lo audita con un verificador
   determinista.

El objetivo de largo plazo es una base de conocimiento cada vez más completa
(NK, economía abierta, fricciones financieras, HANK), alimentada en sesiones
cortas con metas diarias. Ver `ROADMAP.md`.

---

## Estructura

```
crash_course/            Curso abierto (handout, slides, taller). Ver su README.
context/
  DYNARE_CONTEXT.md      Base de conocimiento: sintaxis, errores, convenciones.
                         Es el system prompt de MacroBuilt: mantenlo preciso.
  classnotes_*.tex       Notas de clase de introducción a Dynare (fuente).
examples/                Biblioteca de .mod por tema (01_rbc, 02_new_keynesian,
                         03_open_economy, 04_financial_frictions, 05_advanced).
                         Procedencia obligatoria en examples/SOURCES.md.
dynare_translate/core/
  verifier.py            Verificador estático (sin IA). CLI con exit code.
  prompts.py             System prompt = contexto + ejemplos verificados.
  translator.py          Llamada al LLM (BYOK) + bucle de auto-reparación.
  ocr.py, bootcamp.py    Foto de pizarra y lecciones interactivas.
app.py                   Interfaz Gradio (Hugging Face Space).
tests/                   pytest; deben pasar sin red y sin SDKs instalados.
assets/                  brand/ (logo, arquitectura), readme/ (imágenes del
                         README), ejemplos/ (fotos de prueba del OCR).
docs/startup/            Archivo del proyecto de curso Startup (jun. 2026).
                         Histórico: no se actualiza.
```

---

## Antes de escribir o modificar un `.mod`

1. Lee `context/DYNARE_CONTEXT.md` y busca un ejemplo parecido en `examples/`.
2. **#ecuaciones = #variables** declaradas en `var`.
3. **Timing**: `X(-1)` rezago, `X(+1)` expectativa. El capital disponible en t
   es `K(-1)` (convención de fin de período).
4. Clasifica variables de estado y de salto para anticipar Blanchard–Kahn.
5. Escribe el estado estacionario analítico en `steady_state_model` cuando se
   pueda.
6. Pasa el verificador:
   ```bash
   python dynare_translate/core/verifier.py ruta/al/modelo.mod
   ```
7. Si es posible, córrelo en Dynare 7.x. El verificador estático no sustituye
   una corrida real.

### Estándar de calidad de un `.mod`

- Encabezado con nombre del modelo, referencia, versión de Dynare, descripción
  y autor/fuente.
- Comentario en cada bloque y en cada ecuación (intuición económica).
- Logs vs niveles documentado; nada de mezclar sin decirlo.
- Ningún parámetro sin valor (Dynare solo avisa y el resultado sale mal).
- Regla de Taylor con coeficiente de inflación > 1.
- Cuidado con nombres que chocan con funciones de MATLAB (`gamma`, `beta`,
  `i`, `e`): en el bloque `model` están permitidos, en el preámbulo no siempre.

---

## Reglas del repositorio

**Crash course** (`crash_course/`):
- Es abierto para cualquiera: no lo ates a un curso, práctica dirigida ni
  universidad específicos en el contenido.
- Autor único: Alejandro Ventura. No agregues coautores.
- La solución del taller (`rbc_taller_solucion.mod`, `SOLUCIONARIO.md`) **no**
  se publica: está en `.gitignore`.
- Material del libro de Galindo, Montecinos y Ortiz (PDF, códigos, datos):
  **no** se publica. Citarlo está bien.
- El handout se compila con pdfLaTeX; las slides con XeLaTeX + Biber.
- `crash_course/handout/rbc_analytical.mod` y `examples/01_rbc/rbc_analytical.mod`
  deben ser idénticos (hay una prueba que lo exige).

**Corpus** (`examples/`):
- Solo código de fuente real y atribuida, o verificado en Dynare por una
  persona. Registra cada archivo en `examples/SOURCES.md`.
- Los ejemplos de más de 12 000 caracteres no se usan como few-shot (nunca se
  recortan).

**MacroBuilt y claves de API**:
- Cada usuario trae su propia clave (BYOK). En un Space público nunca se usa
  la clave del servidor, salvo que el dueño active
  `MACROBUILT_ALLOW_SERVER_KEY=1`.
- Nunca escribas una clave en el código, en un test, en un log ni en un
  mensaje de error. `.env` está en `.gitignore`.
- Las pruebas no pueden llamar a una API real: simula `_call_llm` o el SDK.

**Privacidad**:
- Los datos crudos de la encuesta (`**/research/data/*.csv`) tienen correos:
  nunca se versionan.
- No publiques correos ni datos personales de terceros.

**Git**:
- Rama de trabajo: `first_branch`; se integra a `main` por pull request.
- No edites `.github/` sin que el dueño lo pida.

---

## Comandos útiles

```bash
pip install -r requirements-dev.txt                       # dependencias + pytest
python -m pytest tests/ -q                                # pruebas
python dynare_translate/core/verifier.py examples/*/*.mod # auditar el corpus
python app.py                                             # app local (Gradio)
```

En MATLAB:

```matlab
addpath('C:\dynare\7.2\matlab')   % solo la carpeta matlab de Dynare
cd crash_course/handout
dynare rbc_analytical             % caso base
dynare rbc_analytical -DDELTA1=1  % experimento delta = 1
```
