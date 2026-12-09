"""Geração do pacote reservado e da vista mínima. Na raiz: python -m src.mc1_demo."""
from datetime import datetime
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from .mc1_data import ROOT, build_tables, check, digest, load_sources, resolve
from .mc1_ledger import build_ledger, project, trace, validate
from .mc1_relations import SCENARIOS, build_relations, episode, review_episode, scenario


def prepare():
    original, normalized, source_hash = load_sources()
    tables = build_tables(original, normalized)
    relations = build_relations(tables["messages"])
    review_episode(relations)
    ledger = build_ledger(tables["messages"], relations, source_hash)
    validate(ledger, original, source_hash)
    public = project(ledger)
    validate(public, original, source_hash, public=True)
    for name, rows in public.items():
        path = ROOT / "data/ledger" / (name + ".jsonl")
        check(rows == [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()],
              "A projeção publicada diverge: " + name)
    return original, tables, relations, ledger


def details(record_id, ledger, original, version=1):
    related = trace(ledger, record_id, version)
    check(bool(related), "Registro sem vínculo ou ID/versão desconhecido")
    rec = next(r for r in ledger["records"] if (r["record_id"], r["version"]) == (record_id, version))
    return dict(record_id=record_id, version=version, member=rec["member"], pointer=rec["pointer"],
                value=resolve(original, rec["pointer"]), links=related)


def chart_data(relations, ledger):
    edge = episode(relations)
    source_time = datetime.fromisoformat(edge["source_time"])
    records = {r["message_id"]:r for r in ledger["records"] if r["pointer"].endswith("/content")}
    points = []
    for name in SCENARIOS:
        row = scenario([edge], name)[0]
        cases = [(row["source_id"], "Origem")]
        if row["displayed_id"]:
            cases.append((row["displayed_id"], "Candidato ambíguo" if name=="S2" else "Alvo bruto futuro"))
        for message_id, role in cases:
            rec = records[message_id]
            claim = "C-W2-02" if name=="S2" else "C-W2-01"
            if message_id == row["source_id"] and name != "S2":
                rec = next(r for r in ledger["records"] if r["message_id"] == message_id and r["pointer"].endswith("/responding_to"))
            check(any(link["claim_id"] == claim for link in trace(ledger,rec["record_id"])), "Marcador sem alegação")
            points.append(dict(scenario=name, role=role, claim_id=claim, record_id=rec["record_id"],
                               pointer=rec["pointer"], timestamp=rec["timestamp"], message_id=message_id,
                               minutes=(datetime.fromisoformat(rec["timestamp"])-source_time).total_seconds()/60,
                               raw_target=row["raw_target"], status=row["status"]))
    return points


def figure(relations, ledger):
    import altair as alt
    import pandas as pd
    points = pd.DataFrame(chart_data(relations, ledger))
    choose = alt.param(name="cenario", value="S0", bind=alt.binding_select(options=list(SCENARIOS), name="Cenário "))
    select_record = alt.selection_point(name="detalhe", fields=["record_id"], on="click", empty=False)
    base = alt.Chart(points).transform_filter(alt.datum.scenario == choose)
    dots = base.mark_point(filled=True, size=145).encode(
        x=alt.X("minutes:Q", title="Minutos em relação à origem", scale=alt.Scale(domain=[-12, 315])),
        y=alt.Y("role:N", title=None, sort=["Origem","Alvo bruto futuro","Candidato ambíguo"]),
        shape=alt.Shape("role:N", title="Registro", scale=alt.Scale(
            domain=["Origem","Alvo bruto futuro","Candidato ambíguo"],range=["circle","square","diamond"]),legend=None),
        color=alt.Color("role:N",scale=alt.Scale(domain=["Origem","Alvo bruto futuro","Candidato ambíguo"],
                        range=["#24647a","#983b2a","#7c590b"]),legend=None),
        tooltip=["message_id:N","timestamp:N","status:N","raw_target:N","claim_id:N","record_id:N","pointer:N"],
    ).add_params(select_record).properties(width=490,height=105,title="Tempo da referência no episódio selecionado")
    detail = base.transform_filter(select_record).mark_text(align="left",fontSize=11).encode(
        x=alt.value(2), text="record_id:N").properties(width=490,height=23,title="Campo selecionado para consulta")
    return alt.vconcat(dots, detail).add_params(choose)


def restricted_package(destination):
    original, tables, relations, ledger = prepare()
    collections = {**tables, "relations": relations}
    collections.update({s:scenario(relations,s) for s in SCENARIOS})
    collections.update({"ledger/"+name:rows for name,rows in ledger.items()})
    files = {name+".jsonl": "".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows).encode("utf-8")
             for name,rows in collections.items()}
    manifest = dict(version="W2 v0.1.0",source_sha256=ledger["records"][0]["source_sha256"],
                    files={p:dict(rows=len(collections[p[:-6]]),sha256=digest(b)) for p,b in files.items()})
    files["manifest.json"] = json.dumps(manifest,ensure_ascii=False,indent=2).encode("utf-8")
    destination = Path(destination)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent,delete=False) as handle:
        tmp = Path(handle.name)
    try:
        with ZipFile(tmp, "w") as archive:
            for name,data in sorted(files.items()):
                archive.writestr(ZipInfo(name, (2026,12,7,0,0,0)), data, compress_type=ZIP_DEFLATED)
        tmp.replace(destination)
    finally:
        tmp.unlink(missing_ok=True)
    return manifest


if __name__ == "__main__":
    output = ROOT / "outputs/W02_resultados_restritos_v01.zip"
    manifest = restricted_package(output)
    print(output.name, digest(output.read_bytes()), len(manifest["files"]), "coleções")
