# Procedencia del corpus

Registro de cada `.mod` de `examples/`: de dónde viene, quién lo escribió y
cómo se verificó. Mantenerlo al día es obligatorio: el corpus alimenta los
ejemplos few-shot del traductor, así que un archivo dudoso enseña errores.

| Archivo | Modelo | Fuente / autor | Estático | En Dynare |
|---|---|---|:---:|:---:|
| `01_rbc/rbc_analytical.mod` | RBC con trabajo endógeno; calibración de King y Rebelo (1999); switch `-DDELTA1=1` para δ = 1 | Alejandro Ventura. Modelo de referencia del crash course (copia idéntica de `crash_course/handout/rbc_analytical.mod`) | ✅ | ✅ 7.1 y 7.2 (MATLAB R2026a): estado estacionario, BK e IRF contrastados con el handout |
| `01_rbc/RBC_BarroKing.mod` | RBC con preferencias Barro–King (elasticidad de Frisch separable); corre con η = 1 y η = 2 | Solución de un *problem set* de Macroeconomía III (Universidad del Pacífico, 2026-I) | ✅ | ⏳ por confirmar |
| `02_new_keynesian/NK_Government.mod` | NK con Calvo, dinero y gasto público AR(1); Galí (2015), cap. 3 | Solución de un *problem set* de Macroeconomía III (Universidad del Pacífico, 2026-I) | ✅ | ⏳ por confirmar |

**Estático**: pasa `python dynare_translate/core/verifier.py <archivo>`.
**En Dynare**: alguien lo corrió y revisó el resultado. Anota versión y qué se revisó.

## Fuentes recomendadas para crecer

- Johannes Pfeifer, [DSGE_mod](https://github.com/JohannesPfeifer/DSGE_mod): réplicas verificadas de papers clásicos.
- [Macroeconomic Model Data Base (MMB)](https://www.macromodelbase.com/): modelos estandarizados. Tiene licencia propia; se usa como referencia local (`mmb-rep-master/` está en `.gitignore`).
- Ejemplos oficiales de Dynare (carpeta `examples/` de la instalación) y su manual.
- Repositorios de autores y materiales de escuelas de verano, siempre con atribución.
