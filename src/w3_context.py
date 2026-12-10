"""Contexto por rodada com valores brutos, qualificações de medida e trilhas externas."""
import argparse
import json
from pathlib import Path

import altair as alt
import pandas as pd

from .mc1_demo import prepare
from .w3_a import write_table
from .w3_case import build_case


def context_rows(tables, notes):
    rows=[]
    for r in tables["rounds"]:
        context=r["environment_context"]
        prefix=r["pointer"]+"/environment_context/"
        for group,obj in [("",context),("market_snapshot/",context["market_snapshot"])]:
            for field,raw in obj.items():
                if isinstance(raw,dict):
                    continue
                pointer=prefix+group+field
                base=dict(hour=r["hour"],field=field,pointer=pointer)
                if isinstance(raw,list):
                    items=enumerate(raw) if raw else [(None,None)]
                    for i,value in items:
                        rows.append(dict(**base,state="lista vazia" if i is None else "item",
                            item_pointer=pointer if i is None else pointer+"/"+str(i),raw=value,
                            number=None,n=len(raw),note=None))
                else:
                    number=None
                    if field in ("percent_change","stock_price") and raw is not None:
                        number=float(raw.strip().replace("$","").replace("%","").replace(",",""))
                    rows.append(dict(**base,state="ausente" if raw is None else "registrado",item_pointer=pointer,
                        raw=raw,number=number,n=None,note=notes.get(r["hour"]) if field=="stock_price" else None))
    return pd.DataFrame(rows)


def figure(rows):
    tip=["hour:N","raw:N","state:N","note:N","item_pointer:N"]
    charts=[]
    for field,title in [("stock_price","Preço bruto em dólar · losangos indicam inconsistência contextual"),
                        ("percent_change","Variação registrada (%)")]:
        frame=rows[rows.field==field]
        base=alt.Chart(frame)
        x=alt.X("hour:O",title=None,axis=alt.Axis(labels=False,ticks=False))
        points=base.transform_filter("isValid(datum.number)").mark_point(filled=True,size=65).encode(
            x=x,y=alt.Y("number:Q",title=field),shape=alt.condition("isValid(datum.note)",alt.value("diamond"),alt.value("circle")),
            color=alt.condition("isValid(datum.note)",alt.value("#a55622"),alt.value("#276879")),tooltip=tip)
        missing=base.transform_filter("!isValid(datum.number)").mark_text(text="∅",color="#666").encode(
            x=x,y=alt.value(75),tooltip=tip)
        charts.append((points+missing).properties(width=720,height=82,title=title))
    sent=rows[rows.field=="sentiment"]
    charts.append(alt.Chart(sent).mark_point(filled=True,size=55).encode(x=alt.X("hour:O",axis=None),
        y=alt.Y("raw:N",title="Mercado"),tooltip=tip).properties(width=720,height=75,title="Sentimento do mercado por rodada"))
    lists=rows[rows.state.isin(["lista vazia","item"])].groupby(["hour","field","pointer"],as_index=False).agg(
        n=("n","first"),items=("raw",lambda series:" | ".join(v for v in series if isinstance(v,str))))
    charts.append(alt.Chart(lists).mark_rect().encode(x=alt.X("hour:O",axis=alt.Axis(labelAngle=-45),title="Rodadas em ordem"),
        y=alt.Y("field:N",title=None),color=alt.Color("n:Q",title="Itens",scale=alt.Scale(scheme="tealblues")),
        tooltip=["hour:N","field:N","n:Q","items:N","pointer:N"]).properties(width=720,height=155,
        title="Notícias, mídia, hashtags, alertas, ações externas, indisponibilidade e prazos"))
    return alt.vconcat(*charts).resolve_scale(y="independent").properties(title="Contexto observado · ∅ dado ausente")


def build(recipe, prior, out):
    views=build_case(recipe,prior,out)
    _,tables,_,legacy=prepare()
    rows=context_rows(tables,recipe["quality_notes"])
    write_table(out,"contexto",rows)
    chart=figure(rows)
    chart.usermeta=dict(corpus=legacy["records"][0]["source_sha256"],version=recipe["version"],view="Atlas-V07")
    chart.to_dict(validate=True)
    chart.save(str(out/"V07.html"))
    views["V07"]=chart
    return views


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("recipe","prior","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    build(json.loads(args.recipe.read_bytes()),args.prior,args.out)
