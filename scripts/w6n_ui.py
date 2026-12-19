"""Ensaio local opcional do caderno executado e confiável. Não gera capturas."""
from pathlib import Path
import os
import sys

import nbformat
from playwright.sync_api import sync_playwright

from w6n_sync import MODEL


def verify(executed):
    nb = nbformat.read(executed, as_version=4)
    clean = nbformat.read(MODEL, as_version=4)
    assert [(c.id,c.source) for c in nb.cells] == [(c.id,c.source) for c in clean.cells]
    outputs = []
    for cell in nb.cells:
        if cell.cell_type == "code":
            assert cell.execution_count is not None
            for out in cell.outputs:
                assert out.output_type != "error"
                outputs.append(out.get("data",{}).get("text/html",""))
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        page = browser.new_page(offline=True, viewport={"width":1280,"height":1000})
        errors = []
        page.on("pageerror",lambda e: errors.append(type(e).__name__))
        page.set_content('<meta charset="utf-8">'+"".join(outputs))
        def frame(title):
            return page.locator('iframe[title="'+title+'"]').element_handle().content_frame()
        chart = frame("modelos")
        for w in "ABCD":
            chart.locator("#janela82").select_option(w)
            for label in ("Canal paralelo","Equipe","A dois","Pessoal","Oficial","Anônimo"):
                chart.locator("select:not(#janela82)").select_option(label=label)
                chart.wait_for_function("""() => Array.from(document.querySelectorAll("svg text"))
                    .filter(t=>t.textContent.startsWith("O ")).length===3""")
        network = frame("cenarios")
        for k in range(3):
            network.locator("input[type=radio]").nth(k).check()
            assert network.locator("input:checked").count()==1
            network.wait_for_function("s => document.querySelector('output').textContent.startsWith(s)",arg=f"S{k}")
        graph = frame("Mapa de argumentos e evidências")
        graph.locator("#tq").click()
        ids = set()
        for i,n in enumerate((13,13,11)):
            graph.locator("#qc button").nth(i).click()
            nodes = graph.locator("#records button")
            assert nodes.count() == n
            for j in range(n):
                nodes.nth(j).click()
                assert f"vínculo {j+1} de {n}" in graph.locator("#status").inner_text()
                assert graph.locator("#raw pre").inner_text().strip()
                ids.add(graph.locator("#detail p b").first.inner_text())
        assert len(ids)==31 and not errors
        browser.close()
    print("24 seleções, três cenários exclusivos e 37 vínculos para 31 registros.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
