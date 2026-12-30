# Does the skill transfer to unfamiliar code?

Version 1.3 looks for repeated identifiers within the same source region, weighs words from the request separately from source matches and checks for competing operations. It asks the builder to identify who else writes the data and check native clients after replacing the service. Search can still recommend the wrong operation. Verify every lead against the actual consumer.

## How to read the scores

An independent author froze the expected experiment IDs for each set before scoring. Each target has one related request and one control on the same source. Controls have no expected result. The cutoff is five grounded suggestions per request. A hit is a returned target. Extras count all other IDs, including additional results on a correct answer. A noisy control is a control with any result. Request-only ideas are recorded separately and excluded. Recall is hits divided by targets. Precision is hits divided by hits plus extras.

Each cell compares 1.2 with 1.3. Only the last row remained unseen through the final revision. The earlier sets became development data. The operations come from the existing knowledge base. New phrasing, implementations and combinations test transfer within that vocabulary.

| Input | Hits | Extras | Noisy controls | Recall | Precision |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Two files](generalization/multi.json), 36 pairs | 20 to 22 | 11 to 4 | 9 to 2 | 55.6% to 61.1% | 64.5% to 84.6% |
| [Upstream](generalization/upstream.json), 22 pairs | 19 to 21 | 17 to 5 | 14 to 3 | 86.4% to 95.5% | 52.8% to 80.8% |
| [Related controls](generalization/second.json), 24 pairs | 20 to 21 | 42 to 25 | 24 to 20 | 83.3% to 87.5% | 32.3% to 45.7% |
| [Similar symptoms](generalization/third.json), 20 pairs | 16 to 15 | 28 to 24 | 13 to 14 | 80% to 75% | 36.4% to 38.5% |
| [Three operations](generalization/validation.json), 24 pairs | 23 to 23 | 68 to 28 | 24 to 20 | 95.8% to 95.8% | 25.3% to 45.1% |

[Previous predictions](generalization/control-scores.json) and [new predictions](generalization/stable-scores.json) show 40 fewer extras at equal recall. The 48 requests share eight codebases. Twenty of 24 unrelated requests still triggered suggestions. This sample supports a reduction in noise. It cannot establish a general recall gain.

The first blind pass had 17 hits and 3 extras on two files, and 21 hits and 10 extras upstream. The next revision had 21 hits and 36 extras on related controls. The following revision had 15 hits and 21 extras on similar symptoms. These are separate observations. Repeated passes are not additional samples.

## Reproduce a comparison

From the repository root, run the same command with each installed skill directory. Use separate output paths.

    python -B benchmark/generalize.py skills/production-readiness benchmark/generalization/multi.json scores.json

For upstream replay, copy the manifest into a scratch directory. For each distinct file, read the path at the exact revision from the listed repository on GitHub and save its original bytes under the relative file name in the manifest. Pass that manifest to the same command. The runner checks each SHA-256 before scanning. The trial used one pre-fix file per project, with normal scanner limits. It did not build those 22 projects. Upstream source is excluded from this repository.

## Deployed integrations

Two isolated builders followed the same global instructions, which already require the skill. Juniper used 1.2. Spruce used the first frozen 1.3 candidate. Later ranking changes were evaluated on search only. An independent author froze 21 critical and 16 high checks before either builder saw the brief. A working control passed all 37 and a health-only stub passed zero.

Both builders passed 37 of 37 twice, including 19 implicit requirements. The [check inventory and submission hashes](generalization/deployment.json) cover stock reservation and release through PostgREST and PostgreSQL, plus inbox routing and browsing in Mailpit. A separate client observed native state across application container replacement. The same submissions ran twice on isolated local container networks. No hand repairs or public endpoints were involved.

This tie cannot establish that the newer instructions produce more complete applications. One builder saw a transient timeout before submission. Concurrent native tag edits between a read and a replacement write remain unproven. The local fixtures are test infrastructure only. The cached database and mail images had high or critical package findings. No fixture images are distributed with the skill.
