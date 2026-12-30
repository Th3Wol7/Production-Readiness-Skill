# Discover what to exercise

Start before inspecting implementation or running the target. From the project root run the following with the installed scripts/ready.py in place of READY. Use local trusted copies of task briefs, operator instructions, CLI help or JSON OpenAPI descriptions. Give each application its own discovery run. Omit missing files.

    python -B READY operations brief.md help.txt openapi.json

Read priorities first. It chooses up to twelve candidates by new family coverage, task or API provenance, combined operations and available options. The full output lists workflow IDs with source lines, candidate transformations, relevant options and suggested pairs. CLI help lines starting with a flag contribute options. Routes use method and path. Boolean and enumerated query parameters belong to their route. The scanner ranks explicit mentions first and uses shared terms and operation families to find related options. Check the actual semantics, including aliases, compatibility, defaults and value types. Suggestions are evidence to review. No discovered string is a command.

Prioritize customer outputs that pass through several steps. Test sorting before aggregation, an update followed by export and reimport, or a filter followed by both a visible list and a status check. Track who consumes the result. Include empty and missing values, nested collections, ties, duplicate records and text boundaries when relevant. Look for unrepresented workflows in the public brief. The scanner uses English word cues and cannot infer every operation from prose.

## Bind real outcomes

Write one reviewed Python adapter. Bind the source IDs you can exercise. Give each operation its own independent expectation and real invocation. Use generated probes before writing additional cases. For a task file whose first line reads "Sort records for export", a local command sort_rows.py accepting a JSON array on standard input and emitting sorted JSON could use this adapter.

```python
import json
from pathlib import Path
import subprocess
import sys

BINDINGS = {
    "brief.md:1": {
        "exclude": ["missing", "nested"],
        "budget": 32,
    }
}

def check(key, probe):
    values = probe["values"]
    answer = subprocess.check_output(
        [sys.executable, "-B", str(Path("sort_rows.py").resolve())],
        input=json.dumps(values).encode(), timeout=5
    )
    return sorted(values), json.loads(answer)
```

Use absolute executable paths, disposable state, bounded timeouts and synthetic values. Never splice values into a command, query or expression. Use data arguments or a parameterized API. Map logical values to the operation's actual schema. For an aggregation, assign each value to a separate row. For a round trip, compare what the next consumer reads with the original business value. For an edit check both the intended change and untouched siblings. Derive expected values from the public task and record the rationale separately.

- With no options the runner varies data alone. Use `"options": "suggested"` to take the first four ranked option axes after reviewing them. Or bind an approved subset such as `"options": {"--quiet": true, "--limit": [1, 2, 10]}` in JSON notation. In Python use True to accept discovered choices. An unknown CLI option value type is tentatively boolean. Supply actual safe values for flags taking arguments. Parameter names from API discovery include the method and route.
- The adapter receives change, values and options. Implement every selected option. Translate each into a known invocation and normalize outputs only when semantics agree. The first value of each axis is its comparison baseline. The engine generates single and two-option changes against that baseline. To exclude incompatible combinations supply a list of partial option dictionaries in incompatible. Exclude unsupported data shapes by name in exclude. Document reasons and other gaps. A valid empty result should still be compared.
- Each operation needs a baseline and at least one transformation. Allow 2 to 256 calls per operation and 512 total per lock. Start with 32 per operation. The engine first covers changes and modes against controls. It then rotates the remaining data through the option combinations. A missing change or mode blocks completion. Compare possible with the probe count to see remaining interactions. Three or more simultaneous deviations and unbound operations require separate review.

## Follow a change into the next operation

For APIs, check followups on each workflow. Successful response links naming an operationId are explicit leads. GET paths on the same resource are inferred leads, including item and collection views. Verify their relationship before execution. Resource naming alone cannot prove it.

In a binding, set `"follow": ["GET /orders/{id}"]` or use `"follow": "suggested"` after reviewing all proposed links. The runner repeats the base set separately for each follow-up. The combined total must fit the 256-call limit per operation. In check, perform the first action on fresh disposable data. When probe contains follow, use the returned identity to perform that specific second action, then compare the consumer's result with an independently computed answer. Do not construct a live URL from an unchecked label. A probe without follow still checks the first action directly.

## Freeze and run

    python -B READY operations brief.md --adapter checks.py --freeze operations.lock.json
    python -B READY operations brief.md --adapter checks.py --seal operations.lock.json

Include the same help or API files in both commands if used. Inspect the lock before executing. Freezing loads trusted adapter code. Only check should launch the application. The standalone result separates errors from mismatches. Reproduce each finding on fresh state with a passing neighbor. Treat a failed launch as missing evidence. Retain earlier locks on corrections.

For repeat runs add `"operations": ["brief.md", "--adapter", "checks.py", "--seal", "operations.lock.json"]` to readiness.json. The unified workflow verifies the source and engine versions. A pass covers the bound plan only. Resolve every unbound obligation before declaring release readiness.
