"""Small write contract for the open recovery example. No Basira SDK required."""
from abc import ABC, abstractmethod
import json
import re
from uuid import uuid4


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def checked(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9._:-]{1,160}", value):
        raise ValueError(f"Invalid {field}")
    return value


class WriteStore(ABC):
    """One writer per WorldMemory checkpoint. Use separate connections in other threads."""

    def _init_namespace(self, namespace):
        self.namespace = checked(namespace, "namespace")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def create_entity(self, entity_type, name, *, description="", idempotency_key):
        if entity_type != "monde":
            raise ValueError("This example supports worlds only")
        request = canonical([entity_type, name, description])
        entity = self._create(checked(idempotency_key, "key"), request)
        return {"entity_id": entity, "memory_space_id": self.space_id}

    def write_assertion(self, body, *, entity_id, idempotency_key):
        claim = checked(body["claim_key"], "claim")
        candidate = checked(body["candidate_id"], "candidate")
        revised = body.get("declared_revision", False)
        if type(revised) is not bool or not isinstance(body.get("content"), str) or not body["content"]:
            raise ValueError("Expected text and an optional boolean revision flag")
        return self._write(checked(idempotency_key, "key"), canonical([entity_id, body]),
                           checked(entity_id, "entity"), claim, revised, candidate)

    def _receipt(self, entity, claim, candidate, revision):
        return dict(receipt_id=uuid4().hex, status="completed", entity_id=entity,
                    memory_space_id=self.space_id, claim_key=claim, candidate_id=candidate,
                    revision=revision, odvl_applied=False)

    @abstractmethod
    def _create(self, key, request):
        """Return the same entity for identical retries. Reject conflicting key reuse."""

    @abstractmethod
    def _write(self, key, request, entity, claim, revised, candidate):
        """Commit the request and original receipt together or replay the receipt."""

    @abstractmethod
    def rows(self, entity_id):
        """Read committed records directly from storage, in insertion order."""

    @abstractmethod
    def close(self):
        """Release resources."""


def committed_facts(store, entity_id):
    """Read the stored facts by entity, including historical revisions, in commit order."""
    return [dict(body=json.loads(row["request"])[1], receipt=row["receipt"])
            for row in store.rows(entity_id)]
