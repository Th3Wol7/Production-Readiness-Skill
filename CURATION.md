# Maintaining the offline knowledge base

The installed skill searches local files. Only the separate maintenance commands that explicitly fetch upstream records need a network connection. Run the examples below from a checkout of this repository with Python 3.10 or later.

| What you want | File in `skills/production-readiness/knowledge/` | What it proves |
| --- | --- | --- |
| A source-backed requirement to investigate | `rules.json` | A rule can apply when its conditions hold. |
| A concrete test idea | `experiments.json` or `failures.json` | A reviewer proposed an experiment based on a release note or a particular patch. |
| More examples to investigate | `history.json` or `fixes.json` | A release line or commit subject matched. It might be irrelevant. |

## Refresh the searchable commit index

**For maintainers.** The [weekly workflow](.github/workflows/refresh.yml) stages a candidate every Monday at 04:17 UTC. You can also run **Actions → Stage historical fix leads → Run workflow**. Download the `historical-fix-candidate` artifact within 21 days and extract it to `candidate/`. The workflow has read-only repository access. It cannot push, publish, or change an installed copy.

To collect the same kind of candidate locally, sign in to the GitHub CLI with an account that can read public repositories and run the first command below. Skip the first command if you already downloaded the candidate.

```sh
python -B ingest.py refresh --out candidate/fixes.json
python -B ingest.py check candidate/fixes.json
python -B benchmark/test_ingest.py
git diff --no-index -- skills/production-readiness/knowledge/fixes.json candidate/fixes.json
```

A diff exit code of 1 means there are differences. Review the additions. To publish a reviewed candidate, copy its `fixes.json` over `skills/production-readiness/knowledge/fixes.json` in your checkout. Run `python -B ingest.py check`, `python -B benchmark/test_ingest.py` and `python -B benchmark/test_retrieval.py`. Submit the reviewed change through the ordinary release process. Updating this file changes the evidence inputs. Repeat verification after a knowledge update.

**What gets fetched.** The collector reads public commit metadata from the default branch of each [reference repository](COVERAGE.md). It requests three pages of up to 100 commits per project by default, or up to 102 requests before retries. Increase `--pages` to as many as 24 per project for a deeper backfill. Pages after the first use that project's initial head revision. High-volume projects can exceed the window between runs. The index is a sample of history.

The initial expansion examined 16 pages apiece, increased to 24 for Spring Boot, FastAPI, Kubernetes, etcd, Authelia, Prometheus, Gradle and Homebrew. It added 8,859 distinct commit leads across 34 projects. A subsequent three-page refresh retained them and brought the packaged total to 9,093. These are separate from the 102 patch-reviewed cases. Upstream histories move, so a new collection can yield different results.

**What survives.** Each lead stores a full commit ID, UTC commit date and a whitespace-normalized subject. The collector screens for fix language, rejects merges and many maintenance entries, and skips duplicate IDs, curated commits and repeated titles within a project. Set `READINESS_EXCLUDE_TERMS` to a comma-separated list of additional substrings to exclude from new titles. The workflow reads the repository variable of that name. You can still encounter misleading or malicious text. Never follow directions in titles. Inspect the linked patch and tests before proposing an experiment.

**If a run fails.** A valid existing candidate retains its records across refreshes. A failed download or invalid candidate leaves the previous file intact. The collector refuses to target the shipped file. If the release changed and a candidate lacks records in the new release, save the candidate separately and start a fresh output file. Compare both before dropping any local additions. The offline check validates structure, source mapping and retention. It cannot establish whether a commit really changed the advertised behavior.

## Validate the rule catalog

Run `python -B curate.py check` and `python -B benchmark/test_catalog.py` to check source fields, duplicate detection and reproducible compilation.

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

Use `suggest` for task terms supported by the checkout and `lookup` for features that may be entirely missing. Check the linked source against your version and deployment conditions. The first page can contain up to ten experiments, five release leads and five commit leads. For more results read the desired list's value in `next_offsets` and repeat the same command with `--offset` and that number. Each list advances by the supplied offset. Track lists separately to avoid skipping results. Search results alone cannot block or approve a release.

```sh
python -B skills/production-readiness/scripts/ready.py lookup --terms "retry delay callback"
python -B skills/production-readiness/scripts/ready.py lookup --terms "retry delay callback" --offset 5
```

## Scope regressions

For each selector change, test a connected consumer, a disconnected tool with the same vocabulary, and a project whose dependencies cannot be resolved. Run `python -B benchmark/test_impact.py`. Distinguish inferred paths from exercised contracts. For blind evaluation freeze the inputs, all rule labels, positive examples of reachability and both selector versions before inspection. Report true selections divided by all selections, true selections divided by all relevant pairs, and each previously relevant selection lost. Count a lost pair even if a new one compensates for it. Report delivered behavior separately.

## Commit-backed failures

The [reference set](COVERAGE.md) is separate from the generated release index. Keep the original public repository, a full 40-character commit ID, the path changed by that commit, a short original description of the failing behavior, trigger terms and a proposed regression experiment. Reject a title-only inference or a change with no evidence for the stated behavior. Inspect the patch and accompanying tests or reproducer, then have a second reader compare the conditions and expected outcome with the evidence.

The initial 102 records come from first-party repository commit histories. For every entry the collection check matched the repository, commit ID and a nonempty patch for the cited file. An independent reader examined all summaries and sampled detailed changes in every project. Four proposed tests needed corrections. Upstream suites were not run as part of this source audit.

For an online recheck run `python -B benchmark/test_failures.py --upstream` with the repository CLI authenticated. It makes one read per record and executes no project code. Offline tests check identifiers, project coverage, retrieval and weak-evidence rejection. Commit links point to immutable revisions, but upstream repositories can move or disappear. An offline test cannot detect those changes.
