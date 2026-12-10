from copy import deepcopy
import pandas as pd
import pytest
from src.w3_ledger import attach, history, record_review, public_projection, validate_general
from src.w3_behavior import model_cell
from src.w3_query import count_cell, contingency


def empty():
    return dict(records=[], claims=[], links=[], reviews=[])


def add(ledger, **options):
    return attach(ledger, "TEST", "Observação", ["Q1"], "Outra leitura", "Inspeção", [], **options)


def test_initial_review_revision_and_retrieval():
    ledger = empty()
    add(ledger)
    assert not ledger["reviews"]
    record_review(ledger, "TEST", 1, rid="REV", kind="autoavaliacao", reviewer="executor",
                  verdict="em_revisao", levels=["temporal"], search="Confrontados ambos os instantes",
                  alternatives="Hora narrada distinta", source="ensaio sintético", date="2026-12-10")
    before = deepcopy(history(ledger, "TEST", 1))
    with pytest.raises(ValueError):
        add(ledger)
    add(ledger, previous_version=1, change_reason="Restrição do escopo")
    assert history(ledger, "TEST", 1) == before
    assert not history(ledger, "TEST", 2)["reviews"]
    assert history(ledger, "TEST", 2)["claim"]["previous_version"] == 1
    validate_general(ledger, {}, "test", {}, public=public_projection(ledger))
    with pytest.raises(ValueError):
        history(ledger, "TEST", 3)
    with pytest.raises(ValueError):
        add(ledger, previous_version=1, change_reason="Versão vencida")
    ledger["reviews"][0]["claim_version"] = 3
    with pytest.raises(ValueError):
        validate_general(ledger, {}, "test", {})


def test_public_projection_and_invalid_query():
    ledger = empty()
    add(ledger)
    projection = public_projection(ledger)
    assert "text" not in projection["claims"][0]
    projection["claims"][0]["text"] = "cópia reservada"
    with pytest.raises(ValueError):
        validate_general(ledger, {}, "test", {}, public=projection)
    with pytest.raises(ValueError):
        count_cell(pd.DataFrame({"pointer":["/0"]}), {"absent":1})


def test_model_members_coverage_and_historical_recipe():
    data = {"messages":pd.DataFrame([
        dict(window="A", agent_id="old", channel="x", pointer="/0"),
        dict(window="B", agent_id="old", channel="x", pointer="/1"),
        dict(window="B", agent_id="new", channel="y", pointer="/2")])}
    old = model_cell(data,"test","channel","x","B",legacy=True)
    new = model_cell(data,"test","channel","x","B")
    assert old["result"]["N"] == 3
    r = new["result"]
    assert (r["N_universe"],r["N_window"],r["N"],r["N_covered"],r["O"],r["O_covered"]) == (3,2,2,1,1,1)
    assert r["E_adjusted"] is None
    assert r["E_covered"] == 1
    ledger = empty()
    ledger["records"].extend([old,dict(new,record_id=old["record_id"],version=2,previous_version=1)])
    validate_general(ledger,{},"test",data)
    ledger["records"][-1]["result"]["N"] += 1
    with pytest.raises(ValueError):
        validate_general(ledger,{},"test",data)


def test_missing_category_requires_explicit_coverage():
    with pytest.raises(ValueError):
        contingency(pd.DataFrame({"window":["B"],"channel":[None]}),"channel")


def test_structural_anomaly_and_consent_are_distinct():
    from src.w3_review import assess_case
    assert assess_case({"id":"L04"}, "V", "F") == ("integridade_estrutural", "inconsistência estrutural")
    assert assess_case({"id":"L02"}, "I", "F") == ("norma", "indeterminado")


def test_channel_adjustment_matches_observed_coverage():
    from src.w3_behavior import channel_adjusted
    from src.mc1_demo import prepare
    from src.w3_query import frames
    _, tables, relations, historical = prepare()
    data = frames(tables, relations)
    r = channel_adjusted(data,historical["records"][0]["source_sha256"],"B","legal")["result"]
    assert (r["N_window"], r["N_covered"], r["O_window"], r["O_covered"]) == (384,380,120,116)
    assert r["E_covered"] == pytest.approx(86.60964439655)
