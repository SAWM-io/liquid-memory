"""MongoDB replica-set store. The URI must name an application database."""
from uuid import uuid4

from .base import WriteStore


class MongoStore(WriteStore):
    def __init__(self, uri: str, namespace: str):
        self._init_namespace(namespace)
        if not uri:
            raise ValueError("An explicit MongoDB URI is required")
        from pymongo import MongoClient, ReadPreference, ReturnDocument
        from pymongo.errors import ConfigurationError, DuplicateKeyError
        from pymongo.read_concern import ReadConcern
        from pymongo.write_concern import WriteConcern

        self._after = ReturnDocument.AFTER
        self._duplicate = DuplicateKeyError
        self._snapshot = ReadConcern("snapshot")
        self._client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        try:
            try:
                self._db = self._client.get_default_database(
                    read_preference=ReadPreference.PRIMARY, read_concern=ReadConcern("majority"),
                    write_concern=WriteConcern("majority"))
            except ConfigurationError:
                raise ValueError("MongoDB URI must name a database") from None
            if not self._db.command("hello").get("setName"):
                raise ValueError("MongoDB requires a replica set")
            self.version = self._client.server_info()["version"]
            self._entities = self._db["lm_entities"]
            self._events = self._db["lm_assertions"]
            for collection in (self._entities, self._events):
                collection.create_index([("space", 1), ("key", 1)], unique=True)
            owner = [("space", 1), ("entity", 1)]
            self._entities.create_index(owner, unique=True)
            self._events.create_index(owner + [("seq", 1)], unique=True)
            self._events.create_index(owner + [("claim", 1), ("seq", -1)])
            space = self._once(self._db["lm_spaces"], {"_id": self.namespace},
                               {"space_id": "mongo-" + uuid4().hex})
            self.space_id = space["space_id"]
        except Exception:
            self.close()
            raise

    def close(self):
        self._client.close()

    def _once(self, collection, selector, fields):
        # A namespace or entity fits in one document. Never modify it on replay.
        try:
            return collection.find_one_and_update(
                selector, {"$setOnInsert": fields}, upsert=True, return_document=self._after)
        except self._duplicate:
            winner = collection.find_one(selector)
            if winner is None:
                raise ValueError("Conflicting MongoDB identity") from None
            return winner

    def _create(self, key: str, request: str) -> str:
        row = self._once(self._entities, {"space": self.space_id, "key": key},
                         {"entity": "ent_" + uuid4().hex, "request": request, "seq": 0})
        if row["request"] != request:
            raise ValueError("Creation key reused with different input")
        return row["entity"]

    def _transaction(self, callback):
        with self._client.start_session() as session:
            return session.with_transaction(
                callback, read_concern=self._snapshot, write_concern=self._db.write_concern,
                read_preference=self._db.read_preference)

    def _write(self, key: str, request: str, entity: str, claim: str,
               revised: bool, candidate: str) -> dict:
        owner = {"space": self.space_id, "entity": entity}
        identity = {"space": self.space_id, "key": key}

        def replay(row):
            if not row or row["entity"] != entity or row["request"] != request:
                raise ValueError("Assertion key reused with different input")
            return row["receipt"]

        def append(session):
            prior = self._events.find_one(identity, session=session)
            if prior:
                return replay(prior)
            # All writers for one entity contend on this counter. A write conflict
            # retries the entire transaction, including receipt and head lookup.
            world = self._entities.find_one_and_update(
                owner, {"$inc": {"seq": 1}}, return_document=self._after, session=session)
            if not world:
                raise ValueError("Unknown entity in this memory space")
            head = self._events.find_one({**owner, "claim": claim},
                                         sort=[("seq", -1)], session=session)
            if bool(revised) != bool(head):
                raise ValueError("Revision flag does not match claim history")
            revision = head["receipt"]["revision"] + 1 if head else 1
            receipt = self._receipt(entity, claim, candidate, revision)
            self._events.insert_one({**identity, **owner, "claim": claim, "seq": world["seq"],
                                     "request": request, "receipt": receipt}, session=session)
            return receipt

        try:
            return self._transaction(append)
        except self._duplicate:
            # The unique key also covers simultaneous requests on different entities.
            return replay(self._events.find_one(identity))

    def rows(self, entity_id: str) -> list[dict]:
        owner = {"space": self.space_id, "entity": entity_id}

        def read(session):
            if not isinstance(entity_id, str) or not self._entities.find_one(owner, session=session):
                raise ValueError("Unknown entity in this memory space")
            fields = {"_id": 0, "key": 1, "request": 1, "receipt": 1}
            return list(self._events.find(owner, fields, session=session).sort("seq", 1))

        return self._transaction(read)
