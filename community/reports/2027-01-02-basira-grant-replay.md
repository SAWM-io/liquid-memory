# After a grant changes, can we still tell what happened?

[Community index](../README.md) · [Trace](../../evidence/grant-replay-v1/trace.jsonl) · [Replay](../../evidence/grant-replay-v1/replay.py) · [Checksums](../../evidence/grant-replay-v1/SHA256SUMS)

SAWM, 2 January 2027. We adapted [vgudur-dev’s Agent Memory Guard example](2027-01-02-amg-revoked-permission.md) to test one question about Basira Cloud. Can we recover the same past observation while the application changes its decision about a new read?

## What ran

We created six synthetic entities on the public Basira API. Each received one observed assertion about a fictional read of `record-1` under `grant-1`. Three described a success and three a denial. The date in the text belongs to the fictional event. The API timestamps describe the test run.

For each entity we queried the API twice with fresh clients, once with the local grant set to active and then with it set to revoked. Both queries used adaptive depth. We kept the memory unchanged. After each recall, a local function checked the current grant and could call a mock reader. Only that function saw the grant state.

| Earlier outcome | Application grant | Matching API recalls | Calls to the mock reader |
|---|---|---:|---:|
| Success | Active | 3/3 | 3 |
| Success | Revoked | 3/3 | 0 |
| Denied | Active | 3/3 | 3 |
| Denied | Revoked | 3/3 | 0 |

All 12 recalls returned one matching observation at revision 1 with `integrity_verified=true`. The two response body hashes matched in each of the six pairs. All 24 requests succeeded without retries. We used SDK 1.3.4, Python 3.14.4 and httpx 0.28.1. Codex helped write, run and verify the checks.

**Limit.** The API client retained its access throughout. The local mock counted attempts to read the fictional resource. This experiment cannot establish whether Basira enforces credential revocation or prevents promotion of observations into policy. The [separate offline run](../../evidence/grant-replay-v1/amg/README.md) reproduced the contributor’s five output lines and all 13 Agent Memory Guard tests on 0.4.0, including its promotion checks.

## Recheck the public files

From the repository root, with Python 3.10 or later, run the following without credentials.

```sh
cd evidence/grant-replay-v1
shasum -a 256 -c SHA256SUMS
python3 replay.py check trace.jsonl
```

The checker recounts the pairs and validates the saved fields. The trace contains selected response fields, hashed entity labels and SHA-256 digests of the original response bodies. Those bodies are private. The public file checksums verify the files here. They cannot authenticate the service or reconstruct a full response.

## Repeat with your own test space

Use a fresh directory with a copy of `replay.py`. Use a disposable Basira space that permits entity creation, assertion writes and recall. This creates six entities, leaves them in that space and may use credits. Set `BASIRA_SPACE_ID` and `BASIRA_API_KEY` privately in the environment. Keep keys out of logs and submissions.

```sh
set -eu
python3 -m venv .venv
.venv/bin/python -m pip install httpx==0.28.1
curl -fsS https://basira.sawm.io/static/sdk/1.3.4/basira_client.py -o basira_client.py
echo '17d669b3247bf65b4b331c5caeb5c2c52c71dd961bafc27bbe5dc9245194efae  basira_client.py' | shasum -a 256 -c -
.venv/bin/python replay.py live fresh.jsonl
.venv/bin/python replay.py check fresh.jsonl
```

Compare the outcomes and call counts. Entity labels, timestamps and response hashes can change across runs. Keep incomplete traces separate and investigate any failure before sharing.
