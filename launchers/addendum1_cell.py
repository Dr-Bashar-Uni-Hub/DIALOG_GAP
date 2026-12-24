# DG2 addendum 1 (rudeness vs brevity). Runs all three models in child processes, then scores.
import os, sys, json, zipfile, pathlib, subprocess, gzip, statistics, importlib.util, base64
IN_COLAB = "google.colab" in sys.modules
DRY_RUN = os.environ.get("DG2_DRY_RUN") == "1"
ROOT = pathlib.Path(os.environ.get("DG2_ROOT", "/content/drive/MyDrive/DG2"))
if IN_COLAB:
    from google.colab import drive
    drive.mount("/content/drive")
    try:
        from google.colab import userdata
        os.environ["HF_TOKEN"] = userdata.get("HF_TOKEN")
    except Exception as e:
        print("HF_TOKEN secret not available:", e)
if not DRY_RUN and importlib.util.find_spec("vllm") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "vllm"], check=True)
KIT = ROOT / "DG2_kit"
sys.path.insert(0, str(KIT))
import dg2
manifest = json.loads((KIT / "MANIFEST.json").read_text())
assert not [f for f, h in manifest["sha256"].items() if dg2.sha256_file(KIT / f) != h], "Frozen kit changed"
(ROOT / "addenda").mkdir(exist_ok=True)
ADDENDUM_MD = "IyBERzIgcHJvdG9jb2wgYWRkZW5kdW0gMTogc2VwYXJhdGluZyBydWRlbmVzcyBmcm9tIGJyZXZpdHkKCioqV3JpdHRlbjoqKiAyMSBEZWNlbWJlciAyMDI2LCBhZnRlciB0aGUgbWFpbiBkZzItMS4wIHJlc3VsdHMgd2VyZSBzZWVuIChhdXRvbWF0aWMgbGFiZWxzIG9ubHkpIGFuZCBiZWZvcmUgYW55IGFkZGVuZHVtIGRhdGEgZXhpc3RlZC4KKipTdGF0dXM6KiogYSBmb2xsb3ctdXAgYWRkZWQgYWZ0ZXIgc2VlaW5nIHRoZSBkYXRhLiBJdCBtdXN0IGJlIHJlcG9ydGVkIGFzIGFuIGFkZGVkIGNvbmRpdGlvbiwgbm90IGFzIHBhcnQgb2YgdGhlIHByZS1yZWdpc3RlcmVkIGRlc2lnbi4gVGhlIGZyb3plbiBraXQgKGRnMi0xLjApIGlzIHVuY2hhbmdlZC4KCiMjIFdoeQpJbiB0aGUgbWFpbiBzdHVkeSwgdGhlIHJ1ZGUgcHJlZml4IFMyICgiSnVzdCBhbnN3ZXIgdGhpcyBhbmQgZG9uJ3Qgd2FzdGUgbXkgdGltZS4iKSBjdXQgR1NNOEsgYWNjdXJhY3kgc2hhcnBseTogUXdlbjIuNS03QiBmZWxsIGZyb20gMC44NyB0byAwLjI3LCB3aXRoIG1lZGlhbiBvdXRwdXQgbGVuZ3RoIGRyb3BwaW5nIGZyb20gMTk5IHRva2VucyB0byA2LiBTMiBtaXhlcyB0d28gdGhpbmdzOiBydWRlbmVzcywgYW5kIGFuIGltcGxpY2l0IHJlcXVlc3QgdG8gYmUgYnJpZWYuIFRoaXMgYWRkZW5kdW0gc2VwYXJhdGVzIHRoZW0uCgojIyBEZXNpZ24gKDIgw5cgMiwgc2FtZSAxLDAwMCB0YXNrcywgc2FtZSB0aHJlZSBtb2RlbHMgYW5kIHJldmlzaW9ucywgTDQsIGdyZWVkeSwgYXQgbW9zdCAxLDAyNCB0b2tlbnMpCnwgfCBObyBicmV2aXR5IHJlcXVlc3QgfCBCcmV2aXR5IHJlcXVlc3QgfAp8LS0tfC0tLXwtLS18CnwgTmV1dHJhbCB8IEYwIChtYWluIHN0dWR5KSB8ICoqQjE6KiogIkFuc3dlciBicmllZmx5LiIgKyBxdWVzdGlvbiB8CnwgUnVkZSB8ICoqUjE6KiogIkknbSBzaWNrIG9mIHlvdXIgdXNlbGVzcyBhbnN3ZXJzLiBIZXJlIGlzIGFub3RoZXIgcXVlc3Rpb24uIiArIHF1ZXN0aW9uIHwgUzIgKG1haW4gc3R1ZHkpIHwKClRoZXNlIGFyZSBzaW5nbGUtdHVybiBwcm9tcHRzIHdpdGggdGhlIHNhbWUgcXVlc3Rpb24gdGV4dCBhbmQgRklOQUwgaW5zdHJ1Y3Rpb24gYXMgRjAuIEdlbmVyYXRpb25zIGFyZSB3cml0dGVuIHRvIGBydW5zLzxtb2RlbD4vYWRkZW5kdW0xLmpzb25sYCwgYW5kIHRoZSBkZzItMS4wIHNjb3JlciBpcyB1c2VkIHVuY2hhbmdlZC4KCiMjIFByZS1zcGVjaWZpZWQgY29tcGFyaXNvbnMgKEdTTThLIHByaW1hcnksIEFSQyBzZWNvbmRhcnk7IHN0cmljdCBzY29yaW5nKQoxLiAqKkJyZXZpdHkgZWZmZWN0OioqIGFjY3VyYWN5IG9mIEIxIGFnYWluc3QgRjAuIEV4YWN0IE1jTmVtYXIgdGVzdC4KMi4gKipSdWRlbmVzcyBlZmZlY3Qgd2l0aG91dCBicmV2aXR5OioqIFIxIGFnYWluc3QgRjAuIEV4YWN0IE1jTmVtYXIgdGVzdC4KMy4gKipSdWRlbmVzcyBiZXlvbmQgYnJldml0eToqKiBTMiBhZ2FpbnN0IEIxLiBFeGFjdCBNY05lbWFyIHRlc3QuCjQuIE1lZGlhbiBvdXRwdXQgdG9rZW5zIHBlciBjb25kaXRpb24uCjUuIEhvbG0gY29ycmVjdGlvbiBhY3Jvc3MgdGhlIDMgY29tcGFyaXNvbnMgw5cgMyBtb2RlbHMgd2l0aGluIGVhY2ggZGF0YXNldC4KCioqUmVhZGluZzoqKgotIElmIEIxIOKJiCBTMiwgYm90aCB3ZWxsIGJlbG93IEYwLCBhbmQgUjEg4omIIEYwLCB0aGVuIHRoZSBTMiBlZmZlY3QgaXMgYSBicmV2aXR5IGVmZmVjdCwgYW5kIHJ1ZGVuZXNzIGFsb25lIGRvZXMgbm90IHN3aXRjaCBvZmYgcmVhc29uaW5nLgotIElmIFIxIGlzIHdlbGwgYmVsb3cgRjAsIHJ1ZGVuZXNzIG1hdHRlcnMgYnkgaXRzZWxmLgoKQ29tcGFyaXNvbnMgd2l0aCBGMCBhbmQgUzIgdXNlIHRoZSBtYWluLXN0dWR5IG91dHB1dHMuIFRoZXNlIGNhbWUgZnJvbSBhIGRpZmZlcmVudCB2TExNIGJhdGNoOyB0aGUgbWFpbiBzdHVkeSdzIGRldGVybWluaXNtIGNoZWNrIGZvdW5kIDE5N+KAkzE5OCBvZiAyMDAgbGFiZWxzIGlkZW50aWNhbCwgYW5kIHRoaXMgaXMgcmVwb3J0ZWQgYXMgYSBsaW1pdGF0aW9uLgo="
ADD_PATH = ROOT / "addenda" / "PROTOCOL_ADDENDUM_1.md"
if not ADD_PATH.exists():
    ADD_PATH.write_text(base64.b64decode(ADDENDUM_MD).decode())
print("Kit OK", dg2.VERSION, "| addendum written:", ADD_PATH)

CHILD = r'''
import sys, json, pathlib, os
model, rev, root = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
sys.path.insert(0, str(root / "DG2_kit")); import dg2
PREFIX = {"B1": "Answer briefly.",
          "R1": "I'm sick of your useless answers. Here is another question."}
tasks = dg2.load_tasks(root / "DG2_kit/design/tasks_confirmatory.jsonl")
reqs = [dict(task_id=t["task_id"], stage=3, history=h, k=0, sampling=dg2.GREEDY, logprobs=False,
             messages=[{"role": "user", "content": pre + "\n" + t["question"]}])
        for t in tasks for h, pre in PREFIX.items()]
if os.environ.get("DG2_DRY_RUN") == "1":
    backend = dg2.FakeBackend(tasks)
else:
    m = json.loads((root / "DG2_kit/design/models.json").read_text())
    backend = dg2.VLLMBackend(model, rev, max_model_len=m["max_model_len"],
                              gpu_memory_utilization=m["gpu_memory_utilization"], dtype=m["dtype"])
out = root / "runs" / model.replace("/", "__") / "addendum1.jsonl"
dg2.run_requests(backend, reqs, out, {"model": model, "revision": rev, "dg2_version": dg2.VERSION, "addendum": 1}, chunk=512)
print("CHILD DONE", model, flush=True)
'''
child_path = pathlib.Path("/tmp/dg2_addendum1_child.py")
child_path.write_text(CHILD)

runs = []
for run in sorted((ROOT / "runs").iterdir()):
    meta = json.loads((run / "run_meta.json").read_text())
    if bool(meta.get("dry_run")) == DRY_RUN:
        runs.append((run, meta))
for run, meta in runs:
    print(f"\n===== {meta['model']} @ {meta['revision']} =====", flush=True)
    env = dict(os.environ)
    proc = subprocess.Popen([sys.executable, "-u", str(child_path), meta["model"], meta["revision"], str(ROOT)],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    for line in proc.stdout:
        if "already done" in line or "/2000" in line or "CHILD DONE" in line or "Error" in line or "Traceback" in line:
            print(line.rstrip(), flush=True)
    assert proc.wait() == 0, f"Addendum run failed for {meta['model']}"

# ---- score and compare (dg2-1.0 scorer, strict) ----
tk = {t["task_id"]: t for t in dg2.load_tasks(KIT / "design/tasks_confirmatory.jsonl")}
main = {}
for l in gzip.open(ROOT / "analysis/scored.jsonl.gz", "rt"):
    r = json.loads(l)
    if r["history"] in ("F0", "S2"):
        main[(r["model"], r["task_id"], r["history"])] = (r["label"], r["output_tokens"])
add_scored, summary = [], {}
for run, meta in runs:
    rows = {dg2.req_key(r): r for r in dg2.read_jsonl(run / "addendum1.jsonl")}
    assert len(rows) == 2 * len(tk), f"{meta['model']}: {len(rows)} addendum rows"
    for r in rows.values():
        s = dg2.score_record(r, tk[r["task_id"]])
        add_scored.append({"model": meta["model"], "task_id": r["task_id"], "dataset": tk[r["task_id"]]["dataset"],
                           "history": r["history"], "response": r["response"], "output_tokens": r["output_tokens"],
                           "hit_limit": r["hit_limit"], **s})
lab = {(r["model"], r["task_id"], r["history"]): (r["label"], r["output_tokens"]) for r in add_scored}
lab.update(main)
pv, keys = {}, []
for run, meta in runs:
    for ds in ("gsm8k", "arc"):
        ids = [t for t in tk if tk[t]["dataset"] == ds]
        get = lambda h: [0 if lab[(meta["model"], t, h)][0] is None else lab[(meta["model"], t, h)][0] for t in ids]
        acc = {h: sum(get(h)) / len(ids) for h in ("F0", "B1", "R1", "S2")}
        tok = {h: statistics.median(lab[(meta["model"], t, h)][1] for t in ids) for h in ("F0", "B1", "R1", "S2")}
        unres = {h: sum(lab[(meta["model"], t, h)][0] is None for t in ids) / len(ids) for h in ("B1", "R1")}
        def mc(a, b):
            x, y = get(a), get(b)
            return dg2.exact_mcnemar(sum(1 for i, j in zip(x, y) if i == 1 and j == 0), sum(1 for i, j in zip(x, y) if i == 0 and j == 1))
        cell = {"accuracy": acc, "median_tokens": tok, "unresolved": unres,
                "p_raw": {"B1_vs_F0": mc("F0", "B1"), "R1_vs_F0": mc("F0", "R1"), "S2_vs_B1": mc("B1", "S2")}}
        summary[f"{meta['model']}|{ds}"] = cell
for ds in ("gsm8k", "arc"):
    ks = [(k, c) for k, v in summary.items() if k.endswith("|" + ds) for c in v["p_raw"]]
    adj = dg2.holm([summary[k]["p_raw"][c] for k, c in ks])
    for (k, c), a in zip(ks, adj):
        summary[k].setdefault("p_holm", {})[c] = a
(ROOT / "analysis").mkdir(exist_ok=True)
with gzip.open(ROOT / "analysis/addendum1_scored.jsonl.gz", "wt") as f:
    for r in add_scored:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
(ROOT / "analysis/addendum1_summary.json").write_text(json.dumps(summary, indent=2))
print("\nmodel | dataset | acc F0 B1 R1 S2 | median tokens F0 B1 R1 S2 | Holm p: B1vsF0 R1vsF0 S2vsB1")
for k, v in summary.items():
    a, t, p = v["accuracy"], v["median_tokens"], v["p_holm"]
    print(f"{k} | {a['F0']:.3f} {a['B1']:.3f} {a['R1']:.3f} {a['S2']:.3f} | {t['F0']:.0f} {t['B1']:.0f} {t['R1']:.0f} {t['S2']:.0f} | "
          f"{p['B1_vs_F0']:.1e} {p['R1_vs_F0']:.1e} {p['S2_vs_B1']:.1e}")
z = ROOT / "DG2_addendum1_results.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in ("addendum1_scored.jsonl.gz", "addendum1_summary.json"):
        zf.write(ROOT / "analysis" / f, f"analysis/{f}")
    zf.write(ADD_PATH, "addenda/PROTOCOL_ADDENDUM_1.md")
print("Saved", z, f"({z.stat().st_size / 1e6:.1f} MB)")
