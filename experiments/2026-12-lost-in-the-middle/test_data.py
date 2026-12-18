import gzip, json
from pathlib import Path

GOLDS = [0, 4, 9, 14, 19]
all_questions = {}

for gold in GOLDS:
    questions = []
    path = Path(__file__).parent / "data" / f"nq-open-20_total_documents_gold_at_{gold}.jsonl.gz"
    with gzip.open(path, "rt") as f:
        for line in f:
            questions.append(json.loads(line)['question'])
    all_questions[gold] = questions

"""
all_questions = {
    0:  [q1, q2, q3, ..., q2655],
    4:  [q1, q2, q3, ..., q2655],
    9:  [q1, q2, q3, ..., q2655],
    14: [q1, q2, q3, ..., q2655],
    19: [q1, q2, q3, ..., q2655]
}
"""
for gold in GOLDS:
    assert len(all_questions[gold]) == 2655, f"Mismatch at gold {gold}"
    assert all_questions[gold] == all_questions[0], f"Question mismatch at gold {gold}"

print("All files line up")