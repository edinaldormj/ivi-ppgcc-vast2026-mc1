"""Host de navegador e entrada nativa Qt para a prova offline."""
import os
from pathlib import Path

import qt
import slicer

atlas=Path(os.environ["W4D_ATLAS"]).resolve()
signals=Path(os.environ["W4D_KEY_DIR"])
signals.mkdir(parents=True,exist_ok=True)
widget=slicer.qSlicerWebWidget()
widget.resize(1280,900)
widget.show()
widget.activateWindow()
widget.setUrl((atlas/"index.html").as_uri())
command=signals/"tecla"
ack=signals/"recebida"
keymap={"Enter":(qt.Qt.Key_Return,"\r"),"Tab":(qt.Qt.Key_Tab,"\t"),"ArrowDown":(qt.Qt.Key_Down,"")}


def input_event():
    if not command.is_file():return
    name=command.read_text()
    command.unlink()
    key,text=keymap[name]
    web=widget.webView()
    receiver=web.focusProxy() or web
    for typ in (qt.QEvent.KeyPress,qt.QEvent.KeyRelease):
        qt.QApplication.sendEvent(receiver,qt.QKeyEvent(typ,key,qt.Qt.NoModifier,text))
    ack.write_text(name)


timer=qt.QTimer()
timer.connect("timeout()",input_event)
timer.start(30)
qt.QTimer.singleShot(180000,slicer.util.exit)
