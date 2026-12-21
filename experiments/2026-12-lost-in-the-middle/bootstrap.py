import json
import numpy as np
from pathlib import Path

HERE = Path(__file__).parent
rows = [json.loads(l) for l in open(HERE / "outputs" / "raw.jsonl")]
assert len(rows) == 6000
# print("still capped at 500:", sum(r["tokens_out"] >= 500 for r in rows))

ids = json.load(open(HERE / "indices.json"))['indices']  # 500 random questions indices

MODELS = ["gpt-4o-mini", "gpt-6-luna"]
GOLDS = [0, 4, 9, 14, 19, "closed"]

acc = {}
for model in MODELS:
    for gold in GOLDS:
        by_i = {r["i"]: int(r["correct"]) for r in rows if r["model"] == model and r["gold"] == gold}
        acc[(model, gold)] = np.array([by_i[i] for i in ids])

"""
Create a lookup table:

acc = {
  ("gpt-4o-mini", 0):        [1, 1, 0, 1, ... 500 numbers],
  ("gpt-4o-mini", 4):        [ ... 500 numbers],
  ("gpt-4o-mini", 9):        [ ... ],
  ("gpt-4o-mini", 14):       [ ... ],
  ("gpt-4o-mini", 19):       [ ... ],
  ("gpt-4o-mini", "closed"): [ ... ],
  ("gpt-6-luna", 0):         [ ... ],
  ...
}
"""


# Bootstrap for gaps:
mini_gaps, luna_gaps, diffs = [], [], []
rng = np.random.default_rng(0)
for _ in range(1000):
    position = rng.integers(0, 500, 500)
    m0 = acc[("gpt-4o-mini", 0)][position].mean()
    m9 = acc[("gpt-4o-mini", 9)][position].mean()
    l0 = acc[("gpt-6-luna", 0)][position].mean()
    l9 = acc[("gpt-6-luna", 9)][position].mean()

    mini_gap = m0 - m9
    luna_gap = l0 - l9
    mini_gaps.append(mini_gap)
    luna_gaps.append(luna_gap)
    diffs.append(mini_gap - luna_gap)

for name, vals in [("4o-mini gap", mini_gaps), ("Luna gap", luna_gaps), ("difference", diffs)]:
    lo, hi = np.percentile(vals, [2.5, 97.5])
    print(f"{name}: {np.mean(vals):.3f}  95% interval [{lo:.3f}, {hi:.3f}]")