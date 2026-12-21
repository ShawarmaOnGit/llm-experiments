import json
from collections import Counter
from pathlib import Path
import pandas as pd

path = Path(__file__).parent / "outputs" / "raw.jsonl"
rows = [json.loads(l) for l in open(path)]

df = pd.DataFrame(rows)
df["capped"] = df["tokens_out"] >= 500
# print(df.groupby(["model", "gold"])["capped"].mean().round(2), end="\n\n")
# print(df.groupby(["model", "capped"])["correct"].mean().round(2), end="\n\n")
# print(df.groupby("model")["capped"].agg(["mean", "count"]).round(2))
# print(df.groupby(['model'])['tokens_out'].agg(['min', 'max', 'mean', 'skew']).round(2))
# print(df.groupby(['model', 'gold'])['correct'].mean().round(4))
# print(df.groupby(["model", "gold"])["capped"].sum())