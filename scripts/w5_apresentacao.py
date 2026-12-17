"""Confere a estrutura da apresentação e a origem das figuras do pacote autorizado."""
from pathlib import Path
import re
import sys
from xml.etree.ElementTree import fromstring
from zipfile import ZipFile


def check(root):
    with ZipFile(root / "Apresentacao_221B.pptx") as z:
        assert z.testzip() is None
        names = z.namelist()
        assert len([n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]) == 13
        assert all(n.endswith(".png") for n in names if n.startswith("ppt/media/"))
        tables = []
        for i in range(1, 14):
            doc = fromstring(z.read(f"ppt/slides/slide{i}.xml"))
            text = " ".join(t.text or "" for t in doc.findall(".//{*}t"))
            assert len(text) > 100 and ("MINI-CHALLENGE 1" if i == 1 else "MC1") in text, i
            if doc.find(".//{*}tbl") is not None:
                tables.append(i)
        assert tables == [4, 6, 8, 10, 11]
        for i, (slide, figure) in enumerate([(2,1), (3,4), (5,5), (7,3), (9,6)], 2):
            rel = fromstring(z.read(f"ppt/slides/_rels/slide{slide}.xml.rels"))
            path = f"media/image{i}.png"
            assert any(r.get("Target").endswith(path) for r in rel)
            assert z.read("ppt/"+path) == (root / f"figuras/F{figure:02}.png").read_bytes()
    print("13 slides, cinco tabelas nativas e cinco figuras idênticas às do Atlas.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
