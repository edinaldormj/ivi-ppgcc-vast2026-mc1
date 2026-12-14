"use strict";
(async function () {
  const data = window.CADERNO;
  const page = location.pathname.split("/").pop().split(".")[0];
  const controls = document.getElementById("controle");
  const query = document.getElementById("consulta");
  const proof = document.getElementById("prova");
  const roles = ["intern","judge","legal","platform_trust","pr","pr_intern","social_media"];
  if(!data || !Array.isArray(data.rails) || data.rails.some(r=>!r.id||!r.hour||!r.pointer))throw Error("Catálogo de raias incompleto. Reextraia o pacote verificado.");
  const channels = Array.from(new Set(data.edges.map(r => r.channel))).sort();
  const glossary={intern:"Estágio",judge:"Supervisão",legal:"Jurídico",platform_trust:"Confiança da plataforma",pr:"Relações públicas",
    pr_intern:"Estágio em RP",social_media:"Mídias sociais",anonymous_post:"Publicação anônima",comms_huddle:"Grupo de comunicação",
    official_post:"Publicação oficial",one_on_one_chat:"Conversa individual",personal_post:"Publicação pessoal",side_huddle:"Grupo paralelo"};
  const relations = ["S1 · anterior","S0 · anterior","S0 · futura","S2 · anterior","S2 · candidata","Destinatário","Menção · S0","Ausência · S0","S1 · excluída"];
  const periods = ["Geral","Dia crítico","Episódio","A","B","C","D"];
  const url = new URL(location.href);
  const options = {periodo:periods, agente:["Todos"].concat(roles), canal:["Todos"].concat(channels), classe:relations};
  const state = {};
  const invalid=[];
  const count=(n,one,many)=>n+" "+(n===1?one:many);
  const noTarget=["Menção · S0","Ausência · S0","S1 · excluída"];
  for(const k of url.searchParams.keys())if(!Object.keys(options).includes(k))invalid.push("parâmetro desconhecido");
  Object.keys(options).forEach(k => {
    const raw=url.searchParams.get(k);
    const value=raw===null?null:raw.normalize("NFC");
    if(raw!==null && (!options[k].includes(value)||url.searchParams.getAll(k).length!==1))invalid.push(k);
    state[k]=!invalid.includes(k) && options[k].includes(value) ? value : options[k][0];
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
  function go(values,focus) {
    try{sessionStorage.setItem("foco-caderno",focus||"aplicar");}catch(e){}
    location.assign(href(location.href,values));
  }
  function win(t) {
    if(!t || t.slice(0,10)>"2046-06-05") return "";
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
    select.onchange=()=>{status.textContent="Seleção alterada. Use Aplicar filtros para atualizar o recorte.";};
  });
  const apply=button(form,"Aplicar filtros",()=>{
    const next=Object.assign({},state);
    Object.keys(options).forEach(k=>{next[k]=document.getElementById(k).value;});
    go(next,"aplicar");
  });
  apply.id="aplicar";apply.disabled=!active;
  button(form,"Limpar filtros",()=>go({},"reset")).id="reset";
  const status=node(controls,"p",invalid.length?"Endereço com filtro inválido. Os valores reconhecidos foram recuperados; confira o recorte ou limpe os filtros.":"");
  status.setAttribute("role","status");
  node(controls,"p",descriptions[page]||"Página de referência. As escolhas acompanham os links para as vistas aplicáveis.","meta");
  for(const disabled of [false,true]){
    const keys=Object.keys(options).filter(k=>document.getElementById(k).disabled===disabled);
    if(keys.length)node(controls,"p",(disabled?"Guardados para outras vistas — ":"Aplicados nesta vista — ")+keys.map(k=>labels[k]+" "+state[k]).join(" · "),"resumo");
  }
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
    if(r.state==="lista vazia")node(parent,"p","Lista de origem vazia [] · zero itens no catálogo.");
    if(r.state==="ausente")node(parent,"p","Campo classificado como ausente nesta rodada. O ponteiro identifica o caminho consultado.");
    for(const k of (r.classe?["target_id","raw_target"]:[])){
      if(!(k in r)){node(dl,"dt",names[k]);node(dl,"dd","Chave ausente neste registro derivado");}
    }
    for(const k of Object.keys(r).filter(k=>!k.startsWith("_"))){
      const v=r[k];
      let text;
      if(v===null)text=k==="r"?"Indefinido no modelo":"Nulo no registro apresentado";
      else if(v===undefined)text="Indefinido no derivado";
      else if(v==="")text="Campo vazio no catálogo derivado; valor bruto não estabelecido por esta célula.";
      else if(Array.isArray(v))text=v.length?JSON.stringify(v):"Lista vazia []";
      else text=typeof v==="object"?JSON.stringify(v):String(v);
      node(dl,"dt",names[k]||k);node(dl,"dd",text);
    }
    if(r.state==="ausente"||r.status==="ausente")node(parent,"p","Ausência classificada na fonte indicada. A célula vazia do catálogo não especifica, por si, um null no JSON original.");

  }
  function detail(title,rows,recipe) {
    proof.textContent="";
    const h=node(proof,"h2",title); h.tabIndex=-1;
    node(proof,"p",recipe);
    if(["R22/049","R22/051"].includes(title))node(proof,"p","Às 18h40 o escrito ainda era esperado. Os relatos das 18h48 e 18h50 atribuem sua chegada às 18h32. A reiteração deixa sem confirmação independente o recebimento e a eficácia contratual.","aviso");
    if(title==="AM-06"){
      const post=data.rails.find(r=>r.id.endsWith("_21_055"));
      node(proof,"p","O único ajuste foi retirar o prefixo POSTED_ANONYMOUS: e o espaço seguinte. Os dois textos coincidem no mesmo corpus. Independência, intenção, inventário completo e autoria da pista inicial permanecem indeterminados.","aviso");
      const box=node(proof,"div",undefined,"comparar");
      for(const pair of [["Ação declarada · R21",rows[0].value],["Mensagem "+post.id,post.title]]){
        const col=node(box,"div");node(col,"strong",pair[0]);node(col,"blockquote",pair[1]);
      }
      node(proof,"p","Mensagem correspondente · "+post.pointer,"meta");
    }
    node(proof,"p","Campos dos catálogos e modelos derivados. Valores primários verificados aparecem como Valor original. Fonte W3-F · MC1_final_00.json · SHA-256 do arquivo "+data.source,"meta");
    if(!rows.length) node(proof,"p","Nenhum membro neste recorte. Limpe os filtros para recuperar a visão geral.");
    for(const [i,r] of rows.entries()){
      const d=node(proof,"details"); d.open=rows.length===1;
      node(d,"summary",(i+1)+" · "+(r.key||r.id||r.source||r.category||r.canal||r.field||"Registro")+" · "+(r.classe||r.kind||r.pointer||"Detalhe"));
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
    if(!rows.length || !columns.length){node(parent,"p","Nenhuma marca neste recorte. Limpe os filtros ou amplie o período.","aviso");return;}
    node(parent,"p","Em tela estreita, role a tabela horizontalmente. Pelo teclado, use Tab para entrar e as setas na área de rolagem.","instrucoes");
    const scroll=node(parent,"div",undefined,"matriz");scroll.tabIndex=0;scroll.setAttribute("aria-label","Área de rolagem da matriz");
    const table=node(scroll,"table");
    node(table,"caption",page==="V05"?"Marcas por agente e rodada":"Pesos por origem e destino");
    const head=node(table,"thead");const tr=node(head,"tr");node(tr,"th","Origem").scope="col";
    columns.forEach(c=>{node(tr,"th",c).scope="col";});
    const body=node(table,"tbody");
    for(const row of rows){
      const line=node(body,"tr");node(line,"th",row).scope="row";
      for(const col of columns){
        const cell=node(line,"td"), members=lookup(row,col);
        const b=button(cell,String(members.length),()=>action(row,col,members));
        b.setAttribute("aria-label",cellLabel(row,col,members));if(!members.length)b.className="zero";
      }
    }
  }
  if(page==="V05"){
    node(query,"h2","Raias por rodada");
    node(query,"p",count(drawn.length,"marca","marcas")+" no recorte. Estados internos, ações declaradas e ações de atores externos estão no catálogo complementar abaixo. Os totais das células contam marcas.");
    const uniqueMessages=new Set(lanes.filter(r=>!r.id.startsWith("EV-") && ["Comunicação interna","Post público"].includes(r.kind)).map(r=>r.id));
    node(query,"p",count(uniqueMessages.size,"comunicação única","comunicações únicas")+" de 912 no corpus. Marcos editoriais podem citar a mesma mensagem.");
    const hours=Array.from(new Set(drawn.map(r=>r.hour))).sort();
    const rounds=Array.from(new Set(data.rails.map(r=>r.hour))).sort();
    const cols=hours.map(h=>"R"+rounds.indexOf(h));
    grid(query,cols,Array.from(new Set(drawn.map(r=>r.actor))).sort(),
      (a,c)=>drawn.filter(r=>r.actor===a&&r.hour===hours[cols.indexOf(c)]),
      (a,c,m)=>a+" · "+c+" · "+count(m.length,"marca","marcas"),
      (a,c,m)=>detail(a+" · "+c,m,"B_raias.csv · interseção de rodada, agente e canal ativos. "+m.length+" de "+count(drawn.length,"marca","marcas")+" no recorte. Cenário temporal observado."));
    button(query,"Abrir catálogo do recorte ("+lanes.length+")",()=>detail("Catálogo da raia",lanes,"B_raias.csv · "+lanes.length+" de 1.100 entradas, incluindo as camadas complementares."));
  }
  const selected=data.edges.filter(r=>r.classe===state.classe && period(r.window) && party(r));
  function pair(a,b){return selected.filter(r=>r.sender===a&&r.destino===b);}
  function scenarioNote(){
    const notes={"S2 · candidata":"Substituição hipotética. O alvo carece de validação.",
      "Menção · S0":"Menção observada sem ID resolvido. Não determina o destinatário.",
      "Ausência · S0":"Referência classificada como ausente. A ausência se refere ao registro.",
      "S1 · excluída":"Referência bruta eliminada pela regra de anterioridade."};
    return notes[state.classe]||"Uma referência registrada, isoladamente, não demonstra recepção ou causalidade.";
  }
  function showPair(a,b,m){detail(a+" → "+b,m,scenarioNote()+" "+"A_V06_relacoes.csv · classe "+state.classe+" · "+m.length+" de "+selected.length+" referências selecionadas. Cada membro conta uma vez. Zero é definido para este par.");}
  if(page==="V06"){
    button(query,"Exemplo guiado · Legal / janela C / futura",()=>go({periodo:"C",agente:"legal",canal:"comms_huddle",classe:"S0 · futura"})).id="guiado";
    node(query,"p","S0 conserva o campo bruto: 309 referências anteriores, 174 futuras, 266 menções sem ID resolvido e 163 ausências. S2 distingue anteriores e candidatos. Os cenários releem as mesmas mensagens.");
    const legend=node(query,"div",undefined,"legenda");
    [["anterior","Anterior · contínua"],["futura","Futura S0 · traços longos"],["candidata","Candidata S2 · pontilhada"]].forEach(p=>node(legend,"span",p[1],p[0]));
    legend.hidden=noTarget.includes(state.classe);
    if(legend.hidden)legend.remove();
    node(query,"h3",state.classe+" · "+count(selected.length,"registro","registros"));
    if(["Menção · S0","Ausência · S0","S1 · excluída"].includes(state.classe)){
      node(query,"p","Matriz sem células. Esta classe não define alvo. Consulte os valores brutos e os motivos da classificação.");
      button(query,"Examinar registros sem destino",()=>detail(state.classe,selected,scenarioNote()+" A_V06_relacoes.csv · "+count(selected.length,"registro","registros")+" no recorte. Menção sem ID, campo ausente e exclusão temporal são classes distintas."));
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
    if(page==="V06" && r.sender && r.destino){
      const members=pair(r.sender,r.destino);
      if((r.classe && r.classe!==state.classe)||r.peso!==members.length){
        detail("Seleção incompatível",[],"A marca e os membros diferem. Reaplique os filtros.");return;
      }
      showPair(r.sender,r.destino,members);return;
    }
    if(r.node || (page==="V06" && r.role)){
      const role=r.node||r.role;
      const item=data.nodes.find(n=>n.node===role);
      detail("Entidade · "+(glossary[role]||role),[item?{nome:role,tipo:item.kind,descrição:item.detail}:{nome:role,tipo:"Destinatário coletivo"}],
        page==="V06"?"Nó na matriz dirigida. ALL representa o coletivo; a diagonal pode conter destinatários próprios.":"Mapa conceitual do caso. O tipo identifica o papel no cenário.");return;
    }
    if(page==="V01" && r.relation){detail("Vínculo · "+r.source+" / "+r.target,[{origem:r.source,vínculo:r.relation,destino:r.target,pointer:r.pointer}],"Relação conceitual no catálogo W3-F.");return;}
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
        if(ref && val) r=Object.assign({},ref,r,{window:"B",janela:"B",E:ref[val],universo:ref.N,N_janela:ref.N_period,N_coberto:val==="E_adjusted"?ref.coverage:ref.N_period});
      }
      const model=data.models.find(x=>x.window===(r.window||r.janela)&&x.category===(r.category||r.categoria)&&x.field===(r.field||r["dimensão"]));
      if(model){
        const covered=Number(r.N_coberto||model.N_period);
        r=Object.assign({N_categoria:model.N_category,N_janela:model.N_period,N_coberto:covered,
          taxa_de_cobertura:covered/Number(model.N_period),filtro:model.field+" = "+model.category+" · janela "+model.window},r);
      }
      const m=[r];
      const field=r.field||r["dimensão"],category=r.category||r.categoria;
      if(field==="channel" || field==="agent_role"){
        const ids=new Set(data.edges.filter(e=>(!r.janela||e.window===r.janela)&&(!r.window||e.window===r.window)&&
          (field==="channel"?e.channel:e.sender)===category).map(e=>e.source));
        m.push(...data.rails.filter(x=>ids.has(x.id)&&(!r.hour||r.hour===x.hour)));
      }
      const limit=category==="official_post" && ["C","D"].includes(r.window||r.janela) && Number(r.O)===0?" Não houve publicação oficial registrada nesta janela. Permanece aberta a possibilidade de publicação externa.":"";
      const zero=Number(r.E)===0 && Number(r.O)>0?" A referência prevê zero com atividade observada. O resíduo é indefinido; o observado continua informativo.":"";
      detail("Célula de atividade",m,limit+zero+" Consultar A_V04_atividade.csv por hora, campo e categoria ou C_modelos.csv por janela e categoria. O e N conservam a unidade indicada. Resíduo de Pearson r = (O − E) / √E quando E > 0 e O e E pertencem ao mesmo universo. Com cobertura parcial, a interpretação se restringe ao subconjunto coberto.");return;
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
    if(page==="V06" && ["Menção · S0","Ausência · S0","S1 · excluída"].includes(state.classe)){
      block.parentNode.hidden=true;
      continue;
    }
    const figure=block.parentNode;
    const target=block.previousElementSibling;
    target.classList.add("grafico"); target.tabIndex=0;
    const hint=document.createElement("p"); hint.className="instrucoes";hint.textContent="Em tela estreita, role o gráfico horizontalmente. Use a consulta por teclado para abrir as marcas.";
    figure.insertBefore(hint,target);
    const title=document.createElement("p");title.className="titulo-figura";
    title.textContent=page==="V01"?"Mapa conceitual · atores e tipos de entidade":
      (typeof input.title==="string"?input.title:(input.title && typeof input.title.text==="string"?input.title.text:""));
    if(title.textContent)figure.insertBefore(title,hint);
    if(page==="V01"){
      const zoom=button(figure,"Ajustar grafo à largura disponível",()=>{
        const fit=target.classList.toggle("ajustado");
        zoom.textContent=fit?"Ampliar e rolar o grafo":"Ajustar grafo à largura disponível";
        zoom.setAttribute("aria-pressed",String(fit));
      });zoom.className="zoom";zoom.setAttribute("aria-pressed","false");figure.insertBefore(zoom,target);
    }
    const view=new vega.View(vega.parse(spec),{renderer:"svg",container:block.previousElementSibling,hover:true});
    if(page==="V06"){view.signal("janela",["A","B","C","D"].includes(state.periodo)?state.periodo:"Todas");view.signal("rotuloPeriodo",state.periodo);view.signal("canal",state.canal).signal("agente",state.agente).signal("relacao",state.classe);}
    await view.runAsync();
    const via=node(figure,"details",undefined,"via");node(via,"summary","Consultar marcas pelo teclado");
    const label=node(via,"label","Marca visível"); const chooser=node(label,"select");
    let choices=[];
    function updateChoices(){
      const seen=new Set();choices=[];chooser.textContent="";
      function walk(item){
        if(item.mark && item.mark.role==="mark" && item.datum && !item.items){
          const raw=item.datum;
          const name=item.description||[raw.node,raw.role,raw.source,raw.target,raw.sender,raw.destino,raw.id,raw.hour||raw.hora,raw.modelo,raw.categoria||raw.category,raw.field,raw.janela,raw.estado,raw.valor].filter(Boolean).join(" · ")||raw.rotulo;
          const key=JSON.stringify(raw);
          if(name && !seen.has(key)){seen.add(key);choices.push(raw);node(chooser,"option",name);}
        }
        if(item.items) item.items.forEach(walk);
      }
      walk(view.scenegraph().root);
    }
    via.ontoggle=()=>{if(via.open)updateChoices();};
    chooser.onfocus=updateChoices;
    button(via,"Abrir marca",()=>{if(choices[chooser.selectedIndex])selectedMark(choices[chooser.selectedIndex]);});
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
  if(page==="V04"){
    const section=node(query,"section");node(section,"h2","Legal · ajuste por canal");
    node(section,"p","Em cada estrato, a taxa de Legal na janela A determina a expectativa. O e E abaixo cobrem os mesmos canais. Anonymous_post fica fora nas janelas B, C e D por falta de referência em A. O resíduo de Pearson mede distância à expectativa, sem estabelecer significância, causalidade ou qualidade de modelo.");
    for(const r of data.legal.filter(v=>period(v.window))){
      const text="Janela "+r.window+" · "+r.N_covered+"/"+r.N+" cobertas · O "+r.O+" · E "+r.E.toFixed(2)+" · r "+r.residual.toFixed(2);
      button(section,text,()=>detail("Legal · janela "+r.window,r.groups.map(g=>({canal:g.channel,N:g.N,O:g.O,baseline_A:g.N_A,E:g.expected,cobertura:g.N_A?"incluído":"excluído por falta de baseline em A",membros:g.members})),
        "O e E usam "+r.N_covered+" de "+r.N+" mensagens ("+(100*r.N_covered/r.N).toFixed(1)+"%). "+text+". Fórmula por estrato: N do canal na janela × taxa de Legal no canal em A. O resíduo é calculado após somar os estratos cobertos."));
    }
    node(section,"p","Na matriz de modelos, o domínio de r vai de −22 a +22. Os rótulos usam uma casa decimal. A faixa cromática forte indica |r| > 11; o limiar é descritivo. E < 5 sinaliza expectativa pequena. E = 0 deixa r indefinido, inclusive quando O > 0.");
  }
  try{
    const focus=sessionStorage.getItem("foco-caderno");sessionStorage.removeItem("foco-caderno");
    if(focus && !location.hash && document.getElementById(focus))document.getElementById(focus).focus();
  }catch(e){}
  document.body.dataset.render="ok";
})().catch(err=>{document.body.dataset.render="error";const alert=document.createElement("p");alert.setAttribute("role","alert");alert.textContent="Não foi possível renderizar o caderno. "+String(err);document.body.append(alert);});
