# CrewAI memory: retrying the same flow or starting a new one

[Community index](../README.md) · [Script](2027-01-01-crewai-retry-boundary.py)

**Result:** CrewAI first plans a memory change, then writes it. With my open pull request, retrying the same plan (`execute_plans()` on the same flow) stored the decision once in all four error cases. Released 1.15.56 stored it twice if the first write had landed before the error. Starting again makes a new plan. If the first write had landed and the new plan inserts again, the decision is stored twice, even with the pull request. `Memory.remember()` starts again on every call.

## What I checked

- Credit: [LucaFrancoAtlas](https://github.com/LucaFrancoAtlas)
- Date: 1 January 2027
- Source: [crewAIInc/crewAI#11768](https://github.com/crewAIInc/crewAI/pull/11768), not merged yet. The question came from [@ulookme](https://github.com/ulookme).
- Scope: another system. No Basira call was made.
- Versions: CrewAI 1.15.56, without and with the pull request at `48d865c`. LanceDB 0.42.1, Python 3.12.3, Linux.
- LanceDB is real. The model and embeddings are scripted, and the errors are injected.

The memory holds "Delivery is on Friday". The new decision is "Delivery is on Monday", and the plan deletes Friday. One storage call raises once, before or after its effect. Correct is one Monday and no Friday.

## What happened

Number of Monday records with the pull request and a plan that always inserts. Friday was gone in every cell. Each cell ran three times with the same result.

| Next step after the error | save failed before writing | save wrote, then raised | delete failed before deleting | delete worked, then raised |
|---|---|---|---|---|
| Same flow, `execute_plans()` | 1 | 1 | 1 | 1 |
| Same flow object, new `kickoff()` | 1 | **2** | **2** | **2** |
| New `Memory.remember()` | 1 | **2** | **2** | **2** |
| Process killed there, then `remember()` in a new one | 1 | **2** | **2** | **2** |
| Agent asks once for the memory tool (text tool calls) | 1 | **2** | **2** | **2** |

- **The boundary is the plan, not the object.** `kickoff()` on the same flow object makes a new plan and behaves like a new flow.
- **An agent can cross it without asking to.** With text tool calls, CrewAI invokes a tool again when it raises. The model asked for one save, two records were stored, and it was only told "Saved to memory". When every save wrote and then raised, that one request left **six** Monday records, and Friday was still there: three attempts, each calling the tool twice. The double call is already known ([#7449](https://github.com/crewAIInc/crewAI/issues/7449), [#9341](https://github.com/crewAIInc/crewAI/issues/9341)), and the outer retry is tracked in [#9799](https://github.com/crewAIInc/crewAI/issues/9799). With native tool calls, CrewAI itself made no second attempt.
- **The plan decides between 1 and 2.** With a plan that recognises the stored Monday and does not insert, every cell is 1. But when Monday was decided twice on purpose, without any error, that plan kept only one record. The text alone does not say whether it is a retry or a new decision.

Without the pull request, several cells differ. These three matter most:

| | 1.15.56 | with #11768 |
|---|---|---|
| save failed before writing, nobody retries | Friday and Monday both missing | Friday kept |
| save wrote, then raised, same flow retried | 2 | 1 |
| delete failed, or worked and then raised, then a new `remember()` | 1 | **2** |

The last row is a cost of my change. 1.15.56 deletes before it inserts, so an error there stops it before the insert. The pull request deletes last to keep the old decision safe, and a new flow can then store the new one again.

## What would close the gap

While the process lives, `remember()` could retry `execute_plans()` on the same flow itself. Once a new plan is made, something has to say "this is the same decision". As an experiment, the script tags each save with a caller key and then keeps one record per key. That gave 1 in all four cases, also after a killed process.

This is not a recipe. It deletes records, the key is lost when a plan updates an existing record instead of inserting, and with the recognising plan two decisions with different keys still left only one record. The built-in memory tool also has no field for a key. One option is to check the key inside CrewAI before the plan is made. That is a decision for its maintainers.

## How to repeat it

From `community/reports`, in a clean virtual environment. No API key is needed.

```sh
pip install crewai==1.15.56 lancedb==0.42.1
python 2027-01-01-crewai-retry-boundary.py /tmp/before.json

# the pull request changes one source file
curl -fsSL -o "$(python -c 'import crewai.memory.encoding_flow as m; print(m.__file__)')" \
  https://raw.githubusercontent.com/crewAIInc/crewAI/48d865cb3f29274a4ebd303d22fcfe118b001dee/lib/crewai/src/crewai/memory/encoding_flow.py
python 2027-01-01-crewai-retry-boundary.py /tmp/after.json
```

Each run takes about three minutes and prints many expected "injected" errors. CrewAI itself leaves `crewai:*.lock` files in the temp folder and may create a key file under `~/.local/share/crewai`.

Script SHA-256: `7dbd59d59b2390fda4ffca43bfb98d0e0ceb4da099e6738c8a846e31037f973e`

## Limits

- No real model was asked, so this does not say how often a real plan inserts a second record.
- In the agent row, the script set scope, categories and importance to skip an extra model call.
- One caller at a time, one decision per save, LanceDB only.

Checked with my ATLAS verification framework. The script and this report were written with AI help.
