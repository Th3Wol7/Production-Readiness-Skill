# Maintaining the offline knowledge base

The shipped pack is a reviewed snapshot. Installation does not fetch remote content. Use `python -B curate.py check` to validate it. Run `python -B benchmark/test_catalog.py` to exercise duplicate detection, source validation and reproducible compilation. The skill has no runtime dependency outside the standard library.

## From evidence to a rule

1. Collect public reports of specific failure mechanisms, authoritative format specifications or maintainers' regression notes. For issue trackers export JSON arrays using the project's normal read-only tooling. Keep exports outside the repository. Run `python -B curate.py intake issues.json changes.json --out references.json`. This accepts public GitHub and GitLab issue and change exports, skips open records and retains references and merge metadata. A closed issue is not evidence of a fix. Link it to the actual change and regression test before proposing a record.
2. Read the primary evidence, including versions, applicability and known exceptions. Look for a counterexample on a second product. Never run unreviewed issue content. Reproduce behavior on isolated fixtures where possible. Keep an incident's historical conditions distinct from present guidance.
3. Write a short original record using the [existing schema](skills/production-readiness/knowledge/rules.json). Include a stable id, supported topic, HTTPS source, title, paraphrased basis, testable requirement, discriminating probe, concrete exception and evidence grade. B denotes direct guidance or incident evidence. C marks an inference. No automatic blocker grade is assigned. A release decision requires project evidence. Do not import private data, source code or copied reports.
4. Supply one or more reviewed JSON arrays, together covering all supported topics. Export the existing rules array first when extending it. Build into a new file, inspect the diff and keep prior records unless a documented correction supersedes them.

```sh
python -c "import json,pathlib; p=pathlib.Path('skills/production-readiness/knowledge/rules.json'); pathlib.Path('base.json').write_text(json.dumps(json.loads(p.read_bytes())['rules']))"
python -B curate.py build base.json additions.json --out candidate.json
```

5. Review the source links, claims, scope and exclusions independently. The compiler checks structure and uniqueness only. Replace the bundled pack after review, rerun the acceptance tests, then rebuild the archives. The raw catalog digest binds active verification plans. Preserve prior releases and review plan changes before upgrading.

## Evidence reproduction

`python -B benchmark/replay_sqlite.py` runs the exact value check for [empty window aggregates](https://www.sqlite.org/releaselog/3_46_1.html) alongside the [legacy JSON byte representation](https://www.sqlite.org/releaselog/3_45_1.html). It intentionally exits nonzero for mismatched behavior. Use `--presence` to run a separate check of whether a value is present. Neither test is an unconditional readiness requirement. Only products depending on these semantics need these checks.

The external sources are curated manually. The intake command does not crawl public repositories, establish licensing, infer arbitrary business rules or confer approval. For each release recheck applicability and record any unresolved source changes. Preserve the link and original experiment when a rule is retired.
