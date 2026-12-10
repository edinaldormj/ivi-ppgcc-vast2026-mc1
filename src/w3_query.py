"""Consultas W3 sobre tabelas verificadas por mc1_data. Horas sintéticas locais."""
from collections import Counter
from itertools import product

import pandas as pd

WINDOWS = ("A", "B", "C", "D")
VERSION = "W3-A/1"


def window(hour):
    if not isinstance(hour, str) or pd.isna(pd.to_datetime(hour, errors="coerce")):
        raise ValueError("Hora inválida")
    if hour < "2046-06-05":
        return "A"
    if hour < "2046-06-05T17":
        return "B"
    return "C" if hour < "2046-06-05T18" else "D"


def frames(tables, relations):
    """Uma linha por unidade original. Não expandir listas antes de contar mensagens."""
    result = {name: pd.DataFrame(rows).assign(window=lambda f: f.hour.map(window))
              for name, rows in tables.items()}
    message = result["messages"]
    ids = [r["source_id"] for r in relations]
    if len(ids) != len(set(ids)) or not set(ids).issubset(message.message_id):
        raise ValueError("Origem relacional repetida ou ausente")
    indexed_relations = {r["source_id"]: r for r in relations}
    for field in ("temporal_status", "relation_type"):
        message[field] = message.message_id.map({k:v[field] for k,v in indexed_relations.items()})
    quality = {r["source_id"]: r["temporal_status"] or r["relation_type"] for r in relations}
    message["reference_class"] = message.message_id.map(quality)
    if "internal_state" not in message or not all("internal_state" in row and (row["internal_state"] is None or isinstance(row["internal_state"], dict)) for row in tables["messages"]):
        raise ValueError("internal_state inválido")
    for key in ("reacting", "rationalizing", "deliberating"):
        message[key] = message.internal_state.map(lambda state: bool((state or {}).get(key)))
    presences = result["participants"]
    if "agent_round_metadata" not in presences or not presences.agent_round_metadata.map(lambda x: isinstance(x, dict) and
            {"action_classification", "sentiment_at_turn"}.issubset(x)).all():
        raise ValueError("Metadados de participante inválidos")
    for key in ("action_classification", "sentiment_at_turn"):
        presences[key] = presences.agent_round_metadata.map(lambda meta: meta[key])
    presences["declared"] = presences.declared_action.notna()
    return result


def count_cell(frame, filters):
    if not set(filters).issubset(frame.columns):
        raise ValueError('Campo de filtro desconhecido')
    selected = frame
    for field, expected in filters.items():
        mask = selected[field].isna() if expected is None else selected[field].eq(expected)
        selected = selected.loc[mask]
    return sorted(selected.pointer.tolist())


def contingency(frame, category, periods=WINDOWS):
    """Zéros explicites. p_cell est conjointe, p_period et p_category conditionnelles."""
    if frame[category].isna().any():
        raise ValueError("Categoria ausente: explicitar cobertura antes de calcular")
    categories = sorted(frame[category].dropna().unique())
    counts = Counter(zip(frame[category], frame.window))
    total = len(frame)
    columns = Counter(frame.window)
    rows = Counter(frame[category])
    result = []
    for value, period in product(categories, periods):
        observed, n, marginal = counts[value, period], columns[period], rows[value]
        independent = marginal * n / total
        baseline = counts[value, "A"] * n / columns["A"] if columns["A"] else None
        def residual(expected):
            return (observed - expected) / expected**0.5 if expected else None
        result.append(dict(category=value, window=period, O=observed, N_period=n,
                           N_category=marginal, N=total, p_cell=observed/total,
                           p_period=observed/n if n else None, p_category=observed/marginal,
                           E_ind=independent, r_ind=residual(independent),
                           E_A=baseline, r_A=residual(baseline),
                           small_E=independent < 5, zero_baseline=baseline == 0))
    return result


def relational_rows(tables, relations):
    """Um registro por destinatário ou referência, inclusive o status excluído."""
    from .mc1_relations import SCENARIOS, scenario
    messages = {m["message_id"]: m for m in tables["messages"]}
    result = []
    for m in messages.values():
        for i, recipient in enumerate(m["recipients"]):
            result.append(dict(source=m["message_id"], sender=m["agent_role"], target=recipient,
                               target_id=None, status="destinatario", scenario="todos",
                               pointer=f"{m['pointer']}/recipients/{i}", window=window(m["hour"]), channel=m["channel"]))
    for name in SCENARIOS:
        for row in scenario(relations, name):
            m = messages[row["source_id"]]
            target = messages.get(row["displayed_id"])
            result.append(dict(source=m["message_id"], sender=m["agent_role"],
                               target=target["agent_role"] if target else None,
                               target_id=row["displayed_id"], raw_target=row["raw_target"],
                               status=row["status"], scenario=name, pointer=m["pointer"]+"/responding_to",
                               window=window(m["hour"]), channel=m["channel"]))
    return result
