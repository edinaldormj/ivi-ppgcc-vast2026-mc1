"""Executar com python -m src.w3_a --recipe <arquivo reservado> --out <diretório>."""
import argparse
import json
from pathlib import Path

import pandas as pd

from .mc1_data import check, digest, resolve
from .mc1_demo import prepare
from .mc1_ledger import value_hash
from .w3_atlas import activity, anatomy, conceptual
from .w3_ledger import aggregate, attach, primary, public_projection, validate_general
from .w3_query import VERSION, WINDOWS, contingency, frames, relational_rows


def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")


def write_table(out, name, data):
    pd.DataFrame(data).to_csv(out/(name+".csv"), index=False, encoding="utf-8-sig",lineterminator="\n")


def build(recipe, out):
    out.mkdir(parents=True,exist_ok=True)
    corpus,tables,relations,ledger=prepare()
    source_hash=ledger["records"][0]["source_sha256"]
    f=frames(tables,relations)
    m,p=f["messages"],f["participants"]
    categories={}
    for field in ("channel","message_type","agent_role","reference_class"):
        rows=contingency(m,field)
        categories[field]=rows
        write_table(out,"mensagens_"+field,rows)
    comparisons=[]
    for field,expected in recipe["historical"].items():
        observed={(row["category"],row["window"]):row["O"] for row in categories[field]}
        check(set(observed)=={(c,w) for c in expected for w in WINDOWS},"Categorias W0 divergentes")
        for c,values in expected.items():
            for period,n in zip(WINDOWS,values,strict=True):
                comparisons.append(dict(field=field,category=c,window=period,W0=n,W3=observed[c,period],
                                        difference=observed[c,period]-n))
    write_table(out,"reconciliacao_W0_04",comparisons)
    for name,df,keys in [
        ("papel_canal_periodo",m,["agent_role","channel","window"]),
        ("papel_tipo_periodo",m,["agent_role","message_type","window"]),
        ("canal_tipo",m,["channel","message_type"]),
        ("classificacao_presencas",p,["agent_role","window","action_classification"]),
        ("sentimento_presencas",p,["agent_role","window","sentiment_at_turn"])]:
        counts=df.groupby(keys,dropna=False).size().rename("O").reset_index()
        counts["N"]=len(df)
        counts["p_conjunta"]=counts.O/len(df)
        write_table(out,name,counts)
    exposure=m.groupby(["hour","agent_id"]).size().rename("mensagens").reset_index()
    write_table(out,"exposicao",p[["hour","agent_id","agent_role","window","pointer"]].merge(
        exposure,on=["hour","agent_id"],how="left",validate="one_to_one").fillna({"mensagens":0}))
    edges=relational_rows(tables,relations)
    write_table(out,"V06_relacoes",edges)
    edf=pd.DataFrame(edges)
    write_table(out,"V06_pesos",edf.groupby(["scenario","window","channel","sender","target","status"],
                dropna=False).size().rename("n_registros").reset_index())
    for h in recipe["claims"]:
        evidence=[]
        for spec in h["records"]:
            unit=spec["unit"]
            if "filters" in spec:
                rec=aggregate(unit,spec["filters"],spec["denominator"],f,source_hash)
            else:
                row=next(r for r in tables[unit] if r["pointer"]==spec["pointer"])
                rec=primary(unit,row,spec["field"],corpus,source_hash)
            evidence.append((spec.get("role","favoravel"),rec))
        attach(ledger,h["cid"],h["text"],h["questions"],h["alternative"],h["reason"],evidence)
    projection=public_projection(ledger)
    validate_general(ledger,corpus,source_hash,f,public=projection)
    for name,rows in ledger.items():
        save(out/("ledger_"+name+".json"),rows)
    save(out/"projecao_estrutural.json",projection)
    sample=[dict(**s,field_sha256=value_hash(resolve(corpus,s["pointer"]))) for s in recipe["sample"]]
    save(out/"amostra_cega.json",dict(corpus=source_hash,version=VERSION,scenarios=["S0","S1","S2"],
        instruction="Localize cada registro e seus vizinhos. Registre julgamento, alternativa, contraevidência e confiança qualitativa antes de comparar. Use o mesmo corpus e a mesma versão de regra.",
        rules=["responding_to/1","segmento-da-rodada/1"],items=sample))
    views={}
    views["V01"]=conceptual(tables,corpus,recipe["actors"])
    views["V02"],schema=anatomy(tables)
    views["V04"],activity_table=activity(f)
    write_table(out,"V02_campos",schema)
    write_table(out,"V04_atividade",activity_table)
    inventory={}
    for field in ("agent_id","agent_role","agent_label","channel","message_type","reference_class"):
        inventory[field]=m[field].value_counts().to_dict()
    for field in ("action_classification","sentiment_at_turn"):
        inventory[field]=p[field].fillna("(nulo)").value_counts().to_dict()
    inventory["recipients"]=m.recipients.explode().dropna().value_counts().to_dict()
    inventory["recipient_lists_empty"]=int(m.recipients.map(len).eq(0).sum())
    inventory["internal_fields_per_message"]=m[["reacting","rationalizing","deliberating"]].sum(axis=1).value_counts().to_dict()
    inventory["internal_state_objects"]=int(m.internal_state.notna().sum())
    inventory["coverage"]={name:df.groupby("window").size().to_dict() for name,df in f.items()}
    save(out/"inventario.json",inventory)
    for key,chart in views.items():
        chart.usermeta=dict(corpus=source_hash,version=VERSION,scenario="todos",view="Atlas-"+key)
        chart.to_dict(validate=True)
        chart.save(str(out/(key+".html")))
    save(out/"recipe_A.json",recipe)
    code={path.name:digest(path.read_bytes().replace(b"\r\n",b"\n")) for path in Path(__file__).parent.glob("w3_*.py")}
    save(out/"manifesto.json",dict(corpus=source_hash,baseline="971c010abbc428a916cde01438fe99c589d11016",
        version=VERSION,code_sha256=code,files={p.name:digest(p.read_bytes()) for p in sorted(out.iterdir())
        if p.is_file() and p.name!="manifesto.json"}))
    return views


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe",required=True,type=Path)
    parser.add_argument("--out",required=True,type=Path)
    args=parser.parse_args()
    build(json.loads(args.recipe.read_bytes()),args.out)
