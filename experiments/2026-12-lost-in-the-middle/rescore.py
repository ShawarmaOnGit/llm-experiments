import json
from pathlib import Path
import numpy as np
from run import is_correct

HERE = Path(__file__).parent
ids = json.load(open(HERE / "indices.json"))["indices"]
MODELS = ["gpt-4o-mini", "gpt-6-luna"]
GOLDS = [0, 4, 9, 14, 19]

def whole(reply):
    return reply

def first_line(reply):   # the paper's rule
    return reply.split("\n")[0].strip()

rng = np.random.default_rng(0)
draws = rng.integers(0, 500, (10000, 500))

for label, filename in [("500 tokens", "raw.jsonl"), ("100 tokens", "raw_cap100.jsonl")]:
    rows = [json.loads(line) for line in open(HERE / "outputs" / filename)]
    for rule in (whole, first_line):
        print(f"\n{label}, {rule.__name__}: ")
        for model in MODELS:
            acc = {}
            for gold in GOLDS:
                by_i = {r["i"]: is_correct(rule(r["reply"]), r["answers"])
                        for r in rows if r["model"] == model and r["gold"] == gold}
                acc[gold] = np.array([by_i[i] for i in ids], dtype=float)
            gap = acc[0] - acc[9]
            boot = gap[draws].mean(axis=1)
            low, high = np.percentile(boot, [2.5, 97.5])
            by_position = [round(float(100 * acc[g].mean()), 1) for g in GOLDS]
            print(f"{model:12} {by_position}  gap {100*gap.mean():.1f} [{100*low:.1f}, {100*high:.1f}]")