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
    dados["fração"] = dados.O / dados.N_janela
    dados["distância"] = dados.r.map(lambda x: "indefinido" if pd.isna(x) else
                                   "0,00" if abs(x)<0.005 else f"{x:+.2f}".replace(".",","))
    canal = alt.param(name="canal", value="Canal paralelo",
                      bind=alt.binding_select(options=list(canais.values()),name="Canal  "))
    escolha = alt.selection_point(fields=["janela"], value=[{"janela":"B"}],
                                  on="click", clear=False, toggle=False, name="periodo")
    serie = alt.Chart(dados[dados.modelo=="Independência"]).transform_filter(alt.datum.canal==canal)
    left = serie.mark_bar(size=35).encode(
        x=alt.X("janela:N",title="Clique em uma janela"),
        y=alt.Y("fração:Q",axis=alt.Axis(format=".0%"),title="Parcela das mensagens"),
        color=alt.condition(escolha,alt.value(verde),alt.value("#8dabbc")),
        tooltip=["canal:N","janela:N","O:Q","N_janela:Q",alt.Tooltip("fração:Q",format=".2%")]
    ).properties(width=216,height=180,title="Frequência por janela").add_params(escolha)
    direita = alt.Chart(dados).transform_filter(alt.datum.canal==canal).transform_filter(escolha)
    direita = direita.encode(y=alt.Y("modelo:N",title=None,sort=["Independência","Referência A","Ajuste por agente"]),
        tooltip=["janela:N","modelo:N","O:Q",alt.Tooltip("E:Q",format=".3f"),"distância:N","N_coberto:Q"])
    regua = direita.mark_rule(strokeWidth=3,color="#94aaad").encode(x=alt.X("E:Q",title="Mensagens",scale=alt.Scale(zero=True)),x2="O:Q")
    previsto = direita.mark_point(shape="square",size=160,color=azul,strokeWidth=2).encode(x="E:Q")
    visto = direita.mark_point(filled=True,color=verde,size=70).encode(x="O:Q")
    rot = direita.mark_text(dy=-18,fontSize=13,color=tinta).encode(x=alt.value(155),
        text=alt.Text("rotulo:N")).transform_calculate(rotulo="'O '+datum.O+'     E '+replace(format(datum.E,'.2f'),'.',',')+'     r '+datum['distância']")
    right = (regua+previsto+visto+rot).properties(width=310,height=180,title="Quadrado = esperado    •    ponto = observado")
    filtros = alt.param(name="cenario", value="S0 · futura",
        bind=alt.binding_radio(options=["S0 · futura","S1 · excluída","S2 · candidata"],name="Cenário  "))
    recorte = pd.DataFrame([r for r in d.atlas["edges"] if r["window"]=="C" and r["sender"]=="legal"
        and r["channel"]=="comms_huddle" and r["classe"] in ("S0 · futura","S1 · excluída","S2 · candidata")])
    assert len(recorte)==30 and recorte.source.nunique()==10 and recorte.groupby("classe").source.nunique().eq(10).all()
    recorte["Alvo"] = recorte.destino.map({"legal":"Legal","":"Sem alvo","intern":"Estagiário geral","social_media":"Mídias sociais"})
    recorte = recorte[["Alvo","classe","source","pointer"]]
    eixo = alt.Chart(recorte).transform_filter(alt.datum.classe==filtros).mark_circle(size=155,color=verde).encode(
        y=alt.Y("source:N",title="Mensagem de Legal"),x=alt.X("Alvo:N",title=None,axis=alt.Axis(orient="top",labelAngle=0),
        scale=alt.Scale(domain=["Legal","Sem alvo","Estagiário geral","Mídias sociais"])),
        tooltip=["source:N","classe:N","Alvo:N","pointer:N"]
    ).properties(width=520,height=245,title="Mesmos dez registros em C   /   canal da equipe").add_params(filtros)
    def estilo(v):
        return v.configure(background="#fffdf7",font="Arial").configure_view(stroke=None).configure_axis(
            labelFontSize=12,titleFontSize=13,gridColor="#dfe6e2").configure_title(fontSize=14,anchor="start",color=tinta)
    return estilo(alt.hconcat(left,right,spacing=25).add_params(canal)), estilo(eixo)
