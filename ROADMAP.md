# Hoja de ruta

## Objetivo

Que una persona y una IA puedan programar modelos DSGE en Dynare correctamente.
Para eso el repo combina tres piezas que se refuerzan entre sí:

| Pieza | Para qué |
|---|---|
| **Crash course** (`crash_course/`) | Enseñar a escribir y leer un `.mod`, del papel al código |
| **Base de conocimiento** (`context/`, `examples/`) | Darle a la IA reglas y ejemplos verificados |
| **MacroBuilt** (`app.py`, `dynare_translate/`) | Traducir un modelo derivado a mano y auditarlo sin IA |

Se avanza por sesiones cortas, con una meta concreta por sesión. Calidad antes
que volumen: cinco ejemplos perfectos valen más que quinientas páginas a medias.

Estado: ✅ hecho · 🚧 en curso · ⬜ pendiente

---

## Fase 1 — Fundamentos y RBC

- ✅ Estructura del repositorio
- ✅ Base de conocimiento `context/DYNARE_CONTEXT.md`: sintaxis, errores
  frecuentes, timing oficial, valores por defecto de `stoch_simul`
- ✅ RBC con trabajo comentado y **corrido en Dynare 7.1/7.2**
  (`examples/01_rbc/rbc_analytical.mod`)
- ✅ Crash course: handout (73 pp.), slides (57) y taller con 20 huecos
- 🚧 Ingesta del manual oficial de Dynare, sección por sección
- ⬜ Cheatsheet de comandos de una página
- ⬜ Plantilla de entrada para el traductor (qué debe entregar el investigador)

## Fase 2 — New Keynesian

- 🚧 NK con gobierno y dinero, Galí (2015) cap. 3
  (`examples/02_new_keynesian/NK_Government.mod`; falta confirmarlo en Dynare)
- ⬜ NK básico de tres ecuaciones con regla de Taylor
- ⬜ NK con hábitos y costos de ajuste de capital
- ⬜ Guía de especificación de reglas de Taylor (principio de Taylor, determinación)

## Fase 3 — Economía abierta

- ⬜ SOE básico (Galí y Monacelli)
- ⬜ Tipo de cambio, UIP y sus variantes
- ⬜ Dos países y mercados incompletos
- ⬜ Caso de prueba real: Corsetti y Müller (2006), *Twin Deficits*

## Fase 4 — Fricciones financieras

- ⬜ Acelerador financiero (Bernanke, Gertler y Gilchrist, 1999)
- ⬜ Intermediarios financieros (Gertler y Karadi, 2011)

## Fase 5 — Modelos avanzados

- ⬜ TANK como puerta de entrada a HANK
- ⬜ HANK básico y mercados incompletos

## Transversal — Crash course

- ⬜ Guion docente para dictar la sesión de 3 horas
- ⬜ Módulo de simulaciones (momentos empíricos, `periods`, semillas)
- ⬜ Módulo de evidencia empírica (datos, filtro HP, comparación con el modelo)
- ⬜ Video de instalación de MATLAB y Dynare

## Transversal — MacroBuilt y herramientas

- ✅ Verificador estático determinista (conteos, símbolos, parámetros, BK)
- ✅ Traductor con auto-reparación y OCR de pizarra
- ✅ Bootcamp interactivo de 4 lecciones
- ✅ Cada usuario usa su propia clave de API (BYOK)
- ⬜ Verificación dinámica: correr cada `.mod` del corpus en Dynare/Octave en CI
- ⬜ Parser multiarchivo (`@#include`) para auditar los modelos del MMB
- ⬜ Plantillas por tipo de modelo y más lecciones en el bootcamp
- ⬜ Guías de calibración y de estimación bayesiana

---

## Criterio de calidad de los ejemplos

Cada `.mod` del corpus debe tener:

1. Encabezado con modelo, referencia, versión de Dynare, descripción y fuente.
2. Comentarios en cada bloque y en cada ecuación (intuición económica).
3. Estado estacionario analítico cuando sea posible.
4. Verificación estática aprobada y, en lo posible, una corrida en Dynare.
5. Registro de procedencia en `examples/SOURCES.md`.

---

## Bitácora

| Fecha | Hito |
|---|---|
| 2026-05-23 | Estructura base del repositorio |
| 2026-06-20 | Visión: un traductor de DSGE a Dynare; el investigador deriva, la IA transcribe |
| 2026-06-21 | MacroBuilt en línea: verificador, traductor, OCR y bootcamp; despliegue en Hugging Face |
| 2026-06-23 | Presentado como proyecto final (formato *startup*) de Data Science con Python; archivo en `docs/startup/` |
| 2026-10-19 | Manual oficial ingerido en la base de conocimiento; `rbc_analytical.mod` corrido en Dynare |
| 2026-11-05 | Crash course completo: handout, slides y taller |
| 2026-12-08 | Crash course abierto a todos; nuevo README; MacroBuilt con clave propia de cada usuario; reorganización del repo |
