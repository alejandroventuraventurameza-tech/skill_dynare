"""Núcleo del producto: traducción y verificación de modelos DSGE a Dynare.

Capas:
- verifier:   análisis estático determinista de un archivo .mod (sin LLM).
- prompts:    system prompt a partir de la base de conocimiento y los ejemplos.
- translator: entrada económica -> .mod con el proveedor LLM que elija el
              usuario (DeepSeek, OpenAI o Anthropic), usando su propia clave.
- ocr:        foto de pizarra -> texto (PaddleOCR PP-OCRv4 vía ONNX Runtime).
- bootcamp:   lecciones interactivas autocorregidas con el verificador.
"""

from .verifier import analyze, Report  # noqa: F401
