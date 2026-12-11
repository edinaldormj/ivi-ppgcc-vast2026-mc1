"""Protótipos do gate A. Entradas derivadas, somente leitura."""
import hashlib
import json
import math
from pathlib import Path

import altair as alt
import pandas as pd


THEMES = {
    "caderno": dict(ink="#182D3D", accent="#155873", warning="#824900", paper="#FFFFFF",
                    font="sans-serif", grid="#DBE2E5", muted="#475965"),
    "parecer": dict(ink="#302941", accent="#553D74", warning="#804000", paper="#FFFCF5",
                    font="serif", grid="#DED9CF", muted="#574F60"),
}
BASE = "W3-F / d42868aa3f9b2f05910f00408d00fce3fcd3c245"
AGENTS = ["intern", "judge", "legal", "platform_trust", "pr", "pr_intern", "social_media"]
EPISODE = "2046-06-05T17"
DAY = "2046-06-05"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(root):
    for line in (root / "manifesto.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        if digest(root / name.lstrip("*")) != expected:
            raise ValueError(f"Hash divergente em {name}")


def get_csv(root, name):
    return pd.read_csv(root / "Atlas" / (name + ".csv"), keep_default_na=False)


def historical_spec(root, name):
    html = (root / "Atlas" / name).read_text()
    return json.JSONDecoder().raw_decode(html.split("var spec = ", 1)[1])[0]


def domain(root, t):
    sets = historical_spec(root, "A_V01.html")["datasets"].values()
    edges = pd.DataFrame(max((v for v in sets if "relation" in v[0]), key=len))
    nodes = pd.DataFrame(next(v for v in sets if "node" in v[0]))
    left = nodes.query("kind=='Emissor'").node.tolist()
    right = [n for n in nodes.node if n not in left + ["TenantThread", "CivicLoom"]]
    coords = {n: (1, i) for i, n in enumerate(left)}
    coords.update({n: (6, i) for i, n in enumerate(right)})
    coords.update(TenantThread=(3.4, 3), CivicLoom=(8.1, coords["HarborCrest"][1]))
    for col, name in [("node", nodes), ("source", edges), ("target", edges)]:
        name[col + "_x"] = name[col].map(lambda n: coords[n][0])
        name[col + "_y"] = name[col].map(lambda n: coords[n][1])
    x = alt.Scale(domain=[0, 9.2])
    y = alt.Scale(domain=[-0.5, 6.7])
    lines = alt.Chart(edges).mark_rule(color=t["muted"], opacity=.62).encode(
        x=alt.X("source_x:Q", scale=x, axis=None), x2="target_x:Q",
        y=alt.Y("source_y:Q", scale=y, axis=None), y2="target_y:Q",
        tooltip=["source", "relation", "target", "pointer"])
    labels = alt.Chart(nodes).encode(x=alt.X("node_x:Q", scale=x, axis=None),
        y=alt.Y("node_y:Q", scale=y, axis=None), tooltip=["node", "kind", "detail"])
    marks = labels.mark_point(size=95, filled=True, color=t["accent"]).encode(
        shape=alt.Shape("kind:N", legend=None))
    txt = labels.mark_text(dy=-12, fontWeight="bold").encode(text="node")
    edge_tags = edges[~edges.source.isin(left)].copy()
    edge_tags["mid_x"] = (edge_tags.source_x + 2 * edge_tags.target_x) / 3
    edge_tags["mid_y"] = (edge_tags.source_y + 2 * edge_tags.target_y) / 3
    rel = alt.Chart(edge_tags).mark_text(dy=-6,fontSize=10,color=t["muted"]).encode(
        x=alt.X("mid_x:Q",scale=x,axis=None),y=alt.Y("mid_y:Q",scale=y,axis=None),text="relation:N")
    return [(lines + rel + marks + txt).properties(width=710, height=235)], [
        ("Entidades e papéis", nodes[["node", "kind", "detail"]]),
        ("Relações conceituais e origem", edges[["source", "relation", "target", "pointer"]])]


def anatomy(root, t):
    data = get_csv(root, "A_V02_campos")
    sample = data[data.path.isin(["/declared_action", "/responding_to", "/recipients",
                                  "/internal_state", "/environment_context/market_snapshot/stock_price"])].copy()
    sample["campo"] = sample.path.str.split("/").str[-1]
    counts = sample.melt(id_vars=["campo", "parents"], value_vars=["nulls", "empty", "missing"],
                         var_name="estado", value_name="n")
    counts["estado"] = counts.estado.map(dict(nulls="Nulo", empty="Lista vazia", missing="Chave ausente"))
    counts["fracao"] = counts.n / counts.parents
    counts["legenda"] = counts.n.astype(str) + " / " + counts.parents.astype(str)
    chart = alt.Chart(counts).mark_bar(color=t["accent"]).encode(
        x=alt.X("fracao:Q", title="Fração dos objetos-pai", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%")),
        y=alt.Y("campo:N", title=None), tooltip=["campo", "estado", "n", "parents"])
    value = alt.Chart(counts).mark_text(align="left", dx=3).encode(
        x="fracao:Q", y="campo:N", text="legenda")
    panel = (chart + value).properties(width=185, height=125).facet(column=alt.Column("estado:N", title=None))
    return [panel], [("Árvore dos campos por unidade · caminho a partir do objeto-pai",
                      data[["table", "path", "types", "parents", "nulls", "empty", "missing"]])]


def event_sources(root, events):
    """Recupera o valor original espelhado no congelamento, com checagem canônica."""
    records = json.loads((root / "ledger/ledger_records.json").read_text())
    rails = get_csv(root,"B_raias")
    context = get_csv(root,"D_contexto")
    bodies = {}
    for r in rails[~rails.id.str.startswith("EV-")].itertuples():
        bodies.setdefault(r.pointer,[]).append(("Atlas/B_raias.csv",r.title))
    for r in context.itertuples():
        bodies.setdefault(r.item_pointer,[]).append(("Atlas/D_contexto.csv",r.raw))
    rows = []
    for e in events.itertuples():
        exact = [r for r in records if r.get("record_id")==e.record_id and
                 r.get("pointer")==e.pointer and r.get("value_sha256")==e.field_sha256]
        values = [("ledger/ledger_records.json",r.get("excerpt","")) for r in exact]
        values.extend(bodies.get(e.pointer,[]))
        for file, value in values:
            encoded = json.dumps(value,ensure_ascii=False,separators=(",",":")).encode("utf-8")
            if hashlib.sha256(encoded).hexdigest()==e.field_sha256:
                rows.append(dict(id=e.id,fonte=file,pointer=e.pointer,valor=value,sha256=e.field_sha256,
                                 id_no_ledger="sim" if exact else "somente no catálogo"))
                break
        else:
            raise ValueError(f"Origem não recuperada: {e.id}")
    return pd.DataFrame(rows)


def chronology(root, t):
    d = get_csv(root, "B_eventos")
    common = alt.Chart(d).mark_point(size=75, filled=True, color=t["accent"]).encode(
        x=alt.X("timestamp:T", title="Calendário do cenário", axis=alt.Axis(format="%d/%m")),
        y=alt.Y("precision:N", title=None), shape=alt.Shape("precision:N", legend=None),
        tooltip=["id", "hour", "timestamp", "precision", "title", "pointer"])
    sample = d[d.id.isin(["EV-11","EV-17","EV-20","EV-21","EV-22","EV-25","EV-26","EV-27"])].copy()
    names = ["Pista anônima","Reportagem","Ordem de Legal","Conta de Legal","Social-Manager","Marco formal","Relato do marco","Relato do escrito"]
    sample["marco"] = sample.timestamp.str[11:16] + "  ·  " + sample.id.map(dict(zip(
        ["EV-11","EV-17","EV-20","EV-21","EV-22","EV-25","EV-26","EV-27"],names)))
    detail = alt.Chart(sample).mark_point(size=105, filled=True, color=t["accent"]).encode(
        x=alt.X("timestamp:T", title="Hora registrada em 05/06", axis=alt.Axis(format="%H:%M")),
        y=alt.Y("marco:N", title=None, sort=sample.marco.tolist(),axis=alt.Axis(labelLimit=0)), shape=alt.Shape("precision:N", title="Precisão"),
        tooltip=["id", "title", "hour", "timestamp", "record_id", "pointer"])
    return [common.properties(width=550, height=56, title="Marcos selecionados pelo W3 no calendário geral"),
            detail.properties(width=520, height=215, title="Do primeiro sinal ao relato retrospectivo")], [
                ("Catálogo de marcos · ordem de registro", d), ("Origem recuperada · SHA-256 canônico",event_sources(root,d))]


def model_rows(root):
    d = get_csv(root, "C_modelos").query("field=='channel' and category=='side_huddle'").copy()
    b = d.query("window=='B'").iloc[0]
    rows = []
    for model, field, n in [("Independência","E_ind",b.N_period), ("Referência A","E_A",b.N_period),
                            ("Ajuste por agente","E_adjusted",b.coverage)]:
        e = float(b[field])
        if n != b.N_period:
            raise ValueError("O integral incompatível com a cobertura do modelo")
        rows.append(dict(modelo=model, O=b.O, E=e, r=(b.O-e)/math.sqrt(e) if e>0 else None,
                         universo=b.N, janela=b.N_period, cobertura=n, campo=field))
    return d, pd.DataFrame(rows)


def activity(root, t):
    d, models = model_rows(root)
    obs = alt.Chart(d).mark_bar(color=t["accent"]).encode(x=alt.X("O:Q", title="Mensagens no canal"),
        y=alt.Y("window:N", title="Janela"), tooltip=["window","O","N_period","p_period"])
    marks = alt.Chart(models.melt(id_vars=["modelo"], value_vars=["O","E"], var_name="medida",
                                  value_name="mensagens")).mark_point(size=120, filled=True).encode(
        x=alt.X("mensagens:Q", scale=alt.Scale(zero=True), title="Mensagens · janela B"),
        y=alt.Y("modelo:N", title=None), shape=alt.Shape("medida:N",scale=alt.Scale(domain=["O","E"],range=["square","circle"]),title="Medida"),
        color=alt.Color("medida:N",title="Medida",scale=alt.Scale(domain=["O","E"],range=[t["ink"],t["accent"]])))
    bound = math.ceil(models.r.abs().max())
    res = alt.Chart(models).mark_point(size=85, color=t["ink"], filled=True).encode(
        x=alt.X("r:Q",title="Resíduo padronizado",scale=alt.Scale(domain=[-bound,bound])),
        y=alt.Y("modelo:N",title=None), tooltip=["O","E","r","cobertura"])
    zero = alt.Chart(pd.DataFrame({"zero":[0]})).mark_rule(color=t["muted"],strokeDash=[3,3]).encode(x="zero:Q")
    adj = pd.DataFrame(json.loads((root / "ajuste_canal.json").read_text())).drop(columns="groups")
    return [obs.properties(width=335,height=100,title="Atividade em side_huddle"),
            alt.hconcat(marks.properties(width=240,height=100), (zero+res).properties(width=200,height=100))], [
        ("Contagem e proporção dentro da janela",d[["window","O","N_period","p_period","N"]]),
        ("Expectativas para o mesmo O em B",models),
        ("Legal · ajuste por canal · O e E no universo coberto",adj[["window","N","N_covered","O","E","residual"]])]


def lanes(root, t):
    d = get_csv(root, "B_raias")
    episode = d
    # Cada linha é uma marca com função própria. Um marco editorial pode citar a mesma mensagem.
    comm = episode[episode.kind.isin(["Comunicação interna","Post público"]) & ~episode.id.str.startswith("EV-")]
    events = episode[episode.id.str.startswith("EV-") | episode.kind.isin(
        ["agents_unavailable","critical_deadlines","social_manager_alerts","media_events"])]
    visible = pd.concat([comm, events]).copy()
    visible["camada"] = visible.kind.where(visible.kind.isin(["Comunicação interna","Post público"]), "Marco ou contexto")
    visible["dia_critico"] = visible.timestamp.str.startswith(DAY)
    visible["episodio"] = visible.dia_critico & visible.timestamp.ge(EPISODE)
    period = alt.param(name="periodo",value="Episódio",bind=alt.binding_select(
        options=["Geral","Dia crítico","Episódio"],name="Período "))
    chart = alt.Chart(visible).add_params(period).transform_filter(
        "periodo == 'Geral' || (periodo == 'Dia crítico' && datum.dia_critico) || (periodo == 'Episódio' && datum.episodio)"
    ).mark_point(size=74, opacity=.8).encode(
        x=alt.X("timestamp:T", title="Calendário e hora do registro ou rodada",axis=alt.Axis(tickCount=7,labelExpr="periodo == 'Geral' ? timeFormat(datum.value, '%d/%m') : timeFormat(datum.value, '%H:%M')")),
        y=alt.Y("actor:N",scale=alt.Scale(domain=AGENTS+["Contexto"]),title="Raia"),
        shape=alt.Shape("camada:N",title="Marca",legend=alt.Legend(orient="bottom",labelLimit=180)),
        color=alt.Color("camada:N",title="Marca",scale=alt.Scale(range=[t["muted"],t["warning"],t["accent"]]),legend=alt.Legend(orient="bottom",labelLimit=180)),
        tooltip=["id","kind","title","timestamp","precision","pointer"])
    return [chart.properties(width=525,height=225)], [("Catálogo geral das marcas · todos os períodos",visible[
        ["id","actor","kind","hour","timestamp","precision","channel","title","pointer","field_sha256"]])]


def network(root, t):
    d = get_csv(root, "A_V06_relacoes").query("window=='C' and channel=='comms_huddle' and sender=='legal'").copy()
    panels = []
    order = AGENTS + ["ALL"]
    for scenario in ["todos","S0","S1","S2"]:
        sub = d[d.scenario.eq(scenario) & d.status.isin(
            ["destinatario","bruto_anterior","bruto_futuro","candidata_nao_validada"])]
        edges = sub.groupby(["sender","target","status"]).size().rename("peso").reset_index()
        for col in ("sender","target","status"):
            edges[col] = edges[col].astype(str)
        # Um nó com o mesmo nome nas duas colunas representa o mesmo papel.
        edges["y1"] = edges.sender.map(order.index)
        edges["y2"] = edges.target.map(order.index)
        edges["origem"], edges["alvo"] = 0, 1
        base = pd.DataFrame([dict(x=x,y=y,role=role) for x in [0,1] for y,role in enumerate(order)])
        xs = alt.Scale(domain=[-.18,1.18]); ys = alt.Scale(domain=[-.5,7.5],reverse=True)
        nodes = alt.Chart(base).mark_point(size=26,color=t["muted"]).encode(
            x=alt.X("x:Q",axis=None,scale=xs),y=alt.Y("y:Q",axis=None,scale=ys),tooltip=["role"])
        lines = alt.Chart(edges).mark_rule(color=t["warning"] if scenario=="S2" else t["accent"],
            strokeDash=[4,3] if scenario=="S2" else [1,0]).encode(
            x=alt.X("origem:Q",scale=xs,axis=None),x2="alvo:Q",y=alt.Y("y1:Q",scale=ys,axis=None),y2="y2:Q",
            size=alt.Size("peso:Q",scale=alt.Scale(domain=[0,10],range=[0,5]),legend=None),
            tooltip=["sender:N","target:N","status:N","peso:Q"])
        labels = alt.Chart(base.query("x==1")).mark_text(dx=5,align="left",fontSize=9).encode(
            x=alt.X("x:Q",scale=xs,axis=None),y=alt.Y("y:Q",scale=ys,axis=None),text="role:N")
        title = {"todos":"Destinatário","S0":"S0 · bruto","S1":"S1 · anterior","S2":"S2 · candidato"}[scenario]
        panels.append((lines+nodes+labels).properties(width=115,height=190,title=title))
    return [alt.hconcat(*panels,spacing=40)], [("Uma linha por referência e cenário, inclusive exclusões",d)]


def context(root, t):
    q = get_csv(root,"V07_qualidade")
    d = get_csv(root,"D_contexto")
    q["preco"] = pd.to_numeric(q.preco_original.str.lstrip("$"),errors="coerce")
    q["estado"] = q.nota.map(lambda n: n if n in ["ausente","presente"] else "conflito de extração")
    x = alt.X("indice:O",title="Índice da rodada · espaçamento ordinal",axis=alt.Axis(labelAngle=0))
    price = alt.Chart(q[q.preco.notna()]).mark_point(filled=True,size=74).encode(
        x=x,y=alt.Y("preco:Q",title="Preço bruto ($)"),shape=alt.Shape("estado:N",title="Qualidade",scale=alt.Scale(domain=["presente","conflito de extração"],range=["circle","diamond"]),legend=alt.Legend(orient="bottom",labelLimit=220)),
        color=alt.Color("estado:N",title="Qualidade",scale=alt.Scale(domain=["presente","conflito de extração"],
            range=[t["accent"],t["warning"]]),legend=alt.Legend(orient="bottom",labelLimit=220)),tooltip=["hora","preco_original","nota","pointer"])
    missing = alt.Chart(q[q.preco.isna()]).mark_text(text="×",fontSize=18,color=t["warning"]).encode(
        x=x,tooltip=["hora","nota","pointer"])
    items = d[d.field.isin(["news","social_manager_alerts","critical_deadlines","media_events"])].copy()
    groups = items.drop_duplicates(["hour","field"]).copy()
    groups["indice"] = groups.hour.map(q.set_index("hora").indice)
    groups["itens"] = pd.to_numeric(groups.n)
    groups["trilha"] = groups.field.map(dict(news="Notícias",social_manager_alerts="Alertas",
                                             critical_deadlines="Prazos",media_events="Imprensa"))
    tile = alt.Chart(groups).mark_text(fontSize=13,fontWeight="bold",color=t["accent"]).encode(
        x=x,y=alt.Y("trilha:N",title=None),text="itens:Q",tooltip=["field","hour","n","state","pointer"])
    sentiment = d[d.field.eq("sentiment")].copy()
    sentiment["indice"] = sentiment.hour.map(q.set_index("hora").indice)
    sent = alt.Chart(sentiment).mark_point(filled=True,color=t["accent"]).encode(
        x=x,y=alt.Y("raw:N",title="Sentimento de mercado"),tooltip=["hour","raw","pointer"])
    return [alt.vconcat(price.properties(width=550,height=105),missing.properties(width=550,height=20,
        title="× campo sem preço"),tile.properties(width=550,height=75,title="Itens registrados por rodada"),
        sent.properties(width=550,height=100)).resolve_scale(x="shared")], [
        ("Preço e qualidade · string original e justificativa",q),
        ("Contexto, sentimento de mercado e itens de lista",d)]


VIEWS = [domain, anatomy, chronology, activity, lanes, network, context]
