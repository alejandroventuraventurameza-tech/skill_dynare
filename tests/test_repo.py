"""Pruebas de integridad del repositorio (enlaces, corpus y sincronía)."""

import glob
import os
import re
import sys
from urllib.parse import unquote

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from dynare_translate.core.prompts import load_verified_examples  # noqa: E402
from dynare_translate.core.verifier import analyze  # noqa: E402

DOCS_WITH_LINKS = [
    "README.md",
    "crash_course/README.md",
    "crash_course/taller/README.md",
    "crash_course/slides/README.md",
    "examples/README.md",
    "docs/README.md",
    "docs/startup/README.md",
]

_MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
_HTML_LINK = re.compile(r"""(?:src|href)=["']([^"']+)["']""")


def _local_targets(md_path):
    text = open(os.path.join(ROOT, md_path), encoding="utf-8").read()
    for target in _MD_LINK.findall(text) + _HTML_LINK.findall(text):
        if re.match(r"^(https?:|mailto:|#)", target):
            continue
        yield unquote(target.split("#")[0])


@pytest.mark.parametrize("md_path", DOCS_WITH_LINKS)
def test_local_links_exist(md_path):
    base = os.path.dirname(os.path.join(ROOT, md_path))
    missing = [t for t in _local_targets(md_path)
               if t and not os.path.exists(os.path.normpath(os.path.join(base, t)))]
    assert not missing, f"{md_path}: enlaces rotos {missing}"


def test_corpus_passes_static_verifier():
    paths = sorted(glob.glob(os.path.join(ROOT, "examples", "**", "*.mod"),
                             recursive=True))
    assert paths, "examples/ no tiene modelos"
    failing = [os.path.relpath(p, ROOT) for p in paths
               if not analyze(open(p, encoding="utf-8").read()).ok]
    assert not failing, f"No pasan el verificador: {failing}"


def test_every_example_is_registered_in_sources():
    sources = open(os.path.join(ROOT, "examples", "SOURCES.md"), encoding="utf-8").read()
    for path in glob.glob(os.path.join(ROOT, "examples", "**", "*.mod"), recursive=True):
        rel = os.path.relpath(path, os.path.join(ROOT, "examples")).replace(os.sep, "/")
        assert f"`{rel}`" in sources, f"{rel} no está en examples/SOURCES.md"


def test_crash_course_model_matches_example_copy():
    a = open(os.path.join(ROOT, "crash_course/handout/rbc_analytical.mod"), encoding="utf-8").read()
    b = open(os.path.join(ROOT, "examples/01_rbc/rbc_analytical.mod"), encoding="utf-8").read()
    assert a == b, "Las dos copias de rbc_analytical.mod se desincronizaron"


def test_fewshot_examples_are_never_truncated():
    examples = load_verified_examples()
    assert examples, "No hay ejemplos few-shot"
    for rel, code in examples:
        full = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        assert code == full, f"{rel} se recortó"


def test_env_example_has_no_real_key():
    assert not os.path.exists(os.path.join(ROOT, ".env.example")) or \
        "sk-" not in re.sub(r"#.*", "", open(os.path.join(ROOT, ".env.example")).read())
