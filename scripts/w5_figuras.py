"""Reproduz os painéis editoriais a partir de especificações congeladas do Atlas."""
from pathlib import Path
from sys import argv
import vl_convert as vl
from w4.col_c.check import specs

FIG = {"F01": ("V01", 0), "F02": ("V02", 0), "F03": ("V03", 2),
       "F04": ("V05", 0), "F05": ("V04", 2), "F06": ("Q3", 0),
       "F07": ("V06", 0), "F08": ("V07", 2), "F09": ("V04", 1)}

if __name__ == "__main__":
    root, out = map(Path, argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    for name, (page, i) in FIG.items():
        spec = specs(root / "atlas", page)[i]
        png = vl.vegalite_to_png(spec, scale=2, allowed_base_urls=[])
        (out / (name+".png")).write_bytes(png)
