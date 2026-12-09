from collections import Counter
from src.mc1_data import build_tables, load_sources, resolve
from src.mc1_relations import build_relations, review_episode, scenario


def test_all_references_and_scenarios():
    original, norm, _ = load_sources()
    messages = build_tables(original, norm)["messages"]
    rows = build_relations(messages)
    review_episode(rows)
    assert len(rows) == len({r["source_id"] for r in rows}) == 912
    assert Counter(r["relation_type"] for r in rows) == dict(ausente=163, mencao_provisoria=266, id_existente=483)
    assert sum(r["temporal_status"] == "futuro" for r in rows) == 174
    assert sum(r["temporal_status"] in {"anterior","simultaneo"} for r in rows) == 309
    assert all(resolve(original, r["source_pointer"]) == r["raw_target"] for r in rows)
    for name, expected in [("S0",483),("S1",309),("S2",483)]:
        view = scenario(rows, name)
        assert [r["raw_target"] for r in view] == [r["raw_target"] for r in rows]
        assert sum(r["displayed_id"] is not None for r in view) == expected
        assert sum(r["status"] == "candidata_nao_validada" for r in view) == (174 if name=="S2" else 0)
        for source, display in zip(rows, view):
            if source["temporal_status"] == "futuro":
                assert display["displayed_id"] == {"S0":source["raw_target"], "S1":None, "S2":source["candidate_id"]}[name]
