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
        for row in rows:
            fields = W3_RECORD_PUBLIC if table == "records" and "kind" in row else PUBLIC[table]
            check(all(field in row for field in fields), "Campos obrigatórios ausentes")
            check(isinstance(row[key], str) and bool(row[key]), "ID inválido")
            if table == "links":
                check(all(row.get(k) for k in ("responsible","rationale","rule")), "Vínculo incompleto")
            if table == "reviews":
                check(all(k in row for k in ("reviewer","counterevidence_search","alternatives","disagreements","adjudication")), "Revisão incompleta")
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
            rebuilt=model_cell(frames,source_hash,q["column"],q["category"],q["period"], legacy=rec["version"] == 1 and q["rule"] == "W3-C/1")
        elif rec["kind"] == "channel_adjusted":
            from .w3_behavior import channel_adjusted
            q = rec["query"]
            rebuilt = channel_adjusted(frames,source_hash,q["period"],q["role"])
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
        if rec.get("kind") == "model_cell" and rec.get("previous_version"):
            parent = indices["records"][rec["record_id"], rec["previous_version"]]
            check(parent["kind"] == "model_cell" and parent["query"]["filters"] == rec["query"]["filters"],
                  "Revisão de modelo sem correspondência")
            rebuilt["record_id"] = parent["record_id"]
        for field in rebuilt.keys() - HEADER.keys():
            check(rec[field] == rebuilt[field], "Registro divergente: " + field)
    for c in ledger["claims"]:
        check(c["epistemic_class"] in CLASSES and c["support"] in SUPPORT, "Classe/sustentação")
        if c["version"] > 1:
            check(bool(c.get("change_reason")), "Versão de alegação sem justificativa")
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
        check(all(rev.get(k) for k in ("reviewer", "verdict", "levels", "counterevidence_search", "alternatives")), "Revisão incompleta")
        group = (rev["claim_id"], rev["claim_version"])
        check(not rev["previous_review"] or (*group,rev["previous_review"]) in seen, "Revisão órfã")
        seen.add((*group,rev["review_id"]))
    if public is not None:
        check(public == public_projection(ledger), "Projeção pública divergente")
    return indices


def attach(ledger, cid, text, questions, alternative, reason, records, *,
           support="moderada", epistemic="observacao", state="em_revisao", scenario="todos",
           previous_version=None, change_reason=None, date="2026-12-10"):
    """Cria uma versão imutável da alegação e liga os registros a essa versão."""
    versions = [c["version"] for c in ledger["claims"] if c["claim_id"] == cid]
    if versions:
        check(previous_version == max(versions) and bool(change_reason), "Versão anterior ou motivo inválido")
    else:
        check(previous_version is None, "Alegação inicial sem antecessora")
    version = (previous_version or 0) + 1
    check(all((cid, text, questions, alternative, reason)), "Alegação incompleta")
    check(epistemic in CLASSES and support in SUPPORT, "Classe/sustentação")
    claim = dict(version=version, previous_version=previous_version, date=date, claim_id=cid,
                 text=text, questions=questions, alternatives=alternative, rationale=reason,
                 change_reason=change_reason, responsible="W3-P", support=support,
                 epistemic_class=epistemic, state=state, scenario=scenario)
    known = {(r["record_id"], r["version"]): r for r in ledger["records"]}
    new_records, links = [], []
    used = set()
    for role, rec in records:
        key = rec["record_id"], rec["version"]
        check(role in ROLES and key not in used, "Vínculo inválido ou duplicado")
        used.add(key)
        if key in known:
            check(known[key] == rec, "Colisão de registro")
        else:
            new_records.append(rec)
        links.append(dict(version=1, previous_version=None, date=date,
                          link_id=f"L-{cid}-v{version}-{key[0]}-v{key[1]}", claim_id=cid,
                          claim_version=version, record_id=key[0], record_version=key[1],
                          role=role, scenario=scenario, rule=VERSION, rationale=reason, responsible="W3-P"))
    ledger["claims"].append(claim)
    ledger["records"].extend(new_records)
    ledger["links"].extend(links)
    return claim


def history(ledger, cid, version):
    claims = [r for r in ledger["claims"] if (r["claim_id"], r["version"]) == (cid, version)]
    check(len(claims) == 1, "Versão ausente ou ambígua")
    links = [r for r in ledger["links"] if (r["claim_id"], r["claim_version"]) == (cid, version)]
    keys = {(r["record_id"], r["record_version"]) for r in links}
    return dict(claim=claims[0], links=links, records=[r for r in ledger["records"]
                if (r["record_id"], r["version"]) in keys], reviews=[r for r in ledger["reviews"]
                if (r["claim_id"], r["claim_version"]) == (cid, version)])


def record_review(ledger, cid, version, *, rid, kind, reviewer, verdict, levels, search,
                  alternatives, source, date, disagreements=None, adjudication=None):
    prior = history(ledger, cid, version)["reviews"]
    check(kind in {"autoavaliacao", "revisao_independente", "contestacao_dirigida", "adjudicacao"},
          "Natureza de revisão inválida")
    check(all((rid, reviewer, verdict, levels, search, alternatives, source, date)), "Revisão incompleta")
    check(not any(r["review_id"] == rid for r in ledger["reviews"]), "ID de revisão repetido")
    check(bool(adjudication) == (kind == "adjudicacao"), "Deliberação incompatível")
    ledger["reviews"].append(dict(version=1, previous_version=None, date=date, review_id=rid,
        claim_id=cid, claim_version=version, previous_review=prior[-1]["review_id"] if prior else None,
        nature=kind, source=source, reviewer=reviewer, verdict=verdict, levels=levels,
        counterevidence_search=search, alternatives=alternatives, disagreements=disagreements,
        adjudication=adjudication))
