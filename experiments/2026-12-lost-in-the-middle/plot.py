import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter
from pathlib import Path

HERE = Path(__file__).parent
rows = [json.loads(l) for l in open(HERE / "outputs" / "raw.jsonl")]
ids = json.load(open(HERE / "indices.json"))["indices"]

MODELS = {"gpt-6-luna": ("GPT-6 Luna", "#426D65"),
          "gpt-4o-mini": ("GPT-4o mini", "#9A948A")}
GOLDS = [0, 4, 9, 14, 19]
LABELS = ["1st", "5th", "10th", "15th", "20th"]

# acc[(model, gold)] = 500 values, 1 = correct, same question order everywhere
acc = {}
for model in MODELS:
    for gold in GOLDS + ["closed"]:
        by_i = {r["i"]: int(r["correct"]) for r in rows
                if r["model"] == model and r["gold"] == gold}
        acc[(model, gold)] = np.array([by_i[i] for i in ids])

# the same 1,000 redraws are used for every point (paired)
rng = np.random.default_rng(0)
draws = rng.integers(0, 500, (1000, 500))

def mean_and_interval(a):
    boot = a[draws].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return a.mean(), lo, hi

BG, INK, GREY = "#FAF9F6", "#202020", "#707570"
fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
x = np.arange(len(GOLDS))

for k, (model, (name, color)) in enumerate(MODELS.items()):
    s = np.array([mean_and_interval(acc[(model, g)]) for g in GOLDS])
    shift = (k - 0.5) * 0.10
    ax.errorbar(x + shift, s[:, 0], yerr=[s[:, 0] - s[:, 1], s[:, 2] - s[:, 0]],
                color=color, marker="o", ms=5, lw=2.4, capsize=0, elinewidth=1.0)
    nudge = 0.012 if model == "gpt-4o-mini" else -0.012
    ax.text(x[-1] + 0.22, s[-1, 0] + nudge, name, color=color, va="center",
            fontsize=11, fontweight="bold")

lun1 = acc[("gpt-6-luna", 0)].mean()
ax.annotate("Best with the answer first", (x[0], lun1), xytext=(12, 30),
            textcoords="offset points", color=INK, fontsize=10,
            arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
ax.text(x[2] + 0.5, 0.625, "Most of the drop is done by the 10th position",
        color=INK, fontsize=10, ha="center", va="center")

closed = np.mean([acc[(m, "closed")].mean() for m in MODELS])
ax.axhline(closed, color="#A39C91", ls=(0, (4, 3)), lw=1.3, zorder=1)
ax.text(x[-1] + 1.25, closed + 0.006, f"No documents (both models): {closed:.0%}",
        color="#6B655D", fontsize=10, style="italic", ha="right", va="bottom")

ax.set_xticks(x)
ax.set_xticklabels(LABELS, fontsize=11, color=INK)
ax.set_xlabel("Position of the answer document (out of 20)", color=INK, fontsize=11)
ax.set_ylim(0.55, 0.82)
ax.set_yticks(np.arange(0.55, 0.81, 0.05))
ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
ax.tick_params(length=0, pad=8, colors=INK)
ax.set_ylabel("Accuracy (axis starts at 55%)", color=INK, fontsize=11)
ax.set_xlim(-0.4, x[-1] + 1.3)
ax.grid(axis="y", color="#DCDDD8", lw=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color(GREY)

fig.add_artist(Rectangle((0.06, 0.965), 0.07, 0.012, transform=fig.transFigure,
                         color="#426D65", lw=0))
fig.text(0.06, 0.925, "Both models lose about 5 points by the 10th position",
         fontsize=14, fontweight="bold", color=INK, ha="left")
fig.text(0.06, 0.88, "Accuracy by position of the answer document. 500 questions, 20 documents each.",
         fontsize=10.5, color="#3A3A3A", ha="left")
fig.text(0.06, 0.055, "Bars are 95% intervals per position. The paired 1st-vs-10th gap is 2 to 7 points for both models.",
         fontsize=8.5, color=GREY, ha="left")
fig.text(0.06, 0.025, "Data: Natural Questions, setup from Liu et al. (2023). Dashed line: no-documents score, average of both models.",
         fontsize=8.5, color=GREY, ha="left")
fig.subplots_adjust(top=0.84, left=0.10, right=0.97, bottom=0.20)
fig.savefig(HERE / "accuracy_by_position.png", facecolor=BG)
print("saved accuracy_by_position.png")