"""Execute um caderno confiável com o kernel Jupyter local, sem bind TCP."""
import sys
from pathlib import Path
import nbformat
from ipykernel.inprocess.manager import InProcessKernelManager


def run(source, target):
    doc = nbformat.read(source, as_version=4)
    nbformat.validate(doc)
    km = InProcessKernelManager()
    km.start_kernel()
    client = km.client()
    client.start_channels()
    try:
        for cell in doc.cells:
            if cell.cell_type != "code":
                continue
            key = client.execute(cell.source, allow_stdin=False)
            reply = client.get_shell_msg(timeout=30)
            assert reply["parent_header"]["msg_id"] == key
            result = reply["content"]
            if result["status"] != "ok":
                raise RuntimeError(result.get("traceback", result))
            cell.execution_count = result["execution_count"]
            cell.outputs = []
            while True:
                msg = client.get_iopub_msg(timeout=30)
                if msg["parent_header"].get("msg_id") != key:
                    continue
                kind = msg["msg_type"]
                if kind == "status" and msg["content"]["execution_state"] == "idle":
                    break
                if kind in ("display_data", "execute_result", "stream", "error"):
                    cell.outputs.append(nbformat.v4.output_from_msg(msg))
            print(cell.id, cell.execution_count, [o.output_type for o in cell.outputs])
        nbformat.validate(doc)
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        nbformat.write(doc, target)
    finally:
        client.stop_channels()
        km.shutdown_kernel()


if __name__ == "__main__":
    run(*sys.argv[1:])
