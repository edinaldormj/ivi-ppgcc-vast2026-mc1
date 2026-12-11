"""D-51. Tipografia, paletas, papel editorial e ativos de apresentação."""
import base64
import json

from PIL import Image

from w4.col_a.atlas import THEMES as ARCHIVE_THEMES

PALETTE = dict(night="#0D1B2A", blue="#3A6B8A", green="#245C46", ivory="#F4EFE6",
               brass="#C5A253", ink="#222A35", burgundy="#7A2E2E", ochre="#765B20")
ANALYTIC = dict(negative_strong="#344871", negative="#525F82", positive="#426659",
                positive_strong="#234937")
FONTS = dict(title="Baskerville, Georgia, serif", body="Inter, Arial, sans-serif",
             mono="ui-monospace, Consolas, monospace")
THEMES = {**ARCHIVE_THEMES, "221b": {**ARCHIVE_THEMES["caderno"], "ink":PALETTE["ink"],
          "accent":PALETTE["blue"], "warning":PALETTE["ochre"], "paper":PALETTE["ivory"],
          "grid":"#D7D1C5", "muted":"#48545B", "font":FONTS["body"]}}
PARTS = ["O caso TenantThread","Anatomia da normalidade","O padrão que se rompe",
         "As hipóteses sob exame","O parecer da 221B"]
CHAPTERS = ["O desafio TenantThread","Agentes e atores","Anatomia dos dados","Atlas do MC1",
            "Comportamento típico","Investigação quantitativa","Desvios do esperado",
            "Hipóteses concorrentes","Respostas Q1–Q3","Contraevidências","Incertezas","Conclusões e limites"]
GROUPS = [[1,2,3,4],[5],[6,7,8],[9,10,11],[12]]
ACTS = [[1],[2,3,4],[5,6,7],[8,9],[10,11],[12]]
OBJECTIVES = ["Conhecer","Compreender","Explorar","Descobrir","Explicar","Validar","Comunicar"]
FRAMING = ("Dossiê acadêmico apresentado pela consultoria fictícia 221B Investigações Corporativas "
           "à equipe jurídica da CivicLoom. A empresa investigada é a TenantThread.")


def assets(board, out):
    """Recortes em pixels da prancha oficial de 1680 × 1180. Sem redesenho ou reamostragem."""
    from w4.col_a.atlas import digest
    if digest(board) != "f17d0bb8969083b6eb65d07539f3e10961527b2e493bee05018233085c620522":
        raise ValueError("A prancha difere da referência D-51.")
    with Image.open(board) as im:
        for name, box in {"marca":(60,107,1030,360), "selo":(1225,100,1555,308)}.items():
            im.crop(box).save(out / f"{name}.png")
    tokens = dict(theme="221b", institutional=PALETTE, analytic=ANALYTIC,
                  fonts=FONTS, functional=THEMES["221b"], parts=PARTS)
    (out/"tokens.json").write_text(json.dumps(tokens,ensure_ascii=False,indent=2))


def cover(out):
    """O mesmo SVG é a capa do HTML, do notebook e da exportação."""
    brand = base64.b64encode((out/"marca.png").read_bytes()).decode()
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="960" height="365" viewBox="0 0 960 365" role="img" aria-label="Dossiê TenantThread. Estudo acadêmico da 221B Investigações Corporativas para a equipe jurídica da CivicLoom.">
    <rect width="960" height="365" fill="{PALETTE['night']}"/>
    <image x="40" y="20" width="362" height="95" xlink:href="data:image/png;base64,{brand}"/>
    <path d="M42 137H918" stroke="{PALETTE['brass']}"/>
    <text x="42" y="185" fill="{PALETTE['brass']}" font-family="{FONTS['body']}" font-size="19">DOSSIÊ ACADÊMICO  /  CIVICLOOM</text>
    <text x="40" y="264" fill="{PALETTE['ivory']}" font-family="{FONTS['title']}" font-size="66">O caso TenantThread</text>
    <text x="42" y="318" fill="{PALETTE['ivory']}" font-family="{FONTS['body']}" font-size="21">Divulgação sob embargo · reconstrução para a equipe jurídica</text></svg>'''
    (out/"capa.svg").write_text(svg)
