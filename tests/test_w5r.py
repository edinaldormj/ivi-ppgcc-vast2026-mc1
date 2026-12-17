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
    assert len(INVENTARIO)==len(set(INVENTARIO))==79
    assert {"codigo/w4/col_b/dossier.py","codigo/w4/col_b/identity.py",
            "codigo/src/w3_normal.py","codigo/data/ledger/records.jsonl"}<=set(INVENTARIO)
    for c in n.cells:
        fonte = c.source.replace("data:image/png;base64,{png}", "")
        assert not any(x in fonte for x in ["drive.google.","/workspace/","POSTED_ANONYMOUS:","data:image/","Matrícula"])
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


@pytest.mark.skipif(not os.getenv("W5R_RECURSOS"),reason="requer MC1 e inventário autorizados")
def test_celula_4_sem_descoberta(tmp_path):
    """Reproduz falha de descoberta e a API Image sem argumento alt."""
    import subprocess
    import sys
    script = """
import nbformat, sys, os
from IPython import display
from pathlib import Path
from unittest.mock import patch
class Bloqueio:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == 'src.w5':
            raise ModuleNotFoundError(fullname)
sys.meta_path.insert(0,Bloqueio())
os.environ['W5R_MC1']=os.environ['W5_MC1']
doc=nbformat.read(sys.argv[1],4)
celulas={c.id:c.source for c in doc.cells if c.cell_type=='code'}
ns={}
for nome in ('preparo','opcao','selecao','validacao','base'):
    exec(celulas[nome],ns)
def imagem_antiga(data,width):
    raise AssertionError('A versão sem alt deve usar saída HTML acessível.')
with patch.object(display,'Image',imagem_antiga), patch.object(display,'display') as saida:
    for _ in range(2):
        exec(celulas['ambiente'],ns)
        assert ns['diagnostico']['CLI']=='confere'
        exec(celulas['cena'],ns)
        assert 'alt="V01-atores"' in saida.call_args_list[-2].args[0].data
    exec(celulas['modelos'],ns)
    assert 'PNG de controle' in ns['renderizados'][1]
    assert sys.path.count(str(ns['raiz']/'codigo'))==1
    assert Path(sys.modules['src.w5'].__file__)==ns['raiz']/'codigo/src/w5.py'
"""
    subprocess.run([sys.executable,"-c",script,str(MODELO)],cwd=tmp_path,
                   env=dict(os.environ,TMPDIR=str(tmp_path)),check=True)


def test_conferencia_por_identidade(capsys):
    from unittest.mock import Mock
    from IPython.display import Markdown

    codigo = next(c.source for c in notebook().cells if c.id == "resultado")
    saidas = [
        "V01-atores", "V03-panorama", "V07-contexto", "V04-rotina", "Q1-dia", "Q2-posts",
        "modelos · PNG de controle", "Q2-modelos", "V04-canais", "V04-tipos",
        "V05-raias", "Q1 [0]", "Q1-relogio", "Q2 [0]", "Q3 [0]",
        "Q3-precedentes", "cenarios · PNG de controle", "V06-cenarios",
    ]
    recuperar = Mock(side_effect=lambda: saidas.append("Q1-relogio"))
    import html
    from IPython.display import HTML
    ns = dict(display=Mock(), Markdown=Markdown, HTML=HTML, html=html,
              mostrar_mapa=lambda: saidas.append("V01-atores"),
              casos_conferidos=tuple(f"L{i:02d}" for i in range(1,10)), diagnostico={"CLI": "confere"},
              renderizados=saidas, mostrar_escrito=recuperar)
    exec(codigo, ns)
    assert ns["amostra_completa"] and len(saidas) == 18
    recuperar.assert_not_called()
    saidas.remove("Q1-relogio")
    exec(codigo, ns)
    recuperar.assert_called_once_with()
    assert ns["amostra_completa"] and len(saidas) == 18
    saidas.remove("V01-atores")
    exec(codigo, ns)
    assert ns["amostra_completa"] and len(saidas) == 18
    saidas.append("V01-atores")
    exec(codigo, ns)
    assert ns["amostra_completa"]
    saidas.remove("Q2 [0]")
    exec(codigo, ns)
    assert len(saidas) == 18 and not ns["amostra_completa"]
    assert "7.1.1 · Comparar a autoria das publicações" in capsys.readouterr().out


def test_agentes_e_comparacao_na_narrativa():
    celulas = {c.id: c.source for c in notebook().cells}
    ordem = list(celulas)
    assert ordem.index("caso") < ordem.index("cena") < ordem.index("modelos")
    for papel in ("Assessor Jurídico", "Oficial de Conformidade",
                  "Vice-presidente de Integridade da Plataforma", "Chefe de Comunicação",
                  "Gestor de Redes Sociais", "Estagiário de Relações Públicas", "Estagiário Geral"):
        assert papel in celulas["agentes"] and papel in celulas["ambiente"]
    assert "sete agentes de IA" in celulas["agentes"]
    for identificador in ("judge_eval_agent", "judge_agent", "social_manager_agent", "social_media_agent"):
        assert identificador in celulas["ambiente"]
    assert "60,95" in celulas["mudanca"] and "√E" in celulas["mudanca"]
    assert "O − E" in celulas["modelos"]

    assert "Elena" not in celulas["caso"] and "Atlas" not in celulas["inicio"]
    assert "O Atlas é" in celulas["agentes"]
    assert ordem.index("perguntas") < ordem.index("agentes") < ordem.index("cena")
    assert ordem.index("prova") < ordem.index("respostas")
    assert "K3" in celulas["legenda"]
    assert all(f"L{i:02d}" in celulas["prova"] for i in range(1,10))
