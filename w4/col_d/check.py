"""Testes de contrato e paridade com as tabelas congeladas do candidato."""
import json
import math
import sys
import unittest
from pathlib import Path

from w4.col_b.check import ratio
from w4.col_c.check import specs
from w4.col_c.build import field_hash
from w4.col_d.build import validate


def load(folder):
    return json.loads((folder/"dados.js").read_text()[len("window.CADERNO="):-1])


class Gate(unittest.TestCase):
    def test_projection(self):
        for key,value in load(BASE).items(): self.assertEqual(value,DATA[key],key)
        for n in ("tokens.json","marca.png","selo.png","capa.svg","vega.min.js"):
            self.assertEqual((OUT/n).read_bytes(),(BASE/n).read_bytes())
        self.assertEqual(len(DATA["nodes"]),16)
        self.assertEqual(len(DATA["links"]),15)
        self.assertEqual(len({n["kind"] for n in DATA["nodes"]}),8)

    def test_bad_inputs(self):
        for group,key,value in [("rails","id",""),("rails","timestamp","2046-06-06T17:00:00"),("edges","window",""),("edges","sender","outro"),("edges","destino","outro")]:
            modified=dict(DATA)
            modified[group]=[dict(r) for r in DATA[group]]
            modified[group][0][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):validate(modified)

    def test_raw_values(self):
        for r in DATA["cases"]:self.assertEqual(field_hash(r["value"]),r["sha"])
        events=[r for r in DATA["rails"] if r["id"].startswith("EV-")]
        self.assertEqual(len(events),27)
        for r in events:self.assertEqual(field_hash(r["original"]),r["field_sha256"])
        self.assertEqual(len(DATA["cases"]),6)

    def test_pearson(self):
        cells=next(iter(specs(OUT,"V04")[-1]["datasets"].values()))
        self.assertEqual(len(cells),132)
        self.assertEqual(sum(r["E"]==0 and r["O"]>0 for r in cells),10)
        for r in cells:
            if r["E"]==0:self.assertIsNone(r["r"])
            else:self.assertAlmostEqual((r["O"]-r["E"])/math.sqrt(r["E"]),r["r"])
        maximum=max(abs(r["r"]) for r in cells if r["r"] is not None)
        self.assertLess(maximum,22)
        self.assertAlmostEqual(maximum,21.009064547,8)
        self.assertEqual(cells,next(iter(specs(BASE,"V04")[-1]["datasets"].values())))

    def test_legal(self):
        for r,goal in zip(DATA["legal"],[(417,417,90,90),(380,384,116,86.6096444),(53,55,26,11.6624461),(50,56,22,10.4358836)]):
            covered=[g for g in r["groups"] if g["N_A"]]
            no_base=[g["channel"] for g in r["groups"] if not g["N_A"]]
            self.assertEqual(no_base,[] if r["window"]=="A" else ["anonymous_post"])
            self.assertEqual((sum(g["N"] for g in covered),r["N"],sum(g["O"] for g in covered)),goal[:3])
            self.assertAlmostEqual(sum(g["expected"] for g in covered),goal[-1],6)
            self.assertAlmostEqual((r["O"]-r["E"])/math.sqrt(r["E"]),r["residual"])

    def test_context_logic(self):
        q=(OUT/"Q3.html").read_text()
        self.assertIn("P / Q / P → Q",q)
        self.assertIn("Critério operacional",q)
        self.assertIn("CF-07",q)
        self.assertEqual(q.count("<summary>L"),(BASE/"Q3.html").read_text().count("<summary>L"))
        self.assertTrue(any(r["state"]=="lista vazia" for r in DATA["context"]))
        self.assertTrue(any(r["state"]=="ausente" for r in DATA["context"]))

    def test_contrast(self):
        for fg,bg in [("#0D1B2A","#fffdf6"),("#48545B","#f4efe6"),("#48545B","#e5e1d5"),("#765B20","#f4efe6"),("#245C46","#f4efe6"),("#7A2E2E","#f4efe6")]:
            actual=ratio(fg,bg)
            print(fg,bg,round(actual,2))
            self.assertGreaterEqual(actual,4.5)


if __name__=="__main__":
    BASE,OUT=map(Path,sys.argv[1:])
    DATA=load(OUT)
    unittest.main(argv=["gate_d"],verbosity=2)
