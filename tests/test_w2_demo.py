import json
from zipfile import ZipFile
from src.mc1_data import digest
from src.mc1_demo import chart_data, details, figure, prepare, restricted_package


def test_chart_markers_resolve():
    original, _, relations, ledger = prepare()
    points = chart_data(relations, ledger)
    assert [p["scenario"] for p in points] == ["S0","S0","S1","S2","S2"]
    assert [p["minutes"] for p in points] == [0,297,0,0,-3]
    for p in points:
        detail = details(p["record_id"], ledger, original)
        assert detail["pointer"] == p["pointer"]
        assert any(l["claim_id"] == p["claim_id"] and l["record_id"] == p["record_id"] for l in detail["links"])
    spec = figure(relations, ledger).to_dict(validate=True)
    assert len(spec["vconcat"]) == 2


def test_package_roundtrip(tmp_path):
    path = tmp_path / "results.zip"
    manifest = restricted_package(path)
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert json.loads(z.read("manifest.json")) == manifest
        for name, entry in manifest["files"].items():
            data = z.read(name)
            assert digest(data) == entry["sha256"]
            assert len(data.splitlines()) == entry["rows"]
    previous = path.read_bytes()
    restricted_package(path)
    assert previous == path.read_bytes()
