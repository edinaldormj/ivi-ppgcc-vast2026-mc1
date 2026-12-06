"""Reproduz os três controles estruturais reportados pelo Og sobre o MC1 oficial."""
import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import pytest

MEMBER = "VAST_Challenge_2026_MC1/MC1_final_00.json"
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def pairs():
    source = Path(os.environ.get("MC1_INPUT", ROOT / "data/raw/VAST_Challenge_2026_MC1.zip"))
    if source.suffix.lower() == ".zip":
        with ZipFile(source) as archive:
            raw = archive.read(MEMBER)
    else:
        raw = source.read_bytes()
    manifest = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))
    expected = next(item["sha256"] for item in manifest["official_mc1_members"] if item["path"] == MEMBER)
    assert hashlib.sha256(raw).hexdigest() == expected
    rounds = json.loads(raw)["rounds"]
    by_id = {m["message_id"]: m for r in rounds for m in r["communications"]}
    result = []
    for message in by_id.values():
        target = by_id.get(message["responding_to"])
        if target is None or datetime.fromisoformat(target["timestamp"]) <= datetime.fromisoformat(message["timestamp"]):
            continue
        parts = target["message_id"].split("_")
        parts[1] = message["message_id"].split("_")[1]
        result.append((message, by_id["_".join(parts)]))
    assert len(result) == 174
    return result


def test_estritamente_anteriores(pairs):
    for source, candidate in pairs:
        assert datetime.fromisoformat(candidate["timestamp"]) < datetime.fromisoformat(source["timestamp"]), source["message_id"]


def test_mesmo_canal(pairs):
    for source, candidate in pairs:
        assert candidate["channel"] == source["channel"], source["message_id"]


def test_sem_autorreferencia(pairs):
    for source, candidate in pairs:
        assert candidate["message_id"] != source["message_id"], source["message_id"]
