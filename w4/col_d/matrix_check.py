"""Compara as células da matriz, arestas SVG e fichas no navegador offline."""
import argparse
from itertools import product
from pathlib import Path
from urllib.parse import urlencode
from w4.col_d.browser_check import Gate

COMPARE = """(()=>{
 const s=Object.fromEntries(Array.from(document.querySelectorAll('#controle select'),e=>[e.id,e.value]));
 const windows={Geral:['A','B','C','D'],'Dia crítico':['B','C','D'],'Episódio':['C','D']};
 const selected=CADERNO.edges.filter(e=>(windows[s.periodo]||[s.periodo]).includes(e.window) && e.classe===s.classe &&
  (s.agente==='Todos' || s.agente===e.sender) && (s.canal==='Todos' || s.canal===e.channel));
 const head=document.querySelector('#consulta h3:last-of-type');
 if(!head || !document.querySelector('#consulta').innerText.includes(s.classe+' · '+selected.length+' registro'))throw Error('Cabeçalho');
 const actual=new Map(Array.from(document.querySelectorAll('figure .mark-rule.role-mark line'),e=>{let d=e.__data__.datum;return [d.sender+'|'+d.destino,d.peso]}));
 const matrix=new Map(Array.from(document.querySelectorAll('figure .mark-text.role-mark text'),e=>e.__data__.datum).filter(d=>d.sender&&d.destino).map(d=>[d.sender+'|'+d.destino,d.peso]));
 const cells=document.querySelectorAll('.matriz td button');let inspected=0;
 for(const b of cells){
   const sender=b.closest('tr').querySelector('th').textContent;
   const dest=b.closest('table').querySelectorAll('thead th')[b.closest('td').cellIndex].textContent;
   const k=sender+'|'+dest,m=selected.filter(e=>e.sender===sender && e.destino===dest);
   if(+b.textContent!==m.length || (actual.get(k)||0)!==m.length || (matrix.get(k)||0)!==m.length)throw Error(k+': peso divergente');
   if(!m.length)continue;
   b.click();
   const details=Array.from(document.querySelectorAll('#prova details'),d=>d.textContent);
   if(details.length!==m.length || !m.every((e,i)=>details[i].includes(e.source) && details[i].includes(e.pointer) && details[i].includes(e.classe)))throw Error(k+': ficha divergente');
   inspected++;
 }
 return [cells.length,inspected,selected.length];
})()"""


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("atlas",type=Path);p.add_argument("--port",type=int,default=9250)
    p.add_argument("--periodo",choices=["Geral","Dia crítico","Episódio","A","B","C","D"])
    a=p.parse_args()
    b=Gate(a.port,a.atlas,Path("."));b.errors=[]
    b.call("Runtime.enable");b.call("Log.enable")
    cases=0;sums=[0,0,0]
    for period,kind,(role,chan) in product([a.periodo] if a.periodo else ["Geral","Dia crítico","Episódio","A","B","C","D"],
            ["S1 · anterior","S0 · anterior","S0 · futura","S2 · anterior","S2 · candidata","Destinatário"],
            [("Todos","Todos"),("legal","comms_huddle"),("legal","side_huddle")]):
        b.open("V06","?"+urlencode(dict(periodo=period,classe=kind,agente=role,canal=chan)))
        counts=b.js(COMPARE)
        print(period,kind,role,chan,counts,flush=True)
        sums=[s+n for s,n in zip(sums,counts)]
        cases+=1
    assert cases==(18 if a.periodo else 126) and not b.errors and b.network<={"file","data","about"}
    print("PASS",cases,"combinações · células, pares positivos e membros (com repetição entre recortes)",sums)
