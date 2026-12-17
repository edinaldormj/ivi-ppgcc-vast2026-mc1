"""Cria o conjunto mínimo de recursos a partir da distribuição histórica autenticada e das figuras do kit."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from io import BytesIO
from .w5e_colab import validar_zip, exigir, sha, conferir, MANIFESTO
from .w5r_boot import recursos, V2

SRC = "mc1_data mc1_demo mc1_ledger mc1_relations w3_a w3_atlas w3_behavior w3_case w3_ledger w3_normal w3_query w3_review w5"
W4 = "col_a/atlas col_b/check col_b/dossier col_b/identity col_b/metrics col_b/views col_c/build col_c/check col_d/build"
PAGINAS = "index V01 V02 V03 V04 V05 V06 V07 Q1 Q2 Q3"
ATLAS = "capa.svg dados.js explorar.css explorar.js fontes.css marca.png revisao.css selo.png tokens.json vega-lite.min.js vega.min.js"
INSUMOS = "ajuste_canal.json am.json deducoes_F.json hyp.txt qs.txt"
LEDGER = "claims links records reviews"
FIGS = "V01-atores V03-panorama V07-contexto V04-rotina V05-raias Q2-modelos V04-canais V04-tipos Q1-relogio V06-cenarios Q3-precedentes Q2-posts Q1-dia Q3-cinco"
NOMES = sorted(
    ["codigo/src/"+x+".py" for x in SRC.split()] +
    ["codigo/w4/"+x+".py" for x in W4.split()] +
    ["atlas/"+x+".html" for x in PAGINAS.split()] +
    ["atlas/"+x for x in ATLAS.split()] +
    ["insumos/"+x for x in INSUMOS.split()] +
    ["insumos/ledger/ledger_"+x+".json" for x in LEDGER.split()] +
    ["codigo/data/ledger/"+x+".jsonl" for x in LEDGER.split()] +
    ["licencas/"+x+".txt" for x in ("DejaVu","vega","vega-lite")] +
    ["BASE.sha256","codigo/data/manifest.json","codigo/LICENSE","logs/cli.json"])
VISUAIS = ["FIGURAS/"+x+".png" for x in FIGS.split()]+["LICENCA-Lucide.txt"]
INVENTARIO = sorted(NOMES+VISUAIS)


def pacote(historico, pasta_kit):
    with ZipFile(historico) as z:
        validar_zip(z)
        bruto = {n:z.read(n) for n in z.namelist() if not n.endswith("/")}
    selados = conferir(bruto,"MANIFESTO.sha256",MANIFESTO)
    exigir(set(NOMES)<=selados,"Faltam origens autenticadas.")
    dados = {k:bruto[k] for k in NOMES}
    for k in VISUAIS:
        dados[k]=(Path(pasta_kit)/k).read_bytes()
    manifesto = "".join(sha(dados[k])+"  "+k+"\n" for k in INVENTARIO).encode()
    buf = BytesIO()
    with ZipFile(buf,"w") as z:
        for k in INVENTARIO+[V2]:
            info = ZipInfo(k)
            info.external_attr = 0o100600 << 16
            z.writestr(info,manifesto if k==V2 else dados[k],compress_type=ZIP_DEFLATED)
    recursos(buf.getvalue(),sha(manifesto),INVENTARIO)
    return buf.getvalue(),manifesto
