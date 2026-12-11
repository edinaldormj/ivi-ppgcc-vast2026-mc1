// node render.cjs PASTA_HTML DESTINO_SVG
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const [folder, out] = process.argv.slice(2).map(value => path.resolve(value));
const ctx = vm.createContext({console, setTimeout, clearTimeout, structuredClone});
for (const name of ["vega.min.js", "vega-lite.min.js"]) {
  vm.runInContext(fs.readFileSync(path.join(folder,name),"utf8"),ctx);
}
async function run() {
  fs.mkdirSync(out,{recursive:true});
  for (const file of fs.readdirSync(folder).filter(name=>/^V\d\d\.html$/.test(name)).sort()) {
    const html = fs.readFileSync(path.join(folder,file),"utf8");
    const parts = [...html.matchAll(/<script class="spec" type="application\/json">([\s\S]*?)<\/script>/g)];
    if (!parts.length) throw new Error("Nenhum gráfico em "+file);
    for (const [index,match] of parts.entries()) {
      const input = vm.runInContext("JSON.parse("+JSON.stringify(match[1])+")",ctx);
      const compiled = ctx.vegaLite.compile(input).spec;
      const view = new ctx.vega.View(ctx.vega.parse(compiled),{renderer:"none"});
      const svg = await view.toSVG();
      if (file === "V03.html" && index === 1 && !svg.includes("Ordem de Legal</text>")) throw new Error("Rótulo de Legal cortado");
      if (!svg.includes("role-mark")) throw new Error("Vista sem marcas: "+file);
      fs.writeFileSync(path.join(out,file.slice(0,-5)+"-"+(index+1)+".svg"),svg);
      console.log(file,index+1,svg.length);
      if (input.usermeta.view === "Atlas-V05") {
        const source = Object.values(input.datasets)[0];
        const markData = compiled.marks.find(mark => mark.type === "symbol").from.data;
        for (const period of ["Episódio","Dia crítico","Geral","Episódio"]) {
          await view.signal("periodo",period).runAsync();
          const expected = source.filter(row => period === "Geral" ||
            (period === "Dia crítico" ? row.timestamp >= "2046-06-05" : row.timestamp >= "2046-06-05T17")).length;
          const count = view.data(markData).length;
          if (!count || count !== expected) throw new Error("Recorte incorreto: "+period);
          console.log(file,period,count);
        }
      }
      view.finalize();
    }
  }
}
run().catch(err=>{console.error(err);process.exitCode=1});
