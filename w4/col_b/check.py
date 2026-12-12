"""python -m w4.col_b.check W3F_DIR OUT SVG_DIR"""
import hashlib
import json
import math
import re
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from w4.col_a import atlas as a
from w4.col_b import dossier as d, identity as brand
from w4.col_b.metrics import NODES, activity_data, clocks, expectation_data, relations


def luminance(color):
    c=color.lstrip("#")
    if len(c)==3:c="".join(ch*2 for ch in c)
    v=[int(c[i:i+2],16)/255 for i in (0,2,4)]
    return sum(w*(k/12.92 if k<=.04045 else ((k+.055)/1.055)**2.4)
               for w,k in zip((.2126,.7152,.0722),v))
def ratio(fg,bg):
    a1,a2=sorted((luminance(fg),luminance(bg)))
    return (a2+.05)/(a1+.05)


def check_pairs():
    p=brand.PALETTE;t=brand.THEMES["221b"]
    pairs=[]
    for color in [p["night"],p["ink"],p["green"],p["blue"],p["ochre"],p["burgundy"],t["muted"],"#000"]:
        pairs.append((color,p["ivory"],4.5))
    pairs.extend([(p["ivory"],p["night"],4.5),(p["brass"],p["night"],4.5)])
    for color in brand.ANALYTIC.values():
        pairs.extend([(p["ivory"],color,4.5),(color,p["ivory"],3.)])
    return [dict(foreground=f,background=b,required=r,measured=ratio(f,b)) for f,b,r in pairs]


def specs(path):
    return [json.loads(x) for x in re.findall(r'<script class="spec" type="application/json">(.*?)</script>',path.read_text(),re.S)]


class GateB(unittest.TestCase):
    def test_frozen_source_and_historical_themes(self):
        a.verify(ROOT)
        self.assertEqual(len((ROOT/'manifesto.sha256').read_text().splitlines()),45)
        self.assertEqual(set(a.THEMES),{"caderno","parecer"})
        for k in a.THEMES:self.assertEqual(a.THEMES[k],brand.THEMES[k])

    def test_identity_and_chapters(self):
        page=(OUT/'index.html').read_text()
        self.assertTrue(all(t in page for t in brand.PARTS+brand.CHAPTERS+brand.OBJECTIVES))
        self.assertEqual(sorted(sum(brand.ACTS,[])),list(range(1,13)))
        self.assertEqual(json.loads((OUT/'tokens.json').read_text())['institutional'],brand.PALETTE)
        self.assertEqual(len(brand.PALETTE),8)
        self.assertIn(brand.FRAMING,page)
        for p in OUT.glob('*.html'):
            if p.name!='index.html':
                for s in specs(p):
                    self.assertNotIn("221B",json.dumps(s.get("datasets",{}),ensure_ascii=False))
            self.assertNotRegex(p.read_text(),r'<(?:img|script)[^>]+src="https?://')

    def test_units_fields_and_density(self):
        p=a.get_csv(ROOT,'A_V02_campos')
        self.assertEqual(len(p),37)
        self.assertEqual(p.groupby('table').parents.max().to_dict(),dict(rounds=23,participants=100,messages=912))
        x=activity_data(ROOT)
        for f in ['agent_role','channel','message_type']:self.assertEqual(int(x[x.field==f].O.sum()),912)
        self.assertEqual(x[x.field=='declared_action'].O.sum(),32)
        self.assertEqual(x[x.field=='declared_action'].N.sum(),100)
        self.assertEqual(x[x.field=='internal_state'].O.sum(),86)
        self.assertTrue(((x.p-x.O/x.N).abs()<1e-10).all())
        route=d.rounds_table(ROOT)
        self.assertEqual(len(route),23)
        self.assertEqual(route['mensagens únicas'].sum(),912)
        self.assertEqual(set(a.get_csv(ROOT,'B_raias').actor),set(a.AGENTS+['Contexto']))

    def test_clocks_and_provenance(self):
        events=a.get_csv(ROOT,'B_eventos')
        self.assertEqual(len(a.event_sources(ROOT,events)),27)
        c=clocks(ROOT)
        self.assertEqual(c.registro.str[-8:].tolist(),['18:40:00','18:48:00','18:50:00'])
        self.assertEqual(c.hora_alegada.tolist(),['—','18:32','18:32'])
        for r in c.itertuples():
            self.assertEqual(hashlib.sha256(json.dumps(r.valor_bruto,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),r.sha256)

    def test_models(self):
        m=expectation_data(ROOT)
        self.assertEqual(len(m),132)
        self.assertTrue(m[m.E==0].r.isna().all())
        self.assertTrue(m[(m.E>0)&(m.E<5)].validade.eq("E < 5").all())
        self.assertEqual(m.groupby('janela').N_janela.max().tolist(),[417,384,55,56])
        self.assertTrue(m.universo.eq(912).all())
        self.assertGreater(m.r.abs().max(),20)
        self.assertIn(f"−{math.ceil(m.r.abs().max())}",(OUT/"V04.html").read_text())
        s=m.query("dimensão=='channel' and categoria=='side_huddle' and janela=='B'")
        self.assertEqual(s.O.tolist(),[72]*3)
        for v,k in zip(s.E,[46.73684,11.05036,8.99396]):self.assertAlmostEqual(v,k,4)
        legal=json.loads((ROOT/'ajuste_canal.json').read_text())[1]
        self.assertEqual((legal['N'],legal['N_covered'],legal['O']),(384,380,116))
        self.assertAlmostEqual(legal['residual'],3.1581,4)

    def test_directed_weights_and_positions(self):
        r=relations(ROOT)
        self.assertTrue(r[r.target.eq('social_manager')].destino.eq('social_media').all())
        self.assertEqual(set(r.destino)-{''},set(NODES))
        recipient=r[r.status=='destinatario']
        self.assertGreater(len(recipient[recipient.sender==recipient.destino]),0)
        tot=r.groupby('classe').size()
        self.assertEqual([tot[x] for x in ['S0 · anterior','S0 · futura','S1 · anterior','S2 · candidata']],[309,174,309,174])
        self.assertTrue(r[r.status.isin(['mencao_provisoria','ausente','invertida_excluida'])].destino.eq('').all())
        b=r.query("window=='B' and channel=='side_huddle'")
        self.assertEqual(b.source.nunique(),72)
        self.assertEqual(len(b[b.status=='destinatario']),203)
        spec=specs(OUT/'V06.html')[0]
        data=next(v for v in spec['datasets'].values() if v and 'role' in v[0])
        self.assertEqual([(v['x'],v['y'],v['role']) for v in data],[(x,i,n) for i,n in enumerate(NODES) for x in [0,1]])

    def test_quality(self):
        q=a.get_csv(ROOT,'V07_qualidade')
        self.assertEqual(q[q.nota=='ausente'].shape[0],5)
        self.assertEqual(q[q.indice.isin([15,18,19])].preco_original.tolist(),['$180','$18.0','$18.0'])
        vs=specs(OUT/'V07.html')
        normal=next(iter(vs[1]['datasets'].values()))
        self.assertEqual(len(normal),15)
        self.assertTrue(all(row['nota']=='presente' for row in normal))
        self.assertEqual(len(next(iter(vs[2]['datasets'].values()))),3)
        self.assertNotIn('preco:Q',str(vs[2]['encoding'].get('y',{})))
        self.assertEqual(vs[2]['encoding']['y']['type'],'nominal')

    def test_questions_and_manifest(self):
        claims=json.loads((ROOT/'claims_f.json').read_text())
        for claim in claims:
            from html import unescape
            page=unescape((OUT/(claim['id'][-2:]+'.html')).read_text())
            for k in ['text','reason','alternative']:self.assertIn(claim[k],page)
        count=0
        for p in OUT.glob('*.html'):
            for s in specs(p):
                count+=1
                for f,h in s['usermeta']['sources'].items():self.assertEqual(a.digest(ROOT/f),h)
                self.assertTrue(s['usermeta']['scope'])
        self.assertEqual(count,len(list(CAPT.glob('V*.svg')))+len(list(CAPT.glob('Q*.svg'))))

    def test_rendered_heatmap_text_on_cell(self):
        svg=ET.parse(CAPT/'V04-4.svg')
        backgrounds={}
        for node in svg.iter():
            label=node.get('aria-label','')
            if not label.startswith('Janela:'):continue
            key=tuple(label.split(';')[:2])
            role=node.get('aria-roledescription')
            if role=='rect mark':
                backgrounds[key]=node.get('fill')
            elif role=='text mark':
                self.assertGreaterEqual(ratio(node.get('fill'),backgrounds[key]),4.5,key)
        self.assertEqual(len(backgrounds),24)

    def test_contrast_and_rendered_palette(self):
        for row in check_pairs():self.assertGreaterEqual(row['measured'],row['required'],row)
        allowed=set(brand.PALETTE.values())|set(brand.ANALYTIC.values())|{T for T in (brand.THEMES['221b']['grid'],brand.THEMES['221b']['muted'],"#000")}
        for path in CAPT.glob('*.svg'):
            for node in ET.parse(path).iter():
                for prop in ['fill','stroke']:
                    color=node.get(prop,'')
                    if color.startswith('#'):self.assertIn(color,allowed,(path.name,prop,color))


if __name__=='__main__':
    ROOT,OUT,CAPT=map(Path,sys.argv[1:])
    unittest.main(argv=['gate_b'],verbosity=2)
