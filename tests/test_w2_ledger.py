import copy
import json
import pytest
from src.mc1_data import ROOT, build_tables, load_sources
from src.mc1_relations import build_relations
from src.mc1_ledger import build_ledger, project, validate, trace


@pytest.fixture
def sample():
    original, norm, h = load_sources()
    messages = build_tables(original, norm)["messages"]
    return build_ledger(messages, build_relations(messages), h), original, h


def test_both_projections_and_reverse_lookup(sample):
    full, original, h = sample
    public = project(full)
    assert project(public) == public
    for table, rows in public.items():
        published = (ROOT / "data/ledger" / (table + ".jsonl")).read_text(encoding="utf-8")
        assert rows == [json.loads(line) for line in published.splitlines()]
    for projection in (full, public):
        indices = validate(projection, original, h, public=projection is public)
        assert set(indices["claims"]) == {("C-W2-01",1),("C-W2-02",1)}
        for r in projection["records"]:
            assert any(l["record_id"] == r["record_id"] for l in trace(projection, r["record_id"]))
    for rec in public["records"]:
        assert "excerpt" not in rec
        assert [(l["link_id"],l["version"]) for l in trace(public,rec["record_id"])] == [
            (l["link_id"],l["version"]) for l in trace(full,rec["record_id"])]


@pytest.mark.parametrize("error", ["orphan","duplicate","changed_value","wrong_source","review","wrong_version"])
def test_invalid_ledger(sample, error):
    ledger, original, h = sample
    if error == "orphan":
        ledger["links"][0]["record_id"] = "inexistente"
    elif error == "duplicate":
        ledger["claims"].append(dict(ledger["claims"][0]))
    elif error == "changed_value":
        ledger["records"][0]["excerpt"] = "inválido"
    elif error == "wrong_source":
        ledger["records"][0]["source_sha256"] = "0"*64
    elif error == "review":
        ledger["reviews"][-1]["previous_review"] = "V-W2-01"
    else:
        ledger["reviews"][0]["claim_version"] = 2
    with pytest.raises(ValueError):
        validate(ledger, original, h)


def test_retains_previous_claim_and_review(sample):
    ledger, original, h = sample
    revised = copy.deepcopy(ledger["claims"][0])
    revised.update(version=2,previous_version=1,state="em_revisao")
    ledger["claims"].append(revised)
    indices = validate(ledger, original, h)
    assert indices["claims"][revised["claim_id"],1]["state"] == "verificada_no_corpus"
    assert ledger["reviews"][0]["claim_version"] == 1
