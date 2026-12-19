"""Sincroniza somente funções públicas na célula base da projeção W6-N."""
import ast
import sys
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "notebooks/W6N_E1R_r8_2.ipynb"
SOURCE = {
    "mc1_data": "check resolve",
    "mc1_relations": "RULE RAW_RULE SCENARIOS build_relations scenario",
    "mc1_ledger": "value_hash",
    "w3_query": "WINDOWS VERSION window frames count_cell contingency",
    "w3_ledger": "HEADER aggregate",
    "w3_behavior": "composition model_cell channel_adjusted",
    "w3_review": "ORDER implication operational",
}


def extract():
    parts = ['''#@title Preparação C · Funções públicas de W2 e W3
# Gerada por scripts/w6n_sync.py. Alterar as funções na origem.
import html
from collections import Counter
from datetime import datetime
from hashlib import sha256
from itertools import product
from types import SimpleNamespace
from IPython.display import display, HTML, Markdown

versoes, instalados = perfil()
import altair as alt
import pandas as pd
import vl_convert as vl
from PIL import Image as PILImage
MEMBER = MEMBRO''']
    for module, names in SOURCE.items():
        src = (ROOT / "src" / (module + ".py")).read_text(encoding="utf-8")
        parts.append(f"# src/{module}.py")
        nodes = {}
        for node in ast.parse(src).body:
            if isinstance(node, ast.FunctionDef):
                nodes[node.name] = node
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                nodes[node.targets[0].id] = node
        parts.extend(ast.get_source_segment(src, nodes[key]) for key in names.split())
    return "\n\n".join(parts)


if __name__ == "__main__":
    nb = nbformat.read(MODEL, as_version=4)
    base, = [c for c in nb.cells if c.id == "base"]
    if sys.argv[1:] == ["--write"]:
        base.source = extract()
        nbformat.write(nb, MODEL)
    elif sys.argv[1:] or base.source != extract():
        sys.exit("Confira as fontes e use --write para sincronizar o modelo.")
    else:
        print("Célula base sincronizada com os módulos públicos.")
