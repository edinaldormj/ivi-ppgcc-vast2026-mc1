"""Regressões da projeção W6-N. Nunca persistir as saídas na árvore pública."""
import math
import os
import re
from collections import Counter
from fractions import Fraction
from pathlib import Path

import nbformat
import pytest

from scripts.w6n_sync import MODEL, extract

NB = nbformat.read(MODEL, as_version=4)
CODE = {c.id: c.source for c in NB.cells if c.cell_type == "code"}


def test_projecao_limpa():
    nbformat.validate(NB)
    assert len(set(c.id for c in NB.cells)) == len(NB.cells) == 57
    assert len(CODE) == 30
    assert NB.metadata.colab == {"provenance": []}
    for c in NB.cells:
        assert not c.get("outputs") and c.get("execution_count") is None
        assert not c.get("attachments") and set(c.metadata) <= {"id","cellView","jupyter"}
    for key, code in CODE.items():
        compile(code, key, "exec")
    raw = MODEL.read_text(encoding="utf-8")
    assert not re.search(r"(?:drive|docs)\.google|research\.google\.com/drive|[A-Za-z0-9+/]{120,}|data:image|b64decode|recursos\.bin", raw)


def test_modulos():
    assert CODE["base"] == extract()


def test_seletor(tmp_path):
    ns = {}
    exec(CODE["preparo"], ns)
    for bad in ({}, {"outro.zip": b"invalido"}, {"a": b"", "b": b""}):
        with pytest.raises(ValueError):
            ns["entrada"]("B", tmp_path/"cache", widget=lambda: bad)
    with pytest.raises(ValueError):
        ns["validar_mc"](b"invalido")


@pytest.fixture(scope="module")
def sessao(tmp_path_factory):
    path = os.environ.get("W5R_MC1")
    if not path:
        pytest.skip("Defina W5R_MC1 em ambiente autorizado")
    ns = {}
    cache = tmp_path_factory.mktemp("mc1") / "cache"
    with pytest.MonkeyPatch.context() as patch:
        patch.delenv("W5R_RECURSOS", raising=False)
        for k, code in CODE.items():
            exec(compile(code, k, "exec"), ns)
            if k == "preparo":
                ns["CACHE"] = cache
    assert ns["entrada"]("B", cache) == Path(path).read_bytes()
    return ns


def test_unidades(sessao):
    s = sessao
    assert [len(s[k]) for k in ("R","idx","participacoes")] == [23,912,100]
    assert [len(v) for v in s["W"].values()] == [417,384,55,56]
    assert len({m["agent_id"] for m in s["M"]}) == 7
    cols = [sum(x) for x in zip(*s["mat"])]
    assert (sum(cols[:3]),sum(cols[3:]),cols[3:]) == (835,77,[28,37,12])
    assert s["vistas"] == set(range(1,12))


def test_grade_racional(sessao):
    s = sessao
    rows = s["grade"]
    keys = {(g["dimensão"],g["categoria"],g["janela"],g["modelo"]) for g in rows}
    assert len(keys) == len(rows) == 132
    assert len({(c,w) for d,c,w,_ in keys if d=="channel"}) == 24
    assert sum(d=="channel" for d,*_ in keys) == 72
    assert Counter(g["r"] is None for g in rows) == {True:16, False:116}
    for g in rows:
        w = s["W"][g["janela"]]
        def n(ms):
            return sum(m[g["dimensão"]]==g["categoria"] for m in ms)
        def by(ms,a):
            return [m for m in ms if m["agent_id"]==a]
        obs = n(w)
        expected = {"Independência": Fraction(len(w)*n(s["M"]),len(s["M"])),
                    "Referência A": Fraction(len(w)*n(s["A"]),len(s["A"])),
                    "Ajuste por agente": sum(Fraction(len(by(w,a))*n(by(s["A"],a)),len(by(s["A"],a)))
                                             for a in {m["agent_id"] for m in w})}[g["modelo"]]
        assert obs == g["O"] and len(w) == g["N_coberto"] == g["N_janela"]
        assert math.isclose(g["E"],expected,rel_tol=0,abs_tol=1e-10)
        if expected:
            assert math.isclose(g["r"],float(obs-expected)/math.sqrt(expected),rel_tol=0,abs_tol=1e-10)
        else:
            assert g["r"] is None
    b = [g for g in rows if g["dimensão"]=="channel" and g["categoria"]=="side_huddle" and g["janela"]=="B"]
    assert [x["O"] for x in b] == [72]*3
    assert [x["E"] for x in b] == pytest.approx([46.736842,11.050360,8.993960],rel=0,abs=5e-7)


def test_rede(sessao):
    assert sessao["totais"] == {"S0":483,"S1":309,"S2":483}
    assert sum(r["temporal_status"]=="futuro" for r in sessao["rel"]) == 174
    for name in ("S0","S1","S2"):
        rows = sessao["scenario"](sessao["rel"], name)
        assert len({r["source_id"] for r in rows}) == len(rows) == 912


def test_logica(sessao):
    s = sessao
    assert list(CODE).index("n82-k3") < list(CODE).index("prova")
    assert "".join(row[-1] for row in s["k3_tabela"]) == "VIFVIIVVV"
    assert len(s["fichas"]) == 7
    assert tuple(s["casos_conferidos"]) == tuple(f"L{i:02d}" for i in range(1,10))
    assert (s["d"].logic.P+s["d"].logic.Q).tolist() == "VV IF VI VF FI VI VV VV VV".split()


def test_ledger(sessao):
    d = sessao["d"]
    assert (len(d.ledger["links"]),len(d.ledger["records"])) == (158,102)
    frames = [d.trace("CF-Q"+i)[1] for i in "123"]
    assert list(map(len,frames)) == [13,13,11]
    assert len({(x.id,x.v) for frame in frames for x in frame.itertuples()}) == 31
    assert frames[0].iloc[5].id in set(frames[1].id)
    assert frames[0].iloc[5].origem == "/rounds/21/communications/25/content"
