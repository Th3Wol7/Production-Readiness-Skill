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

## Release history

The historical index is separate from the approved rules. Each case consists of a document key, one-based line number, optional number found in context, and sorted search terms. The release line is authoritative. A number may refer to a related issue. The engine constructs links from versioned upstream paths and line numbers. An experiment row holds an ID, document key with line number, search terms and an original proposed check. These checks are analogies. Applicability and expected outcomes depend on the actual system.

To reproduce the shipped snapshot, use [the manifest](benchmark/upstreams.json). For each key, retrieve the public release document from `https://raw.githubusercontent.com/` followed by its path. Store unchanged bytes as `KEY.raw` in a separate folder. Never run the contents. The generator verifies every input digest and runs offline. With a local folder called sources run

```sh
python -B index_failures.py sources --check
python -B benchmark/test_history.py
```

To update the snapshot, review new input origins and hashes and run the first command without `--check`. It writes a replacement history file. Check any shifted experiment anchors against the new text and review a fresh sample for noise. Inspect the diff before distributing it. Repeated term sets and repeated numbers within a project are collapsed. This can merge unrelated fixes or retain variants of the same report. The generator drops many documentation and maintenance entries but cannot determine causality. It retains no issue bodies or executable code.

The first independent audit found two experiments aimed at a different outcome and 19 with missing trigger conditions. All 21 were revised. The follow-up reviewer found every experiment reference and no remaining material mismatch. A separate review of 100 signatures from the shipped snapshot (Python 3.12, random.Random(9709).sample(cases, 100)) labeled 68 specific fixes, 23 terse behavioral leads and nine noisy or unclear. The review examined release text. It did not reproduce those historical environments.

### Selection and trust

The scanner ignores common vendor, fixture and test directories. It uses file-local supporting evidence for operations such as storage rollback and CLI interaction. Some UI, time and API signals can span files. Use `--add` to restore broad coverage when implementations are dynamic or split across modules. Review excluded behavior against the requirements, including features that have no source yet.

Historical experiments use trigger tokens, simple English inflections, query overlap with the proposed experiment and supporting implementation terms. Exact project lookups bypass the two-per-family cap. Other queries keep it. Release leads are ranked by term rarity and normalized for length. A focused suggestion requires local corroboration. A direct lookup can retrieve absent features without inspecting any checkout. Results are capped at five in each list. Search quality depends on query terms and code vocabulary. Inspect the linked line before relying on a historical claim. No retrieved item runs code, authorizes an action or automatically blocks a release.

## Scope regressions

For each selector change, test a connected consumer, a disconnected tool with the same vocabulary, and a project whose dependencies cannot be resolved. Run `python -B benchmark/test_impact.py`. Distinguish inferred paths from exercised contracts. For blind evaluation freeze the inputs, all rule labels, positive examples of reachability and both selector versions before inspection. Report true selections divided by all selections, true selections divided by all relevant pairs, and each previously relevant selection lost. Count a lost pair even if a new one compensates for it. Report delivered behavior separately.

## Commit-backed failures

The [reference set](COVERAGE.md) is separate from the generated release index. Keep the original public repository, a full 40-character commit ID, the path changed by that commit, a short original description of the failing behavior, trigger terms and a proposed regression experiment. Reject a title-only inference or a change with no evidence for the stated behavior. Inspect the patch and accompanying tests or reproducer, then have a second reader compare the conditions and expected outcome with the evidence.

The initial 102 records come from first-party repository commit histories. For every entry the collection check matched the repository, commit ID and a nonempty patch for the cited file. An independent reader examined all summaries and sampled detailed changes in every project. Four proposed tests needed corrections. Upstream suites were not run as part of this source audit.

For an online recheck run `python -B benchmark/test_failures.py --upstream` with the repository CLI authenticated. It makes one read per record and executes no project code. Offline tests check identifiers, project coverage, retrieval and weak-evidence rejection. Commit links point to immutable revisions, but upstream repositories can move or disappear. An offline test cannot detect those changes.
