"""Prova offline no Chromium via CDP. Inclui entrada física de mouse e teclado."""
import argparse
import json
import time
import os
from pathlib import Path
from w4.col_c.browser_check import Browser


class Gate(Browser):
    def call(self,method,**params):
        self.seq+=1
        self.ws.send(json.dumps(dict(id=self.seq,method=method,params=params)))
        while True:
            result=json.loads(self.ws.recv(timeout=15))
            event=result.get("method")
            p=result.get("params",{})
            if event=="Network.requestWillBeSent":self.network.add(p["request"]["url"].split(":")[0])
            if event=="Runtime.exceptionThrown" or (event=="Runtime.consoleAPICalled" and p["type"]=="error") or (event=="Log.entryAdded" and p["entry"].get("level")=="error"):
                self.errors.append([event,str(p)[:800]])
            if result.get("id")==self.seq:
                if result.get("error"):raise RuntimeError(result["error"])
                return result.get("result",{})

    def click(self,selector):
        coord=self.js("""(function(){const e="""+selector+""";e.scrollIntoView({block:'center'});const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()""")
        for kind in ["mouseMoved","mousePressed","mouseReleased"]:
            self.call("Input.dispatchMouseEvent",type=kind,x=coord[0],y=coord[1],button="left",clickCount=1)

    def key(self,key,code):
        key_dir=os.environ.get("W4D_KEY_DIR")
        if key_dir:
            folder=Path(key_dir)
            ack=folder/"recebida"
            ack.unlink(missing_ok=True)
            temp=folder/"enviar"
            temp.write_text(key)
            temp.replace(folder/"tecla")
            for _ in range(100):
                if ack.exists():
                    time.sleep(.15)
                    return
                time.sleep(.04)
            raise TimeoutError("Entrada Qt: "+key)
        for typ in ["rawKeyDown","keyUp"]:
            self.call("Input.dispatchKeyEvent",type=typ,key=key,code=key,windowsVirtualKeyCode=code,nativeVirtualKeyCode=code)

    def bytext(self,text):
        return "Array.from(document.querySelectorAll('button')).find(b=>b.textContent.includes("+json.dumps(text)+"))"

    def run(self):
        self.errors=[]
        self.call("Log.enable");self.call("Runtime.enable")
        self.call("DOM.enable");self.call("CSS.enable")
        self.call("Emulation.setDeviceMetricsOverride",width=1280,height=850,deviceScaleFactor=1,mobile=False)
        for page in ["index","V01","V02","V03","V04","V05","V06","V07","Q1","Q2","Q3"]:
            self.open(page)
            self.check("document.querySelector('footer').innerText.includes('fictícia')")
        self.open("V01")
        self.check("document.querySelectorAll('figure .mark-symbol.role-mark path').length===16")
        self.click("document.querySelector('figure .mark-symbol.role-mark path')")
        self.check("document.querySelector('#prova h2').innerText.startsWith('Entidade')")
        self.snap("01-grafo-tipado","figure")
        self.js("document.querySelector('.zoom').click()");self.check("document.querySelector('.zoom').getAttribute('aria-pressed')==='true'")
        self.follow("V03");self.click(self.bytext("R22/049"))
        self.check("document.querySelector('#prova .aviso').innerText.includes('18h32') && !!(document.querySelector('#prova .aviso').compareDocumentPosition(document.querySelector('#prova details')) & 4)")
        self.follow("V05");self.open("V05","?periodo=C&agente=legal&canal=comms_huddle")
        self.click("document.querySelector('figure .mark-symbol.role-mark path')")
        self.check("""(()=>{const rows=CADERNO.rails.filter(x=>x.actor==='legal' && x.channel==='comms_huddle' && x.hour.includes('06-05T17') && !x.id.startsWith('EV-') && ['Post público','Comunicação interna'].includes(x.kind));return rows.length>0 && rows.length===document.querySelectorAll('#prova details').length && rows.every(r=>document.querySelector('#prova').textContent.includes(r.id))})()""")
        self.open("V05","?periodo=A&canal=anonymous_post")
        self.check("document.querySelector('#consulta').innerText.includes('Nenhuma marca') && !document.querySelector('.matriz')")
        self.open("V06","?periodo=Dia%20cri%CC%81tico&agente=erro")
        self.check("document.querySelector('#periodo').value==='Dia crítico' && document.querySelector('[role=status]').innerText.includes('inválido') && document.querySelector('figure svg').textContent.includes('Dia crítico')")
        self.click("document.querySelector('#guiado')");self.ready("V06","document.querySelector('#classe').value==='S0 · futura'")
        self.click("document.querySelector('.matriz button[aria-label^=\"legal → legal\"]')")
        self.check("document.querySelectorAll('#prova details').length===10")
        members=self.js("Array.from(document.querySelectorAll('#prova details summary'),x=>x.textContent)")
        self.click("document.querySelector('figure .mark-rule.role-mark line[stroke-dasharray]')")
        assert self.js("Array.from(document.querySelectorAll('#prova details summary'),x=>x.textContent)")==members
        self.check("document.querySelector('#prova h2').innerText.includes('legal')")
        self.follow("V07")
        self.check("document.querySelector('.resumo').innerText.includes('Período C') && !document.querySelector('.resumo').innerText.includes('legal') && document.querySelectorAll('.resumo')[1].innerText.includes('legal')")
        self.follow("V06");self.check("document.querySelector('#classe').value==='S0 · futura'")
        self.js("document.querySelector('#classe').value='S2 · candidata';document.querySelector('#classe').dispatchEvent(new Event('change'))")
        self.check("new URL(location.href).searchParams.get('classe')==='S0 · futura'")
        self.js("document.querySelector('#aplicar').focus()");self.key("Enter",13)
        self.ready("V06","new URL(location.href).searchParams.get('classe')==='S2 · candidata'")
        self.check("document.activeElement.id==='aplicar' && !!document.querySelector('figure [stroke-dasharray=\"1,3\"]')")
        self.open("V06","?classe=Men%C3%A7%C3%A3o+%C2%B7+S0&periodo=B&canal=side_huddle")
        self.check("!document.querySelector('.legenda') && document.querySelector('#consulta').innerText.includes('71 registros')")
        self.click(self.bytext("sem destino"));self.check("document.querySelectorAll('#prova details').length===71")
        self.open("V06","?classe=Destinat%C3%A1rio")
        self.click("Array.from(document.querySelectorAll('.matriz button')).find(b=>b.getAttribute('aria-label').includes('ALL') && +b.textContent>0)")
        self.check("document.querySelector('#prova h2').textContent.includes('ALL')")
        self.click("Array.from(document.querySelectorAll('.matriz button')).find(b=>b.textContent==='0')")
        self.check("document.querySelector('#prova').innerText.includes('Nenhum membro')")
        self.click("document.querySelector('#reset')");self.ready("V06","!location.search")
        self.check("document.activeElement.id==='reset' && document.querySelector('#consulta').innerText.includes('309 registros')")
        self.open("V04","?periodo=C")
        residual="Array.from(document.querySelectorAll('figure:last-of-type .mark-text.role-mark text')).find(e=>e.__data__.datum.categoria==="
        self.click(residual+"'official_post')")
        self.check("document.querySelector('#prova').innerText.includes('publicação externa')")
        self.click(residual+"'anonymous_post')")
        self.check("document.querySelector('#prova').textContent.includes('Indefinido no modelo') && document.querySelector('#prova').innerText.includes('atividade observada')")
        for model in ["Independência","Ajuste por agente","Referência A"]:
            self.js("Array.from(document.querySelectorAll('.vega-bind select')).filter(e=>Array.from(e.options,o=>o.value).includes('Independência')).forEach(e=>{e.value="+json.dumps(model)+";e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));})")
            time.sleep(.15)
            self.check("Array.from(document.querySelectorAll('figure:last-of-type .mark-text.role-mark text')).some(e=>e.__data__.datum.modelo==="+json.dumps(model)+")")
        self.click(self.bytext("53/55"))
        self.check("document.querySelector('#prova').textContent.includes('anonymous_post') && document.querySelector('#prova').textContent.includes('excluído por falta')")
        self.snap("02-legal-estratos","#prova")
        for pg in ["V04","V07"]:
            self.open(pg)
            self.js("document.querySelector('.via summary').focus()");self.key("Enter",13);time.sleep(.15)
            self.check("document.querySelector('.via').open && document.querySelector('.via select').options.length>0")
            self.key("Tab",9);self.check("document.activeElement===document.querySelector('.via select')")
            self.key("ArrowDown",40);self.key("Tab",9);self.check("document.activeElement===document.querySelector('.via button')")
            self.key("Enter",13);self.check("document.activeElement===document.querySelector('#prova h2')")
        self.open("V03");self.click(self.bytext("AM-06"))
        self.check("document.querySelectorAll('.comparar blockquote').length===2 && document.querySelector('.comparar blockquote').textContent.replace(/^POSTED_ANONYMOUS: /,'')===document.querySelectorAll('.comparar blockquote')[1].textContent")
        self.snap("03-am06","#prova")
        self.open("index");self.js("document.querySelector('a[href*=hipoteses]').click()");self.ready("Q3")
        self.check("location.hash==='#hipoteses' && document.querySelectorAll('#logica details').length===9")
        self.call("Emulation.setDeviceMetricsOverride",width=390,height=844,deviceScaleFactor=1,mobile=False)
        for page in ["V01","V05"]:
            self.open(page)
            self.check("document.documentElement.scrollWidth<=innerWidth && document.querySelector('footer').innerText.includes('UFPA')")
            self.check("document.querySelector('.grafico').scrollWidth>document.querySelector('.grafico').clientWidth")
            self.snap("04-estreito-"+page,"figure" if page=="V01" else ".matriz")
        self.open("V06","?classe=S0+%C2%B7+futura")
        self.js("document.querySelector('.legenda').scrollIntoView()")
        self.call("Emulation.setPageScaleFactor",pageScaleFactor=2)
        self.check("visualViewport.scale>=1.9")
        self.call("Emulation.setPageScaleFactor",pageScaleFactor=1)
        self.call("Emulation.setDeviceMetricsOverride",width=1280,height=850,deviceScaleFactor=1,mobile=False)
        for mode in ["deuteranopia","achromatopsia"]:
            self.call("Emulation.setEmulatedVisionDeficiency",type=mode)
            self.snap("05-"+mode,".legenda")
            self.check("Array.from(document.querySelectorAll('.legenda span'),e=>getComputedStyle(e,'::before').borderTopStyle).join(',')==='solid,dashed,dotted'")
        self.call("Emulation.setEmulatedVisionDeficiency",type="none")
        self.open("V01");self.call("Page.reload",ignoreCache=True);self.ready("V01")
        self.js("document.querySelector('svg text').scrollIntoView()");time.sleep(.3)
        doc=self.call("DOM.getDocument")["root"]["nodeId"]
        for selector in ["figure svg text","h1",".top span"]:
            id_=self.call("DOM.querySelector",nodeId=doc,selector=selector)["nodeId"]
            print("Fontes efetivas",selector,self.call("CSS.getPlatformFontsForNode",nodeId=id_),flush=True)
        print("Toque (px) e foco",self.js("Array.from(document.querySelectorAll('#reset,.atalhos button'),b=>[b.innerText,b.offsetWidth,b.offsetHeight,getComputedStyle(b).outlineColor]).slice(0,4)"))
        self.open("V05","?periodo=C")
        print("Controles medidos",self.js("['#periodo','#aplicar','.matriz button','.atalhos button'].map(s=>{const e=document.querySelector(s);e.focus();const c=getComputedStyle(e);return [s,e.offsetWidth,e.offsetHeight,c.outlineWidth,c.outlineColor,c.color,c.backgroundColor]})"))
        print("Erros",self.errors,"esquemas",self.network,flush=True)
        assert not self.errors and self.network<={"file","data","about"}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("atlas",type=Path);p.add_argument("out",type=Path);p.add_argument("--port",type=int,default=9250)
    a=p.parse_args();Gate(a.port,a.atlas,a.out).run()
