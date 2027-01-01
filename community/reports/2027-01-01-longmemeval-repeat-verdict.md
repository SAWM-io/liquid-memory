# One changed judge verdict on 500 identical saved answers

## What I checked
- Credit: [danielfullsite](https://github.com/danielfullsite), maintainer of [Memora Checks](https://github.com/danielfullsite/memora-checks).
- January 1, 2027. Offline re-count of two published Basira LongMemEval-S judge passes; [original analysis](https://github.com/xiaowu0162/LongMemEval/issues/73#issuecomment-8237338391).
- Both saved files identify the judge as `gpt-4o-2024-08-06`. This check verifies recorded labels, not judge accuracy or underlying answers.

## How to repeat it
Download the two public JSONL files from the same pinned [SAWM commit](https://github.com/SAWM-io/basira-longmemeval/tree/b6c391b24e86ee104126491ef465e1ac07b51b19/reponses):
- [Pass 1](https://github.com/SAWM-io/basira-longmemeval/blob/b6c391b24e86ee104126491ef465e1ac07b51b19/reponses/v3-rappel-profond_opus-5.5_juge-passe1.jsonl) as `pass1.jsonl`
- [Pass 2](https://github.com/SAWM-io/basira-longmemeval/blob/b6c391b24e86ee104126491ef465e1ac07b51b19/reponses/v3-rappel-profond_opus-5.5_juge-passe2.jsonl) as `pass2.jsonl`

Save the following as `recount.py`; run `python3 recount.py pass1.jsonl pass2.jsonl` (Python standard library, no model/API calls).

```python
import hashlib
import json
import sys
from pathlib import Path

def load(path, sha256):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha256
    rows = {}
    for line in raw.decode("utf-8").splitlines():
        row = json.loads(line)
        qid, answer, vote = row["question_id"], row["hypothesis"], row["autoeval_label"]
        assert isinstance(qid, str) and qid and qid not in rows
        assert isinstance(answer, str)
        assert vote["model"] == "gpt-4o-2024-08-06"
        assert type(vote["label"]) is bool
        rows[qid] = (answer, vote["label"])
    return rows

a = load(sys.argv[1], "9778d89a89f5bdaa6857ba52771f7eb46d3a565db89f928a5c00fb82c143910f")
b = load(sys.argv[2], "81cc9b0412e0fc47f7e425a6bbe4a89dabfbc93671decaf53e12a711e0b091c9")
assert len(a) == len(b) == 500 and a.keys() == b.keys()
assert all(a[q][0] == b[q][0] for q in a)
changes = [(q, a[q][1], b[q][1]) for q in sorted(a) if a[q][1] != b[q][1]]
print("paired", len(a), "identical answers", len(a))
print("accepted", sum(v[1] for v in a.values()), sum(v[1] for v in b.values()))
print("changed", len(changes), changes)
assert changes == [("gpt4_7fce9456", False, True)]
```

Observed:
```text
paired 500 identical answers 500
accepted 492 493
changed 1 [('gpt4_7fce9456', False, True)]
```

## Evidence and limits
The script rejects duplicate IDs, different ID sets, different answer strings, non-Boolean labels, unexpected judge names and changed input bytes. Joining by question ID avoids mistaking a changed row order for changed verdicts. The 1/500 is an observed difference of saved verdicts, not an estimate of the judge's general error rate. It does not identify which verdict is correct or alter the reported Basira scores. No new judge run. AI helped verify the saved records and draft this report.
