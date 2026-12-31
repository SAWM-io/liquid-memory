"""Verify the frozen bundle, or check fresh standalone recovery reports offline."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / "evidence" / "storage-v1"
BACKENDS = ("sqlite", "postgres", "mongo")
SOURCES = {"memory.py", "check_recovery.py", "stores/__init__.py", "stores/base.py",
           "stores/sql.py", "stores/mongo.py", "verify_recovery.py", "tests/test_stores.py"}
REJECTIONS = ["edited-retry", "premature-revision", "same-key-changed-body",
              "different-space-checkpoint", "different-space-read", "different-space-write"]


def check(value, context):
    if not value:
        raise ValueError(context)


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
                  .encode()).hexdigest()


def verify(data, expected=None):
    backend = data["backend"]
    check(data["schema"] == "liquid-memory-recovery/v1" and backend in BACKENDS
          and (expected is None or expected == backend), "Unexpected schema or backend")
    check(data["sources"] == {s: sha256((ROOT/s).read_bytes()).hexdigest() for s in SOURCES},
          "Source files differ from the run")
    check([c["lost_revision"] for c in data["cases"]] == [1, 2], "Missing case")
    for n, case in enumerate(data["cases"], 1):
        first, second, final = (case[k] for k in ("before", "reopened", "final"))
        check(first["process"] != second["process"] == final["process"], "Worker markers")
        check(case["refused"] == REJECTIONS and case["backend_replays"] == 1, "Replay guards")
        rows = case["committed_rows"]
        facts = ["Dock B83", "Dock T57"][:n]
        check(len(rows) == n and len({r["key"] for r in rows}) == n, "Row count or keys")
        check(len({r["receipt"]["receipt_id"] for r in rows}) == n, "Non-unique receipts")
        for i, row in enumerate(rows):
            entity, body = json.loads(row["request"])
            receipt = row["receipt"]
            check(receipt["status"] == "completed" and receipt["revision"] == i + 1
                  and receipt["entity_id"] == entity == rows[0]["receipt"]["entity_id"]
                  and receipt["memory_space_id"] == rows[0]["receipt"]["memory_space_id"]
                  and receipt["candidate_id"] == body["candidate_id"]
                  and receipt["claim_key"] == body["claim_key"] == rows[0]["receipt"]["claim_key"]
                  and body["content"] == facts[i] and body["evidence"] == "synthetic:dispatch"
                  and body.get("declared_revision", False) is bool(i), "Stored fact or receipt")
        for snap in (first, second, final):
            check(snap["stored"] == n == snap["revision"] and snap["facts"] == facts
                  and snap["receipt_sha256"] == digest(rows[-1]["receipt"])
                  and snap["request_sha256"] == sha256(rows[-1]["request"].encode()).hexdigest()
                  and snap["all_rows_sha256"] == digest(rows), "Changed stored history")
        for snap in (first, second):
            check(snap["pending"] == [f"dispatch-{n}"] and snap["confirmed"] == n-1,
                  "Unconfirmed state")
        check(final["pending"] == [] and final["confirmed"] == n, "Missing confirmation")
    race = data["concurrent"]
    receipt = race["row"]["receipt"]
    check(race["submissions"] == 2 and race["stored"] == 1
          and receipt["revision"] == 1 and receipt["status"] == "completed"
          and race["receipt_hashes"] == [digest(receipt)] * 2, "Concurrent retry")


def verify_bundle():
    # Bound input paths to this distribution. Do not execute files listed by a manifest.
    files = SOURCES | {"requirements-mongo.txt", "requirements-postgres.txt", "docs/storage.md",
                       "tests/ci-stores.sh", "evidence/storage-v1/unittest.txt"}
    files.update(f"evidence/storage-v1/{name}.json" for name in BACKENDS)
    for line in (BUNDLE/"SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        checksum, name = line.split("  ", 1)
        check(name in files and re.fullmatch("[0-9a-f]{64}", checksum), "Manifest entry")
        files.remove(name)
        check(checksum == sha256((ROOT/name).read_bytes()).hexdigest(), f"Mismatch in {name}")
    check(not files, "Incomplete manifest")
    for backend in BACKENDS:
        verify(json.loads((BUNDLE/(backend+".json")).read_text(encoding="utf-8")), backend)
    print("PASS SHA-256 and 9 cases across SQLite, PostgreSQL and MongoDB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="*")
    args = parser.parse_args()
    if not args.reports:
        verify_bundle()
    for path in args.reports:
        data = json.loads(path.read_text(encoding="utf-8"))
        verify(data)
        print(f"PASS {data['backend']} report and source hashes")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, IndexError, ValueError) as error:
        sys.exit(f"FAIL: {error}")
