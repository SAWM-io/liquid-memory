# Do judges agree when an answer is reworded?

**Draft for discussion.** This is a proposed pilot. The ten questions, wording variants, judge version and repeat count are still open. Participation is optional and each team can publish its own findings.

## Compare judgments on fixed answers

1. Agree on ten public questions before testing. Keep the question, source, reference answer and scoring instructions fixed for each item. Record any reference dispute before looking at verdicts.
2. Write a few equivalent versions of each candidate answer. Include the original. Check that the meaning, numbers and dates agree. Agree on the judge snapshot, prompt, parameters, repeat count, order randomization and how to record errors. Save the input file and its SHA-256.
3. Each team runs the same inputs independently. Repeat identical text within each version. Record the item, version, trial, exact inputs, raw verdict and any failure or retry. Remove credentials and private identifiers.
4. Exchange only the SHA-256 of each completed results file first. Once both are locked, exchange the files, verify the digests and compare item by item. Keep every attempt and flag unparseable verdicts separately.
5. For each wording, report yes votes, valid trials and errors. Compare variation on identical text with differences across wordings and across teams. Report uncertainty. A split verdict alone cannot show why the judge changed its mind.

## Optional separate test with a live memory service

Use a fictional correction with a prior source, its replacement and an unchanged context page. Define their effective dates and freeze the expected answers, source IDs and release rule before running. Each participant uses a separate test space and their own credentials.

- Capture the first two hits in order before correction, after correction, at the earlier cutoff and back at the present. Preserve the mapping to retired sources.
- Record answer accuracy and source accuracy separately. For a current query, flag a missing current source and a returned retired source independently. Both can occur together. Treat an unmapped hit as inconclusive.
- Before a proposed release, record whether the check would change the decision. In a separate offline control, deliberately add the retired hit in second place. Label injected controls clearly.

Share only sanitized results by agreement. This optional test measures retrieval and the release rule. Keep its results separate from the ten-question judge comparison and all official scores.
