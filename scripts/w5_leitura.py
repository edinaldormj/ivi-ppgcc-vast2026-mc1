"""Gera a edição de leitura local de um notebook já executado e confiável."""
import ast
from html import escape
import json
from pathlib import Path
import sys
import mistune
import nbformat

CSS = """
body{max-width:980px;margin:auto;background:#fffdf8;color:#0d1b2a;font:17px/1.58 'Liberation Sans',sans-serif;padding:0 4% 5em}
nav{padding:1em 0}a{color:#245c46;text-underline-offset:3px}
h1,h2{font-family:Georgia,serif;line-height:1.2}h1{margin-top:2em;border-top:2px solid #765b20;padding-top:1em}
img{display:block;width:100%;height:auto;margin:1.4em auto}
div.output{max-width:100%;overflow:auto;margin:1em auto}
table{border-collapse:collapse;font-size:14px;line-height:1.4}td,th{padding:8px;text-align:left;border:1px solid #cdc7ba}
thead{color:white;background:#0d1b2a}tbody tr:nth-child(even){background:#f4efe6}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.55 monospace}
details{padding:10px 16px;background:#f4efe6}summary{cursor:pointer;color:#245c46}
"""


def build(root):
    doc = nbformat.read(root/"TenantThread.executed.ipynb", as_version=4)
    nbformat.validate(doc)
    assert ast.literal_eval(doc.cells[-1].outputs[-1].data["text/plain"]) == json.loads(
        (root/"logs/cli.json").read_text(encoding="utf-8"))
    md = mistune.create_markdown(escape=False, plugins=["table"])
    html = ['<!doctype html><html lang="pt-BR"><meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            '<title>221B · Caderno TenantThread</title><style>'+CSS+'</style>',
            '<nav><a href="index.htm">Dossiê</a>　/　<a href="atlas/index.html">Atlas interativo</a></nav>']
    images = 0
    for cell in doc.cells:
        if cell.cell_type == "markdown":
            html.append(md(cell.source))
            continue
        assert cell.execution_count and cell.outputs
        html.append(f"<details><summary>Código da célula {cell.execution_count}</summary><pre>"
                    + escape(cell.source)+"</pre></details>")
        for out in cell.outputs:
            data = out.data
            if "image/png" in data:
                images += 1
                code = f"V{images:02}"
                html.append(f'<a href="atlas/{code}.html">Explorar {code} no Atlas'
                            f'<img alt="Atlas {code}" src="data:image/png;base64,{data["image/png"]}"></a>')
            elif "text/html" in data:
                html.append('<div class="output">'+data["text/html"]+'</div>')
            elif "text/markdown" in data:
                html.append(md(data["text/markdown"]))
            else:
                html.append("<pre>"+escape(data["text/plain"])+"</pre>")
    assert images == 7
    (root/"TenantThread.html").write_text("\n".join(html)+"</html>", encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
