import os
from pathlib import Path
import json
import nbformat
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_structure():
    doc = nbformat.read(ROOT/"notebooks/TenantThread.ipynb", as_version=4)
    nbformat.validate(doc)
    md = [c.source for c in doc.cells if c.cell_type == "markdown"]
    assert len([s for s in md if s.startswith("# ")]) == 5
    assert [s.split('"')[1] for s in md if s.startswith("<a id=")] == [f"c{i}" for i in range(1,13)]
    text = "\n".join(c.source for c in doc.cells)
    assert all(text.index(f"vista('V0{i}')") < text.index('id="c6"') for i in range(1,8))
    assert not any(k in text for k in ("drive.google", "data:image", "/workspace/", "20460605_"))
    assert all(not c.outputs and c.execution_count is None for c in doc.cells if c.cell_type == "code")


@pytest.mark.skipif("W5_ROOT" not in os.environ, reason="pacote reservado")
def test_parity():
    from src.w5 import Dossier, VIEWS
    root = Path(os.environ["W5_ROOT"])
    d = Dossier(root)
    assert all(d.view(v).startswith(b"\x89PNG") for v in VIEWS)
    assert len(d.events)==27 and len(d.logic)==9
    assert all(len(d.trace(f"CF-Q{i}")[1]) for i in (1,2,3))
    assert d.summary() == json.loads((root/"logs/cli.json").read_text())
    assert list(d.models().cobertura)==[384,384,384,417,380,53,50]
