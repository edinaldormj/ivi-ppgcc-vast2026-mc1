"""Duas consultas de exploração para a amostra W5-E1R. Sem dados incorporados."""
def montar_paineis(d, grade):
    import pandas as pd
    import altair as alt
    verde, azul, tinta = "#245c46", "#3a6b8a", "#0d1b2a"
    canais = {"side_huddle":"Canal paralelo", "one_on_one_chat":"A dois",
              "comms_huddle":"Equipe","personal_post":"Pessoal",
              "anonymous_post":"Anônimo","official_post":"Oficial"}
    dados = pd.DataFrame(grade)
    dados = dados[dados["dimensão"]=="channel"].copy()
    dados["canal"] = dados.categoria.map(canais)
    intervalos = {"A":"17/05 a 04/06", "B":"05/06 antes das 17h", "C":"05/06 das 17h às 17h59", "D":"05/06 a partir das 18h"}
    dados["Período"] = dados.janela.map(intervalos)
    dados["fração"] = dados.O / dados.N_janela
    dados["resíduo"] = dados.r.map(lambda x: "indefinido" if pd.isna(x) else
                                   "0,00" if abs(x)<0.005 else f"{x:+.2f}".replace(".",","))
    dados["diferença"] = dados.O - dados.E
    canal = alt.param(name="canal", value="Canal paralelo",
                      bind=alt.binding_select(options=list(canais.values()),name="Canal  "))
    escolha = alt.selection_point(fields=["janela"], value=[{"janela":"B"}],
                                  on="click", clear=False, toggle=False, name="periodo")
    serie = alt.Chart(dados[dados.modelo=="Independência"]).transform_filter(alt.datum.canal==canal)
    left = serie.mark_bar(size=44).encode(
        x=alt.X("janela:N",title="Escolha o período",axis=alt.Axis(labelPadding=8,labelAngle=0,labelExpr="""datum.label=='A'?['A','até 04/06']:datum.label=='B'?['B','09h–16h59']:datum.label=='C'?['C','17h–17h59']:['D','desde 18h']""")),
        y=alt.Y("fração:Q",axis=alt.Axis(format=".0%"),title="Parcela das mensagens"),
        color=alt.condition(escolha,alt.value(verde),alt.value("#8dabbc")),
        tooltip=["canal:N","Período:N",alt.Tooltip("O:Q",title="Observado"),alt.Tooltip("N_janela:Q",title="Total"),alt.Tooltip("fração:Q",format=".2%",title="Parcela")]
    ).properties(width=327,height=180,title="Parcela por período").add_params(escolha)
    direita = alt.Chart(dados).transform_filter(alt.datum.canal==canal).transform_filter(escolha)
    direita = direita.encode(y=alt.Y("modelo:N",title=None,sort=["Independência","Referência A","Ajuste por agente"]),
        tooltip=["Período:N","modelo:N",alt.Tooltip("O:Q",title="Observado"),alt.Tooltip("E:Q",title="Esperado",format=".3f"),alt.Tooltip("diferença:Q",title="O − E (mensagens)",format="+.2f"),alt.Tooltip("resíduo:N",title="Resíduo r"),"N_coberto:Q"])
    regua = direita.mark_rule(strokeWidth=3,color="#94aaad").encode(x=alt.X("E:Q",title="Mensagens",scale=alt.Scale(zero=True)),x2="O:Q")
    previsto = direita.mark_point(shape="square",size=160,color=azul,strokeWidth=2).encode(x="E:Q")
    visto = direita.mark_point(filled=True,color=verde,size=70).encode(x="O:Q")
    rot = direita.mark_text(dy=-18,fontSize=13,color=tinta).encode(x=alt.value(182),
        text=alt.Text("rotulo:N")).transform_calculate(rotulo="'O '+datum.O+'     E '+replace(format(datum.E,'.2f'),'.',',')+'   |   O − E '+replace(format(datum['diferença'],'+.2f'),'.',',')+'   |   r '+datum['resíduo']")
    right = (regua+previsto+visto+rot).properties(width=364,height=180,title="□ E esperado      ● O observado      O − E em mensagens")
    filtros = alt.param(name="cenario", value="S0 · futura",
        bind=alt.binding_radio(options=["S0 · futura","S1 · excluída","S2 · candidata"],labels=["S0 · Manter","S1 · Retirar","S2 · Testar alternativa"],name="Referência  "))
    recorte = pd.DataFrame([r for r in d.atlas["edges"] if r["window"]=="C" and r["sender"]=="legal"
        and r["channel"]=="comms_huddle" and r["classe"] in ("S0 · futura","S1 · excluída","S2 · candidata")])
    assert len(recorte)==30 and recorte.source.nunique()==10 and recorte.groupby("classe").source.nunique().eq(10).all()
    recorte["Alvo"] = recorte.destino.map({"legal":"Jurídico","":"Sem alvo","intern":"Estagiário Geral","social_media":"Redes Sociais"})
    recorte = recorte[["Alvo","classe","source","pointer"]]
    horas = {m["message_id"]:m["timestamp"][11:16] for m in d.original["rounds"][21]["communications"]}
    recorte["Hora"] = recorte.source.map(horas)
    eixo = alt.Chart(recorte).transform_filter(alt.datum.classe==filtros).mark_circle(size=155,opacity=1).encode(
        color=alt.condition(alt.datum.Hora=="17:19",alt.value("#a46a11"),alt.value(verde)),
        y=alt.Y("Hora:N",title="Envio pelo Jurídico"),x=alt.X("Alvo:N",title=None,axis=alt.Axis(orient="top",labelAngle=0),
        scale=alt.Scale(domain=["Jurídico","Sem alvo","Estagiário Geral","Redes Sociais"])),
        tooltip=["source:N","classe:N","Alvo:N","pointer:N"]
    ).properties(width=600,height=245,title="Quem escreveu a mensagem indicada como anterior?   ·   5 de junho").add_params(filtros)
    def estilo(v):
        return v.configure(background="#fffdf7",font="DejaVu Sans").configure_view(stroke=None).configure_axis(
            labelFontSize=12,titleFontSize=13,gridColor="#dfe6e2").configure_title(fontSize=14,anchor="start",color=tinta)
    return estilo(alt.hconcat(left,right,spacing=25).add_params(canal)), estilo(eixo)
