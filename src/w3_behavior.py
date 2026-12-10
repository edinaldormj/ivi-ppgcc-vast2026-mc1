"""Modelos descritivos de referência, cobertura e padronização direta por agente."""
import argparse
import json
from pathlib import Path

import altair as alt
import pandas as pd

from .mc1_demo import prepare
from .mc1_ledger import value_hash
from .w3_a import save, write_table
from .w3_atlas import activity
from .w3_case import network, persist, read_ledger
from .w3_ledger import aggregate, attach
from .w3_query import WINDOWS, contingency, frames


def composition(messages, category, value, period, reference=None):
    base=messages[messages.window.eq("A")] if reference is None else reference
    group=messages[messages.window.eq(period)]
    covered=0
    total=0.0
    for actor,n in group.agent_id.value_counts().items():
        history=base[base.agent_id.eq(actor)]
        if not history.empty:
            covered+=int(n)
            total+=n*history[category].eq(value).mean()
    return dict(N_covered=covered,N_period=len(group),E_covered=float(total),
                E_adjusted=float(total) if covered==len(group) else None)


def model_cell(data,sha,category,value,period, *, legacy=False):
    m=data["messages"]
    rec=aggregate("messages",{"window":period,category:value},{"window":period},data,sha)
    row=next(r for r in contingency(m,category) if r["window"]==period and r["category"]==value)
    adjustment=composition(m,category,value,period)
    rec["kind"]="model_cell"
    rec["query"].update(rule="W3-C/1",function="w3_behavior.model_cell",column=category,
        category=value,model="independencia; baseline A; composição por agent_id",
        formula="Eind=Ncat*Nt/N; EA=Nt*Ocat,A/NA; r=(O-E)/sqrt(E); Eaj=sum(Ng,t*p(cat|g,A))")
    rec["result"].update(row,**{k:v for k,v in adjustment.items() if k!="N_period"})
    rec["result"]["all_members_sha256"]=value_hash(sorted(m.pointer))
    rec["result"]["baseline_sha256"]=value_hash(sorted(m.loc[m.window.eq("A"),"pointer"]))
    if not legacy:
        baseline = m[m.window.eq("A")]
        current = m[m.window.eq(period)]
        covered = current[current.agent_id.isin(baseline.agent_id.unique())]
        observed = covered[covered[category].eq(value)]
        rec["result"].update(N=len(current), N_universe=len(m), N_window=len(current),
            O_covered=len(observed), covered_sha256=value_hash(sorted(covered.pointer)),
            observed_covered_sha256=value_hash(sorted(observed.pointer)))
        rec["result"]["small_E_A"] = None if row["E_A"] is None else row["E_A"] < 5
        rec["query"]["formula"] = "Eind=N_category*N_window/N_universe; EA=N_window*Ocat,A/NA; r=(O-E)/sqrt(E); E_covered=sum(Ng,t*p(cat|g,A))"
        rec["query"]["rule"] = "W3-F1/1"
    rec["recipe_sha256"]=value_hash(rec["query"])
    rec["record_id"]="D3-"+rec["recipe_sha256"][:18]
    rec["value_sha256"]=value_hash(rec["result"])
    return rec


def build(prior,recipe,out):
    out.mkdir(parents=True,exist_ok=True)
    original,tables,relations,legacy=prepare()
    sha=legacy["records"][0]["source_sha256"]
    data=frames(tables,relations)
    m,p=data["messages"],data["participants"]
    ledger=read_ledger(prior)
    all_models=[]
    for field in ("channel","message_type"):
        for row in contingency(m,field):
            adjust=composition(m,field,row["category"],row["window"])
            # Sensibilidade à inclusão das primeiras rodadas sem o monitor.
            later=m[(m.window=="A") & (m.hour >= recipe["baseline_late"])]
            sensitivity=composition(m,field,row["category"],row["window"],later)
            row.update(field=field,E_adjusted=adjust["E_adjusted"],coverage=adjust["N_covered"],
                E_late=sensitivity["E_adjusted"],coverage_late=sensitivity["N_covered"],
                E_late_covered=sensitivity["E_covered"],
                delta_pp=100*(row["p_period"]-m[m.window.eq("A")][field].eq(row["category"]).mean()))
            all_models.append(row)
    models=pd.DataFrame(all_models)
    write_table(out,"modelos",models)
    exposures=p.groupby(["agent_id","window"]).size()
    detailed=[]
    for (role,agent),group in m.groupby(["agent_role","agent_id"]):
        for period in WINDOWS:
            current=group[group.window==period]
            baseline=group[group.window=="A"]
            for channel in sorted(m.channel.unique()):
                o=int(current.channel.eq(channel).sum())
                n=len(current)
                n0=len(baseline)
                o0=int(baseline.channel.eq(channel).sum())
                pres=int(exposures.get((agent,period),0))
                detailed.append(dict(role=role,agent_id=agent,window=period,channel=channel,O=o,N=n,
                    presence=pres,p=o/n if n else None,O_A=o0,N_A=n0,p_A=o0/n0 if n0 else None,
                    messages_per_presence=n/pres if pres else None))
    write_table(out,"padrao_por_papel",detailed)
    for h in recipe["claims"]:
        evidence=[]
        for spec in h["cells"]:
            if "model" in spec:
                rec=model_cell(data,sha,spec["field"],spec["value"],spec["period"])
            else:
                rec=aggregate("messages",spec["filters"],spec["denominator"],data,sha)
            evidence.append((spec.get("role","favoravel"),rec))
        attach(ledger,h["cid"],h["text"],["Q2"],h["alternative"],h["reason"],evidence)
        for link in ledger["links"]:
            if link["claim_id"]==h["cid"]:
                link["rule"]="W3-C/1"
    persist(ledger,out,original,sha,data)
    select=alt.param(name="modelo",value="r_ind",bind=alt.binding_select(options=["r_ind","r_A"],name="Resíduo "))
    df=models.assign(label=models.field+" · "+models.category)
    base=alt.Chart(df).transform_calculate(r="modelo === 'r_ind' ? datum.r_ind : datum.r_A").encode(
        x=alt.X("window:N",title="Janela"),y=alt.Y("label:N",title=None),
        tooltip=["O:Q","N_period:Q","N_category:Q","N:Q","E_ind:Q","r_ind:Q","E_A:Q","r_A:Q",
                 "E_adjusted:Q","delta_pp:Q","coverage:Q"])
    heat=(base.mark_rect().encode(color=alt.condition("isValid(datum.r)",
        alt.Color("r:Q",scale=alt.Scale(scheme="blueorange",domainMid=0),title="Resíduo"),alt.value("#d4d4d4")))+
        base.transform_filter("!isValid(datum.r)").mark_text().encode(text=alt.value("∅"))
        ).properties(width=200,height=alt.Step(26),title="Desvios por modelo · ∅ expectativa zero").add_params(select)
    views={"V04_residuos":heat,"V04_atividade":activity(data)[0],"V06":network(tables,relations)}
    for name,chart in views.items():
        chart.usermeta=dict(corpus=sha,version="W3-C/1",view=name)
        chart.to_dict(validate=True)
        chart.save(str(out/(name+".html")))
    save(out/"recipe.json",recipe)
    return views


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("recipe","prior","out"):
        parser.add_argument("--"+key,required=True,type=Path)
    args=parser.parse_args()
    build(args.prior,json.loads(args.recipe.read_bytes()),args.out)


def channel_adjusted(data, sha, period, role):
    """Padronização por canal com baseline A. O e E usam a mesma cobertura."""
    frame = data["messages"]
    base = frame[frame.window.eq("A")]
    current = frame[frame.window.eq(period)]
    included = current[current.channel.isin(base.channel.unique())]
    observed = included[included.agent_role.eq(role)]
    expected = sum(len(g)*base.loc[base.channel.eq(ch),"agent_role"].eq(role).mean()
                   for ch,g in included.groupby("channel"))
    rec = aggregate("messages", {"window":period,"agent_role":role}, {"window":period}, data, sha)
    rec["kind"] = "channel_adjusted"
    rec["query"].update(function="w3_behavior.channel_adjusted",rule="W3-F/1",role=role,
                        model="composição por canal",formula="sum(N_c,t * O_role,c,A / N_c,A) sobre canais presentes em A")
    rec["result"] = dict(N_universe=len(frame),N_window=len(current),N_covered=len(included),
                         O_window=int(current.agent_role.eq(role).sum()),O_covered=len(observed),E_covered=float(expected),
                         denominator_sha256=value_hash(sorted(included.pointer)), members_sha256=value_hash(sorted(observed.pointer)),
                         window_sha256=value_hash(sorted(current.pointer)),baseline_sha256=value_hash(sorted(base.pointer)))
    rec["recipe_sha256"] = value_hash(rec["query"])
    rec["record_id"] = "D3-"+rec["recipe_sha256"][:18]
    rec["value_sha256"] = value_hash(rec["result"])
    return rec
