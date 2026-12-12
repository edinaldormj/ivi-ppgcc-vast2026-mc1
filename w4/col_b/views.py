"""Famílias do Atlas. Os módulos do A fornecem as vistas e verificações já aceitas."""
import json
import math
import altair as alt
import pandas as pd

from w4.col_a import atlas as a
from w4.col_b.identity import ANALYTIC, PALETTE, THEMES
from w4.col_b.metrics import NODES, RELATION, activity_data, clocks, expectation_data, relations

T=THEMES["221b"]
R=alt.Scale(domain=list(range(23)))
TOTAL="Todas"
ALL="Todos"


def selector(name,options,default,label):
    return alt.param(name=name,value=default,bind=alt.binding_select(options=list(options),name=label+" "))


def domain(root):
    charts,tables=a.domain(root,T)
    nodes=tables[0][1]
    # O grafo mantém a disposição histórica. A chave ordenada identifica todos os tipos por escrito.
    classes=nodes.groupby("kind",as_index=False).agg(entidades=("node",", ".join))
    # Mantém as coordenadas de A. Uma legenda da mesma escala liga as formas às classes.
    marks = charts[0].layer[2]
    marks.encoding.shape = alt.Shape("kind:N",title="Tipo de entidade",scale=alt.Scale(
        domain=sorted(nodes.kind.unique()),range=["circle","square","triangle-up","diamond","cross","triangle-down","triangle-right","triangle-left"]),
        legend=alt.Legend(orient="bottom",columns=4,labelLimit=0))
    tables.insert(0,("Chave dos tipos de nó",classes))
    return charts,tables


def anatomy(root):
    charts,tables=a.anatomy(root,T)
    activity=activity_data(root)
    categories=activity.groupby(["dimensão","field","unidade"],as_index=False).agg(
        categorias=("category",lambda s:", ".join(sorted(set(s)))))
    tables.append(("Categorias observadas e classificações do W3",categories))
    tables.append(("Campos derivados e operação",pd.DataFrame([
        ("rodada","Posição ordinal de hour nas 23 rodadas","rounds/hour"),
        ("p","O dividido pelo N da unidade naquela rodada","A_V04_atividade.csv"),
        ("classe de referência","Resolver ID e verificar anterioridade no cenário","A_V06_relacoes.csv"),
        ("qualidade do preço","Nota de confronto preservada do W3-F","V07_qualidade.csv"),
    ],columns=["derivação","operação","origem"])))
    return charts,tables


def chronology(root):
    charts,tables=a.chronology(root,T)
    q=a.get_csv(root,"V07_qualidade")
    ticks=alt.Chart(q).mark_tick(color=T["accent"],thickness=2,size=25).encode(
        x=alt.X("hora:T",title="Calendário do cenário",axis=alt.Axis(format="%d/%m")),
        tooltip=["indice:O","hora:N","presencas:Q"]).properties(width=620,height=30,
        title="Cobertura temporal · uma marca por rodada")
    c=clocks(root)
    tables.insert(0,("Consentimento escrito · rodada, registro e hora alegada",c))
    tables.append(("As 23 rodadas e suas unidades de participação",q[["indice","hora","presencas"]]))
    return [ticks,*charts],tables


def residual_panel(data):
    max_r=math.ceil(data.r.abs().max())
    w=data.copy()
    def bin_value(r):
        if pd.isna(r): return "indefinido"
        if r==0: return "zero"
        return ("negativo" if r<0 else "positivo")+(" forte" if abs(r)>max_r/2 else "")
    w["faixa"]=w.r.map(bin_value)
    w["texto"]=[("—" if pd.isna(r) else f"{r:+.1f}").replace(".",",")+(" *" if state=="E < 5" else "")
                for r,state in zip(w.r,w.validade)]
    domain=["negativo forte","negativo","zero","positivo","positivo forte","indefinido"]
    colors=[ANALYTIC["negative_strong"],ANALYTIC["negative"],T["paper"],ANALYTIC["positive"],
            ANALYTIC["positive_strong"],T["paper"]]
    model=selector("modelo",w.modelo.unique(),"Referência A","Expectativa")
    dim=selector("metrica",w.dimensão.unique(),"channel","Campo bruto")
    base=alt.Chart(w).add_params(model,dim).transform_filter(
        (alt.datum.modelo==model)&(alt.datum.dimensão==dim)).encode(
        x=alt.X("janela:O",title="Janela"),y=alt.Y("categoria:N",title="Categoria"),
        tooltip=["categoria:N","modelo:N","janela:N","O:Q","E:Q","r:Q","N_janela:Q","N_coberto:Q","validade:N"])
    cells=base.mark_rect(stroke=T["ink"],strokeWidth=.6).encode(color=alt.Color(
        "faixa:N",scale=alt.Scale(domain=domain,range=colors),legend=None))
    numbers=base.mark_text(fontSize=12).encode(text="texto:N",color=alt.condition(
        "datum.faixa === 'zero' || datum.faixa === 'indefinido'",alt.value(T["ink"]),alt.value(T["paper"])))
    return (cells+numbers).properties(width=340,height=150,title=alt.TitleParams(
        text=alt.ExprRef(expr="'Resíduos · ' + modelo + ' · ' + metrica"),subtitle=[
        f"Domínio simétrico −{max_r} a +{max_r}; tom mais escuro acima de |r| = {max_r/2:g}.",
        "O sinal e o número indicam a direção. * E < 5; traço = resíduo indefinido."]))


def activity(root):
    charts,tables=a.activity(root,T)
    d=activity_data(root)
    dim=selector("dimensao",d.dimensão.unique(),"Canal","Dimensão")
    measure=selector("medida",["Contagem","Proporção"],"Contagem","Medida")
    # Linhas independentes por categoria com a mesma escala de rodada.
    base=alt.Chart(d).add_params(dim,measure).transform_filter(alt.datum["dimensão"]==dim).transform_calculate(
        valor="medida === 'Contagem' ? datum.O : datum.p * 100").encode(
        x=alt.X("rodada:O",scale=R,title="Rodada · ordem de observação"),
        y=alt.Y("category:N",title=None),tooltip=["query:N","hour:N","O:Q","N:Q","p:Q","unidade:N"])
    numeric=base.mark_text(fontSize=10,color=T["ink"]).encode(text=alt.Text("valor:Q",format=".1~f")).properties(
        width=680,height=alt.Step(22),title=alt.TitleParams(text=alt.ExprRef(expr="'23 rodadas · ' + dimensao + ' · ' + medida"),subtitle=[
            "Contagem em unidades; proporção em % do denominador da rodada.",
            "Estados internos contam campos registrados. Ação declarada e sentimento usam presenças."]))
    models=expectation_data(root)
    tables.extend([("Atividade por rodada, unidade, consulta e denominador",d),
                   ("Todos os modelos · cobertura, validade e expectativa pequena",models)])
    return [numeric,*charts,residual_panel(models)],tables


def lanes(root):
    charts,tables=a.lanes(root,T)
    charts[0]=charts[0].properties(title=alt.TitleParams(text=alt.ExprRef(expr="'Comunicações e contexto · ' + periodo")))
    catalog=a.get_csv(root,"B_raias")
    msgs=catalog[~catalog.id.str.startswith("EV-") & catalog.kind.isin(["Comunicação interna","Post público"])]
    q=a.get_csv(root,"V07_qualidade")
    dens=msgs.groupby(["hour","actor"],as_index=False).agg(mensagens=("id","nunique"))
    dens["rodada"]=dens.hour.map(q.set_index("hora").indice)
    chart=alt.Chart(dens).mark_circle(filled=True,color=T["accent"]).encode(
        x=alt.X("rodada:O",scale=R,title="Rodada"),y=alt.Y("actor:N",sort=a.AGENTS,title=None),
        size=alt.Size("mensagens:Q",title="Mensagens únicas",scale=alt.Scale(range=[15,300])),
        tooltip=["hour:N","actor:N","mensagens:Q"]).properties(width=615,height=160,
        title="Densidade de comunicações · contagem por ID, agente e rodada")
    tables.append(("Densidade · exclui as marcas editoriais",dens))
    tables.append(("Disponibilidade, alertas, prazos e marcos editoriais",catalog[catalog.id.str.startswith("EV-") |
        catalog.kind.isin(["agents_unavailable","critical_deadlines","social_manager_alerts"])]
        [["id","hour","timestamp","actor","kind","title","pointer"]]))
    return charts+[chart],tables


def network(root):
    raw=relations(root)
    usable=raw[raw.classe!="Repetição de cobertura"]
    weights=usable.groupby(["window","channel","sender","destino","classe"],as_index=False).size()
    scope=selector("janela",[TOTAL,"A","B","C","D"],"C","Janela")
    channel=selector("canal",[ALL,*sorted(raw.channel.unique())],"comms_huddle","Canal")
    author=selector("agente",[ALL,*a.AGENTS],"legal","Origem")
    relation=selector("relacao",RELATION.values(),"S0 · futura","Relação")
    matches=(
        ((scope==TOTAL)|(alt.datum.window==scope)) & ((channel==ALL)|(alt.datum.channel==channel)) &
        ((author==ALL)|(alt.datum.sender==author)) & (alt.datum.classe==relation))
    base=alt.Chart(weights).transform_filter(matches)
    pairs=base.transform_filter("datum.destino !== ''").transform_aggregate(
        peso="sum(size)",groupby=["sender","destino"])
    positions=pd.DataFrame([dict(x=x,y=i,role=role) for i,role in enumerate(NODES) for x in [0,1]])
    scale_x=alt.Scale(domain=[-.32,1.38]);scale_y=alt.Scale(domain=[-.6,7.6],reverse=True)
    nx=alt.X("x:Q",scale=scale_x,axis=None);ny=alt.Y("y:Q",scale=scale_y,axis=None)
    nodes=alt.Chart(positions).mark_point(filled=True,size=40,color=T["muted"]).encode(x=nx,y=ny)
    lhs=alt.Chart(positions.query("x==0")).mark_text(dx=-6,align="right",fontSize=11,color=T["ink"]).encode(x=nx,y=ny,text="role")
    rhs=alt.Chart(positions.query("x==1")).mark_text(dx=6,align="left",fontSize=11,color=T["ink"]).encode(x=nx,y=ny,text="role")
    order=json.dumps(NODES)
    max_weight=int(weights.groupby(["classe","sender","destino"])["size"].sum().max())
    lines=pairs.transform_calculate(y=f"indexof({order}, datum.sender)",y2=f"indexof({order}, datum.destino)",
        x="0",x2="1").mark_rule().encode(x=nx,x2="x2:Q",y=ny,y2="y2:Q",
        size=alt.Size("peso:Q",scale=alt.Scale(type="sqrt",domain=[1,max_weight],range=[1.4,8]),title="Referências",
                      legend=alt.Legend(orient="bottom",values=[1,10,50,max_weight])),
        strokeDash=alt.condition("relacao === 'S2 · candidata'",alt.value([6,3]),alt.value([1,0])),
        color=alt.condition("relacao === 'S2 · candidata'",alt.value(T["warning"]),alt.value(T["accent"])),
        tooltip=["sender:N","destino:N","peso:Q"])
    graph=(lines+nodes+lhs+rhs).properties(width=295,height=195,title="Origem e destino")
    matrix=pairs.mark_text(fontSize=13,fontWeight="bold",color=T["ink"]).encode(
        x=alt.X("destino:N",scale=alt.Scale(domain=NODES),title="Destino",axis=alt.Axis(labelAngle=-35)),
        y=alt.Y("sender:N",scale=alt.Scale(domain=a.AGENTS),title="Origem"),
        text="peso:Q",tooltip=["sender:N","destino:N","peso:Q"]).properties(width=290,height=195,title="Matriz dirigida · nº de referências")
    # O quadro da contagem também funciona para campos sem destino e para seleções vazias.
    counter=alt.Chart(weights).transform_calculate(contrib=alt.expr.if_(matches,alt.datum.size,0)).transform_aggregate(total="sum(contrib)").transform_calculate(
        rotulo="'Registros no recorte: ' + (datum.total || 0) + (indexof(['Menção · S0','Ausência · S0','S1 · excluída'],relacao)>=0 ? ' · sem destino para desenhar' : '') + ' · ' + janela + ' / ' + canal + ' / ' + agente + ' / ' + relacao"
    ).mark_text(align="left",fontSize=14,color=T["ink"]).encode(x=alt.value(0),text="rotulo:N").properties(width=650,height=23)
    combined=alt.vconcat(counter,alt.hconcat(graph,matrix,spacing=30)).add_params(scope,channel,author,relation)
    return [combined],[("Catálogo de referências · inclui valores brutos, membros e exclusões",raw),
                       ("Dicionário auditável · normalização apenas no destino de exibição",pd.DataFrame([
                        ("social_manager","social_media","src/w3_case.py · target.replace; nó Social-Manager-Agent em V01"),
                        ("ALL","ALL","Destinatário coletivo preservado")],columns=["raw","destino exibido","regra"]))]


def context(root):
    charts,tables=a.context(root,T)
    q=tables[0][1]
    normal=q[q.estado=="presente"]
    raw=alt.Chart(normal).mark_point(filled=True,size=62,color=T["accent"]).encode(
        x=alt.X("indice:O",scale=R,title="Rodada"),y=alt.Y("preco:Q",title="Preço bruto ($)",scale=alt.Scale(zero=False)),
        tooltip=["hora","preco_original","nota","pointer"]).properties(width=550,height=115,
        title="Detalhe · somente preços classificados como presentes sem conflito")
    exceptions=q[q.estado=="conflito de extração"]
    exceptions = exceptions.assign(rotulo=exceptions.indice.map(lambda i:f"R{i:02}")+" · "+exceptions.preco_original)
    strip=alt.Chart(exceptions).mark_point(shape="diamond",size=90,filled=True,color=PALETTE["burgundy"]).encode(
        x=alt.X("indice:O",scale=R,title="Rodada"),y=alt.Y("rotulo:N",title=None),
        tooltip=["hora","preco_original","nota","pointer"]).properties(width=550,height=65,
        title="Conflito · strings originais em faixa categórica")
    participant=activity_data(root).query("field=='sentiment_at_turn'")
    tables.append(("Sentimento do participante · frequência por presença e rodada",participant[
        ["hour","category","O","N","p","query"]]))
    return [*charts,raw,strip],tables


FACTORIES=[domain,anatomy,chronology,activity,lanes,network,context]
