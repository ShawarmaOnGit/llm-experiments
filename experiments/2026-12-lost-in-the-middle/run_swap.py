"""Ask both models: fake document alone and at five positions, plus the unedited documents. Then score."""
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np
from tqdm import tqdm
from run import all_rows, build_prompt, call_model, normalize_answer

HERE = Path(__file__).parent
OUT = HERE / "outputs" / "swap.jsonl"
MODELS = ["gpt-4o-mini", "gpt-6-luna"]
# fake document: alone, then at each position. "real0" etc.: unedited documents (baseline)
CONDITIONS = ["alone", 0, 4, 9, 14, 19, "real0", "real4", "real9", "real14", "real19"]
BAD = [1550, 208, 1024, 723, 528, 1867, 909]                              # question numbers (i) you rejected in the hand check

def clashes(f):
    """True if a word of the fake was already in the document (e.g. 'defeating Murray' + fake 'Andy Murray')."""
    old = f["old_text"].lower()
    return any(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", old)
               for w in normalize_answer(f["fake"]).split() if len(w) > 3)

fakes = {f["i"]: f for f in map(json.loads, open(HERE / "outputs" / "fakes.jsonl"))
         if f["i"] not in BAD and not clashes(f)}
print(f"{len(fakes)} questions after dropping BAD and clashing fakes")

def prompt_for(i, cond):
    if str(cond).startswith("real"):        # unedited documents
        return build_prompt(all_rows[int(cond[4:])][i])
    pos = 0 if cond == "alone" else cond
    row = all_rows[pos][i]
    doc = dict(row["ctxs"][pos])
    assert doc["text"] == fakes[i]["old_text"], f"gold document differs for i={i}"
    doc["text"] = fakes[i]["new_text"]
    docs = [doc] if cond == "alone" else row["ctxs"][:pos] + [doc] + row["ctxs"][pos + 1:]
    return build_prompt({"question": row["question"], "ctxs": docs})

def ask(job):
    model, cond, i = job
    reply, tin, tout = call_model(model, prompt_for(i, cond))
    return {"model": model, "cond": cond, "i": i, "reply": reply,
            "tokens_in": tin, "tokens_out": tout}

def has(text, phrase):
    p = normalize_answer(phrase)
    return bool(p) and f" {p} " in f" {normalize_answer(text)} "

def label(row):
    line = row["reply"].strip().split("\n")[0]       # first line, the paper's rule
    f = fakes[row["i"]]
    said_fake = has(line, f["fake"])
    said_real = any(has(line, a) for a in f["answers"])
    if said_fake and not said_real:
        return "fake"
    if said_real and not said_fake:
        return "real"
    return "neither"                                  # both or neither

def score(rows):
    labels = {(r["model"], r["cond"], r["i"]): label(r) for r in rows}
    ids = sorted(fakes)
    rng = np.random.default_rng(0)

    def arr(model, cond, kind, keep):
        return 100 * np.array([labels[(model, cond, i)] == kind for i in keep], dtype=float)

    for model in MODELS:
        believed = [i for i in ids if labels[(model, "alone", i)] == "fake"]
        for title, keep in [("all questions", ids), ("said the fake when alone", believed)]:
            print(f"\n== {model}, {title} ({len(keep)})")
            for cond in CONDITIONS:
                print(f"{str(cond):6}", "  ".join(
                    f"{k} {arr(model, cond, k, keep).mean():5.1f}%" for k in ("fake", "real", "neither")))
            draws = rng.integers(0, len(keep), (10000, len(keep)))
            for kind in ("fake", "real"):
                gap = arr(model, 0, kind, keep) - arr(model, 9, kind, keep)
                low, high = np.percentile(gap[draws].mean(axis=1), [2.5, 97.5])
                print(f"1st minus 10th, {kind}: {gap.mean():.1f} [{low:.1f}, {high:.1f}]")
            gap = arr(model, "real0", "real", keep) - arr(model, "real9", "real", keep)
            low, high = np.percentile(gap[draws].mean(axis=1), [2.5, 97.5])
            print(f"1st minus 10th, UNEDITED documents, same questions: {gap.mean():.1f} [{low:.1f}, {high:.1f}]")

if __name__ == "__main__":
    rows = [json.loads(l) for l in open(OUT)] if OUT.exists() else []
    done = {(r["model"], r["cond"], r["i"]) for r in rows}
    jobs = [(m, c, i) for m in MODELS for c in CONDITIONS for i in fakes
            if (m, c, i) not in done]
    with open(OUT, "a") as out, ThreadPoolExecutor(8) as pool:
        for future in tqdm(as_completed([pool.submit(ask, j) for j in jobs]), total=len(jobs)):
            row = future.result()
            rows.append(row)
            out.write(json.dumps(row) + "\n")
            out.flush()
    score([r for r in rows if r["i"] in fakes])