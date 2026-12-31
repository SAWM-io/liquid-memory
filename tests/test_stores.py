"""Always run SQLite. Opt in to server tests with disposable databases only."""
from contextlib import contextmanager
from copy import deepcopy
import os
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from check_recovery import VARIABLE, connect, run
from memory import WorldMemory
from stores import MongoStore, PostgresStore, SQLiteStore, committed_facts
from verify_recovery import verify


@contextmanager
def fresh(backend):
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        with connect(backend, path, "qa-" + uuid4().hex) as store:
            yield path, store


class StoreContract:
    def test_create_replay_and_conflict(self):
        with fresh(self.backend) as (_, store):
            def create(text):
                return store.create_entity("monde", text, idempotency_key="new")
            first = create("Étoile")
            self.assertEqual(create("Étoile"), first)
            with self.assertRaises(ValueError):
                create("Another")
            self.assertEqual(store.rows(first["entity_id"]), [])

    def test_failed_write_rollback_and_old_receipt(self):
        with fresh(self.backend) as (_, store):
            def create(key):
                return store.create_entity("monde", key, idempotency_key=key)["entity_id"]
            a, b = create("A"), create("B")

            def put(key, value, revised, entity=a):
                body = dict(candidate_id="c-" + key, claim_key="dock", content=value,
                            declared_revision=revised)
                return store.write_assertion(body, entity_id=entity, idempotency_key=key)

            with self.assertRaises(ValueError):
                put("1", "first", True)
            self.assertEqual(store.rows(a), [])
            receipt = put("1", "first", False)
            with self.assertRaises(ValueError):
                put("2", "second", False)
            with self.assertRaises(ValueError):
                put("1", "first", False, b)
            self.assertEqual(put("2", "second", True)["revision"], 2)
            self.assertEqual(put("1", "first", False), receipt)
            self.assertEqual([x["body"]["content"] for x in committed_facts(store, a)],
                             ["first", "second"])
            self.assertEqual(store.rows(b), [])
            self.assertEqual(put("3", "third", False, b)["revision"], 1)

    def test_unicode_reopen_and_unsupported_cloud_controls(self):
        with fresh(self.backend) as (path, store):
            checkpoint = path / "writer.json"
            memory = WorldMemory(store, checkpoint, store.space_id)
            entity = memory.create_world("Monde")["entity_id"]
            memory.record_fact("Monde", "dock", "Quai été ⚓ 港", "fichier:port",
                               operation_id="fact-1", expected_revision=0)
            original = checkpoint.read_bytes()
            with self.assertRaises(NotImplementedError):
                memory.recall("Monde", "quai")
            with self.assertRaises(NotImplementedError):
                memory.observe("Monde")
            with self.assertRaises(NotImplementedError):
                memory.purge_world("Monde", operation_id="purge", confirm_entity_id=entity)
            self.assertEqual(original, checkpoint.read_bytes())
            with connect(self.backend, path, store.namespace) as again:
                other = WorldMemory(again, checkpoint, again.space_id)
                self.assertEqual(other.history("Monde", "dock")[0]["body"]["content"], "Quai été ⚓ 港")
                self.assertEqual(committed_facts(again, entity)[0]["body"]["content"], "Quai été ⚓ 港")

    def test_two_process_recovery_and_simultaneous_retry(self):
        report = run(self.backend)
        verify(report, self.backend)
        for key in ("confirmed", "receipt_sha256", "all_rows_sha256"):
            changed = deepcopy(report)
            changed["cases"][1]["final"][key] = "altered"
            with self.assertRaises(ValueError):
                verify(changed)
        changed = deepcopy(report)
        changed["concurrent"]["receipt_hashes"][1] = "altered"
        with self.assertRaises(ValueError):
            verify(changed)


class SQLiteTests(StoreContract, unittest.TestCase):
    backend = "sqlite"

    def test_require_explicit_storage(self):
        for cls, address in [(SQLiteStore, ":memory:"), (PostgresStore, ""), (MongoStore, "")]:
            with self.assertRaises(ValueError):
                cls(address, "test")


@unittest.skipUnless(os.getenv(VARIABLE["postgres"]), "No dedicated PostgreSQL database configured")
class PostgresTests(StoreContract, unittest.TestCase):
    backend = "postgres"


@unittest.skipUnless(os.getenv(VARIABLE["mongo"]), "No dedicated MongoDB replica set configured")
class MongoTests(StoreContract, unittest.TestCase):
    backend = "mongo"
