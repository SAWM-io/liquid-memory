# Same retrieval list, different revision verdict at the context cutoff

## What I checked
- Credit: [ramonfaurdaniel-png](https://github.com/ramonfaurdaniel-png), maintainer of [Memora Checks](https://github.com/danielfullsite/memora-checks).
- January 1, 2027. Synthetic reproduction of the third-hit control in the [Dify discussion](https://github.com/langgenius/dify/discussions/49430#discussioncomment-20927208).
- Memora Checks source at [5384d17df6ae4dac36f2328084ad96f92ab8f0bf](https://github.com/danielfullsite/memora-checks/tree/5384d17df6ae4dac36f2328084ad96f92ab8f0bf). The comparison runs locally on saved IDs and a fictional indexing record, not Dify or Basira's hosted search.

## How to repeat it
Clone the public Memora Checks repo and check out the exact commit above. Save the script as `replay.py`; run `python3 replay.py /path/to/memora-checks` with Python 3.10+ (standard library only). The script changes only the cutoff; the indexing record and three hits are identical.

```python
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

check = Path(sys.argv[1]).resolve() / "examples/revision-files/check_files.py"
index = {
    "current": {"setup": "1", "steps": "2"},
    "passages": [
        {"id": "setup.1", "page": "setup", "revision": "1"},
        {"id": "steps.2", "page": "steps", "revision": "2"},
        {"id": "steps.1", "page": "steps", "revision": "1"},
    ],
}
hits = ["setup.1", "steps.2", "steps.1"]
with TemporaryDirectory() as tmp:
    a, b = Path(tmp) / "index.json", Path(tmp) / "hits.json"
    a.write_text(json.dumps(index), encoding="utf-8")
    for k, expected, code in [(2, "PASS", 0), (3, "BLOCK", 1)]:
        b.write_text(json.dumps({
            "k": k,
            "questions": [{"id": "quickstart", "pages": ["steps"], "hits": hits}],
        }), encoding="utf-8")
        run = subprocess.run([sys.executable, "-IBS", str(check), str(a), str(b), "--json"],
                             capture_output=True, text=True, check=False)
        result = json.loads(run.stdout)
        assert (result["verdict"], run.returncode) == (expected, code)
        assert not result["missing"]
        ranks = [(h["rank"], h["passage"], h["state"]) for h in result["hits_to_review"]]
        assert ranks == ([] if k == 2 else [(3, "steps.1", "retired")])
        print(f"k={k}", result["verdict"], "exit", run.returncode, ranks)
```

Observed:
```text
k=2 PASS exit 0 []
k=3 BLOCK exit 1 [(3, 'steps.1', 'retired')]
```

## Evidence and limits
The required current section `steps.2` stays at rank 2. At k=3, the known retired revision `steps.1` enters the examined context, so the absolute revision policy blocks even though the required source has not fallen in rank. At k=2 that hit is outside the examined context. The rule is meaningful only if k matches what the agent actually receives and the indexing record is correct; PASS is not a claim that a live answer is correct, or that an unexamined hit is safe. Neither the third hit nor the revision ledger came from a live run. No model, API, private guide text, or deployment. AI helped run the controls and write this report.
