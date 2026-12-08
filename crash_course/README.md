# Un crash course de Dynare

**Del papel al código: un modelo RBC en Dynare.** Material abierto para cualquier
persona que quiera aprender a llevar un modelo DSGE de la pizarra a Dynare.
Autores: Alejandro Ventura y Marcelo Echevarría (Universidad del Pacífico).

El curso recorre un solo modelo de punta a punta: un RBC con trabajo endógeno y
calibración de King y Rebelo (1999). Primero se deriva a mano (condiciones de primer
orden, estado estacionario, log-linealización, Blanchard–Kahn). Luego se programa en
Dynare y se interpreta cada número que imprime.

## Qué hay en esta carpeta

| Carpeta | Qué contiene | Para qué |
|---|---|---|
| [`handout/`](handout/) | `handout_dynare.pdf` (73 págs.) y su `.tex` | La teoría y Dynare, paso a paso, con ejercicios |
| [`slides/`](slides/) | `crash_course_dynare_slides.pdf` (57 láminas) y sus fuentes | La sesión guiada de 3 horas |
| [`taller/`](taller/) | `rbc_taller.mod` con 20 huecos y su guía | Programar el modelo uno mismo, con puntos de control |
| [`handout/cuatro_formas/`](handout/cuatro_formas/) | El mismo modelo escrito de cuatro maneras | Comparar niveles/logaritmos y lineal/no lineal |

Scripts de apoyo en `handout/`:

- `rbc_analytical.mod`: el modelo completo, la referencia del curso.
- `graficar_irfs.m`: dibuja las IRF en porcentaje del estado estacionario.
- `reconstruir_irf.m`: rearma las IRF a mano a partir de `oo_.dr`.

## Cómo usarlo

1. **Instala MATLAB y Dynare.** Dynare es gratuito: https://www.dynare.org/download/
   (probado con Dynare 7.1 y 7.2). En MATLAB, agrega **solo** la carpeta `matlab` de
   Dynare al path, sin subcarpetas:
   ```matlab
   addpath C:\dynare\7.2\matlab                 % Windows
   addpath /Applications/Dynare/7.2/matlab      % macOS
   ```
2. **Lee el handout**, capítulos 1 y 2 (el modelo en la pizarra).
3. **Haz el taller** (`taller/README.md`) con el capítulo 3 del handout al lado.
4. **Interpreta los resultados** con la sección 3.8 del handout o la sección
   "Resultados" de las slides. Luego sigue con los ejercicios del capítulo 4.

Si prefieres Octave (gratuito), Dynare también funciona sobre él; revisa en la página
de descargas la versión compatible.
