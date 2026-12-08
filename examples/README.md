# Biblioteca de ejemplos (`.mod`)

Corpus de referencia del proyecto. Sirve a dos públicos:

- **Personas**: modelos completos y comentados para estudiar o reutilizar.
- **La IA de MacroBuilt**: `dynare_translate/core/prompts.py` toma de aquí los
  ejemplos few-shot. Solo usa los que pasan el verificador, prioriza uno por
  carpeta temática y omite los de más de 12 000 caracteres (nunca los recorta:
  un `.mod` truncado enseñaría código roto).

## Organización

```
examples/
  01_rbc/                 Real Business Cycle
  02_new_keynesian/       New Keynesian (RANK)
  03_open_economy/        Economías abiertas (SOE, dos países)        — pendiente
  04_financial_frictions/ BGG, Gertler–Karadi                         — pendiente
  05_advanced/            TANK, HANK, mercados incompletos            — pendiente
  SOURCES.md              Procedencia y estado de verificación de cada archivo
```

## Reglas para añadir un ejemplo

1. **Fuente real y atribuida**, o modelo escrito por el equipo y **corrido en
   Dynare** por una persona. No se aceptan `.mod` generados por IA sin esa
   corrida: el objetivo del corpus es enseñar código que funciona.
2. Encabezado con modelo, referencia, versión de Dynare, descripción y autor.
3. Respeta la licencia de origen y regístralo en [`SOURCES.md`](SOURCES.md).
4. Debe pasar el verificador estático:
   ```bash
   python dynare_translate/core/verifier.py examples/<carpeta>/<archivo>.mod
   ```
5. Idealmente, córrelo en Dynare y anota la versión en `SOURCES.md`.
