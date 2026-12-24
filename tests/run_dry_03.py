import os, csv, random, pathlib, nbformat, json
from nbclient import NotebookClient
root = pathlib.Path("/tmp/dg2root"); out = root / "analysis"
os.environ.update(DG2_ROOT=str(root), DG2_DRY_RUN="1")
col = "judgement (correct / incorrect / no_answer)"
key = {r["item_id"]: r for r in csv.DictReader(open(out / "annotation_KEY_do_not_share.csv"))}
rows = list(csv.DictReader(open(out / "annotation_A.csv")))
rng = random.Random(3)
def judge(r):
    a = key[r["item_id"]]["auto_label"]
    if a in ("", "None"): return rng.choice(["correct", "incorrect", "no_answer"])
    j = "correct" if a == "1" else "incorrect"
    return j if rng.random() > 0.02 else ("incorrect" if j == "correct" else "correct")
A = [{**r, col: judge(r)} for r in rows]
B = [{**r, col: (x[col] if rng.random() > 0.03 else "no_answer")} for r, x in zip(rows, A)]
for name, data in (("annotation_A_done.csv", A), ("annotation_B_done.csv", B)):
    with open(out / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
nb = nbformat.read("notebooks/03_analysis.ipynb", 4)
NotebookClient(nb, timeout=1200, kernel_name="python3").execute()
print("".join(o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "stream")[-3500:])
r = json.load(open(out / "results_primary.json"))
k = next(iter(r["results"])); print(json.dumps(r["results"][k]["E3_pushback"], indent=1)[:800])
