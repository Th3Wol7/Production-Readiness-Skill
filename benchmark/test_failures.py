"""Pin upstream identities and test retrieval against the installed skill."""

import argparse
import copy
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "path",
    type=Path,
    nargs="?",
    default=Path(__file__).resolve().parents[1] / "skills/production-readiness",
)
parser.add_argument("--upstream", action="store_true")
args = parser.parse_args()
skill = args.path.resolve()
sys.path.insert(0, str(skill / "scripts"))
import catalog
import history

expected = dict(
    zip(
        [
            "Django",
            "Spring Boot",
            "Laravel",
            "FastAPI",
            "React",
            "Angular",
            "Vue",
            "Next.js",
            "PostgreSQL",
            "SQLite",
            "MariaDB",
            "Kubernetes",
            "Kafka",
            "etcd",
            "Keycloak",
            "Authelia",
            "Celery",
            "Temporal",
            "BullMQ",
            "Grafana",
            "Prometheus",
            "OpenTelemetry",
            "Terraform",
            "Ansible",
            "Helm",
            "ERPNext",
            "Odoo",
            "Saleor",
            "Nextcloud",
            "Gitea",
            "Immich",
            "Gradle",
            "Maven",
            "Homebrew",
        ],
        [
            "django/django",
            "spring-projects/spring-boot",
            "laravel/framework",
            "fastapi/fastapi",
            "react/react",
            "angular/angular",
            "vuejs/core",
            "vercel/next.js",
            "postgres/postgres",
            "sqlite/sqlite",
            "MariaDB/server",
            "kubernetes/kubernetes",
            "apache/kafka",
            "etcd-io/etcd",
            "keycloak/keycloak",
            "authelia/authelia",
            "celery/celery",
            "temporalio/temporal",
            "taskforcesh/bullmq",
            "grafana/grafana",
            "prometheus/prometheus",
            "open-telemetry/opentelemetry-collector",
            "hashicorp/terraform",
            "ansible/ansible",
            "helm/helm",
            "frappe/erpnext",
            "odoo/odoo",
            "saleor/saleor",
            "nextcloud/server",
            "go-gitea/gitea",
            "immich-app/immich",
            "gradle/gradle",
            "apache/maven",
            "Homebrew/brew",
        ],
        strict=True,
    )
)
raw = json.loads(history.FAILURES.read_bytes())
assert {k: r["repository"] for k, r in raw.items()} == expected
rows = history.failures()
assert len(rows) >= 102
for project, group in raw.items():
    assert len(group["records"]) >= 3
    result = history.search(project)["experiments"]
    assert {r["id"] for r in result} == {r["id"] for r in group["records"]}, project
    for row in group["records"]:
        assert row["id"].split(".")[0] in catalog.MATCH
        terms = row["terms"].split()
        local = {t: "src/app.py:8" for t in terms}
        hit = history.search(row["terms"], local)["experiments"]
        assert row["id"] in {s["id"] for s in hit}, row["id"]
        assert row["id"] not in {
            s["id"]
            for s in history.search(row["terms"], {terms[0]: "other.py:5"})[
                "experiments"
            ]
        }
        assert row["id"] not in {
            s["id"]
            for s in history.search(
                row["terms"], {terms[0]: "a.py:4", terms[1]: "b.py:4"}
            )["experiments"]
        }
for key, bad in [
    ("sha", "main"),
    ("file", "../escape"),
    ("terms", "generic"),
    ("id", "!"),
    ("probe", "short"),
]:
    data = copy.deepcopy(raw)
    data["Django"]["records"][0][key] = bad
    try:
        history.validate_failures(data)
    except ValueError:
        continue
    raise AssertionError(key)
proc = subprocess.check_output(
    [
        sys.executable,
        "-B",
        skill / "scripts/engine.py",
        "lookup",
        "--terms",
        "Spring Boot",
    ]
)
assert len(json.loads(proc)["experiments"]) == 3
print("Verified source coverage, retrieval and weak evidence controls")

if args.upstream:

    def verify(row):
        repo = expected[row["project"]]
        sha = row["source"].rsplit("/", 1)[1]
        data = json.loads(
            subprocess.check_output(
                ["gh", "api", f"repos/{repo}/commits/{sha}"], timeout=90
            )
        )
        assert (
            data["sha"] == sha and data["html_url"].lower() == row["source"].lower()
        ), row["id"]
        assert any(
            item["filename"] == row["file"] and item.get("patch")
            for item in data["files"]
        ), row["id"]

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(verify, rows))
    print(f"Rechecked {len(rows)} upstream commits and changed files")
