from src.mc1_data import resolve
from src.mc1_demo import prepare
from src.w3_case import catalog, lanes, network, temporal


def test_event_returns_to_primary_and_visual_spec():
    corpus,tables,relations,ledger=prepare()
    row=tables["messages"][0]
    spec=dict(events=[dict(id="E-test",kind="Registro",title="Teste",pointer=row["pointer"]+"/content")])
    records,events=catalog(spec,corpus,tables,ledger["records"][0]["source_sha256"])
    assert events[0]["timestamp"]==row["timestamp"]
    assert records["E-test"]["key"]["message_id"]==row["message_id"]
    tracks=lanes(tables,events)
    assert all(resolve(corpus,event["pointer"]) is not None for event in tracks)
    assert len({r["actor"] for r in tracks if r["precision"]=="mensagem"})==7
    for chart in [temporal(events,"kind","Teste"),temporal(tracks,"actor","Teste"),network(tables,relations)]:
        assert chart.to_dict(validate=True)["params"]
