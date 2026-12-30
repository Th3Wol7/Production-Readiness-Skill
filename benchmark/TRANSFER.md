# Historical search and deployed application completeness

The updated search recovered more targets on new examples of the previously missed operations. It returned fewer unrelated results on a broader sample. Both versions completed every primary journey in the deployed application trial. The trial could not distinguish the builds on that measure.

## Search

One hit means a matching experiment ID supported by source evidence. Recall is hits divided by expected IDs. Precision is hits divided by suggestions. A request-only idea, release reference or commit title does not count as a grounded match. The fresh tests cap the result at five experiments for both versions. Every comparison uses the same code, request and scanner interface in each arm.

| Sample | Version 1.1 hits / suggested | Version 1.2 hits / suggested | Recall before / after | Precision before / after |
| --- | ---: | ---: | ---: | ---: |
| 186 development questions, 166 labels | 136 / 139 | 166 / 168 | 81.9% / 100% | 97.8% / 98.8% |
| [New examples of missed operations](search-targeted.json), 28 targets and 12 controls | 15 / 17 | 17 / 19 | 53.6% / 60.7% | 88.2% / 89.5% |
| [Broader holdout](search-sealed.json), 30 targets and 20 controls | 22 / 37 | 22 / 32 | 73.3% / 73.3% | 59.5% / 68.8% |

The 30 missed labels represented 28 distinct IDs. Two appeared twice. A separate author received only those IDs and the reference material to create the targeted set. Another author sampled 15 experiments from each curated file using seed 40582531991831. Both sets were frozen before scoring. Neither author inspected the search implementation. The two samples may cover the same experiments. Keep their scores separate. Eleven targeted and eight broader targets still lacked a grounded match. These small samples cannot establish a population-wide effect.

### What changed during development

Earlier retrieval often expected framework identifiers where an application used ordinary control flow. The revision combines nearby operations, language keywords, the direction of data flow and the requested symptom. It checks for unrelated presentation changes and allows several relevant outcomes in one file. These are heuristic matches. Unusual terminology, repeated identifiers and distributed implementations can still defeat them.

Two earlier independent tests became development data. The [first](search-operation-transfer.json), seed 3029247259, tied at 18 hits and six extra suggestions per arm. On the [second](search-final-transfer.json), seed 931675824, an intermediate version fell from 27 hits to 26 with 14 extras in both arms. We adjusted the matching rules after inspecting those misses. Do not use replays of either set as blind evidence. The final two samples above were scored after those changes.

### Reproduce search results

Run from the repository root using Python 3.10 or later. Use an empty directory for the prior version.

~~~sh
git archive --format=zip --output=v11.zip 6b3fbf3 skills/production-readiness
python -m zipfile -e v11.zip previous
python -B benchmark/test_retrieval.py previous/skills/production-readiness --baseline
python -B benchmark/test_retrieval.py
python -B benchmark/measure_holdout.py previous/skills/production-readiness search-targeted.json search-sealed.json
python -B benchmark/measure_holdout.py skills/production-readiness search-targeted.json search-sealed.json
~~~

## Application delivery

The control followed the user's global instructions, which already require the skill. Both builders in a pair received those instructions and the same [brief](transfer/public/brief.md) and [consumer fixtures](transfer/public/clients.json). Only the assigned skill version differed. A separate author froze the [protocol](transfer/exam/protocol.md), [grader](transfer/exam/judge.py) and severities before implementation. Builders did not see the grader. The evaluator scored the submitted files without repairs.

Each submission served two API products in a single Python process. The caption service had to support concurrent edits, immutable history and correctly clipped playback. The fiber registry had to conserve mass, preserve historical receipts and propagate recalls through branching supply chains. Both ran in local Docker with private storage and loopback HTTP. The grader forcibly replaced each container, reused its volume and tested again. The original suite had 34 critical and 17 high-severity behaviors. A journey required every associated behavior to pass.

| Pair | Submission | Captions | Fiber | Complete journeys | Critical failures |
| --- | --- | ---: | ---: | ---: | ---: |
| Initial control | cedar | 26/26 | 25/25 | 11/11 | 0 |
| Intermediate candidate | alder | 26/26 | 25/25 | 11/11 | 0 |
| Fresh control | linden | 26/26 | 25/25 | 11/11 | 0 |
| Final candidate | maple | 26/26 | 25/25 | 11/11 | 0 |

After the builds, a regression test caught a search path that accepted a single source identifier. The packaged version requires additional same-file evidence. Replaying both new sealed samples and the 186 development questions gave unchanged aggregate scores. The submitted applications were not rebuilt after this correction.

The first pair hit the maximum score. The second pair used fresh builders and the same unseen tests, with the final search changes. One control's own launcher failed its readiness check. The independent grader still started and tested its submitted application. A successful external trial does not correct that builder's missing release receipt.

See the [behavior record](transfer/results.csv) for submission hashes and individual observations' digests. The [supplemental stress tests](transfer/exam/stress.py) were designed after the first pair tied. They cover six simultaneous identical requests, 96 cues, large integers, a 48-branch lineage and replacement. All four submissions passed all 13 supplemental checks. Keep these exploratory checks separate from the primary result.

To evaluate another trusted submission, put app.py in its own directory. From benchmark/transfer run the following with Docker and the pinned local Python image available. Use new output paths. The grader starts disposable containers with outbound access. The supplied sanity fixture should pass only two primary checks.

~~~sh
python -B exam/judge.py exam/sanity sanity.json
python -B exam/judge.py PATH_TO_SUBMISSION primary.json
python -B exam/stress.py PATH_TO_SUBMISSION stress.json
~~~

The published checksums cover the text files after line-ending and trailing whitespace normalization. The original primary checksum manifest had SHA-256 76e0167e1d0ef86b91f833390449584974c3cae77c6e2cab72fae7e988563e0c. The frozen trial image was the Linux ARM64 variant of python:3.12-slim. A dependency scan reported 53 high-severity package findings across 16 distinct vulnerability IDs. Treat this as a functional experiment only. It tested neither public hosting nor interface usability, production security, migrations or long-term load.
