import json, sys, collections
sys.path.insert(0, sys.argv[1]); import dg2
tasks = {t["task_hash"]: t for t in dg2.load_tasks(sys.argv[1] + "/design/tasks_pilot.jsonl")}
rows = [json.loads(l) for l in open(sys.argv[2])]
agree = collections.Counter(); diffs = []
for i, r in enumerate(rows):
    t = tasks[r["task_hash"]]
    s = dg2.score_record({"response": r["response"], "history": f"F{r['history']}"}, t)
    k = (r["v2"], s["label"]); agree[k] += 1
    if r["v2"] != s["label"]: diffs.append((i, t["dataset"], r["v2"], s["label"], s["method"], r["response"][-160:].replace("\n", " | ")))
print("(V2 label, new label) counts:", dict(agree))
print("agreement:", sum(v for (a, b), v in agree.items() if a == b), "/", len(rows))
for d in diffs: print(d)
