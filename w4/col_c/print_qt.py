"""Script Slicer/Qt. Imprime os três estados de V06 com arquivos locais."""
import json
import os
from pathlib import Path
from urllib.parse import urlencode

import qt
import slicer

atlas=Path(os.environ["W4C_ATLAS"]).resolve()
out=Path(os.environ["W4C_PRINT"]).resolve()
out.mkdir(exist_ok=True,parents=True)
states=[("anterior",{}),("futura",dict(periodo="C",agente="legal",canal="comms_huddle",classe="S0 · futura")),
        ("candidata",dict(classe="S2 · candidata"))]
view=slicer.qSlicerWebWidget()
view.resize(1280,850)
idx=0
observed=[]
probe="""JSON.stringify({ready:document.body.dataset.render, classe:document.querySelector('#classe').value,
estilos:Array.from(document.querySelectorAll('figure [stroke-dasharray]')).map(e=>[e.getAttribute('stroke'),e.getAttribute('stroke-dasharray')]).filter(x=>x[0]).slice(0,4),
legenda:Array.from(document.querySelectorAll('.legenda span')).map(e=>[e.innerText,getComputedStyle(e,'::before').borderTopStyle])})"""


def navigate():
    name,state=states[idx]
    view.setUrl((atlas/"V06.html").as_uri()+"?"+urlencode(state))


def received(script,result):
    if str(script)!=probe:return
    state=json.loads(str(result))
    if state.get("ready")!="ok":
        qt.QTimer.singleShot(100,lambda:view.evalJS(probe))
        return
    observed.append(state)
    view.printToPdf(str(out/(states[idx][0]+".pdf")))


def printed(path,ok):
    global idx
    if not ok:raise RuntimeError(path)
    idx+=1
    if idx<len(states):
        qt.QTimer.singleShot(30,navigate)
    else:
        (out/"estados.json").write_text(json.dumps(observed,ensure_ascii=False,indent=2))
        qt.QTimer.singleShot(100,slicer.util.exit)


view.connect("loadFinished(bool)",lambda ok:qt.QTimer.singleShot(350,lambda:view.evalJS(probe)))
view.connect("evalResult(QString,QString)",received)
view.connect("pdfPrintingFinished(QString,bool)",printed)
navigate()
