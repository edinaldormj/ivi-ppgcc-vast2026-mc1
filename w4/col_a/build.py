"""Gera sete páginas locais e uma prova de identidade alternativa."""
import argparse
import html
import json
from pathlib import Path
import shutil

from atlas import BASE, THEMES, VIEWS, digest, verify

# Pergunta jurídica, estatuto, orientação de leitura, origem congelada e recorte.
CARDS = [
    ("Quem fala pela empresa e quem aparece apenas no contexto?", "Modelo conceitual",
     "Leia os sete papéis emissores à esquerda. À direita, confira a classe e a relação de cada entidade na tabela. Cada ligação descreve um papel no cenário.",
     ["Atlas/A_V01.html"], "Catálogo de entidades e relações tipadas do W3. Unidade: entidade ou ligação conceitual. Sem filtro temporal."),
    ("Em que unidade foi registrada cada informação?", "Perfil de campos",
     "Cada fração usa os objetos-pai daquele campo. Uma lista pode estar presente e vazia. A ação declarada resume a presença de um participante na rodada. As contagens abaixo são derivadas.",
     ["Atlas/A_V02_campos.csv"], "Árvore completa dos campos inventariados por unidade. A amostra gráfica compara cinco campos."),
    ("O que a imprensa já havia publicado quando vieram as confirmações?", "Cronologia de Q1",
     "O primeiro painel situa os marcos no calendário. No segundo, compare a pista anônima, a reportagem, a ordem, as duas contas pessoais e o fim formal do embargo. O horário mencionado dentro de um relato pode ser anterior ao registro. Abra a linha do relato retrospectivo para recuperar os dois horários.",
     ["Atlas/B_eventos.csv","ledger/ledger_records.json","Atlas/B_raias.csv","Atlas/D_contexto.csv"], "Unidade: marco editorial com fonte. Geral e seleção do dia crítico. Os 27 marcos compõem um catálogo selecionado."),
    ("Com qual referência o volume de conversas muda de escala?", "Atividade e expectativa",
     "Leia primeiro O e a fração dentro de cada janela. Compare o mesmo observado com três expectativas em B. A distância padronizada descreve a discrepância do modelo. O quadro de Legal separa a cobertura por canal.",
     ["Atlas/C_modelos.csv","ajuste_canal.json"], "Canal side_huddle, janelas A–D; modelos em B. A antecede 05/06; B vai até 17h exclusive, C de 17h a 18h exclusive e D a partir das 18h. Unidade: mensagem."),
    ("Quem se manifestou antes e depois do marco das 18h?", "Raias do episódio",
     "A mesma mensagem pode aparecer como comunicação e como marco editorial. Consulte a coluna kind e o pointer antes de contar. Uma raia vazia deixa em aberto o que o agente poderia ter lido.",
     ["Atlas/B_raias.csv"], "Marcas de comunicação, marcos editoriais e contexto com recorte inicial a partir das 17h de 05/06. O seletor permite voltar ao episódio ou ampliar para o dia e o período geral. A tabela cobre o catálogo geral. Sete agentes e contexto. O relógio da rodada tem menor precisão."),
    ("O que acontece com uma ligação quando se exige anterioridade?", "Relações empíricas",
     "Leia da coluna de origem à esquerda para a coluna de destino à direita. A origem selecionada é Legal. As linhas têm largura proporcional ao número de referências. ALL é um destinatário coletivo. Em S1, as inversões ficam consultáveis na tabela. O tracejado de S2 indica candidato sem validação semântica.",
     ["Atlas/A_V06_relacoes.csv"], "Janela C, comms_huddle, emissor legal. Destinatário, S0 bruto, S1 estritamente anterior e S2 candidato. Menções provisórias ficam fora das arestas de resposta; a tabela mantém o status original."),
    ("Que pressões externas e falhas de cobertura acompanham cada rodada?", "Contexto e qualidade",
     "Leia cada coluna como uma rodada. Preços mantêm a string de origem; o símbolo de conflito remete à nota de extração. O × marca a ausência de preço. Nas listas, 0 indica lista vazia. O sentimento usa as categorias brutas do mercado.",
     ["Atlas/D_contexto.csv","Atlas/V07_qualidade.csv"], "23 rodadas em ordem; os intervalos no calendário variam. Unidade: preço bruto, item por lista ou categoria de mercado. Sem interpolação."),
]

STYLE = """
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.45 system-ui,sans-serif}
main{max-width:1050px;margin:auto;padding:20px 36px 60px} nav{display:flex;gap:12px;flex-wrap:wrap;border-bottom:1px solid var(--grid);padding-bottom:10px}
a{color:var(--accent)}a[aria-current]{font-weight:750;text-decoration-thickness:3px}a:focus-visible,summary:focus-visible{outline:3px solid var(--warning)}
header{margin:18px 0}header small{color:var(--accent);font-weight:bold}h1{font:700 clamp(25px,3.5vw,37px)/1.12 var(--font);margin:.3em 0}p{max-width:86ch}
figure{margin:8px 0;padding:12px 0;overflow-x:auto;border-bottom:1px solid var(--grid)}.meta{font-size:14px;color:var(--muted)}
details{padding:9px 0;border-top:1px solid var(--grid)}summary{cursor:pointer;font-weight:650;color:var(--accent)}
.scroller{overflow:auto;max-height:420px}table{border-collapse:collapse;font-size:13px}th,td{text-align:left;vertical-align:top;border-bottom:1px solid var(--grid);padding:5px 8px;max-width:580px;overflow-wrap:anywhere}th{background:var(--paper);position:sticky;top:0}code{overflow-wrap:anywhere}
@media(max-width:650px){main{padding:16px} nav{gap:9px}}
"""
RUNNER = """
(async()=>{for(const el of document.querySelectorAll('script.spec')){
const input=JSON.parse(el.textContent);
const spec=vegaLite.compile(input).spec;
await new vega.View(vega.parse(spec),{renderer:'svg',container:el.previousElementSibling,hover:true}).runAsync();
}document.body.dataset.render='ok';})().catch(err=>{document.body.dataset.render='error';document.body.append(String(err));console.error(err)});
"""


def build(root, out, assets, identity="caderno"):
    verify(root)
    out.mkdir(parents=True, exist_ok=True)
    for file in ["vega.min.js", "vega-lite.min.js"]:
        shutil.copyfile(assets/file, out/file)
    t = THEMES[identity]
    for i, factory in enumerate(VIEWS,1):
        code = f"Atlas-V{i:02}"
        title, label, intro, files, coverage = CARDS[i-1]
        charts, tables = factory(root,t)
        nav = " ".join(f'<a href="V{j:02}.html" '+('aria-current="page"' if j==i else '')+f'>V{j:02}</a>' for j in range(1,8))
        body = [f'<nav aria-label="Famílias do Atlas">{nav}</nav><header><small>{code} · {label}</small><h1>{title}</h1><p>{intro}</p></header>']
        for chart in charts:
            spec = chart.configure(background=t["paper"],font=t["font"]).configure_axis(
                labelColor=t["ink"],titleColor=t["ink"],gridColor=t["grid"],labelFontSize=11,
                titleFontSize=12).configure_title(anchor="start",color=t["ink"],fontSize=14).configure_view(stroke=None).to_dict()
            spec["usermeta"] = dict(view=code,source=files,scope=coverage,version=BASE,
                                     function=factory.__name__,sha256={f:digest(root/f) for f in files})
            spec["description"] = f"{title} {coverage}"
            body.append('<figure><div></div><script class="spec" type="application/json">'+
                        json.dumps(spec,ensure_ascii=False,allow_nan=False).replace('<','\\u003c')+'</script></figure>')
        body.append(f'<p class="meta">{coverage}</p>')
        if i == 2:
            tree = {}
            for row in tables[0][1].itertuples(index=False):
                branch = tree.setdefault(row.table, {})
                for element in row.path.strip("/").split("/"):
                    branch = branch.setdefault(element, {})
                branch["_perfil"] = f"{row.types} · {row.parents} objetos-pai · {row.nulls} nulos · {row.empty} listas vazias · {row.missing} chaves ausentes"
            def hierarchy(branch):
                parts = []
                for name, children in branch.items():
                    if name == "_perfil":
                        parts.append(f"<small>{html.escape(children)}</small>")
                    else:
                        parts.append("<details><summary>"+html.escape(name)+"</summary><div style='padding-left:18px'>"+hierarchy(children)+"</div></details>")
                return "".join(parts)
            body.append("<details><summary>Explorar a árvore do JSON</summary>"+hierarchy(tree)+"</details>")
        for title2, tab in tables:
            body.append(f'<details><summary>{html.escape(title2)} · {len(tab)} linhas</summary><div class="scroller">'+
                        tab.to_html(index=False,escape=True,na_rep='—',border=0)+'</div></details>')
        body.append('<details><summary>Fonte, versão e consulta reproduzível</summary>'+
                    f'<p>{BASE} · atlas.py / {factory.__name__}() · {code}</p>'+
                    ''.join(f'<p>{f}<br><code>{digest(root/f)}</code></p>' for f in files)+'</details>')
        variables=';'.join('--'+k+':'+v for k,v in t.items())
        page = ('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
                f'<title>{code} · {html.escape(title)}</title><style>:root{{{variables}}}'+STYLE+
                '</style><script src="vega.min.js"></script><script src="vega-lite.min.js"></script><body><main>'+
                ''.join(body)+'</main><script>'+RUNNER+'</script></body></html>')
        (out/f'V{i:02}.html').write_text(page,encoding="utf-8")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ["root","out","assets"]:
        p.add_argument(name,type=Path)
    p.add_argument("--identity",choices=THEMES,default="caderno")
    a=p.parse_args()
    build(a.root,a.out,a.assets,a.identity)
