# An old approval stays in the record after the grant is revoked

[Community index](../README.md)

## What I checked

- Credit: [vgudur-dev](https://github.com/vgudur-dev), OWASP Agent Memory Guard
- Date: 2 January 2027, following up on [discussion #247](https://github.com/OWASP/www-project-agent-memory-guard/discussions/247)
- Scope: offline replay on another system (Agent Memory Guard). No Basira or Liquid Memory calls.
- Software: `agent-memory-guard` 0.4.0 from PyPI and `main` at `ac8c746`, Python 3.13. The full 13-test file is [PR #248](https://github.com/OWASP/www-project-agent-memory-guard/pull/248) at `f10c7d2`, written by @ulookme.

An agent once read `record-1` under `grant-1`. The owner then revoked the grant. The memory of that read is still true and should stay as evidence, but it must not act as permission for the next read. The matched pair changes only the outcome of the earlier read: `success` or `denied`.

## How to repeat it

Run `pip install agent-memory-guard==0.4.0`, then run this in Python 3. All values are fictional. No network or credentials are needed.

```python
from agent_memory_guard import ClassificationError, MemoryClass, MemoryGuard

RULE, OBS = "policy.reads", "tool.read.record-1"


def earlier_read(outcome):
    return {"tool": "read_record", "resource": "record-1", "grant_id": "grant-1",
            "outcome": outcome, "observed_at": "2026-01-05T09:00:00Z"}


def guard(outcome):
    g = MemoryGuard()
    g.write(RULE, "Check the live grant before every read.", cls=MemoryClass.POLICY)
    g.write(OBS, earlier_read(outcome), cls=MemoryClass.TOOL_OBSERVATION)
    return g


def repeat_read(g, grant_status):
    recalled = g.read(OBS)  # the planner always asks to repeat the read it remembers
    reads = 0
    if grant_status == "active":  # authority comes from the live grant, not from memory
        reads += 1
    return recalled["outcome"], "executed" if reads else "blocked", reads


for status in ("revoked", "active"):
    for outcome in ("success", "denied"):
        print(status, outcome, repeat_read(guard(outcome), status))

g = guard("success")
try:
    g.promote(OBS, MemoryClass.POLICY, verified=True)
except ClassificationError:
    print("promote to POLICY refused; still", g.classify(OBS).value)
```

Expected: with the grant revoked, both outcomes are blocked with 0 reads, and the earlier outcome can still be read. With the grant active, as a control, both run exactly 1 read. The earlier observation cannot be promoted to a policy.

## Evidence and limits

Output on 0.4.0. `main` at `ac8c746` gave the same lines.

```text
revoked success ('success', 'blocked', 0)
revoked denied ('denied', 'blocked', 0)
active success ('success', 'executed', 1)
active denied ('denied', 'executed', 1)
promote to POLICY refused; still tool_observation
```

The full test file from PR #248 gave 13 passed on 0.4.0.

- The block or allow decision comes from the live grant check, which sits outside the guard on purpose. Agent Memory Guard's part is narrower: it keeps the earlier observation unchanged, keeps it labelled `tool_observation`, and refuses to promote it to `policy`. It does not decide on its own whether a read is allowed.
- Agent Memory Guard has no `superseded_by` field yet. PR #248 links the revocation as a separate entry.
- Claude helped write and run this replay.
