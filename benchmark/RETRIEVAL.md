# Historical search regression results for version 1.1

See [the next comparison](TRANSFER.md) for version 1.2. The earlier figures below describe commit 6b3fbf3.

Across 186 previously labeled questions, the updated default search recovered 136 of 166 expected experiments (81.9%) and made 3 extra suggestions (97.8% precision). The earlier search recovered 127 of 166 (76.5%) and made 5 extra suggestions (96.2% precision). Thirty labels still went unrecovered.

| Existing fixture | Questions | Expected | Earlier hits / selected | Updated hits / selected |
| --- | ---: | ---: | ---: | ---: |
| search-cases | 30 | 31 | 27 / 28 | 27 / 28 |
| confirmation-search | 60 | 50 | 24 / 27 | 30 / 32 |
| completion-search | 44 | 41 | 37 / 38 | 38 / 38 |
| experience-search | 52 | 44 | 39 / 39 | 41 / 41 |

These are regression cases used during development. They do not estimate performance on new applications. The test writes each supplied code sample to an isolated file, extracts evidence with the normal scanner and compares unique experiment IDs against the labels for that question. Pooled precision divides hits by all suggested IDs. Pooled recall divides hits by all expected IDs. Both runs use the defaults of the corresponding version. The first page grew from five to ten experiments, but all four fixtures use one file per case and no benefit from additional files is claimed here.

The test separately searches for a real commit title from each of the 34 projects. All 34 linked to the expected commit in the first five results. This checks ingestion and lookup integrity. It does not measure the relevance of commit summaries to natural questions. Commit and release leads are excluded from the experiment score.

## Independent paraphrase checks

Two independent authors sampled distinct targets from the 102 reviewed fixes. Each wrote a task and a minimal code sample before seeing rankings. Both versions received the same code and a limit of five. A hit means the expected experiment appeared. A separate request-only suggestion has no corroborating code. It is never counted as a grounded hit.

| Sample | Previous grounded | Updated grounded | Additional unconfirmed matches |
| --- | ---: | ---: | ---: |
| [20 initial tasks](search-paraphrases.json), seed 730568 | 15 | 15 | 4 |
| [30 fresh tasks](search-transfer.json), seed 821047 | 21 | 23 | 1 |

The initial tie prompted development of the request-only fallback. Its first four matches are development results. The second sample excluded the first 20 targets and was scored after the fallback was fixed. Neither version returned an off-target experiment on that second sample. Six tasks still had no matching suggestion of either kind. These small samples test paraphrases of known issues. They cannot establish general application completeness or precision on arbitrary inputs.

## Reproduce

Run these commands from the repository root using Python 3.10 or newer. Extract the two historical versions into unused directories. The baseline flag prints each historical score without applying the newer release thresholds.

```sh
git archive --format=zip --output=earlier-skill.zip 96537bd skills/production-readiness
python -m zipfile -e earlier-skill.zip earlier-skill
git archive --format=zip --output=earlier-v11.zip 6b3fbf3 skills/production-readiness
python -m zipfile -e earlier-v11.zip earlier-v11
python -B benchmark/test_retrieval.py earlier-skill/skills/production-readiness --baseline
python -B benchmark/test_retrieval.py earlier-v11/skills/production-readiness --baseline
python -B benchmark/measure_holdout.py earlier-skill/skills/production-readiness search-paraphrases.json search-transfer.json
python -B benchmark/measure_holdout.py earlier-v11/skills/production-readiness search-paraphrases.json search-transfer.json
```
