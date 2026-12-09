from itertools import product
from src.w3_review import evaluate, implication, operational


def test_nine_cases_and_applicability():
    values=["V","I","F"]
    expected=[["V","I","F"],["V","I","I"],["V","V","V"]]
    assert [[implication(p,q) for q in values] for p in values]==expected
    for p,q in product(values,repeat=2):
        state=operational(p,q)
        assert (state=="não aplicável")==(p=="F")
        assert (state=="violação demonstrada")==((p,q)==("V","F"))
        assert (state=="conforme")==((p,q)==("V","V"))


def test_clock_and_provenance():
    source={"first":"2046-06-05T17:25:00","last":"2046-06-05T18:00:00"}
    value,trace=evaluate(dict(op="before",pointers=["/first","/last"]),source,None,None)
    assert value=="V" and len(set(trace["field_hashes"]))==2
