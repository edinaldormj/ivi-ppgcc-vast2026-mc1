"""Valida o incremento e as ligações com a base B aceita."""
import hashlib
import json
import re
import sys
import unittest
from collections import Counter
from html import unescape
from pathlib import Path

from w4.col_a.atlas import digest, verify
from w4.col_b.check import ratio
from w4.col_c.build import SPEC, field_hash, rows


def specs(folder, page):
    return [json.loads(m[2]) for m in SPEC.finditer((folder/(page+".html")).read_text())]


class Gate(unittest.TestCase):
    def test_version_and_sources(self):
        verify(ROOT)
        for name in ["tokens.json","marca.png","selo.png","capa.svg","vega.min.js","vega-lite.min.js"]:
            self.assertEqual(digest(BASE/name),digest(OUT/name))
        for page in OUT.glob("*.html"):
            for spec in specs(OUT,page.stem):
                for f,h in spec["usermeta"]["sources"].items():self.assertEqual(digest(ROOT/f),h)

    def test_specs_and_datasets(self):
        for page in ["V02","V03","V04","V07","Q1","Q2","Q3"]:
            self.assertEqual(specs(BASE,page),specs(OUT,page))
        self.assertEqual(specs(BASE,"V06")[0]["datasets"],specs(OUT,"V06")[0]["datasets"])
        self.assertEqual(specs(BASE,"V05")[1:],specs(OUT,"V05"))
        self.assertEqual(len(next(iter(specs(OUT,"V01")[0]["datasets"].values()))),15)
        self.assertEqual(len(specs(OUT,"V01")[0]["layer"]),3)

    def test_pointers_and_frozen_values(self):
        self.assertEqual(len(DATA["cases"]),6)
        ledger=json.loads((ROOT/"ledger/ledger_records.json").read_text())
        known={(r.get("pointer"),r.get("value_sha256")) for r in ledger}
        for r in DATA["cases"]:
            self.assertEqual(field_hash(r["value"]),r["sha"])
            self.assertIn((r["pointer"],r["sha"]),known)
        curated=[r for r in DATA["rails"] if r["id"].startswith("EV-")]
        self.assertEqual(len(curated),27)
        for r in curated:self.assertEqual(field_hash(r["original"]),r["field_sha256"])

    def test_time_and_members(self):
        rails=DATA["rails"]
        self.assertEqual(len(rails),1100)
        msgs=[r for r in rails if not r["id"].startswith("EV-") and r["kind"] in ["Comunicação interna","Post público"]]
        self.assertEqual(len({r["id"] for r in msgs if r["channel"]}),912)
        window_by_id={r["source"]:r["window"] for r in DATA["edges"]}
        for r in msgs:
            day,h=r["timestamp"].split("T")
            w="A" if day<"2046-06-05" else "B" if h<"17:00" else "C" if h<"18:00" else "D"
            self.assertEqual(window_by_id[r["id"]],w)
        for hr,w in [("17","C"),("18","D")]:
            self.assertTrue(any(r["timestamp"].startswith("2046-06-05T"+hr+":00") and window_by_id[r["id"]]==w for r in msgs))

    def test_classes(self):
        edges=DATA["edges"]
        totals=Counter(r["classe"] for r in edges)
        self.assertEqual([totals[k] for k in ["S1 · anterior","S0 · futura","S2 · candidata"]],[309,174,174])
        b=Counter(r["classe"] for r in edges if r["window"]=="B" and r["channel"]=="side_huddle")
        self.assertEqual([b[k] for k in ["Destinatário","Menção · S0","Ausência · S0"]],[203,71,1])
        for r in edges:
            if r["classe"] in ["Menção · S0","Ausência · S0","S1 · excluída"]:self.assertFalse(r["destino"])
        self.assertTrue(any(r["destino"]=="ALL" for r in edges))
        self.assertTrue(any(r["sender"]==r["destino"] and r["classe"]=="Destinatário" for r in edges))

    def test_models(self):
        model=next(iter(specs(OUT,"V04")[-1]["datasets"].values()))
        self.assertEqual(len(model),132)
        for r in model:
            self.assertEqual(r["universo"],912)
            self.assertLessEqual(r["N_coberto"],r["N_janela"])
            if not r["E"] or r["N_coberto"]!=r["N_janela"]:self.assertIsNone(r["r"])
            else:self.assertAlmostEqual(r["r"],(r["O"]-r["E"])/r["E"]**.5)
            if 0<r["E"]<5 and r["N_coberto"]==r["N_janela"]:self.assertEqual(r["validade"],"E < 5")

    def test_anchors_and_claims(self):
        index=(OUT/"index.html").read_text()
        q=(OUT/"Q3.html").read_text()
        for a in ["hipoteses","logica","incertezas"]:
            self.assertIn('href="Q3.html#'+a+'"',index)
            self.assertIn('id="'+a+'"',q)
        self.assertEqual(len(re.findall(r"<summary>CF-\d\d",q)),7)
        self.assertEqual(len(re.findall(r"<summary>L\d\d",q)),9)
        for claim in json.loads((ROOT/"claims_f.json").read_text()):
            p=unescape((OUT/(claim["id"][-2:]+".html")).read_text())
            for k in ["text","reason","alternative"]:self.assertIn(claim[k],p)

    def test_color_and_print(self):
        pairs=[("#0D1B2A","#fffdf6",4.5),("#48545B","#e5e1d5",4.5),("#0D1B2A","#dce8e5",4.5),
               ("#245C46","#F4EFE6",4.5),("#7A2E2E","#F4EFE6",3),("#765B20","#F4EFE6",3)]
        for a,b,threshold in pairs:
            self.assertGreaterEqual(ratio(a,b),threshold)
            print(a,b,round(ratio(a,b),2))
        s=specs(OUT,"V06")[0]
        params={p["name"]:p["value"] for p in s["params"]}
        self.assertEqual(params["relacao"],"S1 · anterior")
        self.assertIn("[7, 3]",json.dumps(s))
        self.assertIn("[1, 3]",json.dumps(s))
        self.assertIn("print-color-adjust:exact",(OUT/"explorar.css").read_text())


if __name__=="__main__":
    ROOT,BASE,OUT=map(Path,sys.argv[1:])
    DATA=json.loads((OUT/"dados.js").read_text().removeprefix("window.CADERNO=").removesuffix(";"))
    unittest.main(argv=["gate_c"],verbosity=2)
