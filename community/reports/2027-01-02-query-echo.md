# When search repeats the query after deletion

## What I checked

DevAtzma (Memtru), 2027-01-02. Synthetic local HTTP fixture, Python 3.14.3,
Memtru 0.1.11. [Pinned test](https://github.com/DevAtzma/memtru-sandbox/blob/0bd23e890dab257629b31575a30ce96507a1125e/test_query_echo.py).

## How to repeat it

1. In a clean virtual environment, install `memtru==0.1.11`, check out the
   [fixture](https://github.com/DevAtzma/memtru-sandbox/tree/0bd23e890dab257629b31575a30ce96507a1125e) and run
   `python -m unittest -v test_query_echo` from its root.
2. Store `SYNTHETIC-A-7f92` (illustrative suffix, randomized in the test).
   Verify that searching for `SYNTHETIC-A` returns the full row. Delete it,
   check the ID read, then check that a fresh control is searchable.
3. **Before**, checking whether the query appears in a hit flags both rows below.
   **After**, keep the suffix out of the query and compare the returned ID and full value.

| Injected hit with the original ID | Result |
| --- | --- |
| `SYNTHETIC-A` | INCONCLUSIVE (a query echo suffices) |
| `SYNTHETIC-A-7f92` | STALE_CONTENT_OBSERVED |

## Evidence and limits

The first setup stopped at HTTP 403 because I omitted the fixture's required
`mt-` namespace prefix. After correcting it, the local search returned an empty
list (ABSENT_AT_PROBE). Both injected controls matched the table. A missing
positive control makes the result inconclusive. No live Basira calls or latency
measurements. This single probe cannot establish permanent erasure or identify
the source of a returned value. AI assisted with authoring, execution and reporting.

SHA-256 of the linked Python file (LF): `dd21351c6378e825e8263e6e43edd7376a1ea30f384e9e3f57c4a1fbfc859395`.
