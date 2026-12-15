"""Testes de W5-E1R, inclusive simulação do seletor e revalidação do cache."""
import io
import os
from pathlib import Path
from zipfile import ZipFile
import nbformat
import pytest
from scripts import w5r_boot as b
from scripts.w5r_notebook import notebook, MODELO, SELO, INVENTARIO


def test_publico():
    n=nbformat.read(MODELO,4)
    assert n==notebook()
    assert len(INVENTARIO)==len(set(INVENTARIO))==76
    assert {"codigo/w4/col_b/dossier.py","codigo/w4/col_b/identity.py",
            "codigo/src/w3_normal.py","codigo/data/ledger/records.jsonl"}<=set(INVENTARIO)
    for c in n.cells:
        assert not any(x in c.source for x in ["drive.google.","/workspace/","POSTED_ANONYMOUS:","data:image/","Matrícula"])
        if c.cell_type=="code":
            assert not c.outputs and c.execution_count is None
            compile(c.source,c.id,"exec")


@pytest.mark.parametrize("modo",["A","C","b",None,""])
def test_modo(modo,tmp_path):
    with pytest.raises(ValueError,match="Modo inválido"):
        b.entrada(modo,tmp_path/"cache",widget=lambda:pytest.fail("abriu seletor"))


@pytest.mark.parametrize("retorno,motivo",[
    ({},"cancelada"),({"1":b"a","2":b"b"},"duplicada"),({b.NOME:b"fora"},"errado"),
    (KeyboardInterrupt,"interrompida"),(EOFError,"interrompida")])
def test_widget(tmp_path,retorno,motivo,capsys):
    cwd=Path.cwd()
    def widget():
        texto=capsys.readouterr().out
        assert b.NOME in texto and texto.rstrip().endswith(b.AVISO)
        if isinstance(retorno,type):
            raise retorno()
        return retorno
    with pytest.raises(ValueError,match=motivo):
        b.entrada("B",tmp_path/"cache",widget=widget)
    assert cwd==Path.cwd() and not (tmp_path/"cache").exists()


def test_hash_e_ausencia(tmp_path):
    with pytest.raises(FileNotFoundError):
        b.entrada("B",tmp_path/"c",local=str(tmp_path/b.NOME))
    buf=io.BytesIO()
    with ZipFile(buf,"w") as z:
        z.writestr("foo","bar")
    with pytest.raises(ValueError,match="errado"):
        b.entrada("B",tmp_path/"c",widget=lambda:{"outro.zip":buf.getvalue()})
    with pytest.raises(ValueError,match="divergente"):
        b.validar_mc(b.entrada("B",tmp_path/"c",widget=lambda:{b.NOME:buf.getvalue()}))


@pytest.mark.skipif(not os.getenv("W5R_RECURSOS"),reason="requer inventário autorizado")
def test_adulteracao():
    recursos=Path(os.environ["W5R_RECURSOS"]).read_bytes()
    itens=b.recursos(recursos,SELO,INVENTARIO)
    for nome in [b.V2,"codigo/src/w3_normal.py","BASE.sha256","atlas/dados.js","FIGURAS/V01-atores.png","codigo/w4/col_b/dossier.py","insumos/ledger/ledger_links.json","extra.py"]:
        buf=io.BytesIO()
        with ZipFile(buf,"w",8) as z:
            for k,v in {**itens,nome:b"x"}.items():
                z.writestr(k,v)
        with pytest.raises(ValueError):
            b.recursos(buf.getvalue(),SELO,INVENTARIO)


@pytest.mark.skipif(not os.getenv("W5R_RECURSOS"),reason="requer MC1 e inventário autorizados")
def test_cache(tmp_path):
    mc=Path(os.environ["W5_MC1"]).read_bytes()
    cache=tmp_path/"c"
    def widget():
        return {b.NOME:mc}
    cache.write_bytes(b"divergente")
    novo=b.entrada("B",cache,widget=widget)
    itens=b.recursos(Path(os.environ["W5R_RECURSOS"]).read_bytes(),SELO,INVENTARIO)
    _,copia=b.extrair(itens,novo,cache)
    assert cache.read_bytes()==mc==copia.read_bytes()
    assert b.entrada("B",cache,widget=lambda:pytest.fail("abriu seletor"))==mc
    with pytest.raises(ValueError,match="cancelada"):
        b.entrada("B",tmp_path/"outra",widget=lambda:{})
    assert b.validar_mc(b.entrada("B",tmp_path/"outra",widget=widget))==mc
