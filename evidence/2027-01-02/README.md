# Basira · Three reproducible checks

SAWM, 2 January 2027. Our own measurements with Codex assistance. No official benchmark scores were changed. Each archive contains redacted evidence, an offline verifier and a file manifest. No account is needed for the recount.

| Check | Observation | Scope |
| --- | --- | --- |
| [Query echo](Basira-Deletion-20270102.zip) | Seven empty first probes after deletion. After C was added, 14 searches for retired prefixes returned only C’s two evidence rows. | [DevAtzma’s exact-row criterion](https://github.com/SAWM-io/liquid-memory/pull/14) remains inconclusive in all seven cases. Sequential events, no delayed-worker race. |
| [Access withdrawal](Basira-Access-20270102.zip) | 40 authorized reads, 20 denials after withdrawal, 2 before a grant, 4 with disabled keys. | [Two sequential QA runs](https://github.com/OWASP/www-project-agent-memory-guard/discussions/247#discussioncomment-21005032) against Basira’s public API. No claims about in-flight requests. |
| [LongMemEval regrading](SAWM-BenchFlip-20270102.zip) | The 21-day split repeated in all ten rounds. The 12-day split repeated in none. | [Post hoc grading control](https://github.com/xiaowu0162/LongMemEval/issues/61#issuecomment-8302894366). Forty calls to gpt-4o-2024-08-06 on four fixed answers. No new retrieval. |

Download [SHA256SUMS](SHA256SUMS) and the desired archive. Compare the output of shasum -a 256 on the archive with its entry, then extract the archive and follow its README. Checksums cover the distributed files. They are not server signatures. Live reruns, where available, use your own isolated test environment and may incur charges.
