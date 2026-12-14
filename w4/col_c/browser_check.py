"""Exercita o Caderno em uma página Chromium via protocolo DevTools local."""
import argparse
import base64
import json
import time
from pathlib import Path
from urllib.request import urlopen

from websockets.sync.client import connect


class Browser:
    def __init__(self,port,atlas,out):
        with urlopen(f"http://127.0.0.1:{port}/json/list",timeout=4) as response:
            tab=next(t for t in json.load(response) if t["type"]=="page")
        self.ws=connect(tab["webSocketDebuggerUrl"],max_size=20_000_000)
        self.seq=0
        self.atlas=atlas.resolve()
        self.out=out
        self.network=set()
        self.call("Network.enable")
        self.call("Network.emulateNetworkConditions",offline=True,latency=0,downloadThroughput=0,uploadThroughput=0)

    def call(self,method,**params):
        self.seq+=1
        self.ws.send(json.dumps(dict(id=self.seq,method=method,params=params)))
        while True:
            res=json.loads(self.ws.recv(timeout=12))
            if res.get("method")=="Network.requestWillBeSent":
                self.network.add(res["params"]["request"]["url"].split(":")[0])
            if res.get("id")==self.seq:
                if "error" in res: raise RuntimeError(res["error"])
                return res.get("result",{})

    def js(self,expr):
        v=self.call("Runtime.evaluate",expression=expr,returnByValue=True)
        if v.get("exceptionDetails"):raise ValueError(v["result"])
        return v["result"].get("value")

    def check(self,expr):
        result=self.js(expr)
        if not result:raise AssertionError(expr)
        print("OK",expr,flush=True)

    def ready(self,name,match="true"):
        for _ in range(90):
            if self.js(f"location.pathname.endsWith('/{name}.html') && document.body && document.body.dataset.render==='ok' && ({match})"):return
            if self.js("document.body && document.body.dataset.render==='error'"):raise ValueError(self.js("document.body.innerText.slice(-450)"))
            time.sleep(.09)
        raise TimeoutError((name,self.js("location.href"),self.js("document.body.innerText.slice(-350)")))

    def open(self,name,query=""):
        self.call("Page.navigate",url=(self.atlas/(name+".html")).as_uri()+query)
        self.ready(name)

    def select(self,name,value,page):
        self.js(f"document.getElementById('{name}').value={json.dumps(value)};document.getElementById('{name}').dispatchEvent(new Event('change'))")
        self.ready(page,f"document.getElementById('{name}').value==={json.dumps(value)} && new URL(location.href).searchParams.get('{name}')==={json.dumps(value)}")

    def follow(self,name):
        self.js(f"""document.querySelector('nav a[href*="{name}.html"]').click()""")
        self.ready(name)

    def snap(self,name,selector):
        self.js(f"document.querySelector('{selector}').scrollIntoView()")
        time.sleep(.15)
        img=self.call("Page.captureScreenshot",format="png",fromSurface=True)
        (self.out/(name+".png")).write_bytes(base64.b64decode(img["data"]))

    def journeys(self):
        self.call("Emulation.setDeviceMetricsOverride",width=1280,height=850,deviceScaleFactor=1,mobile=False)
        for name in ["index","V01","V02","V03","V04","V05","V06","V07","Q1","Q2","Q3"]:
            self.open(name)
            print("ABRIU",name,"figuras",self.js("document.querySelectorAll('figure svg').length"),flush=True)
        self.open("V06")
        self.check("document.querySelector('#classe').value==='S1 · anterior' && document.querySelector('#consulta h3:last-of-type')!==null && document.querySelector('#consulta').innerText.includes('309 registros')")
        self.js("document.querySelector('#guiado').click()")
        self.ready("V06","document.querySelector('#classe').value==='S0 · futura'")
        self.check("document.querySelector('#consulta').innerText.includes('10 registros')")
        self.js("Array.from(document.querySelectorAll('.matriz button')).find(x=>+x.innerText>0).click()")
        self.check("document.querySelector('#prova details').innerText.includes('2046')")
        self.snap("01-futura-membros","#prova")
        self.follow("V05")
        self.check("['C','legal','comms_huddle'].every((v,i)=>document.querySelectorAll('#controle select')[i].value===v)")
        self.follow("V06")
        self.check("document.querySelector('#classe').value==='S0 · futura'")
        self.js("document.querySelector('#reset').click()")
        self.ready("V06","!location.search")
        self.check("document.querySelector('#consulta').innerText.includes('309 registros')")
        self.select("periodo","B","V06");self.select("canal","side_huddle","V06");self.select("classe","Menção · S0","V06")
        self.check("document.querySelector('#consulta').innerText.includes('71 registros') && !document.querySelector('.matriz') && document.querySelector('figure').hidden")
        self.js("Array.from(document.querySelectorAll('button')).find(x=>x.innerText.includes('sem destino')).click()")
        self.check("document.querySelectorAll('#prova details').length===71")
        self.snap("02-mencoes-sem-alvo","#consulta h3:last-of-type")
        self.select("classe","Ausência · S0","V06")
        self.check("document.querySelector('#consulta').innerText.includes('1 registros')")
        self.select("classe","Destinatário","V06")
        self.check("document.querySelector('#consulta').innerText.includes('203 registros') && !!document.querySelector('[aria-label*=ALL]')")
        self.open("V05","?periodo=Dia+cr%C3%ADtico")
        self.check("document.querySelector('#consulta').innerText.includes('531 marcas')")
        self.select("periodo","Episódio","V05")
        self.check("document.querySelector('#consulta').innerText.includes('123 marcas')")
        self.js("Array.from(document.querySelectorAll('.matriz button')).find(x=>+x.innerText>1).click()")
        self.check("document.querySelectorAll('#prova details').length>1")
        self.follow("V03")
        for case in ["AM-02","AM-04","AM-06","R22/041","R22/049","R22/051"]:
            self.js(f"Array.from(document.querySelectorAll('button')).find(x=>x.innerText==={json.dumps(case)}).click()")
            self.check("document.querySelector('#prova').innerText.includes('SHA-256 do campo')")
        self.snap("03-escrito-reiterado","#prova")
        self.follow("V07")
        self.check("document.querySelector('#periodo').value==='Episódio' && document.querySelector('#agente').disabled")
        self.open("V04","?periodo=C")
        self.check("document.querySelector('#agente').disabled && document.querySelectorAll('figure svg').length===4")
        self.js("document.querySelector('figure .mark-text.role-mark text').dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        self.check("document.querySelector('#prova').innerText.includes('Célula de atividade')")
        self.snap("04-atividade-receita","#prova")
        self.open("V06","?periodo=A&canal=anonymous_post")
        self.check("document.querySelector('#consulta').innerText.includes('0 registros')")
        self.js("document.querySelector('.matriz button').click()")
        self.check("document.querySelector('#prova').innerText.includes('Nenhum membro')")
        self.js("document.querySelector('#reset').click()");self.ready("V06","!location.search")
        self.call("Emulation.setDeviceMetricsOverride",width=390,height=844,deviceScaleFactor=1,mobile=False)
        self.open("V01")
        self.check("document.documentElement.scrollWidth<=innerWidth")
        self.snap("05-vinculos-estreito","figure")
        self.open("V05","?periodo=Dia+cr%C3%ADtico")
        self.check("document.documentElement.scrollWidth<=innerWidth")
        self.snap("06-raias-estreito",".matriz")
        self.open("index")
        self.js("document.querySelector('a[href*=hipoteses]').click()");self.ready("Q3")
        self.check("location.hash==='#hipoteses' && document.querySelectorAll('#hipoteses details').length===7 && document.querySelectorAll('#logica details').length===9")
        self.check("!Array.from(document.querySelectorAll('script[src]')).some(x=>/^https?:/.test(x.src))")
        assert self.network<={"file","data","about"},self.network
        print("Esquemas de requisição observados:",sorted(self.network))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("atlas",type=Path);p.add_argument("capturas",type=Path);p.add_argument("--port",type=int,default=9250)
    args=p.parse_args()
    Browser(args.port,args.atlas,args.capturas).journeys()
