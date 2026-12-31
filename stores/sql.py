"""SQLite and PostgreSQL share a schema. All user data uses bound parameters."""
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from .base import WriteStore, canonical


_SCHEMA = (
    """CREATE TABLE IF NOT EXISTS lm_spaces (
        namespace TEXT PRIMARY KEY, space TEXT UNIQUE NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS lm_entities (
        space TEXT NOT NULL REFERENCES lm_spaces(space), idem TEXT NOT NULL,
        entity TEXT NOT NULL, request TEXT NOT NULL,
        PRIMARY KEY(space, idem), UNIQUE(space, entity))""",
    """CREATE TABLE IF NOT EXISTS lm_assertions (
        space TEXT NOT NULL, idem TEXT NOT NULL, entity TEXT NOT NULL,
        seq BIGINT NOT NULL, claim TEXT NOT NULL, revision BIGINT NOT NULL,
        request TEXT NOT NULL, receipt TEXT NOT NULL,
        FOREIGN KEY(space, entity) REFERENCES lm_entities(space, entity),
        PRIMARY KEY(space, idem), UNIQUE(space, entity, claim, revision),
        UNIQUE(space, entity, seq))""",
)


class _SQLStore(WriteStore):
    def _setup(self, prefix):
        try:
            with self._transaction(initial=True) as db:
                for query in _SCHEMA:
                    db(query)
                db("INSERT INTO lm_spaces(namespace,space) VALUES (?,?) "
                   "ON CONFLICT(namespace) DO NOTHING", (self.namespace, prefix + uuid4().hex))
                self.space_id = db("SELECT space FROM lm_spaces WHERE namespace=?",
                                   (self.namespace,)).fetchone()[0]
        except BaseException:
            self.close()
            raise

    def close(self):
        self._conn.close()

    def _create(self, key, request):
        with self._transaction() as db:
            prior = db("SELECT request,entity FROM lm_entities WHERE space=? AND idem=?",
                       (self.space_id, key)).fetchone()
            if prior:
                if prior[0] != request:
                    raise ValueError("Conflicting entity key")
                return prior[1]
            entity = "ent_" + uuid4().hex
            db("INSERT INTO lm_entities(space,idem,entity,request) VALUES (?,?,?,?)",
               (self.space_id, key, entity, request))
            return entity

    def _require_entity(self, db, entity):
        if not db("SELECT 1 FROM lm_entities WHERE space=? AND entity=?",
                  (self.space_id, entity)).fetchone():
            raise ValueError("Unknown entity in this space")

    def _write(self, key, request, entity, claim, revised, candidate):
        with self._transaction() as db:
            self._require_entity(db, entity)
            old = db("SELECT request,receipt FROM lm_assertions WHERE space=? AND idem=?",
                     (self.space_id, key)).fetchone()
            if old:
                if request != old[0]:
                    raise ValueError("Conflicting assertion key")
                return json.loads(old[1])
            seq, head = db("SELECT COALESCE(MAX(seq),0), "
                           "COALESCE(MAX(CASE WHEN claim=? THEN revision END),0) "
                           "FROM lm_assertions WHERE space=? AND entity=?",
                           (claim, self.space_id, entity)).fetchone()
            if revised != bool(head):
                raise ValueError("Revision flag does not match stored history")
            receipt = self._receipt(entity, claim, candidate, head + 1)
            db("INSERT INTO lm_assertions(space,idem,entity,seq,claim,revision,request,receipt) "
               "VALUES (?,?,?,?,?,?,?,?)", (self.space_id, key, entity, seq + 1, claim,
                                             head + 1, request, canonical(receipt)))
            return receipt

    def rows(self, entity_id):
        with self._transaction() as db:
            self._require_entity(db, entity_id)
            records = db("SELECT idem,request,receipt FROM lm_assertions "
                         "WHERE space=? AND entity=? ORDER BY seq", (self.space_id, entity_id))
            return [dict(key=k, request=req, receipt=json.loads(rec)) for k, req, rec in records]


class SQLiteStore(_SQLStore):
    """File-backed SQLite. Use a private directory separate from the checkpoint file."""
    version = sqlite3.sqlite_version

    def __init__(self, path, namespace):
        self._init_namespace(namespace)
        if not str(path) or str(path) == ":memory:":
            raise ValueError("Use a persistent SQLite path")
        path = Path(path)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            path.touch(mode=0o600, exist_ok=False)
        except FileExistsError:
            pass
        self._conn = sqlite3.connect(path, isolation_level=None, timeout=15)
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.execute("PRAGMA synchronous=FULL")
        self._setup("sqlite-")

    @contextmanager
    def _transaction(self, initial=False):
        self._conn.execute("BEGIN IMMEDIATE")
        try:
            yield self._conn.execute
            self._conn.commit()
        except BaseException:
            self._conn.rollback()
            raise


class PostgresStore(_SQLStore):
    """Use a dedicated database and a role allowed to create the three lm_ tables."""
    def __init__(self, uri, namespace):
        self._init_namespace(namespace)
        if not uri:
            raise ValueError("An explicit PostgreSQL DSN is required")
        import psycopg
        self._conn = psycopg.connect(uri, autocommit=True, connect_timeout=10)
        self.version = self._conn.info.parameter_status("server_version")
        self._setup("postgres-")

    @contextmanager
    def _transaction(self, initial=False):
        def execute(query, params=()):
            return self._conn.execute(query.replace("?", "%s"), params)

        with self._conn.transaction():
            execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            execute("SET LOCAL lock_timeout = '15s'")
            if initial:
                # Serialise first-use DDL across simultaneous initializations.
                execute("SELECT pg_advisory_xact_lock(1802329701, 20261231)")
            elif not execute("SELECT 1 FROM lm_spaces WHERE space=? FOR UPDATE",
                             (self.space_id,)).fetchone():
                raise ValueError("Unknown storage space")
            yield execute
