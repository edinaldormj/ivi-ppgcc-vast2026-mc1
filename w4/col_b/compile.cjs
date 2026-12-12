// Compila em Node para que o leitor offline só precise do runtime Vega.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const folder = path.resolve(process.argv[2]);
const ctx = vm.createContext({console,setTimeout,clearTimeout,structuredClone});
for (const source of ["vega.min.js","vega-lite.min.js"]) {
  vm.runInContext(fs.readFileSync(path.join(folder,source),"utf8"),ctx);
}
for (const file of fs.readdirSync(folder).filter(f=>/^(V\d\d|Q\d)\.html$/.test(f))) {
  const name=path.join(folder,file);
  const html=fs.readFileSync(name,"utf8");
  const compiled=html.replace(/<script class="spec" type="application\/json">([\s\S]*?)<\/script>/g,(tag,json)=>{
    const input=vm.runInContext("JSON.parse("+JSON.stringify(json)+")",ctx);
    const output=ctx.vegaLite.compile(input).spec;
    const reuse=[];
    for (const item of output.data || []) {
      if (item.values && input.datasets[item.name] &&
          JSON.stringify(item.values)===JSON.stringify(input.datasets[item.name])) {
        delete item.values;
        reuse.push(item.name);
      }
    }
    const data=JSON.stringify({output,reuse}).replace(/</g,"\\u003c");
    return tag+'<script class="compiled" type="application/json">'+data+'</script>';
  });
  fs.writeFileSync(name,compiled);
}
