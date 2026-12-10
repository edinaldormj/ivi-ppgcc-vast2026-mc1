"""Carga verificada dos dois ZIPs e tabelas sem perda de campos."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MEMBER = "VAST_Challenge_2026_MC1/MC1_final_00.json"
NORMAL = "vast2026_artefatos/dados_normalizados/mc1_msgs.json"
MAPPING = dict(msg_id="message_id", ts="timestamp", agent_id="agent_id",
               role="agent_role", label="agent_label", channel="channel",
               type="message_type", resp="responding_to", recipients="recipients",
               content="content", internal_state="internal_state")


def digest(value):
    return sha256(value).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load_sources():
    manifest = json.loads((ROOT / "data/manifest.json").read_bytes())
    hashes = {s["name"]: s["sha256"] for s in manifest["sources"]}
    names = ("VAST_Challenge_2026_MC1.zip", "VAST2026_artefatos_2026-12-03.zip")
    paths = []
    reproduce_member = os.environ.get("MC1_REBUILD_NORMAL") == "1"
    inputs = zip(names, ("MC1_INPUT", "MC1_MARITACA"))
    for name, variable in inputs:
        if name == names[1] and reproduce_member:
            continue
        path = Path(os.environ.get(variable, ROOT / "data/raw" / name))
        check(digest(path.read_bytes()) == hashes[name], f"Hash divergente: {name}")
        paths.append(path)
    with ZipFile(paths[0]) as archive:
        raw = archive.read(MEMBER)
    expected = next(m["sha256"] for m in manifest["official_mc1_members"] if m["path"] == MEMBER)
    check(digest(raw) == expected, "JSON primário divergente")
    original = json.loads(raw)
    if reproduce_member:
        from .w3_normal import reproduce
        normalized_bytes = reproduce(original)
    else:
        with ZipFile(paths[1]) as archive:
            normalized_bytes = archive.read(NORMAL)
    check(digest(normalized_bytes) == "2a37e0c051e0fa0f82477db7a7be212c6f90de7371b486db4f129d0b6e1b3e9d",
          "Membro normalizado divergente")
    return original, json.loads(normalized_bytes), expected


def build_tables(original, normalized):
    """Índices em pointer localizam o original congelado, não identificam entidades."""
    messages, participants, rounds = [], [], []
    by_id = {m["msg_id"]: m for m in normalized}
    check(len(by_id) == len(normalized), "ID duplicado no normalizado")
    for i, row in enumerate(original["rounds"]):
        hour = row["hour"]
        pointer = f"/rounds/{i}"
        rounds.append(dict(hour=hour, pointer=pointer, environment_context=row["environment_context"]))
        for j, participant in enumerate(row["participants"]):
            participants.append(dict(hour=hour, pointer=f"{pointer}/participants/{j}", **participant))
        for j, raw in enumerate(row["communications"]):
            norm = by_id[raw["message_id"]]
            fields = {dest: norm[src] for src, dest in MAPPING.items()}
            check(fields == raw and norm["hour"] == hour, f"Divergência: {raw['message_id']}")
            messages.append(dict(hour=hour, pointer=f"{pointer}/communications/{j}", **fields))
    seen = {m["message_id"] for m in messages}
    check(len(seen) == len(messages) == len(by_id) and seen == set(by_id), "Cobertura de IDs")
    check(len({r["hour"] for r in rounds}) == len(rounds), "Rodada duplicada")
    check(len({(p["hour"], p["agent_id"]) for p in participants}) == len(participants),
          "Presença duplicada na rodada")
    return dict(rounds=rounds, participants=participants, messages=messages)


def resolve(original, pointer):
    value = original
    for part in pointer.removeprefix("/").split("/"):
        value = value[int(part)] if isinstance(value, list) else value[part.replace("~1", "/").replace("~0", "~")]
    return value


def profile(rows):
    """Tipos e ausências por campo, relativos aos objetos-pai presentes."""
    output = []
    def visit(objects, prefix):
        for key in sorted(set().union(*(o.keys() for o in objects))):
            values = [o[key] for o in objects if key in o]
            path = f"{prefix}/{key}"
            types = Counter(type(v).__name__ for v in values)
            output.append(dict(field=path, parents=len(objects), missing=len(objects)-len(values),
                               nulls=types["NoneType"], types=dict(types),
                               empty_lists=sum(v == [] for v in values)))
            children = [v for v in values if isinstance(v, dict)]
            if children:
                visit(children, path)
    visit(rows, "")
    return output
