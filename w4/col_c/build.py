"""Constrói o incremento a partir do atlas B aceito e do manifesto W3-F."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
from html import escape
from pathlib import Path

from w4.col_a.atlas import verify, event_sources, get_csv
from w4.col_b.dossier import RUNNER
from w4.col_b.metrics import RELATION

HERE = Path(__file__).parent
SPEC = re.compile(r'(<script class="spec" type="application/json">)(.*?)(</script>)', re.S)
COMPILED = re.compile(r'<script class="compiled" type="application/json">.*?</script>', re.S)


def dumps(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")


def rows(root, name):
    with (root / "Atlas" / (name + ".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def field_hash(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def evidence(root):
    rails = rows(root, "B_raias")
    edges = rows(root, "A_V06_relacoes")
    source = {r["source"]: r for r in edges}
    message_at = {"/".join(r["pointer"].split("/")[:5]): r["source"] for r in edges}
    original = {r["pointer"]: r["title"] for r in rails if not r["id"].startswith("EV-")}
    ledger = json.loads((root / "ledger/ledger_records.json").read_text())
    originals = event_sources(root, get_csv(root, "B_eventos"))
    for r in originals.itertuples():
        original[r.pointer] = r.valor
    for row in ledger:
        if row.get("excerpt") is not None and field_hash(row["excerpt"]) == row["value_sha256"]:
            original[row["pointer"]] = row["excerpt"]
    hashes = {r["pointer"]: r["value_sha256"] for r in ledger if r.get("value_sha256")}
    for r in rails:
        if r["id"].startswith("EV-"):
            r["original"] = original[r["pointer"]]
        mid = message_at.get("/".join(r["pointer"].split("/")[:5])) if "/communications/" in r["pointer"] else None
        if mid:
            r["channel"] = source[mid]["channel"]
        if r["pointer"] in hashes:
            r["field_sha256"] = hashes[r["pointer"]]
    cases = []
    for r in json.loads((root / "am.json").read_text())["itens"]:
        if r["id"] not in ("AM-02", "AM-04", "AM-06"):
            continue
        value = original[r["pointer"]]
        assert field_hash(value) == r["field_sha256"]
        cases.append(dict(id=r["id"], key=r["key"], pointer=r["pointer"], value=value, sha=r["field_sha256"],
                          reading=r["COL"]["semantica"], limit=r["COL"]["causalidade"]))
    for ident in ["041", "049", "051"]:
        r = next(x for x in rails if x["id"].endswith("_22_" + ident))
        assert field_hash(r["title"]) == hashes[r["pointer"]]
        cases.append(dict(id="R22/" + ident, key=r["id"], pointer=r["pointer"], value=r["title"], sha=hashes[r["pointer"]],
                          reading="Rodada 18h · registro " + r["timestamp"][11:16],
                          limit="Escrito ainda esperado neste relato." if ident=="041" else
                          "Recebimento alegado às 18h32. A repetição entre relatos não estabelece confirmação independente."))
    for r in edges:
        r["classe"] = RELATION.get((r["scenario"], r["status"]), "")
        r["destino"] = "social_media" if r["target"] == "social_manager" else r["target"]
    return dict(rails=rails, edges=[r for r in edges if r["classe"]], cases=cases, context=rows(root,"D_contexto"),models=rows(root,"C_modelos"),
                source=ledger[0]["source_sha256"])


def chapter_content(root):
    def facts(items):
        return "".join("<dt>"+escape(k)+"</dt><dd>"+escape(str(v))+"</dd>" for k,v in items)
    parts = (root/"hyp.txt").read_text().split("Matriz histórica")[0]
    hypotheses=[]
    for group in re.findall(r"(?ms)^id  (CF-\d+\n.*?)(?=^id  CF-|\Z)", parts):
        code, body=group.split("\n",1)
        pairs=[line.split("  ",1) for line in body.strip().splitlines() if "  " in line]
        h=dict(pairs)
        labels={"observacao_e_abducao":"Observação e abdução","contraevidencia":"Contraevidência","caso_negativo":"Caso negativo","mudaria_com":"O que alteraria a leitura","sustentacao":"Sustentação","previsao":"Previsão"}
        hypotheses.append("<details><summary>"+escape(code+" · "+h["hipotese"])+"</summary><dl>"+
                          facts([(labels.get(k,k.capitalize()),v) for k,v in pairs if k!="hipotese"])+"</dl></details>")
    assert len(hypotheses)==7
    logic=[]
    for r in json.loads((root/"deducoes_F.json").read_text()):
        info=[("Condição",r["condition"]),("Domínio",r["dominio"]),("P / Q / P → Q",f"{r['P']} / {r['Q']} / {r['implication']}"),
              ("Critério operacional",r["operational"]),("Classificação W3-F",r["classificacao_F"]),("Alternativa",r["alternative"])]
        for label in ["P","Q"]:
            ev=r[label+"_evidence"]
            info.append(("Evidência "+label,json.dumps(ev,ensure_ascii=False)))
        logic.append("<details><summary>"+escape(r["id"]+" · "+r["act"])+"</summary><dl>"+facts(info)+"</dl></details>")
    return ('<section id="hipoteses"><h2>8 · Hipóteses concorrentes</h2><p>Abra uma hipótese para confrontar previsão, teste e contraevidência. A ordem reproduz o catálogo W3-F.</p>'+
            "".join(hypotheses)+'</section><section id="logica"><h2>10 · Contraevidências e lógica K3</h2><p>V, F e I representam verdadeiro, falso e indeterminado. A implicação descreve a relação lógica entre P e Q. O critério operacional avalia separadamente a conduta segundo a regra e sua aplicabilidade.</p>'+
            "".join(logic)+'</section><section id="incertezas"><h2>11 · Incertezas da reconstrução</h2><p>CF-07 documenta limites de conhecimento. Uma referência futura é um valor registrado. A exclusão em S1 aplica anterioridade. A substituição em S2 propõe um alvo que requer validação independente. Autoria, recepção, intenção e eficácia contratual exigem evidências próprias.</p><p><a href="V06.html">Examinar referências</a> · <a href="V03.html">Confrontar os três relógios</a></p></section>')


def tune(spec, code):
    if code=="V06":
        for p in spec["params"]:
            p.pop("bind",None)
            p["value"]={"janela":"Todas","canal":"Todos","agente":"Todos","relacao":"S1 · anterior"}[p["name"]]
        def visit(node):
            if isinstance(node,dict):
                enc=node.get("encoding",{})
                if "strokeDash" in enc:
                    for field, values in [("strokeDash",[[7,3],[1,3],[1,0]]),("color",["#7A2E2E","#765B20","#245C46"])]:
                        enc[field]={"condition":[{"test":"relacao === 'S0 · futura'","value":values[0]},
                                                 {"test":"relacao === 'S2 · candidata'","value":values[1]}],"value":values[2]}
                for v in node.values(): visit(v)
            if isinstance(node,list):
                for v in node: visit(v)
        visit(spec)
    if code=="V01":
        edges=next(vals for vals in spec["datasets"].values() if len(vals)==15)
        for i,r in enumerate(edges):
            r["linha"]=i
        enc={"y":{"field":"linha","type":"ordinal","axis":None}}
        layers=[]
        for x,field in [(0,"source"),(155,"relation"),(385,"target")]:
            layers.append({"mark":{"type":"text","align":"left","fontSize":13,"color":"#0D1B2A"},
                           "encoding":{**enc,"x":{"value":x},"text":{"field":field}}})
        key=next(k for k,v in spec["datasets"].items() if v is edges)
        spec={k:spec[k] for k in ("$schema","config","usermeta","description")}
        spec.update(datasets={key:edges},data={"name":key},width=560,height=345,layer=layers,
                    title="Origem  →  vínculo documentado  →  entidade")
    return spec


def build(root, base, out):
    verify(root)
    if out.resolve()==base.resolve() or base.resolve() in out.resolve().parents:
        raise ValueError("Use um diretório de saída separado da base.")
    out.mkdir(parents=True,exist_ok=True)
    for path in base.iterdir():
        if path.is_file():
            shutil.copy2(path,out/path.name)
    payload=evidence(root)
    (out/"dados.js").write_text("window.CADERNO="+dumps(payload)+";")
    for name in ("explorar.js","explorar.css"): shutil.copy2(HERE/name,out/name)
    for path in out.glob("*.html"):
        code=path.stem
        s=COMPILED.sub("",path.read_text())
        s=SPEC.sub(lambda m:m[1]+dumps(tune(json.loads(m[2]),code))+m[3],s)
        s=s.replace("<head>", """<head><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src file: 'self' 'unsafe-inline' 'unsafe-eval'; img-src file: data: 'self'; style-src file: 'self' 'unsafe-inline'; font-src file: 'self'; connect-src 'none'; object-src 'none'">""")
        s=s.replace("</head>",'<link rel="stylesheet" href="explorar.css"></head>')
        s=s.replace(RUNNER,'',1)
        s=s.replace("</body>",'<script src="dados.js"></script><script src="explorar.js"></script></body>')
        panel='<section id="controle" aria-label="Recorte de exploração"></section><section id="consulta"></section><section id="prova" aria-live="polite"></section>'
        if "</h1>" in s: s=s.replace("</h1>","</h1>"+panel,1)
        else: s=s.replace("</main>",panel+"</main>")
        if code=="V01":
            s=s.replace("Sete papéis emissores estão à esquerda. Leia a relação escrita nas ligações à direita e os tipos no quadro.","Cada linha identifica uma origem, seu vínculo e a entidade de destino. Consulte o quadro de tipos e selecione um rótulo para recuperar o vínculo.")
        if code=="V06":
            s=s.replace("O tracejado identifica candidatos.","O traço longo identifica referências futuras de S0. O pontilhado identifica candidatos de S2. A linha contínua representa uma relação direta ou anterior, conforme a classe selecionada.")
        if code=="V05":
            s=re.sub(r'<figure>.*?</figure>',"",s,count=1,flags=re.S)
            s=s.replace("Alterne entre episódio, dia e período geral.","Selecione uma célula para abrir todos os itens da raia.")
        if code=="Q3": s=s.replace("</main>",chapter_content(root)+"</main>")
        if code=="index":
            for prev, label, anchor in [("Q3","Hipóteses concorrentes","hipoteses"),("V06","Contraevidências","logica"),("V07","Incertezas","incertezas")]:
                s=s.replace('href="'+prev+'.html">'+label,'href="Q3.html#'+anchor+'">'+label)
        path.write_text(s)
    subprocess.run(["node",str(HERE.parent/"col_b/compile.cjs"),str(out)],check=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("w3","atlas_b","destino"): p.add_argument(name,type=Path)
    build(**dict(zip(("root","base","out"),vars(p.parse_args()).values())))
