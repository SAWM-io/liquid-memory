# LongMemEval-S three-judge disagreement recount

## What I checked

- Credit: Andrea Otto (`@embervy-founder`), Embervy
- Date and source: 2026-12-31 / 2027-01-01 · [Embervy-ai/embervy-benchmarks](https://github.com/Embervy-ai/embervy-benchmarks) at commit `0227144d0c81648980a3439fdb8a797f0f301958` · [Issue #2](https://github.com/Embervy-ai/embervy-benchmarks/issues/2)
- Scope: Offline recount of three-judge verdicts (`gpt-4o`, `Gemini 3 Flash`, `GPT-5.6 Luna`) across the same 500 published LongMemEval-S answers for Embervy, Basira, and augmem, verifying Prayas Panda's split counts, pairwise Cohen's kappa, majority-of-3 scores, and raw-text-to-boolean consistency. No new model or Cloud calls.

## How to repeat it

1. Clone `Embervy-ai/embervy-benchmarks` and check out commit `0227144d0c81648980a3439fdb8a797f0f301958`.
2. Run the standard-library Python recount below against `results/longmemeval-s/second-judges/{embervy,basira,augmem}.jsonl`:

    ```python
    import json, pathlib

    def kappa(pairs):
        n = len(pairs)
        a = sum(1 for x, y in pairs if x and y)
        b = sum(1 for x, y in pairs if x and not y)
        c = sum(1 for x, y in pairs if not x and y)
        d = sum(1 for x, y in pairs if not x and not y)
        po = (a + d) / n
        pe = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
        return 1.0 if pe == 1.0 else (po - pe) / (1.0 - pe)

    base = pathlib.Path("results/longmemeval-s/second-judges")
    for name in ("embervy", "basira", "augmem"):
        rows = [json.loads(line) for line in (base / f"{name}.jsonl").open()]
        n = len(rows)
        g4 = sum(bool(r["gpt4o"]) for r in rows)
        gm = sum(bool(r["gemini"]) for r in rows)
        lu = sum(bool(r["luna"]) for r in rows)
        maj = sum((bool(r["gpt4o"]) + bool(r["gemini"]) + bool(r["luna"])) >= 2 for r in rows)
        splits = [r["question_id"] for r in rows if len({bool(r["gpt4o"]), bool(r["gemini"]), bool(r["luna"])}) > 1]
        raw_bad = sum(
            (r.get(raw) or "").strip().lower().startswith("yes") != bool(r[col])
            for r in rows for col, raw in (("gemini", "gemini_raw"), ("luna", "luna_raw"))
        )
        k = [
            kappa([(bool(r["gpt4o"]), bool(r["gemini"])) for r in rows]),
            kappa([(bool(r["gpt4o"]), bool(r["luna"])) for r in rows]),
            kappa([(bool(r["gemini"]), bool(r["luna"])) for r in rows]),
        ]
        print(f"{name}: n={n} gpt4o={g4} gemini={gm} luna={lu} maj3={maj} splits={len(splits)} raw_mismatch={raw_bad} kappa={[round(x, 2) for x in k]}")
        print("  splits:", splits)
    ```

3. Observed result (exact match with Prayas Panda's report in Issue #2; 0 raw-text vs. boolean mismatches across all 3,000 checked `gemini_raw`/`luna_raw` fields):

| System (same 500 answers) | gpt-4o | Gemini 3 Flash | GPT-5.6 Luna | Majority-of-3 | Splits | Kappa (4o/Gem, 4o/Luna, Gem/Luna) |
|---|---:|---:|---:|---:|---:|---|
| Basira | 493 (98.6%) | 495 (99.0%) | 495 (99.0%) | 495 (99.0%) | 4 | 0.66, 0.83, 0.80 |
| augmem | 490 (98.0%) | 492 (98.4%) | 491 (98.2%) | 492 (98.4%) | 5 | 0.77, 0.84, 0.82 |
| Embervy | 484 (96.8%) | 491 (98.2%) | 487 (97.4%) | 487 (97.4%) | 11 | 0.63, 0.75, 0.72 |

Split question IDs:
- Basira (4): `gpt4_7fce9456`, `a2f3aa27`, `08f4fc43`, `71017277`
- augmem (5): `66f24dbb`, `71017277`, `8a137a7f`, `dd2973ad`, `gpt4_2f8be40d`
- Embervy (11): `dd2973ad`, `32260d93`, `09d032c9`, `7405e8b1`, `a1cc6108`, `9ee3ecd6`, `09ba9854`, `0bc8ad93`, `08f4fc43`, `gpt4_483dd43c`, `ed4ddc30`

## Evidence and limits

- Files at commit `0227144d0c81648980a3439fdb8a797f0f301958` and their SHA-256 checksums:
  - `results/longmemeval-s/second-judges/basira.jsonl` — `5f12fc6696c28fa3c7f58039f97e30f0e79713c9730970b00a7d05012d5680ea`
  - `results/longmemeval-s/second-judges/augmem.jsonl` — `e1a6623fee27a7e71cc5619889f11595adbf2b81a1e1294d827805f8bf48f907`
  - `results/longmemeval-s/second-judges/embervy.jsonl` — `aa18246a52a00b66bee885b162fe803f29a65ad6714f523c7d655f96e8fa36f0`
- Limits: This recount checks agreement on a single judging pass per judge model over existing saved answers. It does not measure repeat variation across multiple runs of the same judge (see the separate 40-call probe on `08f4fc43`), and the `gpt4o` booleans in `second-judges/*.jsonl` come from the originally published single-pass files rather than re-parsed raw strings stored in those three files.
