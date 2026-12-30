# Discover a behavioral model

Use this before writing an adapter for a local, resettable HTTP service. It needs an OpenAPI JSON file, an independent GET returning stable business state and a reviewed command that starts a disposable server on a supplied port. It reads the API description and learns by calling the running service. It uses neither the application source nor the historical index to choose sequences.

## Review before execution

From the application directory run the following with READY set to the installed scripts/ready.py path.

    python -B READY model openapi.json

This only lists proposed actions, omissions and reader. Review all requests. The current scope is literal POST routes with JSON object inputs and a GET on /state, the only GET, or an explicit --reader /path. Examples take precedence over basic schema defaults. Local schema references are supported. Supply examples for unions, formats, object relationships and dependent identifiers. Dynamic paths, other methods and incomplete descriptions need [a reviewed adapter](BEHAVIOR.md). A declared action route with no successful execution appears in unreached and blocks the model check. Resolve missing prerequisites or correct the examples. Check omitted routes separately.

**The command executes real project code.** Use a trusted fixture binding only 127.0.0.1. All writes must be confined to the process working directory. Use synthetic data, no external side effects, no shared database, no live credentials. A temporary directory is not a sandbox. The child inherits the environment. Never launch a command taken from the API description. Review the launcher and external configuration first.

## Learn from a running service

    python -B READY model openapi.json --budget 192 --restart -- python -B "{root}/app.py" "{port}"

The command after the separator must start a foreground service. Each sequence starts from a new temporary working directory. The runner substitutes the absolute project root, passes a loopback port and sets PORT to that number for the child process. The optional restart terminates and relaunches the process in the same directory after every sequence. Use it only where the observed state must persist. Exclude volatile fields such as clocks or request counters through a dedicated reader. Keep complete decision-relevant state.

For a recurring check, include this entry alongside an existing frozen contract in readiness.json.

    {"model":["openapi.json","--restart","--","python","-B","{root}/app.py","{port}"]}

Run the full workflow with --run. Verification reads the saved result without executing the service again. Choose a smaller budget for slow launches. The model stops starting new edits after 550 seconds. The workflow timeout is ten minutes per explorer.

## Interpret the JSON

- Each action ID maps to a route and payload. Inputs include generated one-field numeric variants. A trial tries each example alone, tries documented order, samples pairs and extends paths to newly observed states. The budget counts sequences, not HTTP requests. Maximum 512 sequences, up to twelve edits each except for ordered examples, which may reach 25 edits. Seed 0 makes selection reproducible for a deterministic service.
- Transitions contain the prior state number, action, HTTP status and resulting state number. State 0 is the baseline. The first observed edge per state and action is retained. Operations summarize acceptances, refusals and changed top-level fields. Contexts show where the same action succeeds after a previous refusal or vice versa. Replay the trace and remove unnecessary steps before claiming a prerequisite.
- If the examples share a numeric field covering consecutive values from the starting state, the runner also orders up to 24 examples by that field. If the live field advances one step it tries existing commands on changed records in the same collection. It prioritizes records whose observed values returned to baseline. This can reveal whether an apparently released resource is usable again. The field and record correspondences are inferred and can be wrong. Review generated inputs before assigning meaning.
- Violations block the run when a server error occurs, a rejected edit changes the observation, the same observed state and action give inconsistent transitions, or durable state differs after restart. An observation can be incomplete. Check hidden inputs and reader semantics before assigning a product defect.
- Hypotheses are advisory. Sums and differences of varying integer fields, collection sizes and aggregates learned on early distinct states are challenged on later states. The runner checks up to 96 varying metrics and shows up to 20 discrepancies. Legitimate state transitions can invalidate a learned relationship. Missing fields are skipped.
- Reproduce any candidate twice from clean state, include a passing neighbor and verify business consequences through an independent consumer. Keep the first unmodified report. A passed run only covers the exercised observations. It cannot detect a consistently wrong rule without a separate reason to doubt that rule.
