# Require evidence before finishing a change

Install the skill first. The optional guard adds two user-level command hooks to a client that supports UserPromptSubmit and Stop events. Use a trusted copy of the skill in a stable location outside projects. The guard runs with your account's permissions. Read [guard.py](scripts/guard.py) before enabling it.

## Enable the hooks

1. Open your client's hook settings and locate its **user-level JSON file**. Some clients have a separate hooks file. Others store hooks alongside general settings. Use the file your client actually loads. This installer expects a JSON object with an optional hooks key. It does not edit other formats.
2. Replace GUARD below with the absolute path to the installed scripts/guard.py and SETTINGS with the absolute path to that JSON file. Use the same Python interpreter for setup and removal.

~~~sh
python -I -B "GUARD" --install "SETTINGS"
~~~

3. Restart the client. In its hook manager inspect the two command entries and approve the exact commands if required. Both should point to the same installed guard. An untrusted, disabled or unsupported hook will not enforce the check.
4. In a disposable project containing app.py, ask for a small code change. Inspect the hook log for discovery. A completion attempt with changed code and no verified plan should return a block. A fresh successful verification should let it finish.

The installer preserves unrelated JSON settings and saves the original file beside it with the suffix .before-readiness on first change. Repeat installation with the same paths to check configuration. If moving the installation or switching interpreters, remove the old entries first.

## What happens during work

| Event | Result |
| --- | --- |
| Prompt in a recognized project | Run local discovery using the first 64 KiB of the prompt as search terms over a private pipe. Tell the agent where to find the skill and how to continue. Save a digest of source and configuration files. |
| Ordinary reply without monitored changes | Allow the reply. |
| Monitored file change or a recognized readiness claim | Run the combined verification command. Block completion on missing, failed or stale evidence. |
| Real blocker | Report a line beginning with UNVERIFIED or BLOCKED followed by a specific reason. Omit readiness claims. This ends the turn without a pass. |

The guard never authorizes a deployment or starts a project build. The agent must review the plan, run the applicable checks and supply fresh evidence using the [workflow guide](RUN.md). A background edit can also change the digest. Use separate working directories for concurrent changes.

## Scope and privacy

The guard sees the client's working directory. Open the actual project root, especially in multi-project workspaces. Empty directories, common project markers and recognized source files at the top level start discovery. Home directories and filesystem roots are excluded. Source detection is heuristic. See SOURCE, MARKERS and SKIP in the script for exact coverage. Files outside the root, unsupported file types, linked files and edits that leave no monitored changes may escape detection. A client that suppresses hooks, times them out or ignores a block cannot enforce the result. Use separate release checks for deployment policy.

The session cache under ~/.production-readiness/sessions stores a digest keyed by a hash of session ID and directory. The guard does not store prompts or transcripts. It sends candidate experiment IDs and counts back to the client. Upstream titles stay out of the hook message. Clear this cache only between sessions. A knowledge refresh can invalidate existing evidence. Rerun the checks if verification reports stale inputs.

## Remove the hooks

~~~sh
python -I -B "GUARD" --remove "SETTINGS"
~~~

Restart the client and confirm both entries disappeared. Removal preserves unrelated entries and does not uninstall the skill.
