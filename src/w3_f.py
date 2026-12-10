"""Consolida os arquivos reservados, preservando os registros históricos."""
import argparse
import json
from pathlib import Path

from .mc1_data import resolve
from .mc1_demo import prepare
from .mc1_ledger import value_hash
from .w3_a import save
from .w3_behavior import model_cell, channel_adjusted
from .w3_case import read_ledger, persist
from .w3_ledger import attach, primary, record_review
from .w3_query import frames


def consolidate(prior, dossier, out):
    original, tables, relations, legacy = prepare()
    sha = legacy["records"][0]["source_sha256"]
    data = frames(tables, relations)
    ledger = read_ledger(prior)
    out.mkdir(exist_ok=True, parents=True)
    by_pointer = {r["pointer"]: (unit, r) for unit, rows in tables.items() for r in rows}
    def field(pointer):
        parent = max((key for key in by_pointer if pointer.startswith(key + "/")), key=len)
        unit, row = by_pointer[parent]
        return primary(unit, row, pointer[len(parent)+1:], original, sha)
    revised = {}
    for old in list(ledger["records"]):
        if old.get("kind") != "model_cell":
            continue
        q = old["query"]
        rec = model_cell(data, sha, q["column"], q["category"], q["period"])
        rec.update(record_id=old["record_id"], version=2, previous_version=1, date="2026-12-10")
        revised[rec["record_id"]] = rec
    records = {(r["record_id"], r["version"]):r for r in ledger["records"]}
    for c in list(ledger["claims"]):
        links = [l for l in ledger["links"] if l["claim_id"] == c["claim_id"]]
        if any(l["record_id"] in revised for l in links):
            references = [(l["role"], revised.get(l["record_id"], records[l["record_id"], l["record_version"]])) for l in links]
            attach(ledger,c["claim_id"],c["text"],c["questions"],c["alternatives"],c["rationale"],
                   references, previous_version=c["version"], change_reason="COR-03: denominadores e integrantes",
                   support=c["support"],epistemic=c["epistemic_class"],scenario=c["scenario"],state=c["state"])
    for review in ledger["reviews"]:
        rid = review["review_id"]
        review["nature"] = "registro_inicial_automatico" if rid.startswith("V-C3") else "autoavaliacao_historica"
        review["source"] = "W3-E congelado"
    for decision in json.loads((prior/"deducoes.json").read_text()):
        from .w3_review import assess_case
        domain, verdict = assess_case(decision, decision["P"], decision["Q"])
        review = next(r for r in ledger["reviews"] if r["review_id"]=="V3-"+decision["id"])
        record_review(ledger,decision["claim"],review["claim_version"],rid="VF-"+decision["id"],
                      kind="autoavaliacao",reviewer="W3-P",verdict=verdict,levels=[domain],
                      search="Reexame do tipo da premissa e do resultado congelado "+decision["id"],
                      alternatives=decision["alternative"],source="W3-E/deducoes.json, "+decision["id"],date="2026-12-10")
    for a in json.loads((dossier/"am.json").read_text())["itens"]:
        cid = "CF-" + a["id"]
        rec = field(a["pointer"])
        if rec["value_sha256"] != a["field_sha256"]:
            raise ValueError(a["id"])
        refs = [("favoravel", rec)]
        if a["id"] == "AM-06":
            refs.append(("contextual",field("/rounds/21/communications/54/content")))
        c = a["COL"]
        attach(ledger,cid,a["recomendacao"],["Q1","Q3"],c["rival_e_contraevidencia"],a["cenarios"],refs)
        record_review(ledger,cid,1,rid="VF-COL-"+a["id"],kind="revisao_independente",
                      reviewer="W3-COL",verdict=c["confianca"],levels=["estrutural","semantica"],
                      search=c["teste"],alternatives=c["rival_e_contraevidencia"],source="EXT-COL-02, julgamento congelado do item",date="2026-12-10")
        ledger["claims"][-1]["confrontacao"] = {k:a[k] for k in ("W3P","gemini","grok","adjudicacao")}
        ledger["claims"][-1]["limite_independencia"] = "Gemini exposto previamente; Grok B contestação dirigida"
    for q in json.loads((dossier/"claims_f.json").read_text()):
        refs = [(role,field(ptr)) for role,ptr in q["references"]]
        if "model" in q:
            refs.extend(("contextual",channel_adjusted(data,sha,w,"legal")) for w in "ABCD")
            refs.extend(("contextual",v) for v in revised.values() if v["query"]["category"]==q["model"])
        attach(ledger,q["id"],q["text"],q["questions"],q["alternative"],q["reason"],refs,support=q["support"])
        record_review(ledger,q["id"],1,rid="VF-"+q["id"],kind="autoavaliacao",reviewer="W3-P",
                      verdict="recomendacao_ao_Og",levels=["temporal","semantica","descritiva"],
                      search=q["reason"],alternatives=q["alternative"],source="Matriz W3-F2 e dossiê W3-F3",
                      date="2026-12-10")
    persist(ledger,out,original,sha,data)
    return ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("prior","dossier","out"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    consolidate(args.prior,args.dossier,args.out)
