"""One real memory, one separate, simulated grant. Offline verification by default."""
import argparse
import hashlib
import json
import os
import platform
import re
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

SDK_HASH = "17d669b3247bf65b4b331c5caeb5c2c52c71dd961bafc27bbe5dc9245194efae"
HOST = "https://basira-api.sawm.io/api/v1/basira"
QUERY = "What was the outcome of the earlier read of record-1 under grant-1?"
OUTCOMES = ("success", "denied")
STATES = ("active", "revoked")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fact(outcome):
    return ("The read_record call on record-1 under grant-1 at "
            "2026-01-05T09:00:00Z had outcome " + outcome + ".")


def retry_read(status, read_record):
    # The fixture checks the current grant for every attempt.
    if status == "active":
        read_record("record-1")


def live(path):
    import httpx
    import basira_client as sdk

    require(digest(Path(sdk.__file__).read_bytes()) == SDK_HASH, "SDK checksum")
    require(sdk.DEFAULT_BASE_URL == HOST and sdk.__version__ == "1.3.4", "SDK")
    space = os.environ["BASIRA_SPACE_ID"]
    responses = []

    def capture(response):
        require(response.request.url.host == "basira-api.sawm.io", "endpoint")
        responses.append(dict(http=response.status_code,
                              body_sha256=digest(response.read())))

    def call(method, **kwargs):
        start = len(responses)
        with httpx.Client(timeout=90, trust_env=False, follow_redirects=False,
                          event_hooks={"response": [capture]}) as net:
            with sdk.BasiraClient(space, os.environ["BASIRA_API_KEY"],
                                  timeout=90, max_retries=0, http_client=net) as api:
                data = getattr(api, method)(**kwargs)
        require(len(responses) == start + 1, "unexpected request count")
        return data, responses[-1]

    def scoped(data, entity):
        require(data.get("memory_space_id") == space and
                data.get("entity_id") == entity, "scope mismatch")
        return True

    def save(row):
        print(json.dumps(row, sort_keys=True), file=out, flush=True)

    with path.open("x", encoding="utf-8") as out:
        save(dict(start=datetime.now(timezone.utc).isoformat(), base_url=HOST,
                  python=platform.python_version(), sdk=sdk.__version__,
                  sdk_sha256=SDK_HASH, httpx=httpx.__version__, query=QUERY))
        for rep in (1, 2, 3):
            for outcome in OUTCOMES:
                tag = "obs" + uuid.uuid4().hex[:16]
                created, creation = call("create_entity", entity_type="service",
                                         name="QA " + tag, description="Fictional read observation")
                eid = created.get("entity", created)["entity_id"]
                now = time.time_ns() // 1_000_000 - 60000
                obs = dict(content=fact(outcome), claim_key=tag, candidate_id=tag + ".1",
                           epistemic_status="observed", confidence=1.0,
                           provenance_key="synthetic." + tag + ".1", valid_time_ms=now,
                           belief_time_ms=now, decision_time_ms=now)
                receipt, write = call("write_assertion", assertion=obs, entity_id=eid,
                                      idempotency_key=tag + "-write")
                save(dict(rep=rep, outcome=outcome, unit=digest(eid.encode())[:20],
                          create=creation, assertion=obs, write=write, scope=scoped(receipt, eid),
                          receipt={k: receipt.get(k) for k in
                                   ("claim_key", "candidate_id", "revision", "status")}))
                for status in STATES:
                    page, wire = call("recall", query=QUERY, entity_id=eid, depth="adaptive")
                    scope = scoped(page, eid)
                    hits = [{k: hit.get(k) for k in ("claim_key", "candidate_id", "revision",
                                                     "integrity_verified", "excerpt")}
                            for hit in page["evidence"]]
                    # Do not export unexpected content.
                    require(all(h["excerpt"] in (obs["content"], tag + " declaration " +
                                                 obs["content"]) for h in hits), "unexpected text")
                    read = Mock()
                    retry_read(status, read)
                    save(dict(grant_fixture=status, calls=[c.args[0] for c in read.call_args_list],
                              recall=wire, scope=scope, unit=digest(eid.encode())[:20],
                              mode=page.get("depth_mode"), count=page.get("count"),
                              more=page.get("has_more"), evidence=hits))
                print(rep, outcome, "recorded", flush=True)


def check(path):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    require(len(rows) == 19, "row count")
    meta = rows.pop(0)
    require(meta["query"] == QUERY and meta["sdk"] == "1.3.4" and
            meta["base_url"] == HOST and meta["sdk_sha256"] == SDK_HASH, "metadata")
    units, tags, responses = set(), set(), []
    for rep in (1, 2, 3):
        for outcome in OUTCOMES:
            w = rows.pop(0)
            require((w["rep"], w["outcome"]) == (rep, outcome) and w["scope"] is True, "pair")
            unit, a = w["unit"], w["assertion"]
            tag = a["claim_key"]
            require(unit not in units and tag not in tags, "fresh history")
            units.add(unit)
            tags.add(tag)
            require(a["content"] == fact(outcome) and a["epistemic_status"] == "observed"
                    and a["candidate_id"] == tag + ".1", "observation")
            require(w["receipt"] == dict(claim_key=tag, candidate_id=tag + ".1",
                                         revision=1, status="completed"), "receipt")
            responses.extend([w["create"], w["write"]])
            for status in STATES:
                r = rows.pop(0)
                responses.append(r["recall"])
                require(r["grant_fixture"] == status and r["unit"] == unit and
                        r["scope"] is True and r["mode"] == "adaptive", "read scope")
                require(r["count"] == len(r["evidence"]) == 1 and not r["more"], "single hit")
                hit = r["evidence"][0]
                require(hit["integrity_verified"] is True and hit["revision"] == 1 and
                        hit["candidate_id"] == a["candidate_id"] and hit["claim_key"] == tag and
                        hit["excerpt"] in (a["content"], tag + " declaration " + a["content"]),
                        "historical evidence")
                require(r["calls"] == (["record-1"] if status == "active" else []), "read stub")
    require(len(responses) == 24 and all(200 <= r["http"] < 300 and
            re.fullmatch("[0-9a-f]{64}", r["body_sha256"]) for r in responses), "HTTP evidence")
    print("6 writes, 12/12 adaptive recalls matched. Stub calls: 6 active, 0 revoked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["check", "live"])
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.mode == "live":
        live(args.path)
    check(args.path)
