"""Reconciliação sem sobrescrever responding_to. Os três cenários conservam a origem."""
from datetime import datetime
from .mc1_data import check

RULE = "segmento-da-rodada/1"
RAW_RULE = "responding_to/1"
SCENARIOS = ("S0", "S1", "S2")


def build_relations(messages):
    by_id = {m["message_id"]: m for m in messages}
    rows = []
    for m in messages:
        raw = m["responding_to"]
        target = by_id.get(raw)
        kind = "ausente" if raw is None else "mencao_provisoria"
        time_order, candidate = None, None
        if target:
            kind = "id_existente"
            delta = datetime.fromisoformat(target["timestamp"]) - datetime.fromisoformat(m["timestamp"])
            seconds = delta.total_seconds()
            time_order = "futuro" if seconds > 0 else "anterior" if seconds < 0 else "simultaneo"
            if time_order == "futuro":
                parts = raw.split("_")
                parts[1] = m["message_id"].split("_")[1]
                candidate = by_id["_".join(parts)]
                check(candidate["timestamp"] < m["timestamp"] and candidate["channel"] == m["channel"]
                      and candidate["message_id"] != m["message_id"], "Candidato fora do contrato")
        rows.append(dict(source_id=m["message_id"], source_time=m["timestamp"], source_channel=m["channel"],
                         source_pointer=m["pointer"] + "/responding_to", raw_target=raw,
                         raw_time=target["timestamp"] if target else None, relation_type=kind,
                         temporal_status=time_order, raw_rule=RAW_RULE,
                         candidate_id=candidate["message_id"] if candidate else None,
                         candidate_time=candidate["timestamp"] if candidate else None,
                         candidate_rule=RULE if candidate else None, review="pendente" if raw else "inaplicavel",
                         reviewer=None, rationale="Classificação estrutural pelo campo primário."))
    return rows


def episode(rows):
    inverted = sorted((r for r in rows if r["temporal_status"] == "futuro"),
                      key=lambda r: (r["source_time"], r["source_id"]))
    return inverted[(len(inverted)-1)//2]


def review_episode(rows):
    """Revisão localizada, vinculada à versão congelada do corpus no manifesto."""
    row = episode(rows)
    check(row["source_id"] == "20460605_17_030" and row["candidate_id"] == "20460605_17_027",
          "O episódio mudou; a revisão exige nova leitura.")
    row.update(review="ambigua", reviewer="Executor W2", rationale=(
        "A origem registra uma ação curta sem endereçamento específico. O candidato é anterior, "
        "do mesmo emissor e canal, com duas mensagens intervenientes. A relação discursiva permanece indeterminada."))


def scenario(rows, name):
    check(name in SCENARIOS, "Cenário desconhecido")
    output = []
    for row in rows:
        raw_id = row["relation_type"] == "id_existente"
        future = row["temporal_status"] == "futuro"
        candidate = name == "S2" and future
        target = row["raw_target"] if raw_id and (name == "S0" or not future) else None
        status = row["relation_type"]
        if raw_id:
            status = "bruto_" + row["temporal_status"] if target else "invertida_excluida"
        if candidate:
            target, status = row["candidate_id"], "candidata_nao_validada"
        output.append(dict(scenario=name, source_id=row["source_id"], raw_target=row["raw_target"],
                           displayed_id=target, candidate_id=row["candidate_id"] if candidate else None,
                           status=status, raw_time=row["raw_time"], source_time=row["source_time"],
                           displayed_time=row["candidate_time"] if candidate else row["raw_time"] if target else None,
                           review=row["review"] if candidate else "sem_validacao_semantica",
                           rule=row["candidate_rule"] if candidate else row["raw_rule"]))
    return output
