from src.mc1_data import build_tables, load_sources, resolve


def test_roundtrip_and_controls():
    original, normalized, _ = load_sources()
    tables = build_tables(original, normalized)
    messages, participants = tables["messages"], tables["participants"]
    assert (len(tables["rounds"]), len(messages), len(participants)) == (23, 912, 100)
    assert len({m["agent_id"] for m in messages}) == 7
    assert sum(m["channel"] in {"personal_post", "anonymous_post", "official_post"} for m in messages) == 77
    for row in messages + participants:
        assert resolve(original, row["pointer"]) == {k:v for k,v in row.items() if k not in {"hour", "pointer"}}
    for row in tables["rounds"]:
        assert resolve(original, row["pointer"])["environment_context"] == row["environment_context"]
    listed = {(p["hour"], p["agent_id"]) for p in participants}
    assert all((m["hour"], m["agent_id"]) in listed for m in messages)
