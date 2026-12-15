"""Sincroniza o modelo público e fecha a amostra de um arquivo adicional."""
import base64
import inspect
import json
from pathlib import Path
import sys
import nbformat as nb
from . import w5e_colab as e, w5r_boot as b
from .w5r_pack import pacote, INVENTARIO
from .w5r_interacao import montar_paineis

RAIZ = Path(__file__).resolve().parents[1]
MODELO = RAIZ/"notebooks/W5E1R_modelo.ipynb"
SELO = "e37358be6ff036c6f647233e690103ffe5fc991bfe42f4fa69b2fd746028782b"
TEXTO = "3edf4e824367450031f5d047996d4985963a7161125c917f6b319e7302ef11bf"


def verificador():
    fonte = inspect.getsource(e)
    txt = fonte[fonte.index("import hashlib"):fonte.index("def preparar(")]
    txt = txt.replace("W5 v1 · teste E1","W5 · E1R").replace(
        "Selecione o candidato W5 v1 preservado.","Reabra a cópia íntegra do candidato.")
    txt += fonte[fonte.index("def perfil("):]
    fonte = inspect.getsource(b)
    txt += '\nimport base64, io, secrets\n'+fonte[fonte.index('NOME = '):]
    txt += "\nSELO = "+repr(SELO)+"\nINVENTARIO = "+repr(INVENTARIO)+"\n"
    txt += 'CACHE = Path(tempfile.gettempdir()) / ("e1r-"+str(getattr(os,"getuid",lambda: 0)())+"-"+SELO+"-"+MC1+".zip")'
    return txt


def notebook(bloco=None, textos=None):
    n = nb.read(MODELO,4)
    if bloco is not None:
        b.recursos(bloco,SELO,INVENTARIO)
        n.cells = [c for c in n.cells if c.id!="publico"]
    for c in n.cells:
        if c.cell_type=="markdown":
            c.source = (textos or {}).get(c.id,c.source)
            continue
        c.outputs=[]
        c.execution_count=None
        titulo = c.source.splitlines()[0]+"\n"
        if c.id=="preparo":
            c.source=titulo+verificador()
        elif c.id=="modelos":
            c.source=titulo+inspect.getsource(montar_paineis)+"\ncomparacao, cenarios = montar_paineis(d,grade)\n"+c.source.split("= montar_paineis(d,grade)\n",1)[1]
        elif c.id=="base" and bloco is not None:
            encoded = base64.b64encode(bloco).decode("ascii")
            linhas = "\n".join(repr(encoded[i:i+4096]) for i in range(0,len(encoded),4096))
            c.source=titulo+"embutido = base64.b64decode((\n"+linhas+"\n), validate=True)\n"+c.source.split("\n",2)[2]
        compile(c.source,c.id,"exec")
    nb.validate(n)
    return n


if __name__=="__main__":
    if len(sys.argv)==1:
        nb.write(notebook(),MODELO)
    elif len(sys.argv) in (4,5):
        arq, kit, pasta=sys.argv[1:4]
        destino=Path(pasta).resolve()
        e.exigir(not destino.is_relative_to(RAIZ),"Escolha destino reservado fora do Git.")
        dados,manifesto=pacote(arq,kit)
        e.exigir(e.sha(manifesto)==SELO,"Recursos diferentes da versão de teste.")
        textos={}
        if len(sys.argv)==5:
            narrativa=Path(sys.argv[4]).read_bytes()
            e.exigir(e.sha(narrativa)==TEXTO,"Prosa divergente.")
            textos=json.loads(narrativa)
        destino.mkdir(exist_ok=True,parents=True)
        (destino/b.V2).write_bytes(manifesto)
        (destino/"recursos.bin").write_bytes(dados)
        nb.write(notebook(dados,textos),destino/"E1R_Colab.ipynb")
    else:
        raise SystemExit("python -m scripts.w5r_notebook [ZIP_HISTORICO KIT_EXTRAIDO DESTINO_PRIVADO [TEXTOS_JSON]]")
