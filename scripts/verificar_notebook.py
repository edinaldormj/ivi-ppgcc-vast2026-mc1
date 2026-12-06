"""Executa o notebook de infraestrutura com o kernel Jupyter no mesmo processo."""
from pathlib import Path

import nbformat
from ipykernel.inprocess.manager import InProcessKernelManager


def main():
    path = Path(__file__).resolve().parents[1] / "notebooks/verificar_ambiente.ipynb"
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    manager = InProcessKernelManager()
    manager.start_kernel()
    try:
        for cell in notebook.cells:
            if cell.cell_type == "code":
                result = manager.kernel.shell.run_cell(cell.source, store_history=True)
                result.raise_error()
                print("OK", cell.id)
        state = manager.kernel.shell.user_ns
        spec = state["chart"].to_dict(validate=True)
        dataset = spec["datasets"][spec["data"]["name"]]
        assert len(dataset) == 6
        assert sum(row["mensagens"] for row in dataset) == state["counts"]["mensagens"]
        print(state["counts"])
        print("Especificação Vega-Lite válida, seis canais.")
    finally:
        manager.shutdown_kernel()


if __name__ == "__main__":
    main()
