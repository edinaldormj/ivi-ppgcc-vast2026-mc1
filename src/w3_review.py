"""Revisão rastreável de deduções, relações ambíguas e sensibilidade."""
import argparse
import json
from itertools import product
from pathlib import Path

from .mc1_data import resolve
from .mc1_demo import prepare
from .mc1_ledger import value_hash
from .mc1_relations import SCENARIOS, scenario
from .w3_a import save, write_table
from .w3_behavior import model_cell
from .w3_case import read_ledger, persist
from .w3_ledger import HEADER
from .w3_query import frames

ORDER=("F","I","V")


def implication(p,q):
    return ORDER[max(2-ORDER.index(p),ORDER.index(q))]


def operational(p,q):
    if p=="F":
        return "não aplicável"
    if p=="I" or q=="I":
        return "indeterminado"
    return "conforme" if q=="V" else "violação demonstrada"


def assess_case(case, p, q):
    """O juízo normativo requer uma obrigação. A inversão é propriedade da aresta."""
    domain = case.get("domain") or {
        "L01":"cronologia", "L02":"norma", "L03":"sequencia_planejada",
        "L04":"integridade_estrutural", "L05":"disponibilidade", "L06":"norma",
        "L07":"corroboracao", "L08":"expectativa_estatistica", "L09":"intervencao_observada",
    }[case["id"]]
    if domain == "norma":
        return domain, operational(p,q)
    if domain == "integridade_estrutural" and p == "V" and q == "F":
        return domain, "inconsistência estrutural"
    return domain, {"V":"previsão corroborada","F":"previsão contrariada","I":"indeterminado"}[q] if p=="V" else "indeterminado"


def evaluate(spec,original,data,sha):
    paths=spec["pointers"]
    values=[resolve(original,path) for path in paths]
    audit=dict(pointers=paths,field_hashes=[value_hash(v) for v in values],method=spec["op"])
    if spec["op"]=="judgment":
        if spec["value"] not in ORDER or not paths:
            raise ValueError("Premissa sem fonte ou valor trivalente")
        return spec["value"],dict(**audit,reason=spec["why"])
    if spec["op"]=="before":
        outcome=values[0]<values[1]
    elif spec["op"]=="contains":
        outcome=spec["value"] in values[0]
    elif spec["op"]=="correspondence":
        a,b=[p.rsplit("/",1)[0] for p in paths]
        same_round=a.split("/")[:3]==b.split("/")[:3]
        same_agent=resolve(original,a)["agent_id"]==resolve(original,b)["agent_id"]
        m=resolve(original,b)
        outcome=(same_round and same_agent and m["channel"]=="anonymous_post" and values[1] in values[0])
    elif spec["op"] in ("coverage","excess"):
        rec=model_cell(data,sha,spec["field"],spec["category"],spec["period"])
        result=rec["result"]
        audit.update(record_id=rec["record_id"],result_hash=rec["value_sha256"])
        if result["E_adjusted"] is None:
            return "I",audit
        outcome=(result["N_covered"]==result["N_period"] if spec["op"]=="coverage"
                 else result["O"]>result["E_adjusted"])
    else:
        raise ValueError("Operação desconhecida")
    return ("V" if outcome else "F"),audit


def review(recipe,prior,out):
    out.mkdir(exist_ok=True,parents=True)
    original,tables,relations,legacy=prepare()
    sha=legacy["records"][0]["source_sha256"]
    data=frames(tables,relations)
    ledger=read_ledger(prior)
    claims={c["claim_id"]:c for c in ledger["claims"]}
    cases=[]
    for case in recipe["cases"]:
        cid=case["claim"]
        claim=claims[cid]
        p,pa=evaluate(case["P"],original,data,sha)
        q,qa=evaluate(case["Q"],original,data,sha)
        domain,state=assess_case(case,p,q)
        entry=dict(id=case["id"],claim=cid,rule=case["rule"],act=case["act"],condition=case["condition"],
                   P=p,Q=q,domain=domain,implication=implication(p,q),operational=state,conflict=case["conflict"],
                   P_evidence=pa,Q_evidence=qa,alternative=case["alternative"])
        cases.append(entry)
        prev=next((r["review_id"] for r in reversed(ledger["reviews"]) if r["claim_id"]==cid),None)
        ledger["reviews"].append(dict(**HEADER,review_id="V3-"+case["id"],claim_id=cid,
            claim_version=claim["version"],previous_review=prev,reviewer="W3-P",verdict=state,
            levels=["logica","semantica"],counterevidence_search=case["condition"],alternatives=case["alternative"],
            disagreements="Fontes em tensão" if case["conflict"] else None,adjudication=None,
            premises=entry))
    save(out/"deducoes.json",cases)
    write_table(out,"tabela_verdade",[dict(P=p,Q=q,implicacao=implication(p,q),operacional=operational(p,q))
                                      for p,q in product(ORDER,repeat=2)])
    judgments={r["id"]:r for r in recipe["edge_reviews"]}
    findings=[]
    sensitivity=[]
    records={r["record_id"]:r for r in ledger["records"]}
    by_id={r["message_id"]:r for r in tables["messages"]}
    for name in SCENARIOS:
        sc={row["source_id"]:row for row in scenario(relations,name)}
        for mid,judgment in judgments.items():
            row=sc[mid]
            target=by_id.get(row["displayed_id"])
            findings.append(dict(**row,source_pointer=by_id[mid]["pointer"],target_pointer=target["pointer"] if target else None,
                                 judgment=judgment["verdict"],semantic_status=judgment["decision"]))
        for cid in claims:
            if not cid.startswith("C3-"):
                continue
            recs=[records[link["record_id"]] for link in ledger["links"] if link["claim_id"]==cid]
            ids=sorted({r["key"]["message_id"] for r in recs if r.get("kind")=="message"})
            displayed=[sc[mid]["displayed_id"] for mid in ids]
            sensitivity.append(dict(claim=cid,scenario=name,records=len(recs),
                evidence_sha256=value_hash(sorted((r["record_id"],r["value_sha256"]) for r in recs)),
                primary_messages=len(ids),displayed_targets=sum(x is not None for x in displayed),
                displayed_target_hash=value_hash(displayed),all_displayed=sum(r["displayed_id"] is not None for r in sc.values()),
                basis="Campos primários/agregados observados; os IDs de resposta não são premissa desta alegação."))
    write_table(out,"sensibilidade",sensitivity)
    save(out/"revisao_arestas.json",findings)
    screen=recipe["screen"]
    screened=[]
    for m in tables["messages"]:
        if m["message_type"]=="public_post" and m["timestamp"]<screen["before"]:
            terms=[t for t in screen["terms"] if t.casefold() in m["content"].casefold()]
            screened.append(dict(message_id=m["message_id"],timestamp=m["timestamp"],
                                pointer=m["pointer"]+"/content",matches=" | ".join(terms)))
    write_table(out,"triagem_posts_anteriores",screened)
    save(out/"recipe.json",recipe)
    persist(ledger,out,original,sha,data)
    return cases


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("recipe","prior","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    review(json.loads(args.recipe.read_bytes()),args.prior,args.out)
