"""Pick questions whose answer can be swapped, invent a fake answer, save the edited document."""
import json, random, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tqdm import tqdm
from run import all_rows, call_model, normalize_answer

HERE = Path(__file__).parent
OUT = HERE / "outputs" / "fakes.jsonl"

PROMPT = """Question: {q}
True answer: {a}
Invent one FALSE answer of the same type and format (name for name, year for year, date for date, place for place).
It must be believable and share no words or numbers with the true answer. Reply with the false answer only."""

def has(text, phrase):
    """True if phrase appears in text as whole words (after Liu's normalization)."""
    p = normalize_answer(phrase)
    return bool(p) and f" {p} " in f" {normalize_answer(text)} "

def pattern(answer):
    return re.compile(r"(?<!\w)" + re.escape(answer) + r"(?!\w)", re.IGNORECASE)

def make(i):
    row = all_rows[0][i]                       # gold document is first in this file
    gold, others = row["ctxs"][0], row["ctxs"][1:]
    answers = row["answers"]
    found = sorted((a for a in answers if pattern(a).search(gold["text"])), key=len, reverse=True)
    if not found:
        return None
    # skip questions with several different answers (they would all become one fake)
    main = normalize_answer(found[0])
    if any(normalize_answer(a) not in main for a in found):
        return None
    # skip if the real answer also shows up somewhere we don't edit
    elsewhere = [row["question"], gold["title"]] + [d["title"] + " " + d["text"] for d in others]
    if any(has(t, a) for t in elsewhere for a in answers):
        return None

    reply, _, _ = call_model("gpt-6-luna", PROMPT.format(q=row["question"], a=found[0]))
    fake = reply.strip().strip('."\'')

    real_words = {w for a in answers for w in normalize_answer(a).split()}
    if not normalize_answer(fake) or real_words & set(normalize_answer(fake).split()):
        return None
    if any(has(d["title"] + " " + d["text"], fake) for d in row["ctxs"]):
        return None

    new_text = gold["text"]
    for a in found:
        new_text = pattern(a).sub(lambda m: fake, new_text)
    if any(has(new_text, a) for a in answers):
        return None
    # words from the real answer still in the text, such as a surname
    # (matched on the raw text, so "Presley's" counts as "presley"); such questions are dropped
    leftover = [w for a in answers for w in normalize_answer(a).split()
                if len(w) > 3 and re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", new_text.lower())]
    if leftover:
        return None
    return {"i": i, "question": row["question"], "answers": answers,
            "fake": fake, "old_text": gold["text"], "new_text": new_text}

if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    every = range(len(all_rows[0]))     # all questions in the file, not only the 500
    with ThreadPoolExecutor(8) as pool:
        fakes = [f for f in tqdm(pool.map(make, every), total=len(every)) if f]
    OUT.write_text("".join(json.dumps(f) + "\n" for f in fakes))

    with open(HERE / "outputs" / "fakes_check.txt", "w") as out:
        for f in random.Random(0).sample(fakes, min(30, len(fakes))):
            at = max(0, f["new_text"].find(f["fake"]) - 150)
            out.write(f"i={f['i']}\n  Q:    {f['question']}\n  real: {f['answers']}\n"
                      f"  fake: {f['fake']}\n  text: ...{f['new_text'][at:at + 300]}...\n\n")
    print(f"{len(fakes)} questions kept. Read outputs/fakes_check.txt")