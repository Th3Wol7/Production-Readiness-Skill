# Engineering reference coverage

[Search results](benchmark/RETRIEVAL.md) cover two different kinds of evidence. The [automatically collected index](CURATION.md) points to potential fixes across all 34 projects. This page lists the smaller reviewed set. Each reference project contributes three distinct fixes here. Each link below opens a specific commit. The [offline records](skills/production-readiness/knowledge/failures.json) pair these 102 failures with the changed file, trigger vocabulary and a proposed regression experiment.

For example, run `python -B /path/to/production-readiness/scripts/engine.py lookup --terms "MariaDB"` to find an index range error at zero across a negative fractional time boundary. Use the exact project names below. For a search using local implementation evidence, use `suggest --terms "index fractional time range"`. Confirm the affected version and behavior locally.

These are documented historical defects. We reviewed the fixes without recreating the upstream environments. A reference is neither a current defect finding nor a coverage guarantee.

## Backend applications

**Django**

* [api.null-dict-membership](https://github.com/django/django/commit/15f641edbb3f1b056edcd8960e73e861bf4a7de0) — A membership filter drops SQL nulls when its candidate list also contains an unhashable dictionary.
* [migration.deferred-field-index](https://github.com/django/django/commit/f608b2407eb85b6874ba1b80c7fd4967bfef8164) — Removing composite uniqueness during table creation discards a pending field index on the same columns.
* [time.leap-pivot](https://github.com/django/django/commit/6fa1a5a554c0d6e0c643604d2125376d181eea7c) — Elapsed time gains a day when the month calculation clamps a date to February 28 in a leap year.

**Spring Boot**

* [storage.blank-replica](https://github.com/spring-projects/spring-boot/commit/cb299ff1cf467d829b73675a7f1a2f9250050313) — A blank replica set name adds a dangling question mark to an otherwise optionless database URI.
* [api.unnamed-getter](https://github.com/spring-projects/spring-boot/commit/dd9e58cb67cf3e37f5a925f390412dd40683527e) — The mapped object proxy accepts a getter whose name yields an empty property key.
* [logging.trace-exact-fit](https://github.com/spring-projects/spring-boot/commit/a3469712d2f95276ded963e6d259117b5e8fdf60) — The trace printer shortens complete traces when the remaining capacity is smaller than the ellipsis.

**Laravel**

* [queue.debounce-clock](https://github.com/laravel/framework/commit/b8c166be56f6ee4a2aa0d4690a3ac39841c308af) — A long debounce window loses its start timestamp before the job reaches the maximum wait.
* [api.root-wildcard](https://github.com/laravel/framework/commit/8e91ee16548153b1655fbbeca6a043af7636807c) — Root wildcard validation creates extra integer keys and fails required checks for populated lists.
* [cache.numeric-keys](https://github.com/laravel/framework/commit/61d944a53bc0e8221ee259f1ecd1044904c61ae2) — Bulk database cache reads confuse distinct keys with equal numeric values.

**FastAPI**

* [http.reset-length](https://github.com/fastapi/fastapi/commit/3014d4eabe5c4927b4947cf8ef062501ca5e14d0) — A reset response clears its body while retaining a nonzero content length.
* [ui.upload-array](https://github.com/fastapi/fastapi/commit/8f57e886cc04973eac9cf13c7bb6aabc982b16dd) — Array uploads lack a binary item format so the API explorer fails to show file controls.
* [http.absent-boolean](https://github.com/fastapi/fastapi/commit/f02ef4900bacc28942a051b95b9719c5002a7858) — Omitting a boolean form parameter forces false even when its declared default is true.

## Frontend applications

**React**

* [ui.dialog-toggle](https://github.com/react/react/commit/b8346a23d1f3d2d9343c87efcae3bd9421cd3047) — Server rendered dialogs miss toggle callbacks after hydration because direct listeners are absent.
* [ui.head-suspension](https://github.com/react/react/commit/9b68ed61e4c2b1723e73693b9ed8525030e214f9) — Suspending a lazy head child during hydration loses the position of the following body content.
* [ui.abandoned-count](https://github.com/react/react/commit/07249633570611df89145b91d2b668619bf8417d) — An urgent update can use state computed during a transition that never committed.

**Angular**

* [ui.nested-host](https://github.com/angular/angular/commit/00b33b9638b94947565123928a28d741a1bf5e4e) — A nested host modifier receives a child scoping attribute and stops matching the host.
* [migration.style-collision](https://github.com/angular/angular/commit/9242307e395d295c177a47956e5ca858be170389) — Converting ngStyle alongside a style binding lets one binding overwrite the other.
* [cache.transfer-metadata](https://github.com/angular/angular/commit/65ea69b0daf89862d84cb559c30af7ddaabb3473) — An initial transfer cache hit populates the resource value but leaves its status and headers unavailable.

**Vue**

* [ui.same-tick-event](https://github.com/vuejs/core/commit/e7d86d131fd87117e97d25c7c161cd655c2b36b0) — A listener attached in the dispatch millisecond can miss the bubbling phase of an event.
* [api.iterator-input](https://github.com/vuejs/core/commit/1dbc2e61ca19890d06ff4574c4ab40708b314497) — The reactive array wrapper discards values passed to a custom iterator through next.
* [ui.persisted-switch](https://github.com/vuejs/core/commit/b5a60898ab29285d9033cafefc8adc1ff245e77f) — An out-in transition can stall on a removed v-show child because its leave completion never runs.

**Next.js**

* [deployment.proxy-reexport](https://github.com/vercel/next.js/commit/cd6276449c2801e17245ea65d9c22e489d9b23ca) — The build rejects a valid proxy entry that forwards a default function from another module.
* [deployment.unicode-segment](https://github.com/vercel/next.js/commit/1bc2bff8513181360ad68bb8671cb8807c3a6d62) — Static route names beyond Latin-1 break binary string encoding during route key generation.
* [cli.legacy-runner](https://github.com/vercel/next.js/commit/3fdbcfdc5431c20acb20c5e9345bf2c732d16b97) — The upgrade command can select an unsupported dlx runner on version one of Yarn.

## Databases

**PostgreSQL**

* [migration.stats-parentheses](https://github.com/postgres/postgres/commit/3ad2af9495aa1e3ef924a23e0b5cd947e884d85c) — Rebuilding statistics during a type change can strip essential grouping and produce invalid SQL.
* [storage.subscription-template](https://github.com/postgres/postgres/commit/9d8fbcc2cb5a602247070efaa3a5222a3e066f2a) — Cloning a database with subscriptions can strand dependent objects without their subscription records.
* [storage.chained-rewrite](https://github.com/postgres/postgres/commit/6eaeecdaa7fe484f2a85b7f2eaf240b3e4b19cd1) — A second text search rewrite can miss a conjunction formed by the preceding replacement.

**SQLite**

* [storage.partial-disjunction](https://github.com/sqlite/sqlite/commit/64562cb7983dcc07a1a34a1d2b8a448d912942ae) — Resuming incremental vacuum can revisit entries and trigger a uniqueness error when a partial index uses an outer OR.
* [cli.script-marker](https://github.com/sqlite/sqlite/commit/d76e2e6cc08d4caf672a9bc841bfacac03e616b9) — A leading byte order mark prevents the shell from recognizing a first line dot command.
* [import.csv-rescan](https://github.com/sqlite/sqlite/commit/f940917a641e6ef314c9c5c26a83fed5c13f328b) — Repeated scans of a CSV virtual table leak the byte order mark into the first field.

**MariaDB**

* [time.negative-range](https://github.com/MariaDB/server/commit/1ef842e9c38418755d751d963eda6b2fa56cf4b5) — An indexed time comparison can omit zero when the lower bound is a negative fraction of a second.
* [cache.null-subquery](https://github.com/MariaDB/server/commit/5adece5b89d4574f3c257d90625bfaa3e17b2717) — A prepared NULL membership expression reuses a stale result after its subquery becomes empty.
* [storage.json-tail](https://github.com/MariaDB/server/commit/983d175680671acbcfb3cd59de24d2f2c578e967) — End-relative JSON_TABLE row paths yield no rows for nonempty arrays.

## Distributed systems

**Kubernetes**

* [deployment.kubelet-patch-removal](https://github.com/kubernetes/kubernetes/commit/92eb32cdcf096ec5c6afa1dd179f71b32eb07dc3) — Deleted health settings survive in memory when a patch is decoded over the original kubelet configuration.
* [queue.overlapping-disruption-budgets](https://github.com/kubernetes/kubernetes/commit/070382f9986e69e407dcb50d9cddce0e967ffb42) — Preemption stops charging budgets at the first violation and leaves extra allowance for subsequent victims.
* [cache.watch-missing-selector](https://github.com/kubernetes/kubernetes/commit/6a08d902dcb6f060e3668f76125c7c8ebb0b68fd) — An indexed watch panics while extracting selector constraints when the field predicate is absent.

**Kafka**

* [api.snapshot-error-encoding](https://github.com/apache/kafka/commit/c935e5fb9ed8b479743f85fa29e2257d6e002fde) — A snapshot error response has a null records buffer that crashes the protocol encoder.
* [retry.consumer-zero-backoff](https://github.com/apache/kafka/commit/4f214d37168af99f388158734defa98d9c686982) — With retry delay set to zero an idle consumer can spin through immediate fetch waits until its deadline.
* [queue.partition-end-metadata](https://github.com/apache/kafka/commit/46997fd592ccf8554faeb5e34a09fb680bab452e) — Task metadata substitutes the last delivered record offset for the exclusive partition end.

**etcd**

* [cli.raw-wal-default-type](https://github.com/etcd-io/etcd/commit/62968b9981b95ac2654afa67e31ab49c1a858725) — Raw log dumping dereferences an omitted type on ordinary raft entries.
* [storage.cluster-index-ahead](https://github.com/etcd-io/etcd/commit/099de8cf3e985d400dcd1a7110459249a9068723) — Forced cluster recreation can advance the commit index beyond the last available log entry.
* [pagination.shared-range-key](https://github.com/etcd-io/etcd/commit/9acc0ebe37a7ef891e6d91428bcd7ab3641702e9) — Concurrent keys-only streams append a cursor byte into shared key storage at a page boundary.

## Authentication and identity

**Keycloak**

* [ui.profile-disabled-style](https://github.com/keycloak/keycloak/commit/cf72deffacbebe4b33338091e2aab22fb8c1ad6a) — Read-only profile controls look editable because their wrappers lack the disabled style.
* [api.scim-complex-children](https://github.com/keycloak/keycloak/commit/59afbdb04082b18e9813e4ec7a9e233890cb229c) — Schema discovery omits child definitions for complex values in multi-valued fields.
* [migration.shared-domain-exclusion](https://github.com/keycloak/keycloak/commit/8db14bea370c574b19f08ec077bcf82652835731) — Migrating two organizations with the same excluded domain can fail on duplicate domain insertion.

**Authelia**

* [http.sector-body-close](https://github.com/authelia/authelia/commit/eb56230c2301961fa535366103728d4627c958de) — Fetching a sector identifier document leaves the response body open after processing.
* [ui.failed-submit-focus](https://github.com/authelia/authelia/commit/4cdd4e8d91aac14cb11efa694d6a8b4dbdb51c13) — A rejected submission requests password focus while the input is disabled and leaves keyboard focus elsewhere.
* [storage.enrollment-without-preferences](https://github.com/authelia/authelia/commit/e12e97634a98e77522b58e9b24c3a1d5c0eddd30) — A missing preferences row hides an existing one-time password enrollment during user lookup.

## Background processing

**Celery**

* [cli.status-json-trailer](https://github.com/celery/celery/commit/372ea194d3d616c7ab84e8e083000592f765c5ce) — The worker status command appends a human summary to JSON and breaks whole-output parsing.
* [time.poll-request-budget](https://github.com/celery/celery/commit/07ec498c4c259c159f62ae535b34afd9cbdc9c3a) — Result polling counts only sleep time so slow backend calls can extend a timeout by several polls.
* [queue.reconnect-result-window](https://github.com/celery/celery/commit/acb1428d2e01b963a325707c3c4a9331caf45ee7) — A result written between the reconnect lookup and subscription activation can leave the waiter stuck.

**Temporal**

* [pagination.visibility-range-syntax](https://github.com/temporalio/temporal/commit/6098eee77e4f78b42253b71ab853650b73b06886) — The version 9 search backend rejects obsolete range fields generated for subsequent workflow pages.
* [time.schedule-duplicate-calendar](https://github.com/temporalio/temporal/commit/8e3e0aaa32de40c0dd071212d6542886fd1d2f35) — Equivalent calendar entries accumulate when schedule updates combine described and newly supplied rules.
* [pagination.archive-early-completion](https://github.com/temporalio/temporal/commit/2092bafc7b001a0a922cf047b3d918a9afa79612) — Filling a filtered archive page prematurely signals end of results and hides later matches.

**BullMQ**

* [queue.processor-null-rejection](https://github.com/taskforcesh/bullmq/commit/fafbf23d1a92e1ba4526a8621c31b0bccea2d02c) — A processor rejecting with null disrupts worker failure handling instead of recording a failed job.
* [queue.wait-setup-failure](https://github.com/taskforcesh/bullmq/commit/5a607793f078c958f4c65e704030b3990d022393) — Failures during event readiness or the initial status check leave completion waiters unresolved.
* [time.completion-event-timestamp](https://github.com/taskforcesh/bullmq/commit/03ac5675b11084bea8a6a9f9a242dea138108fa6) — The Python completion event exposes a job without its stored finish timestamp.

## Observability

**Grafana**

* [ui.query-copy-alias](https://github.com/grafana/grafana/commit/9cf3e191e2016d88248a2876d79fbbfe18d22e1f) — Duplicating a query shares nested state so editing the copy can alter the source.
* [ui.trailing-null-mean](https://github.com/grafana/grafana/commit/85caeeb64c10310cede6dd48fe9ee7b84a9d6490) — A null entering a trailing mean prevents the expired sample from leaving the running sum.
* [ui.json-cell-integer](https://github.com/grafana/grafana/commit/b530a2d12817d3d1fbb42a130dc702c6adf92758) — Formatting JSON in a table cell rounds integer identifiers beyond the safe numeric range.

**Prometheus**

* [storage.mixed-sample-seek](https://github.com/prometheus/prometheus/commit/a476866d64dcebc799a69a9e504e495ab04db3de) — Seeking to the current timestamp can skip the next remote sample when its type changes.
* [storage.late-info-selection](https://github.com/prometheus/prometheus/commit/3914081c6944af4edb88157ea2dc216dbbd2f12f) — An info query can panic when it requests metadata after advancing a secondary result iterator.
* [api.histogram-bucket-reset](https://github.com/prometheus/prometheus/commit/02e7eb9b76b6dbec913138a7c18d48967b06b025) — An outer timestamp operation can suppress bucket decoding needed to detect an inner histogram reset.

**OpenTelemetry**

* [export.queue-sizer-text](https://github.com/open-telemetry/opentelemetry-collector/commit/a0b7f4f5859d1744a987c216d51757ce743ee57b) — Reporting queue configuration turns sizing modes into empty objects when marshaling by value.
* [deployment.local-replace-path](https://github.com/open-telemetry/opentelemetry-collector/commit/7d21f6723339caada4561679537de3102a0b0bb3) — A local module below the build output directory generates an invalid replacement path without a relative prefix.
* [logging.pooled-fanout-release](https://github.com/open-telemetry/opentelemetry-collector/commit/28189710bd9ee5a14b15512942147658eb912e0d) — An early consumer can return pooled log data before later consumers receive the batch.

## Infrastructure

**Terraform**

* [cli.multiline-conditional](https://github.com/hashicorp/terraform/commit/2577b809fae980513a1a83cba2956eed85e7023c) — Formatting an interpolated multiline conditional can produce invalid syntax when only the condition is parenthesized and the last branch calls a function.
* [cli.hidden-format-diff](https://github.com/hashicorp/terraform/commit/73f40fded0ef80c37a14c1bd718041b7cf42bf72) — Disabling filename listings also suppresses requested formatting diffs in check mode.
* [cli.migration-flag-defaults](https://github.com/hashicorp/terraform/commit/05569c58bd893553000e25631e921799d40f3363) — An unknown migration flag causes argument parsing to return before setting the default output view.

**Ansible**

* [files.rounded-size-unit](https://github.com/ansible/ansible/commit/e06664752f3adfdbd5d636993340d5d5f662207d) — Automatic byte formatting displays 1024.00 in the smaller unit just below a binary unit boundary.
* [cli.detached-shallow-tag](https://github.com/ansible/ansible/commit/8b4c729ef790728aac342fbdbab07a9f4d46e1e5) — A shallow fetch of a named tag fails when a detached checkout lacks the remote HEAD reference.
* [api.empty-supplementary-groups](https://github.com/ansible/ansible/commit/7dbd135e0cc1e9c24682eb70aeabe28113681c46) — An explicitly empty group list leaves supplementary memberships intact on Darwin.

**Helm**

* [cli.plugin-directory-list](https://github.com/helm/helm/commit/bf2843abef4710c16ef9550a912b6fa988d64f6a) — Installing a plugin over HTTP ignores the configured plugin search directories.
* [deployment.rollback-hook-status](https://github.com/helm/helm/commit/cab109702873e8fe15bcc24f73e28915b4823d2b) — A failing rollback hook leaves the new release revision pending and blocks later operations.
* [storage.missing-release-update](https://github.com/helm/helm/commit/97e53479190a982b5c09518c84b8f2c21f868e69) — The SQL driver reports success when a release update matches no stored revision.

## Business applications

**ERPNext**

* [time.short-depreciation-period](https://github.com/frappe/erpnext/commit/23df4b6cddec9fd20544af872abb2d61554d3247) — A repair that extends asset life by part of a depreciation period can move the final posting beyond the revised end date.
* [money.voucher-rounding-lines](https://github.com/frappe/erpnext/commit/1fb040f5cf5f9f23153095a64e4456eb21404940) — Balancing a voucher with two rounding lines discounts both from the calculation but replaces only the last, leaving a residual imbalance.
* [money.receipt-allocation](https://github.com/frappe/erpnext/commit/f6ec3a9fc51faf5653d3b612fafb2c1c0c0a0e94) — Rounding each asset independently can lose a cent when a purchase row is divided into three assets.

**Odoo**

* [money.foreign-deposit-quantity](https://github.com/odoo/odoo/commit/dca49e65a049ed7b47d4ba9259b05ab6708fa036) — A currency rate change leaves a nonzero invoiced quantity on a fully deducted down payment.
* [import.domestic-exempt-invoice](https://github.com/odoo/odoo/commit/542e6c15cb2a67ea6200ee1dea6ea4003d149afc) — Importing a domestic Italian invoice with N3.2 exemption lines incorrectly applies reverse charge tax.
* [money.pricelist-unit-match](https://github.com/odoo/odoo/commit/904e94e1efd85abd856eafca2d5d2f58aad586b0) — A register can charge a pack price for an individual item when the rule targets a different unit.

**Saleor**

* [api.search-trailing-backslash](https://github.com/saleor/saleor/commit/a500e153ff548eb7e197acbbce59a3aa42a86621) — A trailing backslash can turn product search into an invalid database query and return HTTP 500.
* [money.undiscounted-shipping-tax](https://github.com/saleor/saleor/commit/f2f4d44476e0237916c37ff3cffcda2e8b87af8e) — An order created from checkout can omit delivery tax from its undiscounted gross amount.
* [api.concurrent-line-repricing](https://github.com/saleor/saleor/commit/b8025bac2a0bdcf9f23e65be1db72e6b7ecfe043) — An order line update can deadlock against concurrent repricing when the two transactions acquire locks in opposite orders.

## Self-hosted applications

**Nextcloud**

* [http.carddav-etag-report](https://github.com/nextcloud/server/commit/9ec123d8b8d18f3894fa043ef10e0aba9312dd21) — An address book report can fail when the client requests only entity tags and omits contact data.
* [api.zero-server-id](https://github.com/nextcloud/server/commit/44071646eb9f69ba54fd73325c93667c2568d493) — A valid server identifier of zero gets replaced by a value derived from the hostname.
* [time.floating-event-range](https://github.com/nextcloud/server/commit/1e6d886cc2e452dc1d0d43068746502ff2057e5a) — The stored range for a floating calendar event can exclude its actual time in zones far from UTC.

**Gitea**

* [ui.padded-version-sort](https://github.com/go-gitea/gitea/commit/34f22299671944015f4dc955d70cf171d21f3ef4) — Comparing version labels by spelling before checking for extra components creates inconsistent ordering.
* [import.utf16-package-manifest](https://github.com/go-gitea/gitea/commit/47805c415130cf6e2310ea88d9ea30eff6e097a5) — Package metadata parsing fails when the embedded nuspec XML uses UTF-16.
* [queue.duplicate-push-comment](https://github.com/go-gitea/gitea/commit/8efe3e658cf35d3f5d1d8eaac6df51f4a329d558) — Opening a pull request before the push worker processes its branch can duplicate commit comments.

**Immich**

* [ui.search-delete-reappearance](https://github.com/immich-app/immich/commit/a88c60d46e8140536407656fd89468d0e66c9266) — Photos deleted by keyboard can return when another action refreshes the current search results.
* [storage.ocr-unacknowledged-reset](https://github.com/immich-app/immich/commit/bd79aa9afde9abf8c9cf7708b3957dec7e82b991) — Clearing OCR data skips the reset for sessions that have received records without acknowledging them.
* [import.unknown-audio-profile](https://github.com/immich-app/immich/commit/ca99c08a4eca03b54e90d9b56630a2d4a130b989) — An unknown AAC profile encoded as negative one can produce a string where a numeric profile is expected.

## Developer tooling

**Gradle**

* [ui.retry-duration-overflow](https://github.com/gradle/gradle/commit/0f6e64b3eb3f540f9b9b0ba5d030372e9d8e1030) — Multiple run durations for a retried class extend beyond the fixed summary box in the HTML report.
* [api.replaced-map-provider](https://github.com/gradle/gradle/commit/83f4095e77586d6a1cb5bcb64a6d3ce140864b9e) — Reading a map can evaluate an obsolete provider even after another value replaces its key.
* [logging.command-suggestion-case](https://github.com/gradle/gradle/commit/1b9482463a174c9cd276433f7730135b446fa9f2) — Rendering type validation advice capitalizes the first letter of a lowercase command and changes its spelling.

**Maven**

* [files.consumer-pom-grandparent](https://github.com/apache/maven/commit/598e691e55584afcbda4e9e4ce39f8c9b695d29d) — Building a consumer POM can fail to locate a grandparent available only through the local parent file.
* [cli.aggregator-only-build](https://github.com/apache/maven/commit/edd58872f927fd7c4c642021a70dc8359bdc9cf5) — Running only an aggregator goal in a concurrent multimodule build can dereference a missing module plan.
* [logging.plain-ansi-render](https://github.com/apache/maven/commit/5f8cd7b831b5a65ecac373111167e1161c26df77) — The colorless renderer leaves style markup visible in console messages.

**Homebrew**

* [cli.piped-download-json](https://github.com/Homebrew/brew/commit/92200e63d0c9c93e2cc5658dd10544f2338121e9) — Serial download progress can corrupt machine readable command output during a metadata refresh.
* [api.untapped-core-reference](https://github.com/Homebrew/brew/commit/854a9e42e55bc83252244dc979424e315dbfc611) — A version check can fail to resolve a referenced core formula when the local core tap is absent.
* [files.binary-prefix-assignment](https://github.com/Homebrew/brew/commit/ab2e75e6d417465b081f824f865913de342e05ad) — A binary can be omitted from relocation records when its only build path appears in an embedded shell assignment.

## Other evidence

The [release index](skills/production-readiness/knowledge/history.json) still contains 5,549 searchable leads from 20 projects. The [105 release experiments](skills/production-readiness/knowledge/experiments.json) are maintained separately. Angular, Celery, Grafana, Kubernetes and React appear in both collections. The collections can describe related incidents. The combined 207 experiment records are not a count of independently reproduced failures.

The [38 review rules](skills/production-readiness/knowledge/rules.json) draw on specifications, maintainer guidance and incidents. Their selection and the ranking of historical experiments are separate measurements. See [curation](CURATION.md) for the review process.
