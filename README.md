---
title: MacroBuilt
emoji: 🧪
colorFrom: indigo
colorTo: blue
sdk: gradio
python_version: "3.12"
app_file: app.py
pinned: false
license: mit
---

<div align="center">

# skill_dynare

**Programar modelos DSGE en Dynare, y programarlos bien.**<br>
Un crash course abierto, una base de conocimiento para IA y MacroBuilt, un traductor con verificación automática.

Alejandro Ventura · Universidad del Pacífico

[![Dynare](https://img.shields.io/badge/Dynare-7.x-1f4e79)](https://www.dynare.org/download/)
[![MATLAB](https://img.shields.io/badge/MATLAB-R2020a%2B-e16737)](https://www.mathworks.com/products/matlab.html)
[![Idioma](https://img.shields.io/badge/idioma-español-c0392b)](#)
[![Demo](https://img.shields.io/badge/demo-Hugging%20Face-ffcc4d?logo=huggingface&logoColor=black)](https://huggingface.co/spaces/resaca2014/dynare-translate)
[![Licencia](https://img.shields.io/badge/licencia-MIT-2ea44f)](LICENSE)

<a href="crash_course/handout/handout_dynare.pdf"><img src="assets/readme/card_handout.png" height="190" alt="Handout del crash course"></a>&nbsp;&nbsp;
<a href="crash_course/slides/crash_course_dynare_slides.pdf"><img src="assets/readme/card_slides.png" height="190" alt="Slides del crash course"></a>&nbsp;&nbsp;
<a href="crash_course/taller/"><img src="assets/readme/card_taller.png" height="190" alt="Taller práctico"></a>

[**Handout**](crash_course/handout/handout_dynare.pdf) ·
[**Slides**](crash_course/slides/crash_course_dynare_slides.pdf) ·
[**Taller**](crash_course/taller/) ·
[**Empieza aquí**](crash_course/README.md) ·
[**Demo de MacroBuilt**](https://huggingface.co/spaces/resaca2014/dynare-translate)

</div>

---

> **¿Por qué ChatGPT, Claude o Gemini se equivocan tanto al programar en Dynare, y cómo aprender a hacerlo bien?**
> La sintaxis de Dynare es muy particular y hay poco material de calidad en internet. Por eso la IA entrega código con errores en el *timing* del capital, en el conteo de ecuaciones o en la condición de Blanchard–Kahn, y quien recién empieza no tiene cómo notarlo. Este repositorio ataca el problema desde dos frentes: **enseñar** a leer y escribir un `.mod` línea por línea, y **verificar** automáticamente el código antes de usarlo.

<div align="center">
<img src="assets/readme/irf_rbc.png" width="760" alt="Funciones de impulso-respuesta del modelo RBC del crash course">
<br>
<sub>Respuesta de la economía a un choque de productividad de una desviación estándar: el modelo RBC del crash course, resuelto en Dynare 7.1.</sub>
</div>

---

## Qué hay en este repositorio

| Componente | Qué es | Dónde | Estado |
|---|---|---|---|
| **Crash course de Dynare** | Curso abierto: handout de 73 páginas, 57 slides y un taller con 20 huecos para programar un RBC de punta a punta | [`crash_course/`](crash_course/) | ✅ Completo |
| **MacroBuilt** | App que traduce a Dynare un modelo derivado a mano (texto o foto de pizarra) y lo audita con un verificador determinista | [`app.py`](app.py), [`dynare_translate/`](dynare_translate/) | ✅ [En línea](https://huggingface.co/spaces/resaca2014/dynare-translate) |
| **Base de conocimiento** | Guía de sintaxis, errores frecuentes y ejemplos `.mod` verificados, pensada para que una IA programe Dynare correctamente | [`context/`](context/), [`examples/`](examples/) | 🚧 En construcción |

---

## 📘 Crash course de Dynare

*Del papel al código: un modelo RBC en Dynare.* Un solo modelo, un RBC con trabajo endógeno calibrado como en King y Rebelo (1999), recorrido de principio a fin. Primero se deriva a mano: condiciones de primer orden, estado estacionario, log-linealización y Blanchard–Kahn. Después se programa en Dynare y se explica cada número que imprime.

| Paso | Qué hacer | Material |
|:---:|---|---|
| 1 | Instalar MATLAB y Dynare; agregar al *path* **solo** la carpeta `matlab` de Dynare | [`crash_course/README.md`](crash_course/README.md) |
| 2 | Leer los capítulos 1 y 2: la motivación y el modelo en la pizarra | [Handout](crash_course/handout/handout_dynare.pdf) |
| 3 | Completar los 20 huecos de `rbc_taller.mod` y comparar con los puntos de control | [`crash_course/taller/`](crash_course/taller/) |
| 4 | Interpretar las IRF ecuación por ecuación (handout §3.8 o slides, "Resultados") | [Slides](crash_course/slides/crash_course_dynare_slides.pdf) |
| 5 | Resolver los ejercicios del capítulo 4 | [Handout](crash_course/handout/handout_dynare.pdf) |

<details>
<summary><b>Scripts de apoyo incluidos</b></summary>

| Archivo | Para qué sirve |
|---|---|
| [`rbc_analytical.mod`](crash_course/handout/rbc_analytical.mod) | El modelo completo, la referencia del curso |
| [`graficar_irfs.m`](crash_course/handout/graficar_irfs.m) | Dibuja las IRF en porcentaje del estado estacionario, listas para presentar |
| [`reconstruir_irf.m`](crash_course/handout/reconstruir_irf.m) | Rearma las IRF a mano desde `oo_.dr`, para entender el orden DR |
| [`cuatro_formas/`](crash_course/handout/cuatro_formas/) | El mismo modelo en niveles y en logaritmos, lineal y no lineal |

</details>

---

## 🧪 MacroBuilt

<div align="center">
<img src="assets/readme/macrobuilt_logo.png" width="340" alt="MacroBuilt">
</div>

MacroBuilt toma la economía que el investigador ya derivó a mano (condiciones de primer orden, vaciado de mercados, leyes de movimiento) y la traduce a un `.mod` que corre, explicado bloque por bloque. **El economista hace el trabajo económico; la herramienta, el técnico.**

- **Traducir**: texto o foto de pizarra → `.mod` comentado.
- **Verificar offline**: auditoría sin IA y sin clave de API.
- **Bootcamp**: lecciones cortas que se autocorrigen con el verificador.

**Cada persona usa su propia clave de API** (DeepSeek, OpenAI o Anthropic). La clave viaja solo con la solicitud, no se guarda y el costo va a la cuenta de quien traduce: con DeepSeek, del orden de un centavo de dólar por traducción. El verificador, el bootcamp y el OCR no necesitan clave.

Antes de entregar nada, un **verificador determinista** (sin IA y con pruebas automáticas) revisa el código:

- número de ecuaciones = número de variables;
- símbolos declarados y parámetros con valor;
- clasificación de variables de estado y de salto para Blanchard–Kahn.

<div align="center">
<img src="assets/readme/arquitectura.png" width="820" alt="Arquitectura de MacroBuilt">
</div>

<details>
<summary><b>Correrlo en local</b></summary>

```bash
pip install -r requirements-dev.txt   # app + pytest
python app.py                         # abre la interfaz en http://127.0.0.1:7860
python -m pytest tests/ -q            # pruebas (no llaman a ninguna API)
```

En local puedes pegar la clave en la app o, si prefieres no pegarla cada vez, copiar `.env.example` a `.env` y escribirla ahí. El verificador también funciona desde la terminal:

```bash
python dynare_translate/core/verifier.py examples/01_rbc/rbc_analytical.mod
```

<sub>Si despliegas tu propio Space en Hugging Face, la app ignora las claves del servidor para que nadie gaste la tuya. Para cambiarlo, define `MACROBUILT_ALLOW_SERVER_KEY=1`.</sub>

</details>

---

## Estructura del repositorio

```
skill_dynare/
├── crash_course/          # Curso abierto de Dynare
│   ├── handout/           #   handout (PDF + .tex), modelo de referencia y scripts
│   ├── slides/            #   diapositivas Beamer (PDF + fuentes)
│   └── taller/            #   rbc_taller.mod con 20 huecos + guía
├── context/               # Base de conocimiento de Dynare para IA
├── examples/              # Biblioteca de .mod verificados, con procedencia
├── app.py                 # MacroBuilt: interfaz Gradio
├── dynare_translate/core/ # verificador, traductor, prompts, OCR y bootcamp
├── tests/                 # Pruebas automáticas (pytest)
├── assets/                # Logo, imágenes del README y fotos de prueba del OCR
├── docs/startup/          # Archivo de MacroBuilt como proyecto de startup (2026)
├── AGENTS.md              # Reglas para asistentes de IA (CLAUDE.md lo importa)
└── ROADMAP.md             # Hoja de ruta y bitácora
```

## Hoja de ruta

El proyecto avanza por fases: modelos RBC, New Keynesian, economía abierta, fricciones financieras y modelos avanzados. Cada fase suma ejemplos verificados a la base de conocimiento. El detalle está en [`ROADMAP.md`](ROADMAP.md).

¿Vas a trabajar en el repo con Claude Code, Codex u otro asistente? Las reglas del proyecto están en [`AGENTS.md`](AGENTS.md).

---

<div align="center">

Hecho por **Alejandro Ventura** · Universidad del Pacífico · [Licencia MIT](LICENSE)<br>
<sub>¿Encontraste un error o tienes una sugerencia? Abre un <a href="https://github.com/alejandroventuraventurameza-tech/skill_dynare/issues">issue</a>.</sub>

</div>
