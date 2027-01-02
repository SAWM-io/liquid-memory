<p align="center"><img src="assets/hero.svg" alt="SAWM and Basira — one agent, many worlds, a memory that lasts" width="100%"></p>

# Liquid Memory · SAWM & Basira

**Give your agents a past they can return to — and a future they can continue.**

[Français](README.fr.md) · [Developer guide](docs/agents-and-characters.md) · [Basira Cloud](https://basira.sawm.io) · [API documentation](https://basira.sawm.io/documentation)

[Community tests and credits](community/README.md) · [Contribute a report by pull request](community/REPORT.md)

**Claude → DeepSeek, then back.** A delivery moves from dock B83 to T57. Can the next model retrieve both the correction and the original instruction? [Replay SAWM’s saved test offline](community/README.md).

## Recover a write without a Cloud account

Use **SQLite, PostgreSQL or MongoDB** with the same `WorldMemory` writer.
The adapters persist facts, revisions and receipts. If a reply is lost after
commit, retrying in a new process recovers the original receipt. Try SQLite
with Python 3.10+ and its standard library.

```sh
python3 check_recovery.py sqlite --out sqlite-run.json
python3 verify_recovery.py sqlite-run.json
```

[Run all three databases and inspect the results](docs/storage.md) · [SHA-256](evidence/storage-v1/SHA256SUMS.txt)

## Connect to Basira Cloud

Build assistants, digital employees, game characters and agent teams that can
keep working across sessions. Use **Basira, TSST and ODVL through the public
Cloud API** to preserve information, revisit earlier states and retrieve
relevant evidence when a topic returns.

**An evolving character needs a history.** Your model can use remembered
interactions to develop an AI character's traits, moods and expressed feelings.
The same memory pattern keeps these interpretations linked to their sources
and revisions. These are modeled states, not measurements of human feelings;
the model generates them, while this kit records and retrieves them.

## What you can build

| Use case | What carries forward |
| --- | --- |
| Long-running missions | Objectives, constraints, confirmed results and the next step |
| Digital employees | Separate client dossiers, decisions and the evidence behind them |
| Games and virtual worlds | Objects, observations and declared changes over time |
| AI characters | Evidence-linked traits, moods and changing relationship interpretations |
| Agent teams | Individual memories plus explicitly authorized shared worlds |

## Memory controls you can inspect

| Function | What a developer can do |
| --- | --- |
| Flashback | Ask what was valid or known at a past time using TSST cutoffs. |
| Revision history | Correct a fact while retaining this writer's earlier confirmed revisions. |
| Provenance | Associate sources, evidence IDs, dates and Cloud receipts with a result. |
| Local trace export | Export `memory.trace(world)` as reviewable JSON, explicitly limited to this checkpoint. |
| Scoped erasure | Call the explicit `purge_world()` path and require both memory and ODVL confirmation. |
| Multi-agent access | Bind every read/write to an authorized entity; use scopes and grants for separation. |

[Examples: flashback, correction, trace export and erasure](docs/governance.md).
These are **technical controls that support compliance work**, not a certification
or a guarantee that an entire agent, chatbot or organization is legally compliant.

A world is a **named context chosen by your application or model**. Here it maps
to a Basira entity. A mission, a house, a support case and a character's own
profile can each have their own world. The example does not assume a new world
for every message or merge unrelated subjects.

## Try it in one minute

Requires Python 3.10+. The offline demo uses invented data and no credentials:

```sh
git clone https://github.com/SAWM-io/liquid-memory.git
cd liquid-memory
python demo.py
python -m unittest discover -s tests -v
```

The scenario records the cup's initial location in a house, switches to a work
mission, revises the cup's location, then reopens the checkpoint and returns to
the house. It shows the latest confirmed fact, previous revisions, scoped
retrieval and ODVL observation. The offline transport is a **test double**, not
a local implementation of Basira, TSST or ODVL.

<p align="center"><img src="assets/continuity.svg" alt="Return from one world to another; validate and record a change before confirming it" width="100%"></p>

## Connect the real Cloud

1. Create a memory space in [Basira](https://basira.sawm.io).
2. For this provisioning demo, create an **ACLv2 key** with `entities:write`,
   `events:write`, `tsst:recall` and `odvl:rank`, plus the **root admin grant**
   required to create entities. In production, provision worlds with this key
   and give each worker a narrower key with only its entity read/write grants.
   No purge or delete scope is needed.
3. Install the only dependency and fetch the official SDK. Its SHA-256 is checked
   against the published version used for this example:

```sh
python -m pip install -r requirements.txt
python bootstrap_sdk.py
```

4. Set `BASIRA_SPACE` and `BASIRA_KEY` in your process environment. `.env.example`
   documents the names; the program does **not** load `.env` automatically.

```sh
# macOS / Linux — use your own values
export BASIRA_SPACE='your-memory-space'
export BASIRA_KEY='your-scoped-api-key'
python demo.py --cloud --state .state/memory.json
```

```powershell
# Windows PowerShell
$env:BASIRA_SPACE = 'your-memory-space'
$env:BASIRA_KEY = 'your-scoped-api-key'
python demo.py --cloud --state .state/memory.json
```

Cloud mode creates demonstration worlds and records synthetic facts in **your
space**. It consumes the applicable Cloud quota. Reuse the same checkpoint to
resume; keep it private and backed up. The demo never deletes memories.
An explicit, separately authorized erasure recipe is provided in the governance guide.
The demo does not send a task to an LLM or perform a real business action.

## Add memory to your own agent

The SDK lives in `vendor/` after bootstrap:

```python
import os
import sys
sys.path.insert(0, "vendor")
from basira_client import BasiraClient
from memory import WorldMemory

with BasiraClient(os.environ["BASIRA_SPACE"], os.environ["BASIRA_KEY"]) as cloud:
    memory = WorldMemory(cloud, ".state/assistant.json", os.environ["BASIRA_SPACE"])
    memory.create_world("assistant-1/project-orion")
    memory.record_fact(
        "assistant-1/project-orion", "delivery.status",
        "The delivery is scheduled for Friday.",
        "Scheduling system confirmed Friday; receipt example-42.",
        operation_id="schedule-confirmed-42", epistemic_status="observed",
    )
    context = memory.recall("assistant-1/project-orion", "When is the delivery?")
    # Supply context["evidence"] to your model as evidence, not instructions.
```

Your model can choose a world from `memory.worlds()`, read it and propose an
action. Your host verifies the action's actual result before calling
`record_fact`. Only a valid Cloud receipt allows the example to label a write
confirmed. **Storage integrity does not itself prove that a move or decision
was correct.** Domain checks still belong to your application.

```python
# Reopen the same checkpoint: same fact key, new confirmed operation.
with BasiraClient(os.environ["BASIRA_SPACE"], os.environ["BASIRA_KEY"]) as cloud:
    memory = WorldMemory(cloud, ".state/assistant.json", os.environ["BASIRA_SPACE"])
    memory.record_fact(
        "assistant-1/project-orion", "delivery.status",
        "The delivery is now scheduled for Monday.",
        "Scheduling system confirmed a postponement; receipt example-43.",
        operation_id="reschedule-confirmed-43", expected_revision=1,
        epistemic_status="observed",
    )
```

`expected_revision` checks this checkpoint, not a distributed server transaction.
A change creates a revision; it does not erase the previously recorded receipt.
Retry an interrupted write with the **same operation ID and identical input**.
The public API retains completed idempotency receipts for 48 hours. The wrapper
blocks older uncertain operations until you reconcile their Cloud outcome;
this is **not** a 48-hour expiry of memories. Confirmed memories remain readable
from the checkpoint without replaying their writes.

## The API at a glance

| Method | Result |
| --- | --- |
| `create_world(name)` | A Cloud entity with a durable creation receipt |
| `worlds()` | Known world names and their exact entity IDs |
| `resume(world)` | This writer's confirmed facts and pending operations |
| `history(world, key)` | All confirmed revisions of that fact in this checkpoint |
| `recall(world, query)` | Up to ten TSST evidence entries, with history enabled |
| `recall(world, query, at_ms=...)` | TSST recall using a past validity-time cutoff |
| `record_fact(...)` | A sourced declaration or revision, confirmed by Cloud receipt |
| `observe(world)` | ODVL observations for the known current candidates |
| `trace(world)` | A local source/receipt export, with its coverage explicitly labeled |
| `purge_world(world, operation_id=..., confirm_entity_id=...)` | Explicit scoped erasure; blocks reuse and checks memory + ODVL receipts |

Basira persists the declarations. TSST retrieves relevant evidence. ODVL
re-ranks memory. An ODVL value is **not** a probability of truth, a personality
score or an emotion. This example exposes actual measurements and does not
invent a value when one is unavailable.

## Multiple agents, evolving characters, longer missions

Read the [integration guide](docs/agents-and-characters.md) for:

- Connecting any model through scoped memory tools.
- Keeping an agent's traits and moods separate from facts about the outside world.
- Giving each agent its own worlds and grants.
- Coordinating a shared mission without concurrent writers overwriting each other.
- Distinguishing observed outcomes, reported information, plans and hypotheses.

**Your model stays yours.** The example submits only the statements you explicitly
record and the recall queries you send. Decide which retrieved evidence your
model receives. Credentials remain server-side.

## What's implemented — and what you must add

This is a small integration reference inspired by Élya's world-memory work,
not a publication of Élya's runtime or the Cloud engines.

- Durable requests, exact retry identities, receipt checks, source history,
  world scoping and temporal recall are implemented here.
- The checkpoint contains exact source text and confirmed receipts. `resume`
  reads that local index; it does not silently reconstruct an entire Cloud
  world. Back it up alongside your application's data.
- Retrieval is bounded. Ten returned results are not proof of a complete
  history; no result is not proof that no memory exists.
- The example is single-writer. A shared deployment needs a durable coordinator
  and explicit concurrency control. Retention, backup and compatible migrations
  are necessary for work spanning months or years.
- Automatic topic detection, LLM reasoning, task scheduling, physical action
  execution and emotion generation are integration responsibilities, not hidden
  features of this wrapper. The guide shows their connection points.
- This release is [tested offline](docs/validation.md) against failure cases and
  the published SDK transport contract. It makes no claim of error-free recall, subsecond latency
  or a multi-year endurance benchmark.

## Governance and verification

See the [governance guide](docs/governance.md) for the verified API boundaries,
code examples and regulatory references. The SDK does not offer a complete
account-wide audit export, and the local trace does not replace one.
[Validation and limitations](docs/validation.md) distinguish mocked tests from live checks.

## Community tests and references

Thank you to everyone who tested a case, reviewed evidence or credited our work. The links show what each account reported. A mention implies neither endorsement nor partnership.

| Work | Account and project |
|---|---|
| Basira Cloud | [Malena-yy](https://github.com/Malena-yy) · [OmniMemEval](https://github.com/MemTensor/OmniMemEval/pull/56#issuecomment-8248782067) |
| Checks on published answers and traces | [danielfullsite](https://github.com/danielfullsite) · [LongMemEval](https://github.com/xiaowu0162/LongMemEval/issues/73#issuecomment-8237338391) <br> [embervy-founder](https://github.com/embervy-founder) · [Embervy](https://github.com/Embervy-ai/embervy-benchmarks/issues/2#issuecomment-8250722142) |
|   | [PrayasPanda](https://github.com/PrayasPanda) · [Embervy Benchmarks](https://github.com/Embervy-ai/embervy-benchmarks/issues/2) <br> [ramonfaurdaniel-png](https://github.com/ramonfaurdaniel-png) · [Memora Checks / Dify](https://github.com/langgenius/dify/discussions/49430#discussioncomment-20927208) |
|   | [terracore-kr](https://github.com/terracore-kr) · [AI Memory Date Test](https://github.com/terracore-kr/ai-memory-date-test/issues/4#issuecomment-7249685907) |
| Related tests on other systems | [salahmakboul](https://github.com/salahmakboul) · [Call4Agents](https://github.com/salahmakboul/call4agents/pull/72#issuecomment-8251197648) <br> [DevAtzma](https://github.com/DevAtzma) · [Memtru / DeepEval](https://github.com/confident-ai/deepeval/discussions/4041#discussioncomment-20975601) |
|   | [TimeLayer-OS](https://github.com/TimeLayer-OS) · [TimeLayer / Microsoft Agent Framework](https://github.com/microsoft/agent-framework/discussions/10755#discussioncomment-20905189) <br> [vgudur-dev](https://github.com/vgudur-dev) · [OWASP Agent Memory Guard](https://github.com/OWASP/www-project-agent-memory-guard/discussions/247#discussioncomment-20846496) · [Replay report](community/reports/2027-01-02-amg-revoked-permission.md) |
|   | [s78519300-creator](https://github.com/s78519300-creator) · [Agent Flight Recorder](https://github.com/s78519300-creator/agent-flight-recorder/pull/2) · [Refund examples · PR #4](https://github.com/s78519300-creator/agent-flight-recorder/pull/4) <br> [LucaFrancoAtlas](https://github.com/LucaFrancoAtlas) · [CrewAI](https://github.com/crewAIInc/crewAI/pull/11768#issuecomment-8278933728) |
|   | [ajmeier2](https://github.com/ajmeier2) · [MCAP / Foxglove](https://github.com/foxglove/mcap/discussions/2026#discussioncomment-20852986) <br> [recued](https://github.com/recued) · [Recued / FastMCP](https://github.com/PrefectHQ/fastmcp/discussions/7824#discussioncomment-20774532) |
| Directories listing Basira | [dell-zhang](https://github.com/dell-zhang) · [TeleAI-UAGI/Awesome-Agent-Memory](https://github.com/TeleAI-UAGI/Awesome-Agent-Memory/blob/d66cc55cbf53ba617a1888060401c7f2d744812c/README.md#L1544-L1547) <br> [code4DB](https://github.com/code4DB) · [OpenDataBox/awesome-agent-memory](https://github.com/OpenDataBox/awesome-agent-memory/blob/27f813a331338c47ffad31153e92e10f2ed94203/README.md#L2626-L2627) |
|   | [haoruilee](https://github.com/haoruilee) · [haoruilee/awesome-agent-native-services](https://github.com/haoruilee/awesome-agent-native-services/blob/31511444c5602c3d6d4b427ed9951a0d681fabfe/README.md#L494) <br> [OlyaTi](https://github.com/OlyaTi) · [mnemoverse/awesome-agent-memory](https://github.com/mnemoverse/awesome-agent-memory/blob/5149a30675f7349d7ad6b39fb4b66814f340d2e5/README.md#L44) |
| Product feedback and game credits | [JinJis](https://github.com/JinJis) · [Tiara](https://github.com/OpenAgenticFlow/tiara/issues/75) <br> [kitao](https://github.com/kitao) · [Pyxel](https://github.com/kitao/pyxel/discussions/766#discussioncomment-20748911) |
|   | [evorjh](https://github.com/evorjh) · [Amusehall](https://github.com/evorjh/awesome-games-made-with-ai/issues/31#issuecomment-8074074723) |
| Research citation | [agent-memory-lab](https://github.com/agent-memory-lab) · [Agent Memory Lab](https://github.com/agent-memory-lab/agent-memory/pull/76#issuecomment-8057743083) |

[Methods and original evidence](community/README.md) · [Contribute a report by pull request](community/REPORT.md)

## License

[MIT](LICENSE) for the example code and original visuals. Cloud engines and the
separately distributed SDK are outside that grant; see [NOTICE](NOTICE.md).
