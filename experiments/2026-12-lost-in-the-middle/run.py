from dotenv import load_dotenv
from openai import OpenAI
import gzip, json, random
from pathlib import Path
import re, string
from tqdm import tqdm

load_dotenv()
client = OpenAI(timeout=60)

SETTINGS = {
    "gpt-4o-mini": {"temperature": 0, "max_tokens": 100},
    "gpt-6-luna":  {"temperature": 0, "reasoning_effort": "none", "max_completion_tokens": 100},
}

GOLDS = [0, 4, 9, 14, 19]
N_QUESTIONS = 500
SEED = 323

all_rows = {}
for gold in GOLDS:
    path = Path(__file__).parent / "data" / f"nq-open-20_total_documents_gold_at_{gold}.jsonl.gz"
    with gzip.open(path, "rt") as f:
        all_rows[gold] = [json.loads(line) for line in f]

"""
all_rows = {
    0:  [row0, row1, ..., row2654],
    4:  [row0, row1, ..., row2654],
    9:  [...],
    14: [...],
    19: [...],
}
"""

n_total = len(all_rows[0])
indices = sorted(random.Random(SEED).sample(range(n_total), N_QUESTIONS))  # 500 indices from 0-2654

for gold in GOLDS:
    for i in indices:
        assert all_rows[gold][i]["ctxs"][gold]["isgold"], f"gold not at {gold} on line {i}"

(Path(__file__).parent / "indices.json").write_text(json.dumps({"seed": SEED, "indices": indices}))


def build_prompt(row):
    """
    Each value in doc_lines is a document. It's then stapled with a newline later.
    """
    instruction = (
        "Write a high-quality answer for the given question using only "
        "the provided search results (some of which might be irrelevant)."
    )

    doc_lines = []
    for j, doc in enumerate(row["ctxs"], start=1):
        doc_lines.append(f"Document [{j}](Title: {doc['title']}) {doc['text']}")
    documents = "\n".join(doc_lines)

    return f"{instruction}\n\n{documents}\n\nQuestion: {row['question']}\nAnswer:"


# Normalization from Liu et al. (SQuAD evaluation script)
def normalize_answer(s):
    s = s.lower()
    s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())

def is_correct(reply, answers):
    reply = normalize_answer(reply)
    answers = [normalize_answer(answer) for answer in answers]
    for answer in answers:
        if answer in reply:
            return True
    return False

# API Loop:

import time

HERE = Path(__file__).parent
MODELS = ["gpt-4o-mini", "gpt-6-luna"]
OUT = HERE / "outputs" / "raw.jsonl"
OUT.parent.mkdir(exist_ok=True)

CLOSEDBOOK_TEMPLATE = "Question: {question}\nAnswer:"

def call_model(model, prompt):
    for attempt in range(5):
        try:
            r = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                **SETTINGS[model],
            )
            return r.choices[0].message.content or "", r.usage.prompt_tokens, r.usage.completion_tokens
        except Exception as e:
            wait = 2 ** attempt
            print(f"  error ({e}); retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError("5 failures in a row; stopping")

def already_done():
    if not OUT.exists():
        return set()
    with open(OUT) as f:
        return {(r["model"], r["gold"], r["i"]) for r in map(json.loads, f)}

def run(question_ids):
    """
    Simply: We are running both models (4o-min and 6 Luna) thru 5 gold positions + closed
    for 500 questions we randomly picked, which are fixed and recorded. If it's a closed
    book question, we send just the question with no documents along. However, if it's a
    gold position question, we send a full prompt with instructions and surrounding context.
    We save them in a JSONL file and write to disk immediately so we can pick back up where 
    we left off just in case there was a stop. And we store a bunch of things in the file, 
    including whether the model got it right and tokens in/out.
    """
    done = already_done()
    with open(OUT, "a") as f:
        for model in MODELS:
            for gold in GOLDS + ["closed"]:
                for i in tqdm(question_ids, desc=f"{model} gold={gold}"):
                    if (model, gold, i) in done:
                        continue
                    row = all_rows[0][i] if gold == "closed" else all_rows[gold][i]
                    prompt = (CLOSEDBOOK_TEMPLATE.format(question=row["question"]) 
                              if gold == "closed" else build_prompt(row))
                    reply, tin, tout = call_model(model, prompt)
                    f.write(json.dumps({
                        "model": model, "gold": gold, "i": i,
                        "reply": reply, "answers": row["answers"],
                        "correct": is_correct(reply, row["answers"]),
                        "tokens_in": tin, "tokens_out": tout,
                    }) + "\n")
                    f.flush()
                print(f"{model} gold={gold}: done")


if __name__ == "__main__":
    run(indices)