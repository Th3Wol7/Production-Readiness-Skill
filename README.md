<img src="assets/mark.svg" width="72" alt="">

# Production Readiness Skill

[![Acceptance](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/workflows/acceptance.yml/badge.svg)](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/workflows/acceptance.yml)

**Give your coding agent a repeatable way to check whether people can use the application you ship.** It looks for missing requirements, tests the running product, and reports what worked, what failed, and what remains untested.

A checkout can return success while charging twice after a retry. A booking can appear saved until you reload. A feature can work through the API while users have no way to reach it. The skill asks the agent to reproduce these problems, fix them when authorized, and check the result again.

[Install](#install) · [Try it](#try-it) · [Automatic execution](skills/production-readiness/HOOKS.md) · [Command guide](skills/production-readiness/RUN.md) · [Latest release](https://github.com/Th3Wol7/Production-Readiness-Skill/releases/latest)

**Available on the main branch.** Ask the agent to [discover which workflows and settings to test](skills/production-readiness/OPERATIONS.md). It reads operator tasks, command help and API descriptions, ranks related options, and tests combinations on real operations through a reviewed adapter. The report shows which operations remain unbound. See the [trial results and limitations](benchmark/OPERATIONS.md).

Automatic scenario generation is pending a bundled release. When a specification leaves a decision open, ask the agent to **infer and test the business rule**. For common decisions such as thresholds, charges, search, ordering and data conversion, it generates competing interpretations directly from independent examples. It selects fresh inputs that distinguish those interpretations and runs them through a reviewed application adapter. Unresolved decisions stay visible. See [intent discovery](skills/production-readiness/INTENT.md) for a working example and [the blind trial](benchmark/INTENT-GENERATION.md) for measured limitations.

## Check business rules independently

Two screens can show the same incorrect invoice. Give the agent your operator guide and API description so it can calculate what the customer should owe, check who may reverse a payment and reconcile the remaining balance. The [business rule guide](skills/production-readiness/SEMANTICS.md) shows how to freeze expectations before testing, run them against the application and see which rules were never exercised. See the [blind comparison and replay instructions](benchmark/SEMANTICS.md) for the measured limits.

## Learn how an application behaves

With an OpenAPI JSON description, a stable state endpoint and a trusted local launch command, the skill can exercise a disposable service without a hand-written test adapter. It reports which operations succeeded, which became possible after earlier changes, what changed and what survived a restart. Use the [automatic discovery guide](skills/production-readiness/MODEL.md) for a first run. Review each proposed business rule against a real consumer before relying on it.

See [what the blind reviewers and automatic runs found](benchmark/MODEL.md), including a failure that the first automatic pass missed.

## Explore behavior you did not write tests for

Give the skill a disposable application and a few actions. It can try different sequences, compare independent observations and show how to reproduce a discrepancy. For example, an operation might fail yet still change a balance. It also tests whether different paths to the same visible state change what the next user can do. The [behavior guide](skills/production-readiness/BEHAVIOR.md) includes a runnable example, the limits of these checks and instructions for adding them to release verification.

See the [blind review and controlled fault results](benchmark/BEHAVIOR.md) for measured detection rates and remaining limits.

## When to use it

| Your task | What the agent checks |
| --- | --- |
| Build an application | Trace each promised action from the user's entry point to the saved result. Find missing screens, permissions, error messages, and recovery paths. |
| Change a feature | Trace affected callers, background jobs, exports, and older clients. Replay previously working cases to catch regressions. |
| Review a user interface | Launch the app, inspect desktop and phone screenshots, measure keyboard effort, and have an independent operator attempt tasks without hints. |
| Prepare a release | Test the packaged app on a clean target and, for upgrades, with existing data. Restart it and check what a fresh client can read. |
| Investigate a specific risk | Run one tool, such as a comparison of exported records or a search for similar upstream failures. |

## Install

You need **Python 3.10 or later** and access to the project to run the checks. For the one-command installer, use Node.js 22.20 or later and Git.

```sh
npx skills add Th3Wol7/Production-Readiness-Skill
```

Choose your agent and installation scope when prompted. Choose user-wide installation to use the skill across projects. For unattended installation, replace `AGENT_ID` with your installer's agent identifier. The `-y` flag accepts prompts, so back up local changes first.

```sh
npx skills add Th3Wol7/Production-Readiness-Skill -g -a AGENT_ID -y
```

**Prefer a file?** [Download the latest release](https://github.com/Th3Wol7/Production-Readiness-Skill/releases/latest). Import `production-readiness.zip` as a skill or `production-readiness-plugin.zip` as a plugin. For a repository installer, select `skills/production-readiness`.

**Prefer Python?** Replace the last argument with your agent's skills directory. You can pass several directories to install for multiple agents.

```sh
git clone https://github.com/Th3Wol7/Production-Readiness-Skill.git
cd Production-Readiness-Skill
python install.py /path/to/user/skills
```

Browser studies also need Node.js, a working Playwright browser launcher, and a trusted local copy of `axe-core`. The skill installer leaves those dependencies to the project.

## Try it

Open your project in a new agent session. Start with a read-only check.

> Use production-readiness to review this project. Run discovery only. Show me the most important user action that might be missing, the files that suggest it, and how to test it. Leave the project unchanged.

Look for a `DISCOVERY` report. A suspected gap needs confirmation. If the agent cannot find the skill, check that its skills directory contains `production-readiness/SKILL.md` and `production-readiness/scripts/ready.py`.

For a full workflow, describe the outcome and where testing is allowed.

> Use production-readiness to fix duplicate orders on retry. Test the packaged app in a disposable environment. Check the order history and receipt after a restart. Leave production untouched.

For a single tool, name it.

> Use production-readiness to search historical failures involving retries after a worker restart. Show the source and a test we can run here.

To make the skill part of everyday work, add the following to your agent's user instructions.

> For application development, fixes, deployment, and release reviews, load production-readiness before making changes and follow its evidence requirements before declaring readiness.

For automatic checks, [configure and test execution hooks](skills/production-readiness/HOOKS.md). Installing the skill alone does not configure your agent's hooks or release pipeline.

## How it reaches a verdict

1. **Find the risks.** The agent compares the request with the code, its callers, and the [offline knowledge base](CURATION.md). Historical fixes suggest experiments. The agent checks whether the same conditions exist here.
2. **Define success.** The agent records expected results before repairs and writes project-specific tests that observe the application. A frozen plan keeps those expectations stable while the code changes.
3. **Run and review.** The agent runs the applicable checks, investigates failures, and repeats them after fixes. Browser releases also require a visual review and an independent first-use session.
4. **Report the evidence.** Ask for the tested revision, target, observed results, exclusions, and unresolved work. `VERIFIED` covers only the checks in the plan. A local run cannot establish what works in production.

Only run reviewed commands on authorized targets. Use synthetic data. Keep reports and screenshots private because they can contain application data.

## Where the test ideas come from

The skill searches 207 curated experiments, 5,549 release-note entries, and more than 9,000 upstream commit references from 34 projects. Commit titles provide leads that still need investigation. For example, a retry problem in a task queue can suggest checking whether a delayed job keeps its original arguments. The agent then checks the behavior in your application.

A [weekly workflow](.github/workflows/refresh.yml) collects new commit references for review. Installed copies search their bundled snapshot offline. Update the skill to receive newly published records. See [how to check sources and refresh the index](CURATION.md).

## Guides and examples

| You want to | Start here |
| --- | --- |
| Run from a terminal or diagnose a failed check | [Workflow, commands, and exit codes](skills/production-readiness/RUN.md) |
| Write tests or verify a deployment | [Verification engine](skills/production-readiness/ENGINE.md) and [working HTTP upgrade example](benchmark/test_live_delivery.py) |
| Check file safety, integrations, and regressions | [Coverage guide](skills/production-readiness/coverage.md) |
| Evaluate a web application | [Interface review](skills/production-readiness/UX.md) and [independent usability study](skills/production-readiness/USABILITY.md) |
| Check sources or refresh historical records | [Reference projects](COVERAGE.md) and [knowledge maintenance](CURATION.md) |
| Evaluate the skill itself | [Acceptance tests](benchmark/README.md), [results](RESULTS.md), and [deployment trials](benchmark/COMPLETION.md) |

## How well does it work?

See the [multi-file and live integration results](benchmark/GENERALIZATION.md) and [earlier search and deployment trials](benchmark/TRANSFER.md) for what changed, how the tests were run and what the skill missed. Search results identify test ideas. Only observed behavior on your application can establish whether a user journey works.

## Update or remove

Back up local edits before upgrading. For a manual install, move the current skill folder outside the search path and reinstall from the reviewed release. The Python installer accepts identical files and refuses to overwrite a different installation. If your installer compares versions numerically, explicitly reinstall when moving from a development snapshot to the `v1` series.

Before removal, disable any hooks that reference the installation. Remove the skill through your installer or delete the manually installed folder. Remove any user instruction you added and start a fresh session.
