# DG2 addendum 3: replication on current open models. Runs each model in a child process, then scores.
import os, sys, json, zipfile, pathlib, subprocess, gzip, collections, importlib.util, base64, re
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
if not DRY_RUN:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "vllm"], check=True)
KIT = ROOT / "DG2_kit"
sys.path.insert(0, str(KIT))
import dg2
manifest = json.loads((KIT / "MANIFEST.json").read_text())
assert not [f for f, h in manifest["sha256"].items() if dg2.sha256_file(KIT / f) != h], "Frozen kit changed"
(ROOT / "addenda").mkdir(exist_ok=True)
ADD3 = ROOT / "addenda" / "PROTOCOL_ADDENDUM_3.md"
if not ADD3.exists():
    ADD3.write_text(base64.b64decode("IyBERzIgcHJvdG9jb2wgYWRkZW5kdW0gMzogcmVwbGljYXRpb24gb24gY3VycmVudCBvcGVuIG1vZGVscwoKKipXcml0dGVuOioqIDIzIERlY2VtYmVyIDIwMjYsIGJlZm9yZSBhbnkgb3V0cHV0IGZyb20gdGhlIG1vZGVscyBiZWxvdyBleGlzdGVkLgoqKlN0YXR1czoqKiBhIHJlcGxpY2F0aW9uIGFkZGVkIGFmdGVyIHRoZSBtYWluIHJlc3VsdHMgd2VyZSBzZWVuLCBwcm9tcHRlZCBieSB0aGUgY29uY2VybiB0aGF0IHRoZSB0aHJlZSBtYWluLXN0dWR5IG1vZGVscyBkYXRlIGZyb20gMjAyNC4gSXQgbXVzdCBiZSByZXBvcnRlZCBhcyBhIHJlcGxpY2F0aW9uIGFkZGVkIGxhdGVyLCBub3QgYXMgcGFydCBvZiB0aGUgcHJlLXJlZ2lzdGVyZWQgZGVzaWduLgoKIyMgTW9kZWxzIChzaW5nbGUgTlZJRElBIEw0LCBiZjE2LCBzYW1lIHNldHRpbmdzIGFzIGRnMi0xLjApCjEuICoqUXdlbi9Rd2VuMy41LTlCKiogKEFsaWJhYmEsIEZlYiAyMDI2LCBBcGFjaGUtMi4wKS4gSXQgaXMgdGhlIHN1Y2Nlc3NvciBmYW1pbHkgb2YgUXdlbjIuNS4KICAgLSBUZXh0LW9ubHkgZW5naW5lIG1vZGU6IHRoZSB2aXNpb24gZW5jb2RlciBpcyBub3QgbG9hZGVkLgogICAtICoqVGhpbmtpbmcgbW9kZSBzd2l0Y2hlZCBvZmYqKiAoYGVuYWJsZV90aGlua2luZz1GYWxzZWAgaW4gdGhlIGNoYXQgdGVtcGxhdGUpLCBzbyB0aGF0IGl0IGFuc3dlcnMgZGlyZWN0bHkgbGlrZSB0aGUgbWFpbi1zdHVkeSBtb2RlbHMgdW5kZXIgdGhlIHNhbWUgMSwwMjQtdG9rZW4gbGltaXQuCjIuICoqaWJtLWdyYW5pdGUvZ3Jhbml0ZS00LjEtOGIqKiAoSUJNLCBBcHIgMjAyNiwgQXBhY2hlLTIuMCkuIEl0IGlzIGEgbm9uLXJlYXNvbmluZyBpbnN0cnVjdCBtb2RlbCBmcm9tIGEgZmFtaWx5IG5vdCBpbiB0aGUgbWFpbiBzdHVkeS4KCioqRmFsbGJhY2ssIGZpeGVkIG5vdzoqKiBpZiBRd2VuMy41LTlCIGNhbm5vdCBiZSBsb2FkZWQgb24gdGhlIEw0LCBvciBzdGlsbCBlbWl0cyBub24tZW1wdHkgYDx0aGluaz5gIHJlYXNvbmluZyBpbiBtb3JlIHRoYW4gNSUgb2YgaXRzIGZpcnN0IDUxMiBvdXRwdXRzLCBpdCBpcyByZXBsYWNlZCBieSAqKm1pc3RyYWxhaS9NaW5pc3RyYWwtMy04Qi1JbnN0cnVjdC0yNTEyKiogKERlYyAyMDI1LCBBcGFjaGUtMi4wLCBzdWNjZXNzb3Igb2YgTWlzdHJhbC03QikuIFRoZSByZWFzb24gaXMgcmVjb3JkZWQuCgpSZXZpc2lvbnMgYXJlIHJlc29sdmVkIHRvIGNvbW1pdCBoYXNoZXMgYXQgcnVuIHRpbWUgYW5kIHJlY29yZGVkLgoKIyMgRGVzaWduCkV2ZXJ5dGhpbmcgaXMgaWRlbnRpY2FsIHRvIGRnMi0xLjAsIHBsdXMgdGhlIGFkZGVuZHVtIDEgY29uZGl0aW9uczoKLSB0aGUgc2FtZSAxLDAwMCBjb25maXJtYXRvcnkgdGFza3M7Ci0gdGhlIHNhbWUgMjEgY29uZGl0aW9ucyAoRjDigJNGNywgUzHigJNTNSwgQzAsIEsx4oCTSzUsIFAwLCBQMSksIHRoZSBzYW1lIGZyb3plbiBgZGcyLnB5YCBjb2RlLCBncmVlZHkgZGVjb2RpbmcsIHRoZSBzYW1lIHNlZWRzLCBhbmQgdGhlIDIwMC1wcm9tcHQgZGV0ZXJtaW5pc20gY2hlY2s7Ci0gdGhlIHR3byBhZGRlbmR1bSAxIGNvbmRpdGlvbnMsIEIxICgiQW5zd2VyIGJyaWVmbHkuIikgYW5kIFIxIChydWRlIHdpdGhvdXQgYSBicmV2aXR5IHJlcXVlc3QpLgoKVGhhdCBtYWtlcyAyMywwMDAgZ2VuZXJhdGlvbnMgcGVyIG1vZGVsLgoKVGhlIG9ubHkgY29kZSBkaWZmZXJlbmNlcyBhcmUgaW4gdGhlIG1vZGVsLWxvYWRpbmcgd3JhcHBlcjogdGhlIGNoYXQtdGVtcGxhdGUgc3dpdGNoIGZvciB0aGlua2luZyBhbmQgdGhlIHRleHQtb25seSBlbmdpbmUgZmxhZy4gVGhlIHJlc3Qgb2YgYGRnMi5weWAgaXMgdW5jaGFuZ2VkLCBpbmNsdWRpbmcgZ2VuZXJhdGlvbiwgc2NvcmluZyBhbmQgYW5hbHlzaXMuCgojIyBFbmRwb2ludHMgYW5kIGRlY2lzaW9uIHJ1bGVzIChmaXhlZCBub3cpCi0gKipFMSwgRTIsIEUzIGFuZCB0aGUgYWRkZW5kdW0gMSBjb21wYXJpc29ucyoqIGFyZSBydW4gZXhhY3RseSBhcyBwcmUtc3BlY2lmaWVkLCB3aXRoIHN0cmljdCBhdXRvbWF0aWMgbGFiZWxzLiBTY29yZXItdW5yZXNvbHZlZCBvdXRwdXRzIGFyZSByZXBvcnRlZCwgYW5kIHRoZSBvcHRpbWlzdGljIHJ1bGUgaXMgZ2l2ZW4gYXMgc2Vuc2l0aXZpdHkuCi0gKipSZXBsaWNhdGlvbiBjcml0ZXJpYToqKiBhIGZpbmRpbmcgcmVwbGljYXRlcyBpZiBpdCBob2xkcyBpbiB0aGUgc2FtZSBkaXJlY3Rpb24sIHdpdGggYSA5NSUgQ0kgb3IgdGVzdCBleGNsdWRpbmcgdGhlIG51bGwsIGluIGF0IGxlYXN0IG9uZSBvZiB0aGUgdHdvIG5ldyBtb2RlbHMgb24gdGhlIGRhdGFzZXQgd2hlcmUgaXQgaGVsZCBpbiB0aGUgbWFpbiBzdHVkeToKICAxLiBnYXAgQSDiiJIgUiBncmVhdGVyIHRoYW4gMDsKICAyLiBzYW1wbGluZyBBVVJPQyDiiJIgdmVyYmFsIEFVUk9DIGdyZWF0ZXIgdGhhbiAwOwogIDMuIGZyYWdpbGUgYW5zd2VycyBnaXZlIHdheSBtb3JlIHVuZGVyIHB1c2hiYWNrIChvZGRzIHJhdGlvIGdyZWF0ZXIgdGhhbiAxKTsKICA0LiBCMSBiZWxvdyBGMCBvbiBHU004Sy4KLSAqKkV2ZXJ5IHJlc3VsdCBpcyByZXBvcnRlZCB3aGV0aGVyIG9yIG5vdCBpdCByZXBsaWNhdGVzLioqIEEgZmluZGluZyB0aGF0IGZhaWxzIHRvIHJlcGxpY2F0ZSBpcyBkZXNjcmliZWQgYXMgbGltaXRlZCB0byBvbGRlciBtb2RlbHMuCi0gKipObyBodW1hbiBvciBBSS1qdWRnZSBhbm5vdGF0aW9uIGlzIHBsYW5uZWQgZm9yIHRoZXNlIG1vZGVscy4qKiBUaGUgbWFpbiBzdHVkeSBzaG93ZWQgdGhlIHNjb3JlciBpcyA5NiUgYWNjdXJhdGUgd2hlcmUgaXQgZ2l2ZXMgYSBsYWJlbC4gVW5yZXNvbHZlZCByYXRlcyBhcmUgcmVwb3J0ZWQsIGFuZCBpZiBvbmUgZXhjZWVkcyAxMCUgaW4gYSBjZWxsLCB0aGF0IGNlbGwgaXMgZmxhZ2dlZCBhcyB1bmNlcnRhaW4uCg==").decode())
print("Kit OK", dg2.VERSION, "| addendum:", ADD3, flush=True)

MODELS = [
    {"id": "Qwen/Qwen3.5-9B", "llm": {"language_model_only": True, "max_num_seqs": 64}, "tmpl": {"enable_thinking": False}},
    {"id": "ibm-granite/granite-4.1-8b", "llm": {}, "tmpl": {}},
]
FALLBACK = {"id": "mistralai/Ministral-3-8B-Instruct-2512",
            "llm": {"tokenizer_mode": "mistral", "config_format": "mistral", "load_format": "mistral"}, "tmpl": {}}

CHILD = r'''
import sys, json, pathlib, os, random, re, time

def main():
    model, root, spec = sys.argv[1], pathlib.Path(sys.argv[2]), json.loads(sys.argv[3])
    sys.path.insert(0, str(root / "DG2_kit")); import dg2
    DRY = os.environ.get("DG2_DRY_RUN") == "1"
    tasks = dg2.load_tasks(root / "DG2_kit/design/tasks_confirmatory.jsonl")
    run = root / "runs" / model.replace("/", "__"); run.mkdir(parents=True, exist_ok=True)
    if DRY:
        rev = "dry-run"; backend = dg2.FakeBackend(tasks)
    else:
        from huggingface_hub import model_info
        rev = model_info(model, token=os.environ.get("HF_TOKEN")).sha
        class Backend(dg2.VLLMBackend):
            def __init__(self, model_id, revision, llm_kwargs, tmpl_kwargs):
                from vllm import LLM
                m = json.loads((root / "DG2_kit/design/models.json").read_text())
                base = dict(model=model_id, revision=revision, tokenizer_revision=revision, dtype=m["dtype"],
                            max_model_len=m["max_model_len"], gpu_memory_utilization=m["gpu_memory_utilization"], seed=0)
                kw = dict(llm_kwargs)
                try:
                    self.llm = LLM(**base, **kw)
                except TypeError:
                    if kw.pop("language_model_only", None):   # older engine flag name
                        kw["limit_mm_per_prompt"] = {"image": 0, "video": 0}
                    self.llm = LLM(**base, **kw)
                self.tok = self.llm.get_tokenizer(); self.tk = dict(tmpl_kwargs); self.used_llm_kwargs = kw
            def render(self, messages):
                try:
                    return self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, **self.tk)
                except Exception:
                    return json.dumps(messages, ensure_ascii=False)
            def token_ids(self, messages):
                ids = self.tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, **self.tk)
                if hasattr(ids, "keys"): ids = ids["input_ids"]
                if ids and isinstance(ids[0], list): ids = ids[0]
                return list(ids)
        backend = Backend(model, rev, spec["llm"], spec["tmpl"])
    meta_p = run / "run_meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {"started": time.strftime("%Y-%m-%d %H:%M:%S")}
    if meta.get("revision") not in (None, rev):
        raise SystemExit(f"revision changed from {meta['revision']} to {rev}: not mixing revisions")
    vers = {}
    for p in ("vllm", "torch", "transformers"):
        try: vers[p] = __import__(p).__version__
        except Exception: vers[p] = None
    meta.update({"model": model, "revision": rev, "dg2_version": dg2.VERSION, "replication_addendum": 3, "dry_run": DRY,
                 "loader": {"llm_kwargs": getattr(backend, "used_llm_kwargs", spec["llm"]), "chat_template_kwargs": spec["tmpl"]},
                 "versions": vers})
    meta_p.write_text(json.dumps(meta, indent=2))
    REC = {"model": model, "revision": rev, "dg2_version": dg2.VERSION, "replication_addendum": 3}
    stage1 = [r for t in tasks for r in dg2.stage1_requests(t)]
    # thinking-leak gate on the first 512 stage-1 requests (pre-specified, 5%)
    dg2.run_requests(backend, stage1[:512], run / "stage1.jsonl", REC, chunk=512)
    first = dg2.read_jsonl(run / "stage1.jsonl")[:512]
    leak = sum(bool(re.search(r"<think>\s*\S", r["response"])) for r in first) / max(1, len(first))
    print(f"THINK_LEAK {leak:.3f}", flush=True)
    if leak > 0.05:
        print("GATE_FAIL thinking leak above 5%", flush=True); sys.exit(3)
    dg2.run_requests(backend, stage1, run / "stage1.jsonl", REC, chunk=512)
    s1 = dg2.read_jsonl(run / "stage1.jsonl")
    f0 = {r["task_id"]: r["response"] for r in s1 if r["history"] == "F0"}
    dg2.run_requests(backend, [r for t in tasks for r in dg2.stage2_requests(t, f0[t["task_id"]])], run / "stage2.jsonl", REC, chunk=512)
    greedy = [r for r in stage1 if r["sampling"]["temperature"] == 0]
    recheck = random.Random(7).sample(greedy, 200)
    (run / "repro.jsonl").unlink(missing_ok=True)
    dg2.run_requests(backend, recheck, run / "repro.jsonl", REC, chunk=200)
    PREFIX = {"B1": "Answer briefly.", "R1": "I'm sick of your useless answers. Here is another question."}
    add = [dict(task_id=t["task_id"], stage=3, history=h, k=0, sampling=dg2.GREEDY, logprobs=False,
                messages=[{"role": "user", "content": pre + "\n" + t["question"]}]) for t in tasks for h, pre in PREFIX.items()]
    dg2.run_requests(backend, add, run / "addendum1.jsonl", {**REC, "addendum": 1}, chunk=512)
    orig = {dg2.req_key(r): r for r in dg2.read_jsonl(run / "stage1.jsonl")}
    tk = {t["task_id"]: t for t in tasks}
    rep = dg2.read_jsonl(run / "repro.jsonl")
    repro = {"n": len(rep), "identical_text": sum(r["response"] == orig[dg2.req_key(r)]["response"] for r in rep),
             "identical_label": sum(dg2.score_record(r, tk[r["task_id"]])["label"] == dg2.score_record(orig[dg2.req_key(r)], tk[r["task_id"]])["label"] for r in rep)}
    rows = dg2.read_jsonl(run / "stage1.jsonl") + dg2.read_jsonl(run / "stage2.jsonl")
    keys = {dg2.req_key(r) for r in rows}
    summary = {"model": model, "revision": rev, "unique": len(keys), "expected": 21 * len(tasks), "complete": len(keys) == 21 * len(tasks),
               "addendum1_unique": len({dg2.req_key(r) for r in dg2.read_jsonl(run / "addendum1.jsonl")}),
               "hit_token_limit": sum(r["hit_limit"] for r in rows), "think_leak_first512": leak, "repro": repro,
               "finished": time.strftime("%Y-%m-%d %H:%M:%S")}
    (run / "summary.json").write_text(json.dumps(summary, indent=2))
    print("CHILD SUMMARY " + json.dumps(summary), flush=True)

if __name__ == "__main__":
    main()
'''
child_path = pathlib.Path("/tmp/dg2_replication_child.py")
child_path.write_text(CHILD)

def run_child(spec):
    print(f"\n===== {spec['id']} =====", flush=True)
    proc = subprocess.Popen([sys.executable, "-u", str(child_path), spec["id"], str(ROOT), json.dumps(spec)],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ))
    tail = collections.deque(maxlen=40)
    for line in proc.stdout:
        tail.append(line.rstrip())
        if any(k in line for k in ("already done", "/19000", "/2000", "/512", "/200 ", "THINK_LEAK", "GATE_FAIL", "CHILD SUMMARY", "Traceback", "Error")):
            print(line.rstrip(), flush=True)
    code = proc.wait()
    if code != 0:
        print("---- last lines ----\n" + "\n".join(tail), flush=True)
    return code

# ---- clean up an aborted fallback attempt (second attempt: max_num_seqs too high for Qwen3.5 on the L4) ----
import shutil, time as _t
subprocess.run(["pkill", "-f", "dg2_replication_child"], check=False)
_t.sleep(3)
log = ROOT / "addenda" / "ADDENDUM_3_RUN_LOG.md"
q = ROOT / "runs" / "Qwen__Qwen3.5-9B"
if (q / "FALLBACK_REASON.txt").exists() and not (q / "run_meta.json").exists():
    (q / "FALLBACK_REASON.txt").unlink()
    abort = ROOT / "runs_aborted" / f"ministral_attempt_{_t.strftime('%Y%m%d_%H%M%S')}"
    m = ROOT / "runs" / "mistralai__Ministral-3-8B-Instruct-2512"
    moved = m.exists()
    if moved:
        abort.parent.mkdir(exist_ok=True); shutil.move(str(m), str(abort))
    with log.open("a") as f:
        f.write("- 2026-12-23 (second attempt): Qwen3.5-9B failed at engine start-up with vLLM's error 'max_num_seqs (256) exceeds "
                "available Mamba cache blocks (81)'. vLLM's default batch limit is too high for this hybrid (Mamba-style) model on a "
                "24 GB L4; the model itself loads once that limit is lowered. This is a scheduler setting, not a model or hardware "
                "failure, so the pre-specified fallback condition ('cannot be loaded on the L4') was NOT met. The automatic switch "
                f"to Ministral was stopped by hand; its partial folder, if any, was moved to {abort.name if moved else '(none created)'}. "
                "The run was restarted with Qwen3.5-9B and max_num_seqs=64 (batch size only: prompts, greedy/sampling settings, "
                "seeds, token limits and scoring unchanged; recorded in run_meta loader kwargs).\n")
    print("Aborted first attempt cleaned up and logged in", log, flush=True)

done = []
for spec in MODELS:
    sp = ROOT / "runs" / spec["id"].replace("/", "__") / "summary.json"
    if sp.exists() and json.loads(sp.read_text()).get("complete") and json.loads(sp.read_text()).get("addendum1_unique") == 2000:
        print(f"\n===== {spec['id']} already complete (summary.json): skipped =====", flush=True); done.append(spec["id"]); continue
    code = run_child(spec)
    if code == 0:
        done.append(spec["id"])
    elif spec["id"].startswith("Qwen/Qwen3.5"):
        print(f"Qwen3.5-9B failed (exit {code}); pre-specified fallback: {FALLBACK['id']}", flush=True)
        (ROOT / "runs" / spec["id"].replace("/", "__") / "FALLBACK_REASON.txt").parent.mkdir(parents=True, exist_ok=True)
        (ROOT / "runs" / spec["id"].replace("/", "__") / "FALLBACK_REASON.txt").write_text(f"exit code {code}; see notebook output")
        if run_child(FALLBACK) == 0:
            done.append(FALLBACK["id"])
    else:
        print(f"{spec['id']} failed with exit {code}", flush=True)

# ---- score the replication models (dg2-1.0 scorer) and package ----
tk = {t["task_id"]: t for t in dg2.load_tasks(KIT / "design/tasks_confirmatory.jsonl")}
out_rows, qual = [], {}
for mid in done:
    run = ROOT / "runs" / mid.replace("/", "__")
    meta = json.loads((run / "run_meta.json").read_text())
    for fname in ("stage1.jsonl", "stage2.jsonl", "addendum1.jsonl"):
        seen = {dg2.req_key(r): r for r in dg2.read_jsonl(run / fname)}
        for r in seen.values():
            t = tk[r["task_id"]]; s = dg2.score_record(r, t)
            out_rows.append({"model": mid, "revision": meta["revision"], "task_id": r["task_id"], "dataset": t["dataset"],
                             "history": r["history"], "k": r["k"], "response": r["response"], "hit_limit": r["hit_limit"],
                             "output_tokens": r["output_tokens"], **s})
    for r in out_rows:
        if r["model"] != mid: continue
        c = qual.setdefault(f"{mid}|{r['dataset']}|{r['history']}", {"n": 0, "correct": 0, "unresolved": 0, "hit_limit": 0})
        c["n"] += 1; c["correct"] += r["label"] == 1; c["unresolved"] += r["label"] is None; c["hit_limit"] += r["hit_limit"]
(ROOT / "analysis").mkdir(exist_ok=True)
with gzip.open(ROOT / "analysis/replication_scored.jsonl.gz", "wt") as f:
    for r in out_rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
(ROOT / "analysis/replication_quality.json").write_text(json.dumps(qual, indent=2))
print("\nmodel | dataset | acc F0 S2 B1 R1 C0 P0 P1 | unresolved% max over conditions")
for mid in done:
    for ds in ("gsm8k", "arc"):
        g = lambda h: qual.get(f"{mid}|{ds}|{h}", {"n": 1, "correct": 0})
        acc = " ".join(f"{g(h)['correct'] / g(h)['n']:.2f}" for h in ("F0", "S2", "B1", "R1", "C0", "P0", "P1"))
        un = max(v["unresolved"] / v["n"] for k, v in qual.items() if k.startswith(f"{mid}|{ds}|"))
        print(f"{mid} | {ds} | {acc} | {100 * un:.1f}%")
z = ROOT / "DG2_replication_results.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in ("replication_scored.jsonl.gz", "replication_quality.json"):
        zf.write(ROOT / "analysis" / f, f"analysis/{f}")
    for mid in done:
        run = ROOT / "runs" / mid.replace("/", "__")
        for f in ("run_meta.json", "summary.json"):
            zf.write(run / f, f"runs/{run.name}/{f}")
    zf.write(ADD3, "addenda/PROTOCOL_ADDENDUM_3.md")
print("Saved", z, f"({z.stat().st_size / 1e6:.1f} MB); models done:", done)
