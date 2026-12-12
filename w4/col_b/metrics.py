"""Transformações das tabelas W3-F. Mantém o campo bruto e o denominador."""
import json
import math
import pandas as pd
from w4.col_a.atlas import AGENTS, get_csv

NODES = AGENTS + ["ALL"]
FAMILY = {"agent_role":"Agente emissor","channel":"Canal","message_type":"Tipo de mensagem",
          "internal_state":"Estado interno","action_classification":"Ação sumária",
          "sentiment_at_turn":"Sentimento do participante","reference_class":"Referência"}
RELATION = {("todos","destinatario"):"Destinatário",("S0","bruto_anterior"):"S0 · anterior",
            ("S0","bruto_futuro"):"S0 · futura",("S1","bruto_anterior"):"S1 · anterior",
            ("S1","invertida_excluida"):"S1 · excluída",("S2","bruto_anterior"):"S2 · anterior",
            ("S2","candidata_nao_validada"):"S2 · candidata",("S0","mencao_provisoria"):"Menção · S0",
            ("S0","ausente"):"Ausência · S0"}


def activity_data(root):
    d=get_csv(root,"A_V04_atividade")
    d["dimensão"]=d.field.map(FAMILY)
    d["rodada"]=d.hour.map({v:i for i,v in enumerate(sorted(d.hour.unique()))})
    d["unidade"]=d.unit.map({"messages":"mensagens","participants":"presenças"})
    q=get_csv(root,"V07_qualidade")
    filled=q[["indice","hora","declaradas","presencas"]].rename(columns={
        "indice":"rodada","hora":"hour","declaradas":"O","presencas":"N"})
    filled=filled.assign(p=filled.O/filled.N,field="declared_action",category="preenchida",
                         dimensão="Ação declarada",unit="participants",unidade="presenças",
                         query="V07_qualidade.csv | indice = rodada | declaradas / presencas")
    return pd.concat([d,filled],ignore_index=True)


def expectation_data(root):
    source=get_csv(root,"C_modelos")
    rows=[]
    for row in source.itertuples():
        for name,field in [("Independência","E_ind"),("Referência A","E_A"),("Ajuste por agente","E_adjusted")]:
            e=float(getattr(row,field))
            coverage=row.coverage if field=="E_adjusted" else row.N_period
            valid=e>0 and coverage==row.N_period
            rows.append(dict(dimensão=row.field,categoria=row.category,janela=row.window,modelo=name,
                             O=row.O,E=e,r=(row.O-e)/math.sqrt(e) if valid else None,
                             universo=row.N,N_janela=row.N_period,N_coberto=coverage,
                             validade="E = 0" if not e else ("Cobertura parcial" if not valid else
                                      ("E < 5" if e<5 else "Definida"))))
    return pd.DataFrame(rows)


def relations(root):
    d=get_csv(root,"A_V06_relacoes")
    # Correspondência usada no W3 em src/w3_case.py. O valor de target fica preservado.
    d["destino"]=d.target.replace({"social_manager":"social_media"})
    d["classe"]=[RELATION.get((s,t),"Repetição de cobertura") for s,t in zip(d.scenario,d.status)]
    if not set(d.destino).issubset(set(NODES+[""])):
        raise ValueError("Destino novo exige revisão do dicionário")
    return d


def clocks(root):
    r=get_csv(root,"B_raias").set_index("id")
    proofs=json.loads((root/"ledger/ledger_records.json").read_text())
    lookup={p["pointer"]:p for p in proofs if p.get("pointer")}
    rows=[]
    for key,meaning in [("20460605_22_041","Escrito ainda esperado"),
                         ("20460605_22_049","Recebimento alegado"),("20460605_22_051","Recebimento reiterado")]:
        v=r.loc[key]
        rows.append(dict(id=key,rodada=v.hour,registro=v.timestamp,leitura=meaning,
                         hora_alegada="18:32" if "6:32" in v.title else "—",
                         valor_bruto=v.title,pointer=v.pointer,sha256=lookup[v.pointer]["value_sha256"]))
    return pd.DataFrame(rows)
