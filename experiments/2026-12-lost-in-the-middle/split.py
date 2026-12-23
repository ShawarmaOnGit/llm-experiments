"""Poke 3: is the 1st-minus-10th drop bigger when the model didn't know the answer without documents?"""
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
ids = json.load(open(HERE / "indices.json"))["indices"]
rows = [json.loads(line) for line in open(HERE / "outputs" / "raw.jsonl")]
rng = np.random.default_rng(0)

def interval(values):
    low, high = np.percentile(values, [2.5, 97.5])
    return f"[{low:.1f}, {high:.1f}]"

for model in ["gpt-4o-mini", "gpt-6-luna"]:
    correct = {(r["gold"], r["i"]): bool(r["correct"]) for r in rows if r["model"] == model}
    print(f"\n{model}")
    print(f"  {'':16}{'questions':>10}{'1st':>8}{'5th':>8}{'10th':>8}{'15th':>8}{'20th':>8}   drop 1st-10th (95% range)")
    boots, drops = [], []
    for name, known in [("knew it", True), ("didn't know it", False)]:
        pile = [i for i in ids if correct[("closed", i)] == known]
        first = 100 * np.array([correct[(0, i)] for i in pile], dtype=float)
        tenth = 100 * np.array([correct[(9, i)] for i in pile], dtype=float)
        gap = first - tenth                                   # per question
        draws = rng.integers(0, len(pile), (10000, len(pile)))
        boot = gap[draws].mean(axis=1)
        boots.append(boot)
        drops.append(gap.mean())
        curve = "".join(f"{100 * np.mean([correct[(g, i)] for i in pile]):>7.1f}%" for g in [0, 4, 9, 14, 19])
        print(f"  {name:16}{len(pile):>10}{curve}   {gap.mean():.1f} {interval(boot)}")
    difference = boots[1] - boots[0]
    low, high = np.percentile(difference, [2.5, 97.5])
    if low > 0:
        verdict = "not knowing makes position hurt MORE"
    elif high < 0:
        verdict = "not knowing makes position hurt LESS"
    else:
        verdict = "CAN'T TELL (the range includes 0)"
    print(f"  Extra drop when it didn't know: {drops[1] - drops[0]:.1f} points {interval(difference)}")
    print(f"  Verdict: {verdict}")
