from copy import deepcopy

import pytest

from src.mc1_data import resolve
from src.mc1_demo import prepare
from src.mc1_ledger import value_hash
from src.w3_ledger import aggregate, attach, primary, public_projection, validate_general
from src.w3_query import contingency, count_cell, frames, relational_rows


@pytest.fixture(scope="module")
def dataset():
    corpus,tables,relations,ledger=prepare()
    f=frames(tables,relations)
    return corpus,tables,relations,ledger,f,ledger["records"][0]["source_sha256"]


def extended(data):
    corpus,tables,_,legacy,f,sha=data
    ledger=deepcopy(legacy)
    records=[primary(u,tables[u][0],field,corpus,sha) for u,field in [
        ("messages","timestamp"),("rounds","environment_context/event_headline"),
        ("participants","agent_round_metadata/sentiment_at_turn")]]
    records.append(aggregate("messages",{"window":"B","channel":"side_huddle"},{"window":"B"},f,sha))
    attach(ledger,"C-TEST","Consulta sintética",["Q2"],"Outro recorte","Teste",[
        ("contextual",r) for r in records])
    return ledger


def test_compatibility_and_provenance(dataset):
    corpus,tables,_,legacy,f,sha=dataset
    for ledger in [legacy,extended(dataset)]:
        projection=public_projection(ledger)
        validate_general(ledger,corpus,sha,f,public=projection)
    rec=ledger["records"][-1]
    subset=[m for r in corpus["rounds"] if r["hour"].startswith("2046-06-05") and
            int(r["hour"][11:13]) < 17 for m in r["communications"]]
    expected=[m for m in subset if m["channel"]=="side_huddle"]
    pointers=count_cell(f["messages"],rec["query"]["filters"])
    assert {resolve(corpus,p)["message_id"] for p in pointers}=={m["message_id"] for m in expected}
    assert rec["result"]["O"]==len(expected) and rec["result"]["N"]==len(subset)
    assert value_hash(pointers)==rec["result"]["members_sha256"]


@pytest.mark.parametrize("damage",["duplicate","orphan","field_hash","source","unit_key","query","count","public"])
def test_rejects_damage(dataset,damage):
    corpus,_,_,_,f,sha=dataset
    ledger=extended(dataset)
    projection=public_projection(ledger)
    if damage=="duplicate":
        ledger["records"].append(ledger["records"][-1])
    elif damage=="orphan":
        ledger["links"][-1]["record_id"]="unknown"
    elif damage=="field_hash":
        ledger["records"][-2]["value_sha256"]="bad"
    elif damage=="source":
        ledger["records"][-1]["source_sha256"]="bad"
    elif damage=="unit_key":
        ledger["records"][-2]["key"]["agent_id"]="unknown"
    elif damage=="query":
        ledger["records"][-1]["query"]["filters"]["window"]="C"
    elif damage=="count":
        ledger["records"][-1]["result"]["O"]+=1
    else:
        projection["records"][-1]["query"]="conteúdo indevido"
    with pytest.raises(ValueError):
        validate_general(ledger,corpus,sha,f,public=projection if damage=="public" else None)


def test_contingency_and_edges(dataset):
    _,t,r,_,f,_=dataset
    rows=contingency(f["messages"],"channel")
    for period in "ABCD":
        group=[x for x in rows if x["window"]==period]
        assert sum(x["O"] for x in group)==group[0]["N_period"]
        assert sum(x["E_ind"] for x in group)==pytest.approx(group[0]["N_period"])
    edges=relational_rows(t,r)
    assert sum(e["status"]=="destinatario" for e in edges)==sum(len(m["recipients"]) for m in t["messages"])
    for s in ["S0","S1","S2"]:
        assert sum(e["scenario"]==s for e in edges)==len(t["messages"])
    assert all(x["r_A"] is None for x in rows if x["E_A"]==0)
