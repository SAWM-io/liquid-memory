"""Reproduce a lost acknowledgement with an actual persistent database, no Basira SDK."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from threading import Barrier
from uuid import uuid4

from memory import WorldMemory
from stores import MongoStore, PostgresStore, SQLiteStore, committed_facts
from stores.base import canonical


VARIABLE = {"postgres": "LIQUID_POSTGRES_DSN", "mongo": "LIQUID_MONGO_URI"}
BACKENDS = ("sqlite", "postgres", "mongo")
SOURCES = ("memory.py", "check_recovery.py", "stores/__init__.py", "stores/base.py",
           "stores/sql.py", "stores/mongo.py", "verify_recovery.py", "tests/test_stores.py")
ROOT = Path(__file__).resolve().parent
WORKER = uuid4().hex  # one random marker per interpreter


def connect(backend, directory, namespace):
    if backend == "sqlite":
        return SQLiteStore(directory / "facts.sqlite", namespace)
    if backend not in VARIABLE or not os.getenv(VARIABLE[backend]):
        raise ValueError(f"Set {VARIABLE[backend]} for a dedicated test database")
    cls = PostgresStore if backend == "postgres" else MongoStore
    return cls(os.environ[VARIABLE[backend]], namespace)


def fingerprint(value):
    return sha256(canonical(value).encode()).hexdigest()


def require(condition, reason):
    if not condition:
        raise AssertionError(reason)


def reject(call, match=None):
    try:
        call()
    except ValueError as exc:
        if match:
            require(match in str(exc), "Unexpected reason for refusal")
        return
    raise AssertionError("Unexpected acceptance")


def snapshot(store, memory, entity):
    rows = store.rows(entity)
    latest = rows[-1]
    return dict(process=WORKER, stored=len(rows),
                facts=[json.loads(r["request"])[1]["content"] for r in rows],
                confirmed=len(memory.history("Orion", "dock")),
                pending=memory.resume("Orion")["pending_operations"],
                revision=latest["receipt"]["revision"],
                receipt_sha256=fingerprint(latest["receipt"]),
                request_sha256=sha256(latest["request"].encode()).hexdigest(),
                all_rows_sha256=fingerprint(rows))


def phase(backend, path, namespace, revision, before):
    checkpoint = path / "writer.json"
    with connect(backend, path, namespace) as store:
        memory = WorldMemory(store, checkpoint, store.space_id)
        entity = memory.create_world("Orion")["entity_id"]

        def write(n, text=None):
            return memory.record_fact("Orion", "dock", text or ("Dock B83" if n == 1 else "Dock T57"),
                                      "synthetic:dispatch", operation_id=f"dispatch-{n}",
                                      expected_revision=n-1)

        send = store.write_assertion
        if before:
            if revision == 2:
                write(1)

            def lose_reply(*args, **kwargs):
                send(*args, **kwargs)  # real commit, then deliberately withhold its receipt
                raise TimeoutError("simulated lost reply")

            store.write_assertion = lose_reply
            try:
                write(revision)
            except TimeoutError as exc:
                require(str(exc) == "simulated lost reply", "Unexpected timeout")
            else:
                raise AssertionError("No lost reply")
            pending = snapshot(store, memory, entity)
            require(pending["stored"] == revision and pending["confirmed"] == revision-1
                    and pending["pending"] == [f"dispatch-{revision}"], "Early confirmation")
            return pending

        reopened = snapshot(store, memory, entity)
        rows = store.rows(entity)
        key = rows[-1]["key"]
        original = rows[-1]["receipt"]
        bound, body = json.loads(rows[-1]["request"])
        require(entity == bound, "Wrong entity")
        reject(lambda: write(revision, "Dock X99"), "changed input")
        reject(lambda: write(revision+1), "pending operation")
        reject(lambda: send(dict(body, content="Another dock"), entity_id=entity, idempotency_key=key))
        with connect(backend, path, namespace + "-other") as other:
            reject(lambda: WorldMemory(other, checkpoint, other.space_id), "space")
            reject(lambda: other.rows(entity))
            reject(lambda: other.write_assertion(body, entity_id=entity, idempotency_key=key))
        calls = []

        def observe(request, *, entity_id, idempotency_key):
            calls.append([entity_id, request, idempotency_key])
            return send(request, entity_id=entity_id, idempotency_key=idempotency_key)

        store.write_assertion = observe
        result = write(revision)
        require(calls == [[entity, body, key]] and result["receipt"] == original, "Replay mismatch")
        require(write(revision) == result and len(calls) == 1, "Local replay was not cached")
        require(store.rows(entity) == rows, "Storage changed during replay")
        final = snapshot(store, memory, entity)
        require(final["confirmed"] == revision and final["pending"] == [], "Unresolved operation")
        require([r["body"]["content"] for r in committed_facts(store, entity)]
                == ["Dock B83", "Dock T57"][:revision], "Stored history mismatch")
        return dict(reopened=reopened, final=final, committed_rows=rows, refused=[
            "edited-retry", "premature-revision", "same-key-changed-body",
            "different-space-checkpoint", "different-space-read", "different-space-write"],
            backend_replays=len(calls))


def two_processes(backend, revision):
    with tempfile.TemporaryDirectory() as work:
        namespace = "qa-" + uuid4().hex
        replies = []
        for stage in ("commit", "recover"):
            # Pass the selected database configuration only. No Cloud or model keys.
            env = {"PATH": os.defpath, "PYTHONUTF8": "1"}
            if backend in VARIABLE:
                var = VARIABLE[backend]
                env[var] = os.environ[var]
            for var in ("SYSTEMROOT", "WINDIR", "SSL_CERT_FILE", "PGSSLROOTCERT"):
                if var in os.environ:
                    env[var] = os.environ[var]
            cmd = [sys.executable, "-B", str(ROOT / "check_recovery.py"), backend, "--step",
                   stage, work, namespace, str(revision)]
            p = subprocess.run(cmd, env=env, cwd=work, capture_output=True, text=True, timeout=180)
            if p.returncode:
                raise RuntimeError(f"{backend} {stage} failed, see local database and driver setup")
            replies.append(json.loads(p.stdout))
        first, second = replies
        restored = second["reopened"]
        require(first["process"] != restored["process"], "Worker reused")
        require({**first, "process": restored["process"]} == restored, "Reopen mismatch")
        return dict(lost_revision=revision, before=first, **second)


def simultaneous_replay(backend):
    with tempfile.TemporaryDirectory() as folder:
        path, namespace = Path(folder), "qa-" + uuid4().hex
        with connect(backend, path, namespace) as store:
            entity = store.create_entity("monde", "Orion", idempotency_key="world")["entity_id"]
            gate = Barrier(2, timeout=30)

            def submit():
                with connect(backend, path, namespace) as second:
                    gate.wait()
                    body = dict(claim_key="dock", candidate_id="dispatch", content="Dock B83")
                    return second.write_assertion(body, entity_id=entity, idempotency_key="retry")

            with ThreadPoolExecutor(max_workers=2) as pool:
                tasks = [pool.submit(submit) for _ in range(2)]
                answers = [task.result() for task in tasks]
            rows = store.rows(entity)
            require(len(rows) == 1 and rows[0]["receipt"] == answers[0] == answers[1],
                    "Concurrent requests did not converge")
            return store.version, dict(submissions=2, stored=len(rows), row=rows[0],
                                       receipt_hashes=[fingerprint(a) for a in answers])


def run(backend):
    if backend in VARIABLE and not os.getenv(VARIABLE[backend]):
        raise SystemExit(f"Set {VARIABLE[backend]} for a dedicated test database")
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cases = [two_processes(backend, revision) for revision in (1, 2)]
    engine, concurrent = simultaneous_replay(backend)
    driver = {"mongo": "pymongo", "postgres": "psycopg"}.get(backend)
    return dict(schema="liquid-memory-recovery/v1", backend=backend, database_version=engine,
                python=platform.python_version(), driver=driver, driver_version=version(driver) if driver else None,
                started_utc=started, ended_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                sources={name:sha256((ROOT / name).read_bytes()).hexdigest() for name in SOURCES},
                cases=cases, concurrent=concurrent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", choices=BACKENDS)
    parser.add_argument("--out", type=Path, help="New evidence file. Defaults to stdout.")
    parser.add_argument("--step", nargs=4, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.step:
        stage, folder, namespace, revision = args.step
        result = phase(args.backend, Path(folder), namespace, int(revision), stage == "commit")
        print(json.dumps(result))
        return
    if args.out and args.out.exists():
        parser.error("Choose a new --out file")
    data = json.dumps(run(args.backend), indent=2, sort_keys=True) + "\n"
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            f.write(data)
        print(f"PASS {args.backend}: lost first receipt, lost revision receipt, concurrent replay")
    else:
        print(data, end="")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # Database drivers may include connection data in error text.
        sys.exit(f"FAIL ({type(error).__name__}). Check database, permissions and dependencies.")
