# Engineering reference coverage

The 34 projects below form a comparison set. Five have historical entries. Three others supply review rules only. A dash means no direct source in the named layer. It says nothing about whether a general rule could help with a project.

| Domain | Indexed project (leads / curated experiments) | Rule sources only | No direct source |
|---|---|---|---|
| Backend applications | — | — | Django, Spring Boot, Laravel, FastAPI |
| Frontend applications | React 246 / 3, Angular 773 / 2 | — | Vue, Next.js |
| Databases | — | PostgreSQL, SQLite | MariaDB |
| Distributed systems | Kubernetes 338 / 7 | — | Kafka, etcd |
| Authentication and identity | — | — | Keycloak, Authelia |
| Background processing | Celery 93 / 7 | — | Temporal, BullMQ |
| Observability | Grafana 177 / 5 | OpenTelemetry | Prometheus |
| Infrastructure | — | — | Terraform, Ansible, Helm |
| Business applications | — | — | ERPNext, Odoo, Saleor |
| Self-hosted applications | — | — | Nextcloud, Gitea, Immich |
| Developer tooling | — | — | Gradle, Maven, Homebrew |

These five indexed projects account for 1,627 of 5,549 leads and 24 of 105 curated experiments. The other 15 indexed projects are Airflow, Click, Flask, HTTPX, Node.js, pandas, Pydantic, pytest, Redis, redis-py, Requests, SQLAlchemy, Traefik, Vite and Werkzeug. A project used in a deployment exercise does not automatically become a source.

## How to audit the counts

* Group [history cases](skills/production-readiness/knowledge/history.json) by their first element. Resolve that key in `sources` and combine versions of the same repository. A lead is a search reference. Multiple leads may describe a single incident.
* Group [experiments](skills/production-readiness/knowledge/experiments.json) by the source key before the line number in the second element. A curated experiment describes a proposed test. It does not prove a reproduction.
* Inspect the source URLs in [rules](skills/production-readiness/knowledge/rules.json). PostgreSQL informs rollback and visibility. SQLite informs legacy JSON and empty aggregates. OpenTelemetry informs observation time and trace correlation. These six rules do not constitute a history of project failures.

See [curation](CURATION.md) for admission requirements. Refresh this comparison when source data changes.
