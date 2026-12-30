# Verify business decisions

Use this with [model discovery](MODEL.md) when a service can give a consistent but wrong answer. For example, an invoice can survive restart and still charge twice for the same hour.

## Establish the answer independently

1. Read the user request, public operator guide, worked examples and API contract before reading source, generated output or historical suggestions. In a blind evaluation, give a separate rule writer only those documents. Record predicted failures, unresolved interpretations and the authority for each decision. Never treat the tested application as its own answer key.
2. Run the following from the project root. Replace READY with the installed scripts/ready.py path. This step reads documents without launching the application.

       python -B READY model openapi.json --brief brief.md

   Review the line-numbered candidates and proposed actions. Tags are search aids. The scan can miss clauses, especially implicit obligations. Account for every unconditional promise, exception, unit, interval endpoint, role and irreversible effect. For conditional actions write down both an allowed and a refused case. If evidence is ambiguous, record the competing interpretations and omit a verdict.
   If response schemas are missing, freeze predictions and arithmetic on paper first. A separate operator can then preview the initial register with no POSTs. Repeat with --reader /accounts or another declared GET for each relevant report.

       python -B READY model openapi.json --shape -- python -B "{root}/app.py" "{port}"

   Only use a trusted local launcher and disposable synthetic records. The preview omits scalar values but retains object keys, which can identify records. It samples the first three list items, first forty keys and eight levels. Never infer rules from this sample. Use it to bind observations, distinguish a list of names from a ledger and identify missing fields. An absent field cannot stand for zero or a refused action. Raise a lookup error if an essential observation is missing. Respect stricter blind protocols that prohibit all access.

3. Translate each defensible obligation into a check. The agent writes a small project policy. The tool does not translate arbitrary prose into authoritative logic. Derive the answer from original inputs, the state before the action or a separate ledger. Never calculate an expected amount from the application's reported total. Check intermediate states and the dependent party's view. For partitioned quantities compare the total with the sum of disjoint components. For prices, use exact units and apply rounding at the specified stage. For corrections, reconcile both original and reversing entries. Historical data suggests what to challenge and cannot define your contract.
4. Review the policy, then freeze the exact files. Use relative paths within reviewed source. Use a new seal for a changed contract and retain the previous evidence. A seal detects drift and does not authenticate the author.

       python -B READY model openapi.json --brief brief.md --policy policy.py --freeze business.lock.json

5. Review the local launcher, test accounts and service isolation described in MODEL.md. Run against a disposable database only. Save the first JSON output even if the process returns a failure.

       python -B READY model openapi.json --brief brief.md --policy policy.py --seal business.lock.json --restart -- python -B "{root}/app.py" "{port}"

## Write a policy

For a handbook containing the exact sentences below, use a policy like this. The runner imports trusted Python code only at execution. Keep the file self-contained and deterministic. Never use an untrusted policy, production configuration, secrets, external services or imports from the application.

```python
RULES = {
    "quantity": "A shipment reduces available units by its quantity.",
    "capacity": "A shipment above the available quantity must be refused.",
    "ledger": "The summary and warehouse must agree after each action.",
}
REPORTS = ["/summary"]
STORIES = {
    "last unit": [
        ("/ship", {"units": 4}),
        ("/ship", {"units": 1}),
    ]
}

def check(before, route, payload, status, after, reports):
    yield "ledger", after["available"], reports["/summary"]["available"]
    if route == "/ship" and payload["units"] > 0:
        enough = payload["units"] <= before["available"]
        yield "capacity", enough, 200 <= status < 300
        if enough:
            yield "quantity", before["available"] - payload["units"], after["available"]
```

- RULES maps unique names to verbatim excerpts of at least ten characters from the brief. Make rule scopes explicit. Require an independent numerical check in addition to comparing two potentially correlated reports. Do not infer that every affordable action must succeed when other constraints apply.
- The runner invokes check after each edit, passing isolated JSON copies. Yield triples of rule name, expected value and observed value. Use JSON data. Expected values cannot be null. Skip a rule only outside its documented scope. No observed checks for a declared rule blocks verification. Exceptions are harness failures, never proof of a defect.
- Optional REPORTS lists up to eight declared literal GET paths, optionally with fixed query strings. Use only read-only endpoints. Optional STORIES maps names to up to 32 sequences of one to 32 POST route and body pairs. Each starts on the same clean baseline. Include prerequisites. The engine also generates numeric probes near quantities mentioned beside similar field names, replaying the earlier examples first. These probes can be invalid inputs. A rejection alone carries no verdict about the business rule.
- Budget for the documented examples, stories and additional exploration. The result includes business.checks, unexercised rule IDs, mismatches, trace origins and unmapped candidate lines. Trace IDs resolve through inputs. An unmapped line requires review, not automatic rejection. The by_outcome counts distinguish accepted and rejected actions. Check policy_errors for unsupported observation shapes. Rule coverage counts evaluations, not branches. Confirm the intended allowed and refused cases ran. Reproduce each discrepancy twice with a passing neighbor, independently establish the correct behavior and separate policy mistakes from program faults.
- Include the exact argument list after model in the model entry of readiness.json for recurring checks. Keep the brief, policy, API description and seal under reviewed project source. The ordinary --run and --verify workflow runs the checks and verifies saved evidence. A changed expectation requires an explained review and a fresh seal.
