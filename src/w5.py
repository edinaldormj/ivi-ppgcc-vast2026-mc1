"""Consultas somente de leitura para o dossiê acadêmico. Saída sempre reservada."""
import json
import re
import sys
from hashlib import sha256
from math import isclose
from pathlib import Path

import pandas as pd
import vl_convert as vl
from .mc1_data import check, resolve
from .mc1_demo import prepare
from .mc1_ledger import value_hash
from .mc1_relations import scenario
from .w3_behavior import channel_adjusted, model_cell
from .w3_case import read_ledger
from .w3_ledger import validate_general
from .w3_query import frames
from .w3_review import implication
from w4.col_c.check import specs
from w4.col_d.build import validate

VIEWS = dict(V01=0, V02=0, V03=2, V04=1, V05=0, V06=0, V07=1)


def verify(root):
    manifest = root / "BASE.sha256"
    check(sha256(manifest.read_bytes()).hexdigest() == "bd210025220a4a353f1bdafe961e28565bf6cb4fb8a3bb49b6c70b4686eaf03f", "Base W5 divergente")
    for line in manifest.read_text().splitlines():
        digest, name = line.split("  ", 1)
        check(sha256((root / name).read_bytes()).hexdigest() == digest, name)


class Dossier:
    def __init__(self, root):
        self.root = Path(root)
        verify(self.root)
        self.folder = self.root / "insumos"
        self.original, tables, self.rel, legacy = prepare()
        self.sha = legacy["records"][0]["source_sha256"]
        self.data = frames(tables, self.rel)
        self.m = self.data["messages"]
        self.ledger = read_ledger(self.folder / "ledger")
        validate_general(self.ledger, self.original, self.sha, self.data)
        raw = (self.root / "atlas/dados.js").read_text(encoding="utf-8")
        self.atlas = json.loads(raw.removeprefix("window.CADERNO=").removesuffix(";"))
        validate(self.atlas)
        self.events = pd.DataFrame([r for r in self.atlas["rails"] if r["id"].startswith("EV-")])
        for row in self.events.itertuples():
            check(value_hash(resolve(self.original, row.pointer)) == row.field_sha256, row.id)
        refs = re.findall(r"(/rounds/\S+)\s+([0-9a-f]{64})", self.text("qs.txt"))
        check(len(refs) == 29, "Fontes Q1–Q3")
        for key, digest in refs:
            check(value_hash(resolve(self.original, key)) == digest, key)
        self.logic = pd.DataFrame(json.loads(self.text("deducoes_F.json")))
        for row in self.logic.itertuples():
            check(implication(row.P, row.Q) == row.implication, row.id)

    def text(self, name):
        return (self.folder / name).read_text(encoding="utf-8")

    def view(self, code, index=None):
        """Reexecuta a especificação Vega-Lite local, sem CDN."""
        spec = specs(self.root / "atlas", code)[VIEWS[code] if index is None else index]
        return vl.vegalite_to_png(spec, scale=1.5, allowed_base_urls=[])

    def trace(self, cid, version=None):
        claims = [c for c in self.ledger["claims"] if c["claim_id"] == cid]
        claim = max((c for c in claims if version is None or c["version"] == version),
                    key=lambda c: c["version"])
        index = {(r["record_id"], r["version"]): r for r in self.ledger["records"]}
        rows = []
        for link in self.ledger["links"]:
            if (link["claim_id"], link["claim_version"]) == (cid, claim["version"]):
                rec = index[link["record_id"], link["record_version"]]
                ptr = rec["pointer"]
                val = resolve(self.original, ptr) if ptr else rec["result"]
                check(value_hash(val) == rec["value_sha256"], rec["record_id"])
                rows.append(dict(id=rec["record_id"], v=rec["version"], papel=link["role"],
                                 origem=ptr or rec["query"], valor=val, sha256=rec["value_sha256"]))
        return claim, pd.DataFrame(rows)

    def models(self):
        b = model_cell(self.data, self.sha, "channel", "side_huddle", "B")["result"]
        rows = [("B · independência", b["O"], b["N_window"], b["N_window"], b["E_ind"]),
                ("B · referência A", b["O"], b["N_window"], b["N_window"], b["E_A"]),
                ("B · por agente", b["O_covered"], b["N_covered"], b["N_window"], b["E_covered"])]
        for item in self.atlas["legal"]:
            w = item["window"]
            a = channel_adjusted(self.data, self.sha, w, "legal")["result"]
            check(isclose(a["E_covered"], item["E"]) and a["O_covered"] == item["O"]
                  and a["N_covered"] == item["N_covered"], w)
            rows.append((w+" · Legal por canal", a["O_covered"], a["N_covered"], a["N_window"], a["E_covered"]))
        df = pd.DataFrame(rows, columns=["comparação", "O", "cobertura", "janela", "E"])
        df["r"] = (df.O - df.E) / df.E.where(df.E > 0).pow(.5)
        return df

    def summary(self):
        counts = {s: sum(bool(r["displayed_id"]) for r in scenario(self.rel, s))
                  for s in ("S0", "S1", "S2")}
        return dict(unidades={k: len(v) for k, v in self.data.items()}, cenarios=counts,
                    posts=self.m[self.m.channel.str.endswith("_post")].channel.value_counts().to_dict(),
                    janelas=self.m.window.value_counts().sort_index().to_dict(),
                    ledger={k: len(v) for k, v in self.ledger.items()},
                    modelos=self.models().round(6).to_dict("records"))


if __name__ == "__main__":
    print(json.dumps(Dossier(sys.argv[1]).summary(), sort_keys=True, ensure_ascii=False))
