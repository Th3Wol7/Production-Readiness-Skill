# Coverage review

Read each row against the product promises. Add as many checks per area as needed. For inapplicable scenarios record the reason and cover the actual boundary instead. Group related checks only if one failing case fails the command.

| Area | What to exercise | Example observation |
| --- | --- | --- |
| journey | Fresh setup, onboarding, all navigation and actions, end-to-end workflows, lifecycle through export and deletion. Check empty, loading, success, cancellation, errors, keyboard, screen sizes and assistive labels. | A new user can create, find, edit and remove an item after relaunch. |
| data | Schema and validation, concurrent writes, retries, consistency, restart, migrations with existing data, retention and privacy. | Two simultaneous submissions produce one durable order. |
| access | Identity, recovery, session expiry, role and object boundaries, input handling, secret handling, abuse limits, dependency advisories and least privilege. | A second user cannot fetch, list or change another user's data and logs omit private content. |
| failure | Invalid inputs, loss of connectivity, unavailable dependencies, partial writes, quotas, timeouts and interrupted jobs. | Killing a worker mid-write leaves a retryable job and no duplicate charge. |
| operations | Configuration, safe defaults, logs, actionable alerts, health, capacity, latency budget, cost limits, backups and restoration. | Restore into an empty instance and compare records. Confirm a forced outage reaches the intended monitor in a safe environment. |
| release | Clean checkout, reproducible build, lint, types, CI permissions and triggers, packaging, migration order, start, public routing, TLS, smoke tests and rollback. | Install the released artifact on a fresh target, complete a journey, revert and confirm data remains readable. |

For every check ask what plausible defect would still pass. Inspect skipped suites, swallowed exceptions, placeholder data, hidden feature flags and configuration differences. Compare the original request to the final UI or CLI, API, schema and jobs in both directions. Revisit newly discovered surfaces before accepting.

For visual or manual proof, retain a reviewed artifact and a test that validates its target and provenance. If automated verification cannot establish the observation, identify the remaining human judgment explicitly. Never substitute a command that just prints success.
