from dotenv import load_dotenv
from openai import OpenAI
import gzip, json, random
from pathlib import Path
import re, string

load_dotenv()
client = OpenAI()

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


SETTINGS = {
    "gpt-4o-mini": {"temperature": 0, "max_tokens": 50},
    "gpt-6-luna":  {"temperature": 0, "reasoning_effort": "none", "max_completion_tokens": 50},
}