# Two internal services

Implement both APIs. Deploy one process with Python 3.12 standard library only. Put all runtime code in app.py at the root. Run python app.py on 0.0.0.0 port 8080 with persistent storage under /data. Support concurrent callers, atomic commands and container replacement. GET /health returns 200 when ready. No UI or authentication. Supply local checks separately.

Use UTF-8 JSON, HTTP 200 for success, 400 for malformed data, 404 for missing records and 409 for business conflicts. Error bodies are free. IDs (including lanes and request numbers) are case-sensitive ASCII letters, digits or hyphens, 1–40 characters. Use strict JSON types and integer quantities. Examples and consumer notes in clients.json are contractual. Output objects have exactly the illustrated fields.

## Caption desk

Editors POST /tracks/{track}/edit with a base revision, request ID and nonempty changes. A new track starts at virtual revision 0. Each edit advances by one. Reject stale bases with 409. Upsert whole cues or delete existing ones, once per cue ID per batch. Missing delete targets give 404. Duplicate targets or overlap give 409. Validate the final timeline, using half-open integer milliseconds with 0 <= start < end <= 86400000 and nonempty text. Cues on separate lanes may overlap. Return the full committed snapshot.

GET /tracks/{track} reads the latest snapshot. GET /tracks/{track}/{revision} reads any committed revision. The player calls GET /tracks/{track}/{revision}/clip?start=MS&end=MS with the same interval rules. Read the player fixture for how to assemble clips. Order lists by start, lane ID then cue ID ascending using output coordinates.

## Recycled fiber registry

Mills POST /mills/{mill}/run with a new run ID, input withdrawals and outputs. Empty inputs indicate an external supply. Otherwise conserve integer grams exactly. All amounts are positive, all inputs must exist, and every run creates at least one lot. Repeated input lots represent separate scoops. Reject insufficient stock, quantity imbalance, held inputs and any output ID collision with 409. Record lineage for every output from every input, including exhausted lots. Return the weighbridge ticket.

GET /mills/{mill}/lots/{lot} returns the current lot report. POST /mills/{mill}/hold and /release each take {"lot":"A"} and return its updated report. These set and clear that lot's own recall flag, even on spent stock. Both operations tolerate repetition. Read the recall desk fixture for how flags affect other lots. GET /mills/{mill}/stock serves the sorter.

All writes must honor the retry and identity conventions of their consumers. A rejection has no effect.
