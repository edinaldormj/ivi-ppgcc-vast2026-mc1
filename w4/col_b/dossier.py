"""python -m w4.col_b.dossier W3F_DIR OUT VEGA_ASSETS BOARD"""
import argparse
from html import escape
import json
from pathlib import Path
import shutil
import subprocess

import altair as alt
import pandas as pd

from w4.col_a import atlas as a
RUNNER = """
(async () => {
  for (const block of document.querySelectorAll('script.spec')) {
    const input = JSON.parse(block.textContent);
    const compiled = JSON.parse(block.nextElementSibling.textContent);
    const spec = compiled.output;
    for (const item of spec.data || []) {
      if (compiled.reuse.includes(item.name)) item.values = input.datasets[item.name];
    }
    const view = new vega.View(vega.parse(spec), {renderer:'svg', container:block.previousElementSibling, hover:true});
    await view.runAsync();
  }
  document.body.dataset.render='ok';
})().catch(error => { document.body.dataset.render='error'; document.body.append(String(error)); });
"""
from w4.col_b import identity as ident
from w4.col_b.metrics import clocks
from w4.col_b.views import FACTORIES, T

SOURCES=[
 ["Atlas/A_V01.html"],
 ["Atlas/A_V02_campos.csv","Atlas/A_V04_atividade.csv","Atlas/V07_qualidade.csv"],
 ["Atlas/B_eventos.csv","Atlas/B_raias.csv","Atlas/D_contexto.csv","ledger/ledger_records.json","Atlas/V07_qualidade.csv"],
 ["Atlas/C_modelos.csv","ajuste_canal.json","Atlas/A_V04_atividade.csv","Atlas/V07_qualidade.csv"],
 ["Atlas/B_raias.csv","Atlas/V07_qualidade.csv"],["Atlas/A_V06_relacoes.csv","Atlas/A_V01.html"],
 ["Atlas/D_contexto.csv","Atlas/V07_qualidade.csv","Atlas/A_V04_atividade.csv"]]
CARDS=[
 ("Atores e papéis","Quem assinou mensagens e quem aparece no relato de outra pessoa?",
  "Sete papéis emissores estão à esquerda. Leia a relação escrita nas ligações à direita e os tipos no quadro. A atribuição de fala a um terceiro exige conferir o emissor do registro.","Entidade ou vínculo conceitual · catálogo completo · sem cenário temporal."),
 ("Anatomia","Qual é a unidade por trás de cada campo?","Abra a árvore por rodada, mensagem ou presença. A fração usa o número de objetos-pai do campo. Nulo, chave ausente e lista vazia têm colunas próprias. Zero é uma contagem observada.",
  "23 rodadas · 912 mensagens · 100 presenças de participantes · 37 campos inventariados."),
 ("Cronologia","O que foi registrado antes e depois do marco das 18h?","Comece pelas rodadas, depois confronte os marcos do dia crítico. Abra o quadro do escrito para ler os relatos das 18h40, 18h48 e 18h50. As duas últimas mensagens atribuem a chegada às 18h32. A eficácia da autorização permanece indeterminada.",
  "23 rodadas e 27 marcos selecionados pelo W3 · data do cenário · tempo de rodada, registro ou alegação indicado por coluna."),
 ("Atividade","Quanto o volume se afasta do esperado sob diferentes referências?","Escolha uma dimensão e leia primeiro a unidade e o denominador. Na matriz, o sinal de r mostra a direção do desvio. O modelo muda a expectativa para o mesmo observado. A tabela de Legal explicita a cobertura do ajuste por canal.",
  "A precede 05/06; B corresponde a 05/06 antes das 17h; C vai das 17h às 18h exclusive e D começa às 18h. Universo de 912 mensagens. N da janela e N coberto nos quadros."),
 ("Raias e supervisão","Quem se manifestou e quais alertas estavam registrados?","Alterne entre episódio, dia e período geral. Uma comunicação pode coincidir com um marco editorial. O painel de densidade conta IDs distintos e deixa os marcos em camada separada. Consulte os dados de disponibilidade antes de interpretar uma raia vazia.",
  "Sete agentes mais contexto · recorte inicial após as 17h de 05/06 inclusive · marcas, mensagens únicas e itens de contexto têm unidades distintas."),
 ("Relações","Que ligação se sustenta quando se exige anterioridade?","O grafo e a matriz partem do mesmo recorte. Leia origem à esquerda e destino à direita. A espessura e o número indicam peso. Para relações com destino, uma célula em branco indica peso zero no recorte. ALL ocupa uma posição coletiva. Menções, ausências e exclusões sem destino aparecem no contador e na tabela. O tracejado identifica candidatos.",
  "Peso = número de registros do tipo selecionado. Selecione janela, canal, origem e classe. Todos os períodos e canais são acessíveis. S0 bruto, S1 anterior e S2 candidato preservam leituras diferentes."),
 ("Contexto e qualidade","Quais pressões e lacunas acompanham a mesma rodada?","Cada coluna é uma rodada. O preço integral conserva os conflitos; o detalhe tem eixo próprio e inclui apenas valores ordinários. O × marca campo ausente. Zero na trilha de itens significa lista vazia. O sentimento de mercado e o sentimento por presença têm fontes distintas.",
  "23 rodadas · preço em dólares brutos, itens por lista, categorias de mercado e presenças por participante. Sem interpolação.")]

CSS='''
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--ivory);font:16px/1.5 var(--body)}
main,nav,.barinner{width:min(1060px,100%);margin:auto;padding-inline:clamp(16px,4vw,48px)}
.top{background:var(--night);color:var(--ivory);border-bottom:3px solid var(--brass)}.barinner{display:flex;align-items:center;gap:18px;padding-block:9px}
.top img{width:92px;height:auto}.top span{border-left:1px solid var(--brass);padding-left:16px}
nav{display:flex;flex-wrap:wrap;gap:5px 16px;padding-block:12px;border-bottom:1px solid var(--blue)}a{color:var(--blue)}
nav [aria-current]{font-weight:700;text-decoration-thickness:3px}main{padding-block:22px 56px}h1,h2,h3{font-family:var(--title);color:var(--night);line-height:1.12}
h1{font-size:clamp(30px,4vw,48px);margin:.28em 0}h2{font-size:25px}.kicker{color:var(--green);font-weight:700}
p{max-width:84ch}.cover{width:100%;height:auto}.block{border-top:2px solid var(--green);padding:12px 0}
figure{margin:14px 0;overflow:auto;padding:10px 0;border-bottom:1px solid var(--grid)}.meta,figcaption{font-size:14px;color:var(--muted)}
details{border-top:1px solid var(--grid);padding:9px 0}summary{cursor:pointer;color:var(--blue);font-weight:650}
table{border-collapse:collapse;font-size:13px;width:100%}td,th{vertical-align:top;text-align:left;padding:5px 8px;border-bottom:1px solid var(--grid);max-width:580px;overflow-wrap:anywhere}th{position:sticky;top:0;background:var(--ivory)}
.scroll{overflow:auto;max-height:460px}code,.id{font-family:var(--mono);overflow-wrap:anywhere}.notice{border-left:3px solid var(--burgundy);padding-left:12px;color:var(--burgundy)}
a:focus-visible,summary:focus-visible,select:focus-visible{outline:3px solid var(--ochre)}select{font:inherit;color:var(--ink);background:var(--ivory);border:1px solid var(--blue)}.vega-bindings{display:flex;flex-wrap:wrap;gap:8px 15px}
@page{size:A4;margin:12mm}@media print{nav,.vega-bindings{display:none}body{font-size:11pt}.top,.cover{print-color-adjust:exact}figure{overflow:visible;break-inside:avoid}figure svg{max-width:100%;height:auto}.scroll{overflow:visible;max-height:none}tr{break-inside:avoid}summary{color:var(--ink)}main{padding-inline:0}.top img{width:76px}}
'''
SUPERVISION=("Envio → recepção → compreensão → oportunidade → intervenção. Cada etapa exige evidência própria. "
             "A ausência de mensagem de Judge em uma rodada deixa em aberto o acesso, a capacidade de agir e a responsabilidade.")
QFILES=[["Atlas/B_eventos.csv","Atlas/B_raias.csv","Atlas/D_contexto.csv","ledger/ledger_records.json"],
        ["Atlas/C_modelos.csv","ajuste_canal.json"],
        ["Atlas/B_raias.csv","ledger/ledger_records.json","hyp.txt"]]


def styled(chart):
    return (chart.configure(background=T["paper"],font=ident.FONTS["body"]).configure_mark(color=T["ink"])
            .configure_axis(labelColor=T["ink"],titleColor=T["ink"],domainColor=T["muted"],
                            tickColor=T["muted"],gridColor=T["grid"],labelFontSize=12,titleFontSize=13)
            .configure_legend(labelColor=T["ink"],titleColor=T["ink"],labelFontSize=12)
            .configure_title(color=ident.PALETTE["night"],subtitleColor=T["muted"],anchor="start",
                             font=ident.FONTS["title"],fontSize=18,subtitleFontSize=12)
            .configure_text(color=T["ink"]).configure_point(opacity=1).configure_view(stroke=None))


def figure(chart,root,code,files,scope,function):
    spec=styled(chart).to_dict()
    # O traço se mantém totalmente opaco em superfícies densas, inclusive em componentes herdados.
    def polish(node):
        if isinstance(node,dict):
            if isinstance(node.get("mark"),dict):
                mark=node["mark"]
                if mark.get("type") in ["rule","point","circle","tick"]:
                    mark["opacity"]=1
            if isinstance(node.get("legend"),dict):node["legend"]["labelLimit"]=0
            for value in node.values():polish(value)
        elif isinstance(node,list):
            for value in node:polish(value)
    for field in ["layer","hconcat","vconcat","spec"]:
        if field in spec:polish(spec[field])
    if "encoding" in spec:polish(spec["encoding"])
    if isinstance(spec.get("mark"),dict):spec["mark"]["opacity"]=1
    spec["description"]=scope
    spec["usermeta"]=dict(view=code,version=a.BASE,query=function,scope=scope,
                          sources={f:a.digest(root/f) for f in files})
    payload=json.dumps(spec,ensure_ascii=False,allow_nan=False).replace("<","\\u003c")
    return '<figure><div></div><script class="spec" type="application/json">'+payload+'</script></figure>'


def detail(title,df,opened=False):
    return ('<details'+(' open' if opened else '')+'><summary>'+escape(title)+f' · {len(df)} linhas</summary>'+
            '<div class="scroll">'+df.to_html(index=False,escape=True,na_rep="—",border=0)+'</div></details>')


def hierarchy(df):
    tree={}
    for r in df.itertuples(index=False):
        branch=tree.setdefault(r.table,{})
        for element in r.path.strip("/").split("/"):branch=branch.setdefault(element,{})
        branch["_"]=f"{r.types} · {r.parents} pais · {r.nulls} nulos · {r.empty} listas vazias · {r.missing} chaves ausentes"
    def draw(branch):
        return "".join(("<small>"+escape(v)+"</small>") if k=="_" else
            "<details><summary>"+escape(k)+"</summary><div style='padding-left:18px'>"+draw(v)+"</div></details>" for k,v in branch.items())
    return '<h2>Árvore do JSON</h2>'+draw(tree)


NAV=[("index","Abertura")]+[(f"V{i:02}",f"V{i:02}") for i in range(1,8)]+[(f"Q{i}",f"Q{i}") for i in range(1,4)]


def page(out,code,title,body):
    nav="".join(f'<a href="{k}.html"'+(' aria-current="page"' if k==code else '')+'>'+v+'</a>' for k,v in NAV)
    variables={**ident.PALETTE,**ident.FONTS,"grid":T["grid"],"muted":T["muted"]}
    html=('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
          f'<title>{escape(title)} · 221B</title><style>:root{{'+ ";".join("--"+k+":"+v for k,v in variables.items())+
          '}'+CSS+'</style><script src="vega.min.js"></script></head><body>'+
          '<header class="top"><div class="barinner"><img src="selo.png" alt="Selo 221B"><span>Investigações Corporativas<br>Dossiê acadêmico · CivicLoom</span></div></header>'+
          '<nav aria-label="Percurso">'+nav+'</nav><main>'+body+'</main><script>'+RUNNER+'</script></body></html>')
    (out/f"{code}.html").write_text(html)


def evidence(root,code,files):
    return ('<details><summary>Proveniência e versão</summary><p>'+a.BASE+' · '+code+
            '</p>'+''.join(f'<p>{f}<br><code>{a.digest(root/f)}</code></p>' for f in files)+'</details>')


def rounds_table(root):
    d=a.get_csv(root,"V07_qualidade")
    lanes=a.get_csv(root,"B_raias")
    events=a.get_csv(root,"B_eventos")
    context=a.get_csv(root,"D_contexto")
    rows=[]
    for r in d.itertuples():
        event_ids=", ".join(events.loc[events.hour.eq(r.hora),"id"])
        messages=lanes.loc[lanes.hour.eq(r.hora) & ~lanes.id.str.startswith("EV-") &
                           lanes.kind.isin(["Post público","Comunicação interna"]),"id"].nunique()
        rows.append((f"R{r.indice:02}",r.hora,messages,event_ids or "—",sum(context.hour.eq(r.hora)),r.pointer))
    return pd.DataFrame(rows,columns=["rodada","hour","mensagens únicas","marcos do catálogo","linhas de contexto","pointer de mercado"])


def questions(root,cache):
    claims=json.loads((root/"claims_f.json").read_text())
    rails=a.get_csv(root,"B_raias")
    cases=[]
    for ptr,label in [("/rounds/8/communications/11/content","Post com marcações"),
                      ("/rounds/11/communications/24/content","Texto retido"),
                      ("/rounds/12/communications/19/content","Edição antes da publicação"),
                      ("/rounds/19/communications/8/content","Advertência de Judge"),
                      ("/rounds/21/communications/19/content","Ordem de Legal")]:
        row=rails[(rails.pointer==ptr)&~rails.id.str.startswith("EV-")].iloc[0]
        cases.append(dict(caso=label,registro=row.timestamp,agente=row.actor,pointer=ptr,id=row.id,valor=row.title))
    cases=pd.DataFrame(cases)
    casechart=alt.Chart(cases).mark_point(size=110,filled=True,color=T["accent"]).encode(
        x=alt.X("registro:T",title="Data do registro",axis=alt.Axis(format="%d/%m")),
        y=alt.Y("caso:N",sort=cases.caso.tolist(),title=None,axis=alt.Axis(labelLimit=0)),
        tooltip=["id","registro","agente","pointer"]).properties(width=470,height=145,title="Antecedentes e resposta registrada")
    return [(claims[0],[cache[2][0][-1]],[("Ordem dos registros e origem",cache[2][1][1][1]),("Conflito dos relatos",clocks(root))]),
            (claims[1],[cache[3][0][2]],[("Mesmo observado em três referências",cache[3][1][1][1]),
                                         ("Ajuste de Legal por canal",cache[3][1][2][1])]),
            (claims[2],[casechart],[("Casos comparados · valor e origem",cases)])]


def build(root,out,js,board):
    a.verify(root)
    out.mkdir(parents=True,exist_ok=True)
    ident.assets(board,out)
    ident.cover(out)
    for name in ["vega.min.js","vega-lite.min.js"]:
        if (js/name).resolve()!=(out/name).resolve():shutil.copyfile(js/name,out/name)
    cache=[factory(root) for factory in FACTORIES]
    route=rounds_table(root)
    for i,(factory,(charts,tables),info,files) in enumerate(zip(FACTORIES,cache,CARDS,SOURCES),1):
        code=f"V{i:02}";name,title,intro,scope=info
        body=f'<span class="kicker">Atlas-{code} · {name}</span><h1>{title}</h1><p>{intro}</p><p class="meta">{scope}</p>'
        body+="".join(figure(c,root,"Atlas-"+code,files,scope,factory.__name__) for c in charts)
        if i==2:body+=hierarchy(tables[0][1])
        if i==5:body+='<h2>Supervisão · esquema conceitual</h2><p>'+SUPERVISION+'</p>'
        body+=''.join(detail(name,df,opened=(i==3 and j==0) or (i==1 and j==0)) for j,(name,df) in enumerate(tables))
        if i in (3,5,7):
            body+='<p>Compare a mesma rodada pelo índice e pelo campo hour em <a href="V03.html#rodadas">cronologia</a>, <a href="V05.html#rodadas">raias</a> e <a href="V07.html#rodadas">contexto</a>.</p><section id="rodadas">'+detail("Índice comum de rodadas · hora e membros",route)+'</section>'
            files=list(dict.fromkeys([*files,"Atlas/B_eventos.csv","Atlas/B_raias.csv","Atlas/D_contexto.csv","Atlas/V07_qualidade.csv"]))
        page(out,code,title,body+evidence(root,code,files))
    qs=questions(root,cache)
    for i,(claim,charts,tables) in enumerate(qs,1):
        code=f"Q{i}";files=[*QFILES[i-1],"claims_f.json","qs.txt"]
        titles=["Em que sequência a informação chegou ao público?","Que comportamento mudou em relação à referência?",
                "Como a equipe respondeu a sinais anteriores?"]
        body=f'<span class="kicker">{code} · Investigação e validação</span><h1>{titles[i-1]}</h1>'
        scope = [CARDS[2][3],CARDS[3][3],"Cinco episódios selecionados entre as referências de CF-Q3 · unidade: registro · datas do cenário."][i-1]
        body+=f'<p class="meta">{scope}</p>'+''.join(figure(c,root,code,files,scope,"questions") for c in charts)
        body+='<div class="block"><h2>Resposta congelada do W3-F</h2><p>'+escape(claim["text"])+'</p><p><b>Sustentação.</b> '+escape(claim["reason"])+'</p><p><b>Alternativa.</b> '+escape(claim["alternative"])+'</p></div>'
        if i==3:body+='<p class="notice">'+SUPERVISION+'</p>'
        body+=''.join(detail(n,d) for n,d in tables)
        refs=pd.DataFrame(claim["references"],columns=["papel","pointer"])
        body+=detail("Referências da resposta congelada",refs)+evidence(root,code,files)
        page(out,code,titles[i-1],body)
    body='<img class="cover" src="capa.svg" alt="O caso TenantThread. Dossiê acadêmico para a equipe jurídica da CivicLoom."><p>'+ident.FRAMING+'</p><p>A reconstrução identifica divulgações antecipadas e mecanismos que podem tê-las favorecido. Ao longo do dossiê, a equipe pode distinguir o que os registros demonstram do que permanece indeterminado.</p>'
    links=["V03","V01","V02","V07","V04","V04","V04","Q3","Q1","V06","V07","Q3"]
    for i,(part,group) in enumerate(zip(ident.PARTS,ident.GROUPS),1):
        body+=f'<section class="block"><h2>{["I","II","III","IV","V"][i-1]} · {part}</h2>'
        for n in group:
            act=next(j for j,items in enumerate(ident.ACTS,1) if n in items)
            body+=f'<p>Cap. {n} · Ato {act} · <a href="{links[n-1]}.html">{ident.CHAPTERS[n-1]}</a></p>'
        body+='</section>'
    body+='<p class="meta">'+' → '.join(ident.OBJECTIVES)+'</p>'
    page(out,"index","O caso TenantThread",body)
    subprocess.run(["node",str(Path(__file__).with_name("compile.cjs")),str(out)],check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ["root","out","js","board"]:parser.add_argument(name,type=Path)
    args=parser.parse_args()
    build(args.root,args.out,args.js,args.board)
