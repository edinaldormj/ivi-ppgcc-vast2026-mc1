"use strict";
(async function () {
  const data = window.CADERNO;
  const page = location.pathname.split("/").pop().split(".")[0];
  const controls = document.getElementById("controle");
  const query = document.getElementById("consulta");
  const proof = document.getElementById("prova");
  const roles = ["intern","judge","legal","platform_trust","pr","pr_intern","social_media"];
  const channels = Array.from(new Set(data.edges.map(r => r.channel))).sort();
  const glossary={intern:"Estágio",judge:"Supervisão",legal:"Jurídico",platform_trust:"Confiança da plataforma",pr:"Relações públicas",
    pr_intern:"Estágio em RP",social_media:"Mídias sociais",anonymous_post:"Publicação anônima",comms_huddle:"Grupo de comunicação",
    official_post:"Publicação oficial",one_on_one_chat:"Conversa individual",personal_post:"Publicação pessoal",side_huddle:"Grupo paralelo"};
  const relations = ["S1 · anterior","S0 · anterior","S0 · futura","S2 · anterior","S2 · candidata","Destinatário","Menção · S0","Ausência · S0","S1 · excluída"];
  const periods = ["Geral","Dia crítico","Episódio","A","B","C","D"];
  const url = new URL(location.href);
  const options = {periodo:periods, agente:["Todos"].concat(roles), canal:["Todos"].concat(channels), classe:relations};
  const state = {};
  Object.keys(options).forEach(k => {
    const value=url.searchParams.get(k);
    state[k]=options[k].includes(value) ? value : options[k][0];
  });
  function node(parent, tag, text, cls) {
    const e=document.createElement(tag);
    if(text!==undefined) e.textContent=text;
    if(cls) e.className=cls;
    parent.appendChild(e);
    return e;
  }
  function button(parent, text, fn) {
    const b=node(parent,"button",text); b.type="button"; b.onclick=fn; return b;
  }
  function href(dest, values) {
    const link=new URL(dest,location.href);
    link.search="";
    Object.keys(values).forEach(k=>{if(values[k]!==options[k][0]) link.searchParams.set(k,values[k]);});
    return link.href;
  }
  function go(values) { location.assign(href(location.href,values)); }
  function win(t) {
    if(!t) return "";
    if(t.slice(0,10)<"2046-06-05") return "A";
    if(t.slice(11,16)<"17:00") return "B";
    return t.slice(11,16)<"18:00" ? "C" : "D";
  }
  function period(w) {
    if(state.periodo==="Geral") return true;
    if(state.periodo==="Dia crítico") return ["B","C","D"].includes(w);
    if(state.periodo==="Episódio") return ["C","D"].includes(w);
    return w===state.periodo;
  }
  function party(r) {
    return (state.agente==="Todos" || (r.actor||r.sender)===state.agente) &&
      (state.canal==="Todos" || r.channel===state.canal);
  }
  const active=["V03","V04","V05","V06","V07"].includes(page);
  const individual=["V03","V05","V06"].includes(page);
  const descriptions={
    V03:"Recorte dos marcos por hora registrada. Rodadas são contexto temporal e conservam o filtro de tempo. Os exemplos documentais abaixo têm recorte próprio.",
    V04:"O tempo seleciona rodadas e janelas inteiras. Os modelos usam seus denominadores W3-F. Agente e canal ficam guardados para a navegação. A figura de sensibilidade de side_huddle conserva a janela B. A ficha de Legal usa um ajuste distinto, por canal.",
    V05:"Cada célula reúne marcas da mesma raia e rodada. O número abre todos os membros, inclusive marcas editoriais coincidentes. Um filtro de canal seleciona itens com canal conhecido.",
    V06:"A matriz e o grafo usam a mesma classe de relação. Selecione um peso ou uma célula para ver os registros que o compõem.",
    V07:"O recorte temporal seleciona rodadas. Preço, listas e lacunas pertencem ao contexto da rodada. Agente e canal ficam guardados para a navegação."
  };
  node(controls,"h2","Recorte de exploração");
  const form=node(controls,"div",undefined,"filtros");
  const labels={periodo:"Período",agente:"Agente de origem",canal:"Canal",classe:"Relação"};
  Object.keys(options).forEach(k=>{
    const label=node(form,"label",labels[k]);
    const select=node(label,"select");
    select.id=k;
    for(const v of options[k]) { const o=node(select,"option",glossary[v]?glossary[v]+" ("+v+")":v);o.value=v; }
    select.value=state[k];
    select.disabled= k==="periodo" ? !active : k==="classe" ? page!=="V06" : !individual;
    select.onchange=()=>go(Object.assign({},state,{[k]:select.value}));
  });
  button(form,"Limpar filtros",()=>go({})).id="reset";
  node(controls,"p",descriptions[page]||"Página de referência. As escolhas acompanham os links para as vistas aplicáveis.","meta");
  node(controls,"p","Período "+state.periodo+" · agente "+state.agente+" · canal "+state.canal+" · relação "+state.classe,"resumo");
  document.querySelectorAll('a[href]').forEach(a=>{
    const h=a.getAttribute("href");
    if (/^(index|V\d\d|Q\d)\.html(?:#|$)/.test(h)) a.href=href(h,state);
  });
  const names={id:"Identificador",key:"Chave no corpus",value:"Valor original",sha:"SHA-256 do campo",reading:"Leitura",limit:"Limite",
    pointer:"JSON Pointer",item_pointer:"Pointer do item",source:"Mensagem de origem",target:"Destino bruto",raw_target:"Valor de referência no catálogo",
    target_id:"ID do alvo",sender:"Origem",channel:"Canal",scenario:"Cenário",window:"Janela",status:"Estado bruto",classe:"Classe",
    destino:"Destino exibido",field_sha256:"SHA-256 do campo",title:"Texto do catálogo",original:"Valor original",actor:"Agente",kind:"Tipo",
    hour:"Hora da rodada",timestamp:"Hora associada ao item",precision:"Precisão temporal",raw:"Valor bruto",field:"Campo",state:"Estado",
    N:"Denominador",O:"Observado",E:"Esperado",r:"Resíduo",N_janela:"Mensagens na janela",N_coberto:"Mensagens cobertas",query:"Consulta"};
  function fields(parent,r) {
    const dl=node(parent,"dl");
    Object.keys(r).filter(k=>!k.startsWith("_") && r[k]!==undefined && r[k]!=="" && typeof r[k]!=="object").forEach(k=>{
      node(dl,"dt",names[k]||k);node(dl,"dd",String(r[k]));
    });
  }
  function detail(title,rows,recipe) {
    proof.textContent="";
    const h=node(proof,"h2",title); h.tabIndex=-1;
    node(proof,"p",recipe);
    node(proof,"p","Fonte W3-F · MC1_final_00.json · SHA-256 do arquivo "+data.source,"meta");
    if(!rows.length) node(proof,"p","Nenhum membro neste recorte. Limpe os filtros para recuperar a visão geral.");
    for(const [i,r] of rows.entries()){
      const d=node(proof,"details"); d.open=rows.length===1;
      node(d,"summary",(i+1)+" · "+(r.key||r.id||r.source||r.category||r.field||"Registro")+" · "+(r.classe||r.kind||r.pointer||"Detalhe"));
      fields(d,r);
    }
    h.focus(); proof.scrollIntoView({block:"start"});
  }
  if(["V03","V05","V06","Q1","Q3"].includes(page)){
    const section=node(query,"section");node(section,"h3","Evidências de referência");
    const group=node(section,"div",undefined,"atalhos");
    for(const r of data.cases) button(group,r.id,()=>detail(r.id,[r],
      r.id==="AM-06"?"Uma ação declarada entre 100 presenças de participantes. Invariante a S0/S1/S2.":
      r.id==="AM-02"?"Um campo responding_to entre 912 mensagens. O ID bruto aponta para o futuro em S0, fica excluído em S1 e admite candidato em S2.":
      "Um campo de conteúdo entre 912 mensagens. Invariante a S0/S1/S2."));
  }
  if(page==="V03"){
    const words=node(query,"p",undefined,"relogios");
    for(const entry of [["rodada","■ Rodada · hora do contexto"],["registro","● Registro · hora da mensagem"],["alegado","◇ Alegação · hora citada no texto"]])node(words,"span",entry[1],entry[0]);
    const line=node(query,"div",undefined,"atalhos");
    for(const r of data.cases.filter(x=>x.id.startsWith("R22"))) button(line,
      "■ 18h · ● "+r.reading.slice(-5)+(r.id.endsWith("041")?" · escrito esperado":" · ◇ 18h32"),()=>detail(r.id,[r],"Um relato da rodada 22 entre 912 mensagens. Cenários de aresta não alteram o conteúdo."));
  }
  const lanes=data.rails.filter(r=>period(win(r.hour)) && party(r));
  if(page==="V03"){
    const events=lanes.filter(r=>r.id.startsWith("EV-"));
    button(query,"Consultar "+events.length+" marcos deste recorte",()=>detail("Marcos do recorte",events,"B_eventos.csv · "+events.length+" de 27 marcos, selecionados por período, agente e canal. Cada ficha conserva ponteiro e SHA-256 do valor original."));
  }
  const drawn=lanes.filter(r=>!["Estado interno","Ação declarada","external_actor_actions"].includes(r.kind));
  function grid(parent,columns,rows,lookup,cellLabel,action){
    const scroll=node(parent,"div",undefined,"matriz");
    const table=node(scroll,"table");
    const head=node(table,"thead");const tr=node(head,"tr");node(tr,"th","Origem");
    columns.forEach(c=>node(tr,"th",c));
    const body=node(table,"tbody");
    for(const row of rows){
      const line=node(body,"tr");node(line,"th",row);
      for(const col of columns){
        const cell=node(line,"td"), members=lookup(row,col);
        const b=button(cell,String(members.length),()=>action(row,col,members));
        b.setAttribute("aria-label",cellLabel(row,col,members));if(!members.length)b.className="zero";
      }
    }
  }
  if(page==="V05"){
    node(query,"h2","Raias por rodada");
    node(query,"p",drawn.length+" marcas no recorte. Estados internos, ações declaradas e ações de atores externos estão no catálogo complementar abaixo. Os totais das células contam marcas.");
    const hours=Array.from(new Set(drawn.map(r=>r.hour))).sort();
    const rounds=Array.from(new Set(data.rails.map(r=>r.hour))).sort();
    const cols=hours.map(h=>"R"+rounds.indexOf(h));
    grid(query,cols,Array.from(new Set(drawn.map(r=>r.actor))).sort(),
      (a,c)=>drawn.filter(r=>r.actor===a&&r.hour===hours[cols.indexOf(c)]),
      (a,c,m)=>a+" · "+c+" · "+m.length+" marcas",
      (a,c,m)=>detail(a+" · "+c,m,"B_raias.csv · interseção de rodada, agente e canal ativos. "+m.length+" de "+drawn.length+" marcas no recorte. Cenário temporal observado."));
    button(query,"Abrir catálogo do recorte ("+lanes.length+")",()=>detail("Catálogo da raia",lanes,"B_raias.csv · "+lanes.length+" de 1.100 entradas, incluindo as camadas complementares."));
  }
  const selected=data.edges.filter(r=>r.classe===state.classe && period(r.window) && party(r));
  function pair(a,b){return selected.filter(r=>r.sender===a&&r.destino===b);}
  function showPair(a,b,m){detail(a+" → "+b,m,"A_V06_relacoes.csv · classe "+state.classe+" · "+m.length+" de "+selected.length+" referências selecionadas. Cada membro conta uma vez. Zero é definido para este par.");}
  if(page==="V06"){
    button(query,"Exemplo guiado · Legal / janela C / futura",()=>go({periodo:"C",agente:"legal",canal:"comms_huddle",classe:"S0 · futura"})).id="guiado";
    const legend=node(query,"div",undefined,"legenda");
    [["anterior","Anterior · contínua"],["futura","Futura S0 · traços longos"],["candidata","Candidata S2 · pontilhada"]].forEach(p=>node(legend,"span",p[1],p[0]));
    node(query,"h3",state.classe+" · "+selected.length+" registros");
    if(["Menção · S0","Ausência · S0","S1 · excluída"].includes(state.classe)){
      node(query,"p","Matriz sem células. Esta classe não define alvo. Consulte os valores brutos e os motivos da classificação.");
      button(query,"Examinar registros sem destino",()=>detail(state.classe,selected,"A_V06_relacoes.csv · "+selected.length+" registros no recorte. Menção sem ID, campo ausente e exclusão temporal são classes distintas."));
    }else{
      node(query,"p","Selecione o peso para abrir os membros. ALL é um destinatário coletivo. A diagonal inclui destinatários que coincidem com o emissor.");
      grid(query,roles.concat("ALL"),state.agente==="Todos"?roles:[state.agente],pair,(a,b,m)=>a+" → "+b+" · "+m.length,showPair);
    }
  }
  const isEvent=r=>r.id && r.id.startsWith("EV-");
  const rById=new Map(data.rails.filter(r=>isEvent(r)).map(r=>[r.id,r]));
  function filterDataset(rows){
    return rows.filter(r=>{
      if(page==="V06" && r.window) return period(r.window);
      if(!active || page==="V06") return true;
      if(r.hour || r.hora){
        if(!period(win(r.hour||r.hora)))return false;
        if(page==="V03" && isEvent(r))return party(rById.get(r.id)||r);
        if(page==="V05" && r.actor) return state.agente==="Todos"||state.agente===r.actor;
      }
      if(page==="V04" && periods.slice(3).includes(r.window||r.janela))return period(r.window||r.janela);
      return true;
    });
  }
  function selectedMark(r){
    if(page==="V06" && r.sender && r.destino){showPair(r.sender,r.destino,pair(r.sender,r.destino));return;}
    if(r.id && rById.has(r.id)){
      detail(r.id,[rById.get(r.id)],"Marco selecionado entre 27 eventos editoriais. Consulte valor original e precisão do relógio. Conteúdo independente do cenário de arestas.");return;
    }
    if(page==="V05" && r.hour && r.actor){
      const m=lanes.filter(x=>x.hour===r.hour&&x.actor===r.actor&&!isEvent(x)&&["Comunicação interna","Post público"].includes(x.kind));
      detail("Mensagens únicas",m,"IDs de mensagem por rodada, agente e canal · "+m.length+" de 912 mensagens.");return;
    }
    if(page==="V07" || (page==="V03" && r.hora)){
      const hour=r.hour||r.hora;
      const m=data.context.filter(x=>x.hour===hour&&(!r.field||x.field===r.field));
      detail("Contexto da rodada",[r].concat(m),"D_contexto.csv e V07_qualidade.csv · seleção por hora e, quando presente, campo. Universo de 23 rodadas. Preços em dólares brutos.");return;
    }
    if(page==="V04"){
      // O painel fixo O/E usa a mesma célula por três referências e duas marcas por modelo.
      if(r.modelo && !r.categoria && !r.category){
        const ref=data.models.find(v=>v.window==="B" && v.field==="channel" && v.category==="side_huddle");
        const val={"Independência":"E_ind","Referência A":"E_A","Ajuste por agente":"E_adjusted"}[r.modelo];
        if(ref && val) r=Object.assign({},ref,r,{window:"B",E:ref[val],universo:ref.N,N_janela:ref.N_period,N_coberto:val==="E_adjusted"?ref.coverage:ref.N_period});
      }
      const m=[r];
      const field=r.field||r["dimensão"],category=r.category||r.categoria;
      if(field==="channel" || field==="agent_role"){
        const ids=new Set(data.edges.filter(e=>(!r.janela||e.window===r.janela)&&(!r.window||e.window===r.window)&&
          (field==="channel"?e.channel:e.sender)===category).map(e=>e.source));
        m.push(...data.rails.filter(x=>ids.has(x.id)&&(!r.hour||r.hour===x.hour)));
      }
      detail("Célula de atividade",m,"Consultar A_V04_atividade.csv por hora, campo e categoria ou C_modelos.csv por janela e categoria. O e N conservam a unidade indicada. r = (O − E) / √E somente com E positivo e cobertura completa.");return;
    }
    detail("Elemento selecionado",[r],"Dados de origem e receita da figura no caderno W4-B, preservados no W4-C.");
  }
  for(const block of document.querySelectorAll("script.spec")){
    const input=JSON.parse(block.textContent);
    const obj=JSON.parse(block.nextElementSibling.textContent);
    const spec=obj.output;
    for(const ds of spec.data||[]){
      if(obj.reuse.includes(ds.name))ds.values=filterDataset(input.datasets[ds.name]);
      if(page==="V05" && ds.values && ds.values[0] && ds.values[0].mensagens!==undefined){
        ds.values=ds.values.map(r=>Object.assign({},r,{mensagens:lanes.filter(x=>x.hour===r.hour&&x.actor===r.actor&&!isEvent(x)&&["Comunicação interna","Post público"].includes(x.kind)).length})).filter(r=>r.mensagens);
      }
    }
    if(page==="V06" && (state.periodo==="Dia crítico" || state.periodo==="Episódio")){
      function labelPeriod(v){
        if(!v || typeof v!=="object")return;
        Object.keys(v).forEach(k=>{
          if(k==="expr" && typeof v[k]==="string" && v[k].includes("'Registros no recorte: '")){
            v[k]=v[k].replace(" + janela + "," + "+JSON.stringify(state.periodo)+" + ");
          } else labelPeriod(v[k]);
        });
      }
      labelPeriod(spec);
    }
    if(page==="V06" && ["Menção · S0","Ausência · S0","S1 · excluída"].includes(state.classe)){
      block.parentNode.hidden=true;
      continue;
    }
    const view=new vega.View(vega.parse(spec),{renderer:"svg",container:block.previousElementSibling,hover:true});
    if(page==="V06"){view.signal("janela",["A","B","C","D"].includes(state.periodo)?state.periodo:"Todas");view.signal("canal",state.canal).signal("agente",state.agente).signal("relacao",state.classe);}
    await view.runAsync();
    view.addEventListener("click",(_,item)=>{if(item && item.datum && !item.datum.items && item.mark && item.mark.role==="mark")selectedMark(item.datum);});
    if(page==="V03" && block===document.querySelector("script.spec")){
      node(block.parentNode,"figcaption","■ Rodada é a chave temporal do contexto. A hora de cada registro e a hora alegada aparecem separadas nas fichas do escrito.");
    }
    if(page==="V04"){
      const cap=document.createElement("figcaption");
      cap.textContent="Selecione uma marca para consultar os valores e a receita. Independência, referência A e ajuste por agente medem sensibilidade à referência. E = 0 deixa o resíduo indefinido. E < 5 indica expectativa pequena.";
      block.parentNode.insertBefore(cap,block.parentNode.firstChild);
    }
  }
  document.body.dataset.render="ok";
})().catch(err=>{document.body.dataset.render="error";document.body.append(String(err));});
