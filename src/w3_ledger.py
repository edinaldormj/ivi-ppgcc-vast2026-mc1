"""Evidence Ledger estendido. Dados integrais e parâmetros de consultas ficam no pacote reservado."""
from .mc1_data import MEMBER, check, resolve
from .mc1_ledger import CLASSES, IDS, PUBLIC, ROLES, SUPPORT, validate, value_hash
from .w3_query import VERSION, count_cell

HEADER = dict(version=1, previous_version=None, date="2026-12-09")
UNITS = {"messages": ("message_id",), "participants": ("hour", "agent_id"), "rounds": ("hour",)}
KINDS = {"messages": "message", "participants": "participant", "rounds": "context"}
W3_RECORD_PUBLIC = ("record_id", "version", "previous_version", "date", "kind",
                    "source_sha256", "member", "pointer", "value_sha256", "recipe_sha256")


def primary(unit, row, field, corpus, source_hash):
    pointer = row["pointer"] + "/" + field
    key = {k: row[k] for k in UNITS[unit]}
    value = resolve(corpus, pointer)
    return dict(**HEADER, record_id="R3-"+value_hash([unit, key, field])[:18],
                kind=KINDS[unit], unit=unit, key=key, field=field, source_sha256=source_hash,
                member=MEMBER, pointer=pointer, value_sha256=value_hash(value), recipe_sha256=None)


def aggregate(unit, conditions, denominator, frames, source_hash):
    """Os filtros do numerador incluem as condições do denominador."""
    check(denominator.items() <= conditions.items(), "Denominador incompatível")
    query = dict(unit=unit, filters=conditions, denominator_filters=denominator,
                 period=conditions.get("window", "todos"), scenario="todos",
                 function="w3_query.count_cell", rule=VERSION, formula="count(pointer)",
                 model="observado", table="contagem_condicional")
    sample = count_cell(frames[unit], conditions)
    base = count_cell(frames[unit], denominator)
    result = dict(O=len(sample), N=len(base), members_sha256=value_hash(sample),
                  denominator_sha256=value_hash(base))
    recipe = value_hash(query)
    return dict(**HEADER, record_id="D3-"+recipe[:18], kind="aggregate", source_sha256=source_hash,
                member=MEMBER, pointer=None, query=query, result=result,
                value_sha256=value_hash(result), recipe_sha256=recipe)


def public_projection(ledger):
    out = {}
    for table, rows in ledger.items():
        out[table] = []
        for row in rows:
            fields = W3_RECORD_PUBLIC if table == "records" and "kind" in row else PUBLIC[table]
            out[table].append({key:row[key] for key in fields})
    return out


def validate_general(ledger, corpus, source_hash, frames, *, public=None):
    """Aceita o formato legado e confere cada campo, versão, vínculo e célula nova."""
    check(set(ledger) == set(IDS), "Coleções divergentes")
    indices = {}
    for table, rows in ledger.items():
        key = IDS[table]
        idx = {(r[key], r["version"]):r for r in rows}
        check(len(idx) == len(rows), "ID/versão duplicado")
        for (rid, version), row in idx.items():
            check(type(version) is int and version >= 1, "Versão inválida")
            previous = row["previous_version"]
            check(previous is None if version == 1 else previous == version-1 and (rid, previous) in idx,
                  "Histórico inválido")
        indices[table] = idx
    legacy_records = [r for r in ledger["records"] if "kind" not in r]
    legacy = dict(records=legacy_records, claims=[], links=[], reviews=[])
    validate(legacy, corpus, source_hash)
    for rec in ledger["records"]:
        if "kind" not in rec:
            continue
        check(rec["source_sha256"] == source_hash and rec["member"] == MEMBER, "Fonte divergente")
        if rec["kind"] == "model_cell":
            from .w3_behavior import model_cell
            q=rec["query"]
            rebuilt=model_cell(frames,source_hash,q["column"],q["category"],q["period"])
        elif rec["kind"] == "aggregate":
            q = rec["query"]
            rebuilt = aggregate(q["unit"], q["filters"], q["denominator_filters"], frames, source_hash)
        else:
            unit = rec["unit"]
            matches = frames[unit]
            for key in UNITS[unit]:
                matches = matches.loc[matches[key].eq(rec["key"][key])]
            check(len(matches) == 1, "Chave primária ausente ou ambígua")
            rebuilt = primary(unit, matches.iloc[0], rec["field"], corpus, source_hash)
        for field in rebuilt.keys() - HEADER.keys():
            check(rec[field] == rebuilt[field], "Registro divergente: " + field)
    for c in ledger["claims"]:
        check(c["epistemic_class"] in CLASSES and c["support"] in SUPPORT, "Classe/sustentação")
        check(all(field in c for field in PUBLIC["claims"]+("text","alternatives","responsible","rationale")),
              "Alegação incompleta")
    for row in ledger["links"] + ledger["reviews"]:
        check((row["claim_id"], row["claim_version"]) in indices["claims"], "Alegação órfã")
    for link in ledger["links"]:
        check((link["record_id"], link["record_version"]) in indices["records"], "Registro órfão")
        claim = indices["claims"][link["claim_id"], link["claim_version"]]
        check(link["scenario"] == claim["scenario"] and link["role"] in ROLES, "Vínculo incompatível")
    seen = set()
    for rev in ledger["reviews"]:
        group = (rev["claim_id"], rev["claim_version"])
        check(not rev["previous_review"] or (*group,rev["previous_review"]) in seen, "Revisão órfã")
        seen.add((*group,rev["review_id"]))
    if public is not None:
        check(public == public_projection(ledger), "Projeção pública divergente")
    return indices


def attach(ledger, cid, text, questions, alternative, reason, records, *,
           support="moderada", epistemic="observacao", state="em_revisao", scenario="todos"):
    ledger["claims"].append(dict(**HEADER, claim_id=cid, text=text, questions=questions,
        alternatives=alternative, rationale=reason, responsible="W3-P", support=support,
        epistemic_class=epistemic, state=state, scenario=scenario))
    existing = {(r["record_id"],r["version"]) for r in ledger["records"]}
    for role, rec in records:
        rid = rec["record_id"]
        if (rid,rec["version"]) not in existing:
            ledger["records"].append(rec)
            existing.add((rid,rec["version"]))
        ledger["links"].append(dict(**HEADER, link_id=f"L-{cid}-{rid}", claim_id=cid,
            claim_version=1, record_id=rid, record_version=rec["version"], role=role, scenario=scenario,
            rule=VERSION, rationale=reason, responsible="W3-P"))
    ledger["reviews"].append(dict(**HEADER, review_id="V-"+cid, claim_id=cid, claim_version=1,
        previous_review=None, reviewer="W3-P", verdict=state, levels=["estrutural","descritiva"],
        counterevidence_search=reason, alternatives=alternative, disagreements=None, adjudication=None))
