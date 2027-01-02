# Community tests and references

[Français](README.fr.md) · [Contribute a report by pull request](REPORT.md) · [Contribution guide](../CONTRIBUTING.md)

Thank you to everyone who tested a case, reviewed evidence or credited our work. The links show what each account reported. A mention implies neither endorsement nor partnership.

## Can another model find the corrected dock?

Claude changed a delivery dock from B83 to T57. DeepSeek retrieved T57, then B83 when asked for the original instruction, then T57 on the next current read. SAWM repeated the test in reverse on another fictional order.

The demo replays SAWM’s saved run of 31 December 2026. All 12 completed checks passed. The protocol documents one interrupted read and its retry. Download the HTML file and open it locally. No credentials or network access are needed for playback.

[Download the offline replay](https://github.com/SAWM-io/liquid-memory/raw/refs/heads/main/community/dock-replay.html) · [SHA-256](SHA256SUMS.txt) · [Original traces and live protocol](https://github.com/SAWM-io/basira-cross-model-memory-test/tree/404f472d789f8db48f1fc161ce3b18f4ba219177)

## Basira Cloud

The reported result covers the two-user check only. The adapter review is separate.

| Account | Project and source | What happened |
|---|---|---|
| [Malena-yy](https://github.com/Malena-yy) | [OmniMemEval](https://github.com/MemTensor/OmniMemEval/pull/56#issuecomment-8248782067) | Reproduced all seven expected values in a fresh Basira Cloud space. B could still retrieve its record after A’s update and deletion. Also [checked the SDK 1.3.3 fix offline](https://github.com/MemTensor/OmniMemEval/pull/56#issuecomment-8270436750). |

### SAWM’s grant replay

[Report and evidence](reports/2027-01-02-basira-grant-replay.md) · All 12 API recalls returned the expected history. After simulated revocation, the local check blocked all six attempts to read the fictional record. The API key remained active.

## Checks on published answers and traces

These checks used existing files. They did not involve a new Cloud run.

| Account | Project and source | What happened |
|---|---|---|
| [danielfullsite](https://github.com/danielfullsite) | [LongMemEval](https://github.com/xiaowu0162/LongMemEval/issues/73#issuecomment-8237338391) | Matched the 500 saved answers across two judging passes. One GPT-4o verdict changed. [Recount](reports/2027-01-01-longmemeval-repeat-verdict.md). |
| [embervy-founder](https://github.com/embervy-founder) | [Embervy](https://github.com/Embervy-ai/embervy-benchmarks/issues/2#issuecomment-8250722142) | Recomputed agreement between judges and [published the comparison](https://github.com/Embervy-ai/embervy-benchmarks/blob/0227144d0c81648980a3439fdb8a797f0f301958/README.md#L96-L104) on saved answers, including Basira’s. [Three-judge recount](reports/2027-01-01-longmemeval-three-judge-recount.md). |
| [PrayasPanda](https://github.com/PrayasPanda) | [Embervy Benchmarks](https://github.com/Embervy-ai/embervy-benchmarks/issues/2) | Compared three judges on 500 published Basira answers and reported four split verdicts. |
| [ramonfaurdaniel-png](https://github.com/ramonfaurdaniel-png) | [Memora Checks / Dify](https://github.com/langgenius/dify/discussions/49430#discussioncomment-20927208) | Replayed two saved files with Memora Checks. Injecting an old result in third place triggered a block at k=3. [Reproduction](reports/2027-01-01-memora-revision-cutoff.md). |
| [terracore-kr](https://github.com/terracore-kr) | [AI Memory Date Test](https://github.com/terracore-kr/ai-memory-date-test/issues/4#issuecomment-7249685907) | Re-scored SAWM’s saved answers and reported 339/360 in the [project table](https://github.com/terracore-kr/ai-memory-date-test/blob/2ec4527e94f5308e5f915fecfffd34d161eeab91/README.md#L24-L31). |

## Related tests on other systems

These authors tried related cases in their own software. The links identify the discussion venues and the software tested.

| Account | Project and source | What happened |
|---|---|---|
| [salahmakboul](https://github.com/salahmakboul) | [Call4Agents](https://github.com/salahmakboul/call4agents/pull/72#issuecomment-8251197648) | Ran seven approval scenarios, including controls, on Linux, macOS and Windows. All 420 simulations matched. [Shared test credit](https://github.com/salahmakboul/call4agents/blob/0ba65a0d783c7f08a4d20a9586577131b6aea281/README.md#L145) · [Results](https://github.com/salahmakboul/call4agents/pull/75) · [Protocol and 420 trials](reports/2027-01-02-withdrawn-approval.md). |
| [DevAtzma](https://github.com/DevAtzma) | [Memtru / DeepEval](https://github.com/confident-ai/deepeval/discussions/4041#discussioncomment-20975601) | Tested both deletion orders on Memtru 0.1.11 and described how to detect a query echo. |
| [TimeLayer-OS](https://github.com/TimeLayer-OS) | [TimeLayer / Microsoft Agent Framework](https://github.com/microsoft/agent-framework/discussions/10755#discussioncomment-20905189) | Checked an original Q-042 PDF and a regenerated copy against the same receipt offline. Only the original matched. |
| [vgudur-dev](https://github.com/vgudur-dev) | [OWASP Agent Memory Guard](https://github.com/OWASP/www-project-agent-memory-guard/discussions/247#discussioncomment-20846496) | Reported 13 local tests on version 0.4.0 covering revoked permissions and historical evidence. [Revoked-grant replay](reports/2027-01-02-amg-revoked-permission.md). |
| [s78519300-creator](https://github.com/s78519300-creator) | [Agent Flight Recorder](https://github.com/s78519300-creator/agent-flight-recorder/pull/2) | Fixed five of six misses in SAWM’s simulated refunds. The [release notes](https://github.com/s78519300-creator/agent-flight-recorder/blob/4de6c014a7f97e2193f94da345ccca6208de2b60/CHANGELOG.md#L3-L18) credit the Basira team. [PR #4](https://github.com/s78519300-creator/agent-flight-recorder/pull/4) shows two examples. Since 0.3.0, the audit flags a refund after the customer withdraws approval. It still treats a “yes” confirming a postal address as permission to refund. |
| [LucaFrancoAtlas](https://github.com/LucaFrancoAtlas) | [CrewAI](https://github.com/crewAIInc/crewAI/pull/11768#issuecomment-8278933728) | Reproduced a duplicate write on a lost acknowledgement and tested a same-flow retry fix. A new run can still duplicate a record. [Retry or new flow: results and script](reports/2027-01-01-crewai-retry-boundary.md). |
| [ajmeier2](https://github.com/ajmeier2) | [MCAP / Foxglove](https://github.com/foxglove/mcap/discussions/2026#discussioncomment-20852986) | Simulated two cuts in a five-message recording. The same exit status hid different recovery counts, four and five. Checked the source of the last observation. |
| [recued](https://github.com/recued) | [Recued / FastMCP](https://github.com/PrefectHQ/fastmcp/discussions/7824#discussioncomment-20774532) | [Replayed three tool lists offline](reports/2027-01-01-stale-mcp-tool.md) from Recued’s MCP server. Merging kept a withdrawn tool. Replacing the complete list removed it. |

## Directories listing Basira

| Account | Project and source | What happened |
|---|---|---|
| [dell-zhang](https://github.com/dell-zhang) | [TeleAI-UAGI/Awesome-Agent-Memory](https://github.com/TeleAI-UAGI/Awesome-Agent-Memory/blob/d66cc55cbf53ba617a1888060401c7f2d744812c/README.md#L1544-L1547) | Lists Basira Memory under Closed-Source, with links to the Python examples, documentation and evaluations. [Documentation review and manual addition](https://github.com/TeleAI-UAGI/Awesome-Agent-Memory/pull/333#issuecomment-8234524135). |
| [code4DB](https://github.com/code4DB) | [OpenDataBox/awesome-agent-memory](https://github.com/OpenDataBox/awesome-agent-memory/blob/27f813a331338c47ffad31153e92e10f2ed94203/README.md#L2626-L2627) | Lists Basira Memory under Frameworks, Products, and Resources and links to SAWM’s own MemoryAgentBench evaluation. |
| [haoruilee](https://github.com/haoruilee) | [haoruilee/awesome-agent-native-services](https://github.com/haoruilee/awesome-agent-native-services/blob/31511444c5602c3d6d4b427ed9951a0d681fabfe/README.md#L494) | Lists Basira Memory under Memory & State Services, with a guide to source evidence, historical recall and MCP setup. |
| [OlyaTi](https://github.com/OlyaTi) | [mnemoverse/awesome-agent-memory](https://github.com/mnemoverse/awesome-agent-memory/blob/5149a30675f7349d7ad6b39fb4b66814f340d2e5/README.md#L44) | Lists SAWM & Basira under Managed memory APIs and services for storing dated messages and retrieving supporting evidence. |

## Product feedback and game credits

| Account | Project and source | What happened |
|---|---|---|
| [JinJis](https://github.com/JinJis) | [Tiara](https://github.com/OpenAgenticFlow/tiara/issues/75) | Credited feedback from sawm.basira on using a phone to take over a session. [Mobile change](https://github.com/OpenAgenticFlow/tiara/pull/87). |
| [kitao](https://github.com/kitao) | [Pyxel](https://github.com/kitao/pyxel/discussions/766#discussioncomment-20748911) | Updated the SAWM / Basira author credit for *The Last Fitting*, gallery entry 245. |
| [evorjh](https://github.com/evorjh) | [Amusehall](https://github.com/evorjh/awesome-games-made-with-ai/issues/31#issuecomment-8074074723) | Included SAWM’s game *Velours Noir*, which offers optional Basira memory, in edition 9. |

## Research citation

| Account | Project and source | What happened |
|---|---|---|
| [agent-memory-lab](https://github.com/agent-memory-lab) | [Agent Memory Lab](https://github.com/agent-memory-lab/agent-memory/pull/76#issuecomment-8057743083) | Cited SAWM’s reported LongMemEval scores and explicitly left the protocol unverified. |

## Automated check

| Account | Project and source | What happened |
|---|---|---|
| [cognition-engines-nous-agent](https://github.com/cognition-engines-nous-agent) | [tfatykhov/awesome-agent-memory](https://github.com/tfatykhov/awesome-agent-memory/issues/82#issuecomment-8257567008) | The automated account reported that the offline uncertain-write test passed. The directory declined the listing at that time. |

## Add or correct a record

Use the [template](REPORT.md) to submit a short report under [reports](reports/README.md), or edit an existing entry by pull request. Failures and inconclusive results are welcome. Choose the credit you prefer. For corrections or removal, you can also email contact@sawm.io.
