"""Prueba de humo de la interfaz (se omite si Gradio no está instalado)."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

pytest.importorskip("gradio")

import app  # noqa: E402


def test_build_demo():
    demo = app.build_demo()
    assert demo is not None


def test_golden_mod_loads():
    assert "model" in app._load_golden_mod()


def test_do_translate_without_key_shows_message(monkeypatch):
    for var in ("DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("SPACE_ID", "usuario/macrobuilt")
    code, report, expl = app.do_translate("var y;", False, "deepseek", "", "")
    assert code == "" and "propia clave" in report
