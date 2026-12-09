"""Executa células IPython em ordem, sem abrir sockets nem gravar saídas restritas."""
import argparse
from pathlib import Path
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
from traitlets.config import Config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("notebook", type=Path)
    path = parser.parse_args().notebook
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    config = Config()
    config.HistoryManager.enabled = False
    shell = InteractiveShell.instance(config=config)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            with capture_output():
                outcome = shell.run_cell(cell.source, store_history=False)
            outcome.raise_error()
            print("OK", cell.id)
    if "chart" in shell.user_ns:
        shell.user_ns["chart"].to_dict(validate=True)
        print("Vega-Lite validado")


if __name__ == "__main__":
    main()
