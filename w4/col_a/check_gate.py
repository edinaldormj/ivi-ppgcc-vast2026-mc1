"""Validação de gate A contra o pacote congelado extraído."""
import argparse
import json
import math
import re
from pathlib import Path
import unittest

from atlas import AGENTS, THEMES, event_sources, digest, get_csv, model_rows, verify
from build import CARDS


def luma(color):
    channels = [int(color[n:n+2],16)/255 for n in (1,3,5)]
    linear = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in channels]
    return sum(c*w for c,w in zip(linear,[.2126,.7152,.0722]))


class GateA(unittest.TestCase):
    def test_frozen_manifest(self):
        verify(ROOT)
        self.assertEqual(len((ROOT/"manifesto.sha256").read_text().splitlines()),45)

    def test_units_and_nulls(self):
        f=get_csv(ROOT,"A_V02_campos")
        parents=f.groupby("table").parents.max().to_dict()
        self.assertEqual(parents,dict(rounds=23,messages=912,participants=100))
        actions=f.query("path=='/declared_action'").iloc[0]
        self.assertEqual(actions.parents-actions.nulls,32)
        self.assertEqual(len(f),len(f.drop_duplicates(["table","path"])))

    def test_windows_and_expectations(self):
        data, models=model_rows(ROOT)
        self.assertEqual(data.N_period.tolist(),[417,384,55,56])
        self.assertEqual(data.O.tolist(),[12,72,13,14])
        self.assertEqual(sum(data.N_period),912)
        for got,expected in zip(models.E,[46.73684,11.05036,8.99396]):
            self.assertAlmostEqual(got,expected,places=4)
        hist=get_csv(ROOT,"C_modelos")
        self.assertTrue(hist.loc[hist.E_A.eq(0),"r_A"].eq("").all())
        b=next(r for r in json.loads((ROOT/"ajuste_canal.json").read_text()) if r["window"]=="B")
        self.assertEqual((b["N"],b["N_covered"],b["O"]),(384,380,116))
        self.assertAlmostEqual((b["O"]-b["E"])/math.sqrt(b["E"]),b["residual"])

    def test_ledger_and_time(self):
        events=get_csv(ROOT,"B_eventos")
        resolved=event_sources(ROOT,events)
        self.assertEqual(len(resolved),27)
        self.assertEqual(resolved.id.tolist(),events.id.tolist())
        self.assertEqual(resolved.sha256.tolist(),events.field_sha256.tolist())
        self.assertEqual(events.query("id=='EV-27'").iloc[0].timestamp[-8:],"18:50:00")
        self.assertEqual(set(get_csv(ROOT,"B_raias").actor),set(AGENTS+["Contexto"]))

    def test_relations(self):
        d=get_csv(ROOT,"A_V06_relacoes")
        raw=d.query("scenario=='S0'")
        resolved=raw[raw.status.isin(["bruto_anterior","bruto_futuro"])]
        self.assertEqual(len(resolved),483)
        self.assertEqual(len(raw.query("status=='mencao_provisoria'")),266)
        self.assertEqual(len(d.query("scenario=='S1' and status=='bruto_anterior'")),309)
        self.assertEqual(len(d.query("scenario=='S2' and status=='candidata_nao_validada'")),174)
        self.assertEqual(len(raw.source.unique()),912)
        self.assertIn("ALL",set(d.query("status=='destinatario'").target))

    def test_prices(self):
        q=get_csv(ROOT,"V07_qualidade").set_index("indice")
        self.assertEqual(q.loc[[15,18,19],"preco_original"].tolist(),["$180","$18.0","$18.0"])
        self.assertEqual(sum(q.nota=="ausente"),5)
        self.assertEqual(q.presencas.sum(),100)
        self.assertEqual(q.declaradas.sum(),32)

    def test_contrast(self):
        for theme in THEMES.values():
            for name in ["ink","accent","warning","muted"]:
                ratio=(luma(theme["paper"])+.05)/(luma(theme[name])+.05)
                self.assertGreaterEqual(ratio,4.5,(name,ratio))

    def test_html_provenance(self):
        for i,card in enumerate(CARDS,1):
            page=(OUT/f"V{i:02}.html").read_text()
            specs=re.findall(r'<script class="spec" type="application/json">(.*?)</script>',page,re.S)
            self.assertTrue(specs)
            for spec in map(json.loads,specs):
                meta=spec["usermeta"]
                self.assertEqual(meta["view"],f"Atlas-V{i:02}")
                for filename in card[3]:
                    self.assertEqual(digest(ROOT/filename),meta["sha256"][filename])
            self.assertNotRegex(page,r'<script src="https?://')


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    ROOT,OUT=args.root,args.out
    unittest.main(argv=["check_gate"],verbosity=2)
