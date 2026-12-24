import os, sys, json, shutil, pathlib, nbformat, time
from nbclient import NotebookClient
kit = pathlib.Path("kit"); root = pathlib.Path("/tmp/dg2root")
shutil.rmtree(root, ignore_errors=True); root.mkdir()
shutil.copy(kit / "DG2_kit.zip", root / "DG2_kit.zip")
os.environ.update(DG2_ROOT=str(root), DG2_DRY_RUN="1")
def run(name, patch=None):
    nb = nbformat.read(kit / "notebooks" / name, 4)
    if patch: nb.cells[1].source = nb.cells[1].source.replace('"Qwen/Qwen2.5-7B-Instruct"', f'"{patch}"')
    t = time.time(); NotebookClient(nb, timeout=1200, kernel_name="python3").execute()
    outs = [o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "stream"]
    print(f"== {name} {patch or ''} OK in {time.time()-t:.0f}s"); print("".join(outs)[-1500:])
run("01_generate.ipynb")
# resumability: cut stage1 of model 2 midway by running, truncating, re-running
run("01_generate.ipynb", "fake/model-two")
p = root / "runs/fake__model-two/stage1.jsonl"; lines = p.read_text().splitlines()
p.write_text("\n".join(lines[:5000]) + "\n" + lines[5000][:40])  # simulate a disconnect mid-write
(root / "runs/fake__model-two/stage2.jsonl").unlink()
run("01_generate.ipynb", "fake/model-two")
run("02_score_and_annotate.ipynb")
