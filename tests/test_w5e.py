import io
import os
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import stat

import nbformat
import pytest

from scripts import w5e_colab as b
from scripts.w5e_notebook import notebook, RAIZ


def test_limpo():
    n = nbformat.read(RAIZ/"notebooks/W5E1_Colab.ipynb",4)
    assert n == notebook()
    for c in n.cells:
        assert "drive.google" not in c.source and "/workspace/" not in c.source
        if c.cell_type == "code":
            assert not c.outputs and c.execution_count is None
            compile(c.source,"celula","exec")
    assert [r for r in (RAIZ/"requirements-colab.txt").read_text().splitlines() if not r.startswith("#")] == [
        k+"=="+v for k,v in b.EXTRAS.items()]


def test_ausencias_e_hash(tmp_path):
    with pytest.raises(FileNotFoundError,match="Pacote W5"):
        b.preparar(None,None)
    p = tmp_path/"exemplo.zip"
    p.write_bytes(b"teste")
    with pytest.raises(FileNotFoundError,match="MC1"):
        b.preparar(p,None)
    with pytest.raises(ValueError,match="Hash divergente do ZIP MC1"):
        b.preparar(p,p)


@pytest.mark.parametrize("nome",["../fora","/absoluto","disco:arquivo","a\\b","x/./y","a//b","link","duplicado"])
def test_inseguro(nome):
    buf = io.BytesIO()
    with ZipFile(buf,"w") as z:
        info = ZipInfo(nome)
        if nome == "link":
            info.external_attr = (stat.S_IFLNK|0o777)<<16
        z.writestr(info,b"alvo")
        if nome == "duplicado":
            z.writestr(nome.upper(),b"outro")
    with ZipFile(buf) as z, pytest.raises(ValueError):
        b.validar_zip(z)


def test_crc():
    buf = io.BytesIO()
    with ZipFile(buf,"w") as z:
        z.writestr("a",b"abcde")
    with ZipFile(io.BytesIO(buf.getvalue().replace(b"abcde",b"abcdf"))) as z, pytest.raises(ValueError,match="CRC"):
        b.validar_zip(z)


def test_perfil(monkeypatch):
    original = b.metadata.version
    def diferente(nome):
        return "0.0.1" if nome=="pandas" else original(nome)
    monkeypatch.setattr(b.metadata,"version",diferente)
    with pytest.raises(ValueError,match="Reinicie"):
        b.perfil(False)


@pytest.mark.skipif(not os.getenv("W5_PACOTE"),reason="requer arquivos autorizados")
def test_raiz_e_adulteracao(tmp_path,monkeypatch):
    w, mc = b.escolher()
    p = tmp_path/"outra.zip"
    def embrulhar(alvo):
        with ZipFile(w) as origem, ZipFile(p,"w") as z:
            for n in origem.namelist():
                z.writestr("Pasta alternativa/subpasta/"+n,origem.read(n)+(b"x" if alvo==n else b""))
    embrulhar(None)
    raiz, path, info = b.preparar(p,mc)
    assert path.is_absolute() and (raiz/"codigo/src/w5.py").is_file()
    assert info["manifesto"]==158 and info["base"]==31
    for n in ["MANIFESTO.sha256","BASE.sha256","codigo/src/w5.py"]:
        embrulhar(n)
        with pytest.raises(ValueError,match="Hash divergente"):
            b.preparar(p,mc)
    monkeypatch.setattr(b,"JSON_MC1","0"*64)
    with pytest.raises(ValueError,match="JSON MC1"):
        b.preparar(w,mc)


@pytest.mark.skipif(not os.getenv("W5_PACOTE"),reason="requer arquivos autorizados")
def test_retomada(tmp_path):
    import subprocess
    import sys
    script = """
from w5e_colab import *
os.environ['MC1_MARITACA']='obsoleto'
os.environ['MC1_REBUILD_NORMAL']='0'
os.environ['W5_ROOT']='obsoleto'
ultimo = None
for tentativa in (1,2):
    r,mc,_ = preparar(*escolher())
    v,_ = perfil(False)
    d = iniciar(r,mc)
    assert r != ultimo and 'MC1_MARITACA' not in os.environ
    assert sys.path[0]==str(r/'codigo') and os.environ['MC1_REBUILD_NORMAL']=='1'
    assert Path(sys.modules['src.w5'].__file__).resolve().is_relative_to(r)
    assert controles(d)['V04']==132
    ultimo = r
"""
    subprocess.run([sys.executable,"-c",script],cwd=tmp_path,
                   env=dict(os.environ,PYTHONPATH=str(RAIZ/"scripts")),check=True)
