"""Vistas de exploração. Entradas e saídas com evidência permanecem no diretório reservado."""
import altair as alt
import pandas as pd

from .mc1_data import profile, resolve


def graph(edges, nodes, title):
    indexed = nodes.set_index("node")
    data = edges.join(indexed[["x","y"]], on="source").join(
        indexed[["x","y"]].rename(columns={"x":"x2","y":"y2"}), on="target")
    data["xm"] = (data.x+data.x2)/2
    data["ym"] = (data.y+data.y2)/2
    def axis(field):
        return alt.X(field+":Q", axis=None, scale=alt.Scale(domain=[-0.28,1.34])) if field.startswith("x") else alt.Y(
            field+":Q", axis=None, scale=alt.Scale(domain=[-0.1,1.1]))
    lines = alt.Chart(data).mark_rule(color="#849395").encode(
        x=axis("x"), y=axis("y"), x2="x2:Q", y2="y2:Q", tooltip=["source:N","relation:N","target:N","pointer:N"])
    labels = alt.Chart(data[data.show_label]).mark_text(fontSize=10,dy=-5,color="#4e5354").encode(
        x=axis("xm"),y=axis("ym"),text="relation:N")
    base = alt.Chart(nodes).encode(x=axis("x"), y=axis("y"))
    dots = base.mark_point(filled=True,size=100).encode(color=alt.Color("kind:N",title="Classe"),
                                                        tooltip=["node:N","kind:N","detail:N"])
    names = base.mark_text(align="left",dx=8,dy=1).encode(text="node:N")
    return (lines+labels+dots+names).properties(width=780,height=450,title=title)


def conceptual(tables, corpus, recipe):
    edges, nodes = [], []
    agents = sorted({(p["agent_role"],p["agent_id"],p["agent_label"]) for p in tables["participants"]})
    nodes.append(dict(node="TenantThread",kind="Organização",detail="Empresa do cenário",x=.49,y=.50))
    for i,(role,aid,label) in enumerate(agents):
        row = next(p for p in tables["participants"] if p["agent_id"]==aid)
        nodes.append(dict(node=role,kind="Emissor",detail=f"{aid} · {label}",x=0,y=i/(len(agents)-1)))
        edges.append(dict(source=role,target="TenantThread",relation="papel no cenário",show_label=i==0,
                          pointer=row["pointer"]+"/agent_role"))
    for item in recipe:
        assert resolve(corpus,item["pointer"])
        nodes.append({k:item[k] for k in ("node","kind","detail","x","y")})
        edges.append(dict(source=item["parent"],target=item["node"],relation=item["relation"],
                          pointer=item["pointer"],show_label=True))
    return graph(pd.DataFrame(edges),pd.DataFrame(nodes),"Quem participa do cenário e quem aparece no contexto")


def anatomy(tables):
    rows = []
    for table, dataset in tables.items():
        clean = [{k:v for k,v in row.items() if k!="pointer" and (k!="hour" or table=="rounds")} for row in dataset]
        for item in profile(clean):
            path = item["field"]
            label = "　"*(path.count("/")-1)+"└ "+path.split("/")[-1]
            rows.append(dict(table=table, label=label, path=path, parents=item["parents"],
                             nulls=item["nulls"], empty=item["empty_lists"], missing=item["missing"],
                             types=", ".join(item["types"]),order=len(rows)))
    charts = []
    for key,title in [("rounds","Rodadas"),("participants","Presenças por rodada"),("messages","Comunicações")]:
        frame=pd.DataFrame([r for r in rows if r["table"]==key])
        frame["text"]=frame.label+"   ·   "+(frame.parents-frame.missing-frame.nulls).astype(str)+"/"+frame.parents.astype(str)
        charts.append(alt.Chart(frame).mark_text(align="left").encode(
            y=alt.Y("order:O",axis=None),x=alt.value(2),text="text:N",
            tooltip=["path:N","types:N","parents:Q","nulls:Q","missing:Q","empty:Q"]).properties(
                width=280,height=alt.Step(20),title=title))
    return alt.hconcat(*charts).properties(title="rounds[] → campos preenchidos / objetos-pai observados"), rows


def activity(frames):
    m,p = frames["messages"],frames["participants"]
    observations = []
    def add(frame,field,unit,domain):
        for hour,group in frame.groupby("hour"):
            counts = group[field].fillna("sem registro").value_counts()
            for category in domain:
                n = int(counts.get(category,0))
                observations.append(dict(hour=hour,category=str(category),field=field,unit=unit,
                    O=n,N=len(group),p=n/len(group),query=f"{unit} | hour={hour} | {field}={category}"))
    for table,frame,fields in [("messages",m,["channel","agent_role","message_type","reference_class"]),
                              ("participants",p,["action_classification","sentiment_at_turn"])]:
        for field in fields:
            add(frame,field,table,sorted(set(frame[field].fillna("sem registro"))))
    for state in ["reacting","rationalizing","deliberating"]:
        for hour,g in m.groupby("hour"):
            n=int(g[state].sum())
            observations.append(dict(hour=hour,category=state,field="internal_state",unit="messages",
                O=n,N=len(g),p=n/len(g),query=f"messages | hour={hour} | {state}=True"))
    data=pd.DataFrame(observations)
    select=alt.param(name="campo",value="channel",bind=alt.binding_select(options=list(data.field.unique()),name="Categoria "))
    metrics=alt.param(name="medida",value="O",bind=alt.binding_select(options=["O","p"],name="Contagem ou proporção "))
    def panel(df,title):
        return alt.Chart(df).transform_filter(alt.datum.field==select).transform_calculate(
            valor="medida === 'O' ? datum.O : datum.p",rodada="substring(datum.hour,5,16)").mark_rect().encode(
            x=alt.X("rodada:O",title="Rodada registrada",axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("category:N",title=None),color=alt.Color("valor:Q",title="Valor",scale=alt.Scale(scheme="tealblues")),
            tooltip=["hour:N","category:N","O:Q","N:Q",alt.Tooltip("p:Q",format=".1%"),"query:N"]).properties(
                width=alt.Step(29),height=alt.Step(23),title=title)
    return alt.vconcat(panel(data,"23 rodadas · espaçamento ordinal"),
                       panel(data[data.hour.str.startswith("2046-06-05")],"5 de junho · detalhe horário")
                       ).add_params(select,metrics), data
