"""Extensão do candidato C a partir dos arquivos locais congelados."""
import argparse
import base64
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

from w4.col_a.atlas import AGENTS, verify
from w4.col_c.build import COMPILED, SPEC, dumps, field_hash

HERE = Path(__file__).parent
NO_TARGET = {"Menção · S0", "Ausência · S0", "S1 · excluída"}


def validate(data):
    for r in data["rails"]:
        for key in ("id","pointer","actor","kind","hour","timestamp"):
            if not r.get(key):
                raise ValueError(f"Raia com {key} vazio em {r.get('pointer')}")
        for key in ("hour","timestamp"):
            if datetime.fromisoformat(r[key]).date()>datetime(2046,6,5).date():
                raise ValueError("Data fora do período congelado: "+r[key])
    messages = {r["id"]: r for r in data["rails"] if r["kind"] in ("Post público","Comunicação interna") and not r["id"].startswith("EV-")}
    channels = {r["channel"] for r in messages.values()}
    for r in data["edges"]:
        m=messages.get(r["source"])
        if not m or r["window"] not in ("A","B","C","D") or r["sender"] not in AGENTS or r["channel"] not in channels:
            raise ValueError("Relação sem origem, canal, agente ou janela válida: "+r["pointer"])
        if r["sender"]!=m["actor"] or r["channel"]!=m["channel"]:
            raise ValueError("Origem inconsistente: "+r["source"])
        if (r["classe"] in NO_TARGET and r["destino"]) or (r["classe"] not in NO_TARGET and r["destino"] not in [*AGENTS,"ALL"]):
            raise ValueError("Destino incompatível: "+r["pointer"])
    if len(messages)!=912 or len(data["rails"])!=1100 or len(data["edges"])!=2781:
        raise ValueError("Universo diferente do congelamento C")
    for r in data["cases"]:
        if field_hash(r["value"])!=r["sha"]:raise ValueError("Valor divergente: "+r["id"])


def fonts(out,source):
    css=[]
    for family,filename in [("Caderno Sans","DejaVuSans"),("Caderno Serif","DejaVuSerif")]:
        value=base64.b64encode((source/(filename+".ttf")).read_bytes()).decode()
        css.append("@font-face{font-family:'"+family+"';src:url(data:font/ttf;base64,"+value+") format('truetype')}")
    (out/"fontes.css").write_text("\n".join(css))


def build(root,base_c,base_b,out,font_dir):
    verify(root)
    if any(out.resolve()==p.resolve() or p.resolve() in out.resolve().parents for p in (root,base_b,base_c)):
        raise ValueError("Escolha destino separado dos insumos")
    data=json.loads((base_c/"dados.js").read_text().removeprefix("window.CADERNO=").removesuffix(";"))
    validate(data)
    data["legal"]=json.loads((root/"ajuste_canal.json").read_text())
    post=next(r for r in data["rails"] if r["id"].endswith("_21_055"))
    am=next(r for r in data["cases"] if r["id"]=="AM-06")
    if not am["value"].startswith("POSTED_ANONYMOUS: ") or am["value"].removeprefix("POSTED_ANONYMOUS: ")!=post["title"]:
        raise ValueError("AM-06: correspondência textual divergente")
    graph=json.loads(SPEC.search((base_b/"V01.html").read_text())[2])
    data["nodes"]=next(v for v in graph["datasets"].values() if "node" in v[0])
    data["links"]=next(v for v in graph["datasets"].values() if len(v)==15 and "source" in v[0])
    # O vínculo está na tabela e na ficha clicável; o mapa mantém apenas os nomes dos nós.
    graph["layer"]=[layer for layer in graph["layer"] if layer.get("encoding",{}).get("text",{}).get("field")!="relation"]
    graph.update(width=740,height=315)
    out.mkdir(parents=True,exist_ok=True)
    for f in base_c.iterdir():
        if f.is_file():shutil.copy2(f,out/f.name)
    for f in ("explorar.js","revisao.css"):shutil.copy2(HERE/f,out/f)
    fonts(out,font_dir)
    (out/"dados.js").write_text("window.CADERNO="+dumps(data)+";")
    for path in out.glob("*.html"):
        s=COMPILED.sub("",path.read_text())
        if path.stem=="V01":
            s=SPEC.sub(lambda m:m[1]+dumps(graph)+m[3],s,count=1)
            s=s.replace("Cada linha identifica uma origem, seu vínculo e a entidade de destino. Consulte o quadro de tipos e selecione um rótulo para recuperar o vínculo.","O grafo mostra os emissores e as entidades por tipo. Selecione um nó ou um vínculo. A tabela abaixo identifica as duas pontas e o campo de origem.")
        if path.stem=="V06":
            def period_label(m):
                spec=json.loads(m[2])
                spec["params"].append({"name":"rotuloPeriodo","value":"Geral"})
                def visit(obj):
                    if isinstance(obj,dict):
                        if "calculate" in obj and "'Registros no recorte: '" in obj["calculate"]:
                            obj["calculate"]=re.sub(r"\bjanela\b","rotuloPeriodo",obj["calculate"])
                        for v in obj.values():visit(v)
                    if isinstance(obj,list):
                        for v in obj:visit(v)
                visit(spec)
                return m[1]+dumps(spec)+m[3]
            s=SPEC.sub(period_label,s)
        if path.stem in ("Q2","V04"):
            s=s.replace(">residual</th>",">r de Pearson (subconjunto coberto)</th>").replace("Resíduo padronizado","Resíduo de Pearson")
        s=s.replace("font-src file: 'self'","font-src file: data: 'self'")
        s=s.replace("</head>",'<link rel="stylesheet" href="fontes.css"><link rel="stylesheet" href="revisao.css"></head>')
        s=s.replace("<body>",'<body><a class="pular" href="#principal">Ir ao conteúdo</a>').replace("<main>",'<main id="principal">')
        s=s.replace("Dossiê acadêmico · CivicLoom","Consultoria fictícia · Dossiê acadêmico · CivicLoom")
        s=s.replace("</main>",'</main><footer>221B Investigações Corporativas · Consultoria fictícia · IVI / PPGCC / UFPA · W4-D</footer>')
        path.write_text(s)
    subprocess.run(["node",str(HERE.parent/"col_b/compile.cjs"),str(out)],check=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("w3","atlas_c","atlas_b","out","font_dir"):p.add_argument(k,type=Path)
    build(*vars(p.parse_args()).values())
