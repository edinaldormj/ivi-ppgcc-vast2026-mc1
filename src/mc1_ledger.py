"""Livro de evidências versionado. A projeção pública só admite campos enumerados."""
from collections import defaultdict
from hashlib import sha256
import json
from .mc1_data import MEMBER, check, resolve
from .mc1_relations import RULE, RAW_RULE, episode

DATE = "2026-12-07"
OWNER = "Executor W2"
IDS = dict(claims="claim_id", records="record_id", links="link_id", reviews="review_id")
PUBLIC = {
    "claims": ("claim_id", "version", "previous_version", "date", "questions", "epistemic_class", "state", "scenario", "support"),
    "records": ("record_id", "version", "previous_version", "date", "source_sha256", "member", "pointer", "message_id", "value_sha256"),
    "links": ("link_id", "version", "previous_version", "date", "claim_id", "claim_version", "record_id", "record_version", "role", "scenario", "rule"),
    "reviews": ("review_id", "version", "previous_version", "date", "claim_id", "claim_version", "previous_review", "verdict", "levels"),
}
CLASSES = {"observacao", "declaracao_de_agente", "fato_corroborado", "associacao_temporal",
           "inferencia_sustentada", "hipotese_causal", "contraevidencia", "insuficiencia"}
ROLES = {"favoravel", "contrario", "contextual"}
SUPPORT = {"forte", "moderada", "fraca", "insuficiente", "contradita"}
PRIVATE = {
    "claims": ("text", "alternatives", "rationale", "responsible"),
    "records": ("excerpt", "timestamp", "agent", "channel"),
    "links": ("rationale", "responsible"),
    "reviews": ("reviewer", "counterevidence_search", "alternatives", "disagreements", "adjudication"),
}


def value_hash(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(data.encode()).hexdigest()


def record(message, field, source_hash):
    return dict(record_id=f"R-{message['message_id']}-{field}", message_id=message["message_id"],
                pointer=message["pointer"] + "/" + field, source_sha256=source_hash, member=MEMBER,
                timestamp=message["timestamp"], agent=message["agent_id"], channel=message["channel"],
                excerpt=message[field], value_sha256=value_hash(message[field]))


def build_ledger(messages, rows, source_hash):
    by_id = {m["message_id"]: m for m in messages}
    edge = episode(rows)
    s, raw, cand = (by_id[edge[k]] for k in ("source_id", "raw_target", "candidate_id"))
    between = sorted((m for m in messages if m["hour"] == s["hour"] and cand["timestamp"] < m["timestamp"] < s["timestamp"]),
                     key=lambda m: (m["timestamp"], m["message_id"]))
    records = [record(m, field, source_hash) for m, field in (
        (s, "responding_to"), (s, "timestamp"), (raw, "timestamp"),
        (s, "content"), (cand, "content"), (cand, "timestamp"), (raw, "content"))]
    records.extend(record(m, "content", source_hash) for m in between)
    claims = [
        dict(claim_id="C-W2-01", text="O identificador bruto selecionado aponta para um registro posterior à origem.",
             epistemic_class="observacao", scenario="S0", support="forte", state="verificada_no_corpus",
             alternatives="O campo pode ter finalidade diferente de registrar uma resposta anterior.",
             rationale="O ID resolve, e os dois horários registrados permitem reproduzir a comparação."),
        dict(claim_id="C-W2-02", text="O candidato pode ter sido o destinatário discursivo da ação registrada.",
             epistemic_class="insuficiencia", scenario="S2", support="insuficiente", state="ambigua",
             alternatives="Ação autônoma ou ligada a outra mensagem próxima.",
             rationale="Compatibilidade de tempo e canal. A origem não individualiza um interlocutor ou mensagem.")
    ]
    for claim in claims:
        claim.update(questions=["Q1"], responsible=OWNER)
    links = []
    def link(c, index, role, reason):
        claim, rec = claims[c], records[index]
        links.append(dict(link_id=f"L-{claim['claim_id']}-{rec['record_id']}", claim_id=claim["claim_id"],
                          claim_version=1, record_id=rec["record_id"], record_version=1, role=role,
                          scenario=claim["scenario"], rule=(RAW_RULE, RULE)[c], rationale=reason, responsible=OWNER))
    for i in (0, 1, 2):
        link(0, i, "favoravel", "Campo primário necessário à comparação entre origem e alvo.")
    link(0, 6, "contextual", "A leitura do alvo permite distinguir o conteúdo do vínculo registrado.")
    link(1, 3, "contrario", "A ação curta carece de referência textual específica ao candidato.")
    link(1, 4, "contextual", "Conteúdo do possível antecedente, examinado integralmente.")
    link(1, 5, "favoravel", "Anterioridade é compatível com uma resposta e insuficiente para identificá-la.")
    for i in range(7, len(records)):
        link(1, i, "contextual", "Comunicação interveniente amplia as interpretações possíveis.")
    reviews = []
    for i, (c, verdict, levels, previous, search, alternatives) in enumerate([
        (0, "sustenta", ["estrutural","temporal"], None, "Conferidos ambos os timestamps e o conteúdo do alvo.", claims[0]["alternatives"]),
        (1, "compatibilidade_estrutural", ["estrutural","temporal"], None, "Conferidos hora, canal e IDs distintos.", claims[1]["alternatives"]),
        (1, "ambigua", ["estrutural","temporal","semantica"], "V-W2-02", "Lidos origem, alvo bruto, candidato, contexto ambiental e as mensagens intervenientes.", claims[1]["alternatives"]),
    ], 1):
        reviews.append(dict(review_id=f"V-W2-{i:02d}", claim_id=claims[c]["claim_id"], claim_version=1,
                            reviewer=OWNER, verdict=verdict, levels=levels, counterevidence_search=search,
                            alternatives=alternatives, disagreements=None, adjudication=None, previous_review=previous))
    ledger = dict(claims=claims, records=records, links=links, reviews=reviews)
    for rows in ledger.values():
        for row in rows:
            row.update(version=1, previous_version=None, date=DATE)
    return ledger


def project(ledger):
    return {table:[{key:row[key] for key in PUBLIC[table]} for row in rows] for table, rows in ledger.items()}


def validate(ledger, original, source_hash, *, public=False):
    check(set(ledger) == set(IDS), "Coleções inesperadas")
    indices = {}
    for table, key in IDS.items():
        index = {}
        for row in ledger[table]:
            identity = row[key], row["version"]
            fields = set(PUBLIC[table]) if public else set(PUBLIC[table] + PRIVATE[table])
            check(fields <= row.keys(), "Campo obrigatório ausente")
            if public:
                check(fields == row.keys(), "Campo fora da projeção pública")
            check(identity not in index and type(identity[1]) is int and identity[1] >= 1, "ID/versão inválido ou duplicado")
            index[identity] = row
        for (identity, version), row in index.items():
            prev = row["previous_version"]
            check((version == 1 and prev is None) or (version > 1 and prev == version-1 and (identity,prev) in index),
                  "Versão anterior ausente")
        indices[table] = index
    for rec in ledger["records"]:
        pointer = rec["pointer"]
        value = resolve(original, pointer)
        check(rec["source_sha256"] == source_hash and rec["member"] == MEMBER, "Fonte incorreta")
        check(resolve(original, pointer.rsplit("/",1)[0])["message_id"] == rec["message_id"], "Mensagem divergente")
        check(value_hash(value) == rec["value_sha256"], "Hash do campo divergente")
        check("excerpt" not in rec or rec["excerpt"] == value, "Trecho divergente")
    for claim in ledger["claims"]:
        check(claim["epistemic_class"] in CLASSES and claim["support"] in SUPPORT, "Qualificação inválida")
    for row in ledger["links"] + ledger["reviews"]:
        check((row["claim_id"],row["claim_version"]) in indices["claims"], "Alegação órfã")
    for row in ledger["links"]:
        check((row["record_id"],row["record_version"]) in indices["records"] and row["role"] in ROLES, "Vínculo inválido")
        check(row["scenario"] == indices["claims"][row["claim_id"],row["claim_version"]]["scenario"], "Cenário divergente")
    seen = defaultdict(set)
    for row in ledger["reviews"]:
        key = row["claim_id"], row["claim_version"]
        prev = row["previous_review"]
        check(prev is None or prev in seen[key], "Revisão anterior ausente ou fora de ordem")
        seen[key].add(row["review_id"])
    return indices


def trace(ledger, record_id, version=1):
    """Do campo à alegação e a todos os campos relacionados, com versões explícitas."""
    links = ledger["links"]
    claims = {(l["claim_id"], l["claim_version"]) for l in links
              if (l["record_id"], l["record_version"]) == (record_id, version)}
    return [l for l in links if (l["claim_id"], l["claim_version"]) in claims]
