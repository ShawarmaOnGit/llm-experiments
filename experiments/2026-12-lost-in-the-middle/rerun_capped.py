import json, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm
import run

HERE = Path(__file__).parent
RAW = HERE / "outputs" / "raw.jsonl"
BACKUP = HERE / "outputs" / "raw_cap100.jsonl"
if not BACKUP.exists():
    shutil.copy(RAW, BACKUP)

rows = [json.loads(l) for l in open(BACKUP)]
todo = [k for k, r in enumerate(rows) if r["tokens_out"] >= 100]
print(len(todo), "capped rows to rerun")        # should print about 1062

run.SETTINGS["gpt-4o-mini"]["max_tokens"] = 300
run.SETTINGS["gpt-6-luna"]["max_completion_tokens"] = 300

def redo(k):
    r = rows[k]
    row = run.all_rows[0 if r["gold"] == "closed" else r["gold"]][r["i"]]
    prompt = (run.CLOSEDBOOK_TEMPLATE.format(question=row["question"])
              if r["gold"] == "closed" else run.build_prompt(row))
    reply, tin, tout = run.call_model(r["model"], prompt)
    return k, reply, tin, tout

with ThreadPoolExecutor(max_workers=8) as pool:      # 8 calls at a time
    """
    The re-run is making a list of todo taken from the results we got 
    where there is a token out of ≥ 100 and we re-run only those questions again, 
    but using ThreadPoolExecutor so it's faster since we do work simultaneously.
    """
    for k, reply, tin, tout in tqdm(pool.map(redo, todo), total=len(todo)):
        rows[k].update(reply=reply, tokens_in=tin, tokens_out=tout,
                       correct=run.is_correct(reply, rows[k]["answers"]), rerun=True)

with open(RAW, "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")