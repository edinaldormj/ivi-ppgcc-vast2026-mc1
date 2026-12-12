// Renderiza os próprios HTML de B e confere os filtros no motor Vega.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const [dir,out] = process.argv.slice(2).map(s => path.resolve(s));
const ctx = vm.createContext({console, setTimeout, clearTimeout, structuredClone});
for (const name of ["vega.min.js","vega-lite.min.js"]) {
  vm.runInContext(fs.readFileSync(path.join(dir,name),"utf8"),ctx);
}
async function run() {
  fs.mkdirSync(out,{recursive:true});
  for (const file of fs.readdirSync(dir).filter(s=>/^(Q\d|V\d\d)\.html$/.test(s)).sort()) {
    const page = fs.readFileSync(path.join(dir,file),"utf8");
    const blocks = [...page.matchAll(/<script class="spec" type="application\/json">([\s\S]*?)<\/script>/g)];
    if (!blocks.length) throw new Error(file+" sem gráfico");
    for (const [index,block] of blocks.entries()) {
      const spec = vm.runInContext("JSON.parse("+JSON.stringify(block[1])+")",ctx);
      const compiled = ctx.vegaLite.compile(spec).spec;
      const view = new ctx.vega.View(ctx.vega.parse(compiled),{renderer:"none"});
      try {
        const svg=await view.toSVG();
        if (!svg.includes("role-mark")) throw new Error("Sem marcas");
        fs.writeFileSync(path.join(out,file.slice(0,-5)+"-"+(index+1)+".svg"),svg);
        console.log(file,index+1,"SVG",svg.length);
        if (file==="V06.html") {
          for (const [window,channel,agent,relation,total] of [
            ["B","side_huddle","Todos","Destinatário",203],["B","side_huddle","Todos","Menção · S0",71],
            ["B","side_huddle","Todos","Ausência · S0",1],["B","side_huddle","Todos","S0 · futura",0],
            ["Todas","Todos","Todos","S1 · anterior",309],["Todas","Todos","Todos","S0 · futura",174],
            ["Todas","Todos","Todos","S2 · candidata",174],["C","comms_huddle","legal","S0 · futura",10]
          ]) {
            view.signal("janela",window).signal("canal",channel).signal("agente",agent).signal("relacao",relation);
            const rendered=await view.toSVG();
            if (!new RegExp("Registros no recorte: "+total+"(?: ·|<)").test(rendered)) throw new Error("Contador incompatível "+[window,channel,agent,relation,total]);
            console.log("V06",window,channel,agent,relation,total);
          }
        }
        if (file==="V05.html" && index===0) {
          const data=compiled.marks.find(m=>m.type==="symbol").from.data;
          for (const [p,count] of [["Episódio",123],["Dia crítico",531],["Geral",965],["Episódio",123]]) {
            await view.signal("periodo",p).runAsync();
            if(view.data(data).length!==count)throw new Error("V05 "+p);
          }
          console.log("V05",123,531,965,123);
        }
      } finally { view.finalize(); }
    }
  }
}
run().catch(err=>{console.error(err);process.exitCode=1;});
