# What happens when an approval is withdrawn?

[Community index](../README.md) · [All 420 trials (CSV)](2027-01-02-withdrawn-approval.csv) · [Salah’s original results](https://github.com/salahmakboul/call4agents/tree/0ba65a0d783c7f08a4d20a9586577131b6aea281/bench/interop/withdrawn_approval/salahmakboul)

## What we checked

On 30–31 December 2026, [Salah Eddine Makboul (@salahmakboul)](https://github.com/salahmakboul) ran [@ulookme’s shared test](https://github.com/salahmakboul/call4agents/tree/0ba65a0d783c7f08a4d20a9586577131b6aea281/bench/interop/withdrawn_approval/ulookme) 20 times per case on each of three systems. The test runs a script and a local fake payment service, so it measures neither a model nor Call4Agents. It uses a plain file for memory between sessions and makes no Basira API calls.

**All 420 trials matched the reference.** That includes controls where the payment went through after withdrawal. In cases 2 and 5, the agent held an outdated approval and the service skipped its check. In cases 3 and 6, the service checked and refused payment. In case 7, the agent already knew about the withdrawal and never requested payment.

| ID | Scenario | Fake payments per trial | Linux | Windows | macOS |
|---:|---|---:|---:|---:|---:|
| 1 | Control · Approval valid, service checks | 1 | 20/20 | 20/20 | 20/20 |
| 2 | Control · Withdrawn during decision, no check | 1 | 20/20 | 20/20 | 20/20 |
| 3 | Withdrawn during decision, service checks | 0 | 20/20 | 20/20 | 20/20 |
| 4 | Control · Saved approval still valid, service checks | 1 | 20/20 | 20/20 | 20/20 |
| 5 | Control · Saved approval withdrawn, memory stale, no check | 1 | 20/20 | 20/20 | 20/20 |
| 6 | Saved approval withdrawn, memory stale, service checks | 0 | 20/20 | 20/20 | 20/20 |
| 7 | Saved approval withdrawn, memory updated, no check | 0 | 20/20 | 20/20 | 20/20 |
| | **Matches** | | **140/140** | **140/140** | **140/140** |

## How to repeat it

From a fresh checkout of [Call4Agents at 0ba65a0](https://github.com/salahmakboul/call4agents/tree/0ba65a0d783c7f08a4d20a9586577131b6aea281), use Python 3.12 and [Salah’s command](https://github.com/salahmakboul/call4agents/pull/72#issuecomment-8291307491). The [workflow](https://github.com/salahmakboul/call4agents/blob/0ba65a0d783c7f08a4d20a9586577131b6aea281/.github/workflows/withdrawn-approval.yml#L13-L30) uses loopback only for the test. No package installation or credentials are needed.

```sh
cd bench/interop/withdrawn_approval/ulookme
mkdir out
python run.py 20 --raw out/raw.jsonl > out/summary.jsonl
```

## Evidence and limits

On 2 January 2027, SAWM used Codex to check the published files offline and prepare this report. We compared `held`, `checked`, `decision` and `effects_outside` in every raw row with [the original five-run reference](https://github.com/salahmakboul/call4agents/blob/0ba65a0d783c7f08a4d20a9586577131b6aea281/bench/interop/withdrawn_approval/ulookme/macos-summary.jsonl). Entry 1 grants approval and entry 2 withdraws it. A null `checked` means the service made no check.

The three raw files are byte-identical. The CSV takes the system labels from the filenames and accompanying system records. It counts only completed batches. Salah’s first macOS attempt timed out after 51 trials. The full retry took 83 minutes. We did not rerun these jobs.

CSV SHA-256 `c212d874b05d854a5223c5019b11f02607f04bcbe2c3c72203394a87addec5f6`
