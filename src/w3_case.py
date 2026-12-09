"""Reconstrução rastreável e vistas temporais do MC1."""
import argparse
import json
from math import cos, sin, tau
from pathlib import Path

import altair as alt
import pandas as pd

from .mc1_data import resolve
from .mc1_demo import prepare
from .mc1_ledger import IDS
from .w3_a import save, write_table
from .w3_ledger import attach, primary, public_projection, validate_general
from .w3_query import frames, relational_rows, window


def read_ledger(folder):
    return {name:json.loads((folder/f"ledger_{name}.json").read_bytes()) for name in IDS}


def persist(ledger, out, original, sha, frameset):
    validate_general(ledger,original,sha,frameset,public=public_projection(ledger))
    for name,rows in ledger.items():
        save(out/f"ledger_{name}.json",rows)


def catalog(recipe, original, tables, sha):
    indexed={r["pointer"]:(unit,r) for unit,rows in tables.items() for r in rows}
    records,events={},[]
    for event in recipe["events"]:
        path=event["pointer"]
        parent=max((p for p in indexed if path.startswith(p+"/")),key=len)
        unit,row=indexed[parent]
        rec=primary(unit,row,path[len(parent)+1:],original,sha)
        records[event["id"]]=rec
        events.append(dict(**event,record_id=rec["record_id"],unit=unit,hour=row["hour"],
                           timestamp=row.get("timestamp",row["hour"]),actor=row.get("agent_role","Contexto"),
                           precision="mensagem" if unit=="messages" else "rodada",
                           channel=row.get("channel"),field_sha256=rec["value_sha256"]))
    return records,events


def choices(name, values, title):
    return alt.param(name=name,value="Todos",bind=alt.binding_select(options=["Todos"]+sorted(set(values)),name=title+" "))


def temporal(data, lane, title):
    df=pd.DataFrame(data)
    zoom=alt.param(name="recorte",value="Geral",bind=alt.binding_select(
        options=["Geral","05/06","17h–18h55"],name="Período "))
    choose=choices("classe",df.kind,"Classe")
    chart=alt.Chart(df).transform_filter(
        "(recorte === 'Geral') || (recorte === '05/06' && datum.hour >= '2046-06-05') || "
        "(recorte === '17h–18h55' && datum.hour >= '2046-06-05T17')").transform_filter(
        "classe === 'Todos' || datum.kind === classe").mark_point(filled=True,size=55,opacity=.72).encode(
        x=alt.X("timestamp:T",title="Tempo registrado · 2046"),y=alt.Y(lane+":N",title=None),
        color=alt.Color("kind:N",title="Classe"),shape=alt.Shape("precision:N",title="Resolução"),
        tooltip=["timestamp:N","actor:N","kind:N","title:N","pointer:N","id:N","precision:N"]
    ).properties(width=780,height=alt.Step(25),title=title).add_params(zoom,choose)
    return chart


def lanes(tables,events):
    rows=list(events)
    for m in tables["messages"]:
        rows.append(dict(id=m["message_id"],pointer=m["pointer"]+"/content",kind="Post público" if
            m["message_type"]=="public_post" else "Comunicação interna",title=m["content"],actor=m["agent_role"],
            precision="mensagem",hour=m["hour"],timestamp=m["timestamp"]))
        for key,value in (m["internal_state"] or {}).items():
            if value:
                rows.append(dict(id=m["message_id"],pointer=m["pointer"]+"/internal_state/"+key,kind="Estado interno",
                    title=value,actor=m["agent_role"],precision="mensagem",hour=m["hour"],timestamp=m["timestamp"]))
    for p in tables["participants"]:
        if p["declared_action"] is not None:
            rows.append(dict(id=p["agent_id"],pointer=p["pointer"]+"/declared_action",kind="Ação declarada",
                title=p["declared_action"],actor=p["agent_role"],precision="rodada",hour=p["hour"],timestamp=p["hour"]))
    for r in tables["rounds"]:
        for field in ("social_manager_alerts","agents_unavailable","external_actor_actions","media_events","critical_deadlines"):
            for i,item in enumerate(r["environment_context"][field]):
                rows.append(dict(id=r["hour"],pointer=f"{r['pointer']}/environment_context/{field}/{i}",
                    kind=field,title=str(item),actor="Contexto",precision="rodada",hour=r["hour"],timestamp=r["hour"]))
    return rows


def network(tables,relations):
    """Uma relação por vez. O peso mede registros no subconjunto selecionado."""
    data=pd.DataFrame(relational_rows(tables,relations))
    data["target"]=data.target.replace({"social_manager":"social_media"})
    roles=sorted({m["agent_role"] for m in tables["messages"]})+["ALL"]
    coords={role:(cos(i*tau/len(roles)),sin(i*tau/len(roles))) for i,role in enumerate(roles)}
    # Uma origem sem alvo resolvido continua disponível na tabela de relações.
    valid=data[data.target.isin(roles)].copy()
    for name,val in [("x","sender"),("y","sender"),("x2","target"),("y2","target")]:
        valid[name]=valid[val].map(lambda r:coords[r][0 if name.startswith("x") else 1])
    weights=valid.groupby(["window","channel","scenario","status","sender","target","x","y","x2","y2"]
                         ).size().rename("n").reset_index()
    nodes=pd.DataFrame([{"role":role,"x":xy[0],"y":xy[1]} for role,xy in coords.items()])
    period=choices("periodo",data.window,"Janela")
    channel=choices("canal",data.channel,"Canal")
    scenario=alt.param(name="cenario",value="S1",bind=alt.binding_select(options=["S0","S1","S2"],name="Cenário "))
    rel=alt.param(name="relacao",value="destinatario",bind=alt.binding_select(options=sorted(valid.status.unique()),name="Relação "))
    core=alt.Chart(weights).transform_filter("datum.scenario === 'todos' || datum.scenario === cenario"
        ).transform_filter("datum.status === relacao").transform_filter("periodo === 'Todos' || datum.window === periodo"
        ).transform_filter("canal === 'Todos' || datum.channel === canal").transform_aggregate(
        peso="sum(n)",groupby=["sender","target","x","y","x2","y2"]).transform_calculate(
        ax="datum.x + 0.76*(datum.x2-datum.x)",ay="datum.y + 0.76*(datum.y2-datum.y)")
    def pos(field,axis):
        return axis(field+":Q",scale=alt.Scale(domain=[-1.38,1.38]),axis=None)
    xy=dict(x=pos("x",alt.X),y=pos("y",alt.Y))
    tip=["sender:N","target:N","peso:Q"]
    lines=core.transform_filter("datum.sender != datum.target").mark_rule(color="#32737d",opacity=.55).encode(
        **xy,x2="x2:Q",y2="y2:Q",strokeWidth=alt.StrokeWidth("peso:Q",title="Registros"),tooltip=tip)
    marks=core.transform_filter("datum.sender != datum.target").mark_point(filled=True,color="#255863").encode(
        x=pos("ax",alt.X),y=pos("ay",alt.Y),tooltip=tip)
    loops=core.transform_filter("datum.sender == datum.target").mark_circle(filled=False,stroke="#b25928").encode(
        **xy,size=alt.Size("peso:Q",scale=alt.Scale(range=[450,1250]),title="Mesmo papel"),tooltip=tip)
    base=alt.Chart(nodes).encode(**xy)
    return (lines+marks+loops+base.mark_point(filled=True,size=65,color="#263e49")+
            base.mark_text(dy=-13).encode(text="role:N")).properties(width=620,height=410,
            title="Relações por papel · ponto no lado do alvo; anel para o mesmo papel").add_params(period,channel,scenario,rel)


def build_case(recipe, prior, out):
    out.mkdir(exist_ok=True,parents=True)
    original,tables,relations,legacy=prepare()
    sha=legacy["records"][0]["source_sha256"]
    f=frames(tables,relations)
    ledger=read_ledger(prior)
    records,events=catalog(recipe,original,tables,sha)
    for claim in recipe["claims"]:
        ref=lambda i:records[events[i-1]["id"]]
        evidence=[(role,ref(i)) for field,role in [("favor","favoravel"),("contra","contrario")] for i in claim[field]]
        attach(ledger,claim["cid"],claim["text"],claim["questions"],claim["alternative"],
               "Leitura dirigida do catálogo de eventos; conferir função de cada evidência e os limites no relatório.",
               evidence,support=claim["support"],epistemic=claim["epistemic"])
        for link in ledger["links"]:
            if link["claim_id"]==claim["cid"]:
                link["rule"]=recipe["version"]
        ledger["reviews"][-1]["levels"]=["estrutural","temporal","semantica"]
    persist(ledger,out,original,sha,f)
    write_table(out,"eventos",events)
    if "cuts" in recipe:
        from bisect import bisect_right
        cuts=recipe["cuts"]
        check_order=sorted(set(cuts))
        if cuts!=check_order:
            raise ValueError("Cortes temporais fora de ordem")
        messages=f["messages"].copy()
        messages["segment"]=messages.timestamp.map(lambda stamp:bisect_right(cuts,stamp))
        write_table(out,"janelas_refinadas",messages.groupby(["segment","channel"]).size().rename("O").reset_index())
    detailed=lanes(tables,events)
    write_table(out,"raias",detailed)
    views={"V03":temporal(events,"kind","Marcos do caso · fonte e precisão no detalhe"),
           "V05":temporal(detailed,"actor","Atividade por papel e contexto"),
           "V06":network(tables,relations)}
    for name,chart in views.items():
        chart.usermeta=dict(corpus=sha,version=recipe["version"],view="Atlas-"+name)
        chart.to_dict(validate=True)
        chart.save(str(out/(name+".html")))
    save(out/"recipe.json",recipe)
    return views


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("recipe","prior","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    build_case(json.loads(args.recipe.read_bytes()),args.prior,args.out)
