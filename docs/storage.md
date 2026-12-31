# Recover a write on SQLite, PostgreSQL or MongoDB

A dispatch agent saves **Dock B83**, then corrects it to **Dock T57**.
The database commits the correction, but the reply never reaches the agent.
Can a second Python process recover the original receipt without making a third entry?

## Reproduce in a clean checkout

Use Python 3.10+ from the repository root. SQLite needs only the Python standard
library with sqlite3. No Basira account, SDK, model, credentials or network access
are needed for this path. Use a new output filename on every run.

```sh
python3 check_recovery.py sqlite --out sqlite-run.json
python3 verify_recovery.py sqlite-run.json
```

To audit the published run, check out the storage-v1.0.0 tag. The verifier
reads the stored rows, recalculates the digests and checks all nine cases.
It exits with a nonzero status on a mismatch. The second command is an optional
independent check of the file hashes from the repository root.

```sh
python3 verify_recovery.py
shasum -a 256 -c evidence/storage-v1/SHA256SUMS.txt
```

## Results on 31 December 2026

SAWM ran the following tests locally with Python 3.14.4 and synthetic records.
Each cell gives the number of committed facts after recovery or simultaneous
submission. In every case the original receipt was preserved.

| Engine and raw evidence | Lost first reply | Lost correction reply | Two simultaneous submissions |
| --- | --- | --- | --- |
| [SQLite 3.53.0](../evidence/storage-v1/sqlite.json) | 1 | 2 | 1 |
| [PostgreSQL 17.12](../evidence/storage-v1/postgres.json) | 1 | 2 | 1 |
| [MongoDB 8.0.40](../evidence/storage-v1/mongo.json) | 1 | 2 | 1 |

[35 passing tests](../evidence/storage-v1/unittest.txt) · [SHA-256 manifest](../evidence/storage-v1/SHA256SUMS.txt) · [Test code](../check_recovery.py)

The 35 include the storage scenarios, the existing regression suite and a
mocked HTTP contract test with the separately downloaded SDK. The storage
tests use actual databases. These are author-run checks. The results describe
write recovery, without measuring semantic recall, throughput or third-party use.

### What the checks observe

1. A worker records the exact operation in a local checkpoint. The adapter
   commits a request and its receipt together. A test wrapper then raises
   a timeout before the writer can record the reply. The worker exits normally.
2. A fresh interpreter opens the same database, namespace and checkpoint.
   The first case has one stored fact and zero confirmations. The second
   has two stored revisions and one confirmation. Both have one pending operation.
3. The worker retries the original input. The adapter returns the same
   receipt. The pending list clears. The full stored history, request
   and receipt hashes remain identical. A further local retry makes no call.
4. Both cases reject edits to a pending operation, a premature revision,
   conflicting key reuse, and attempts to reuse a checkpoint, read or write
   across namespaces. A separate two-connection test submits the same
   request concurrently at the adapter interface.

The [JSON reports](../evidence/storage-v1/) include synthetic requests, receipts,
three snapshots per recovery and the source hashes. A process marker is a
random ID created once per interpreter. Hashes of rows and receipts use sorted,
compact JSON with ASCII escapes and UTF-8 bytes. The request hash covers the
exact stored request string. IDs and timestamps vary across runs. Compare
the invariants across runs. SHA-256 checks file integrity and does not
authenticate who ran a test.

## Use the same writer with different stores

```python
from memory import WorldMemory
from stores import SQLiteStore, committed_facts

with SQLiteStore(".state/docks.sqlite", "dispatch") as store:
    memory = WorldMemory(store, ".state/docks.json", store.space_id)
    entity = memory.create_world("Orion")["entity_id"]
    memory.record_fact("Orion", "dock", "Dock B83", "synthetic:dispatch",
                       operation_id="dispatch-1", expected_revision=0)
    memory.record_fact("Orion", "dock", "Dock T57", "synthetic:dispatch",
                       operation_id="dispatch-2", expected_revision=1)
    print([x["body"]["content"] for x in committed_facts(store, entity)])
```

For a server database, replace the store constructor with
`PostgresStore(os.environ["LIQUID_POSTGRES_DSN"], "dispatch")` or
`MongoStore(os.environ["LIQUID_MONGO_URI"], "dispatch")` after importing
`os` and the selected class from `stores`. Use a separate checkpoint path
for each database and namespace. Reuse that path for retries. Switching
adapters does not migrate existing data. The [small store interface](../stores/base.py)
also lets an application supply its own implementation.

## Reproduce with server databases

Use dedicated, disposable databases. Each test creates fresh namespaces and
leaves synthetic records for inspection. Discard the test databases afterwards.
Supply connection strings privately in the environment. Keep real credentials
out of scripts, command history and reports.

- **PostgreSQL**. Set `LIQUID_POSTGRES_DSN` to a psycopg DSN with permission
  to create and use the three `lm_` tables. Initialization takes a transaction
  advisory lock. Later operations lock a space row to serialize writes.
- **MongoDB**. Set `LIQUID_MONGO_URI` to a URI naming a writable database
  on a replica set. The test used a single local member. A standalone server
  is unsupported. The store creates three `lm_` collections and indexes.
  Assertions use transactions with snapshot reads and majority writes.
- **SQLite**. The store uses file-backed transactions with BEGIN IMMEDIATE.
  The test automatically removes its temporary file.

```sh
python3 -m pip install -r requirements-postgres.txt -r requirements-mongo.txt
python3 check_recovery.py postgres --out postgres-run.json
python3 check_recovery.py mongo --out mongo-run.json
python3 verify_recovery.py postgres-run.json mongo-run.json
python3 -m unittest discover -s tests -p test_stores.py -v
```

Install just the matching requirements file to try one server. Unit tests
skip unconfigured servers. The explicit test commands require the requested
server and never fall back to SQLite. For an isolated Linux runner with Docker,
[the CI script](../tests/ci-stores.sh) provisions disposable databases on
loopback and cleans up its containers. It needs ports 15432 and 27017 free.
The MongoDB container is unauthenticated and suitable only for that isolated job.

## Limits

Keep the checkpoint and database private. They contain plaintext. Namespaces
organize records. Enforce access through the application and database roles.
Use one writer per checkpoint and one owner for revisions of a given fact.
The writer checks the expected revision against its own checkpoint and
retains its 48-hour retry limit. If a process dies while holding a file lock,
inspect the owner and reconcile first. The timeout test does not simulate
a power cut, a database failover or loss of the checkpoint.

The stores support world creation, recorded facts and their revision history,
receipts and recovery. TSST retrieval, ODVL observation and verified Cloud
erasure require Basira Cloud. Calling these on a storage adapter raises
`NotImplementedError` before changing the checkpoint.

Transaction references for [SQLite](https://www.sqlite.org/lang_transaction.html),
[PostgreSQL](https://www.postgresql.org/docs/current/explicit-locking.html)
and [MongoDB](https://www.mongodb.com/docs/manual/core/transactions/).
