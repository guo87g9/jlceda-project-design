# First connection and recovery

## Identify the environment

Planning, documentation review and offline comparisons do not require the editor. The included helpers use the Python 3.9+ standard library. If Python is unavailable, use the available tables and native tools and state which automated checks could not be made.

Native project work requires local command access, project files and the Pro desktop client. A remote shell, web chat, container or WSL session may not see that desktop. Work on the desktop side when possible. If unavailable, identify the missing capability and continue independent offline work without claiming a save.

Locate `lceda-pro` (JLCEDA) or `easyeda-pro` (international). Choose the user's distribution, resolving ambiguity only if necessary. If it is not on PATH, locate the vendor executable or use the path supplied by the user. Verify the publisher, quote paths with spaces and avoid accidentally invoking an executable from the project folder.

## Diagnose

PowerShell: inspect candidates, then run the appropriate command. Set `$edaCli` to the verified full path if needed.

```powershell
Get-Command -Name lceda-pro,easyeda-pro -CommandType Application -ErrorAction SilentlyContinue
```

```powershell
$edaCli = (Get-Command -Name easyeda-pro -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$doctorText = & $edaCli doctor | Out-String
$doctorExit = $LASTEXITCODE
$doctor = $doctorText | ConvertFrom-Json -ErrorAction Stop
$doctorText
```

Bash or zsh:

```sh
command -v lceda-pro
command -v easyeda-pro
```

```sh
eda_cli=easyeda-pro
doctor_text=$("$eda_cli" doctor)
doctor_exit=$?
printf '%s\n' "$doctor_text"
```

Refer to the [official CLI guide](https://prodocs.lceda.cn/public/docs/cli-for-ai.html) and [EasyEDA CLI guide](https://github.com/easyeda/easyeda-cli-skill). For installation use the appropriate [EasyEDA](https://easyeda.com/page/download) or [JLCEDA](https://lceda.cn/page/download) distribution and platform. Avoid fixed versions, downgrades or similarly named third-party packages. Respect client and system authorization.

Check exit code, full JSON, `ok`, connectivity, version agreement and result channel against the installed schema. A successful envelope with `connected=false` is not a usable connection.

1. Inspect `--help`, `session list` and `open --help`. An empty list does not prove there are no user windows. Avoid opening a synchronized project twice. If necessary, open an empty editor, using `--headless true` only if supported and appropriate. Record the new ID and repeat `doctor`. Pause writes if versions disagree or the bridge remains unavailable.
2. Read `mode query` or its installed equivalent. Use the existing mode if adequate. For local work with online library access consider half-offline mode if supported. Explain and confirm persistent global changes affecting other windows, then read back the mode.
3. Identify the new directory or existing project. Do not reuse another user's session, account, path, client version or project assumptions.

## Check the installed API

Pass arguments to the selected executable, e.g. `& $edaCli --help` or `"$eda_cli" --help`.

```text
doc api --search getGeometry
doc api --class-name SCH_SourcePin --method-name getGeometry
invoke --help
```

Follow the actual callPath and signature. Use `invoke --session <id> --code-file <path>` with structured arguments for long snippets. Inspect false, undefined, nested success flags, exceptions and counts. Serialize edits to each document. Specify project, schematic and page for Source operations. Pair primitive IDs with page IDs. Reconfirm the active document, selection and coordinates after switching pages or boards.

## Wait for the right state

Confirm API availability with `doc api`. See the [CLI examples](https://github.com/easyeda/easyeda-cli-skill/blob/0bbcd31e0903db6b4ca2db35129d8a68fea27bb0/SKILL.md).

| Dependency | Check |
| --- | --- |
| Project tree | `eda.dmt_Project.waitForReady(projectUuid, timeoutMs)`. On false, check timeout and project selection before interpreting an empty tree. |
| Tab | Activate a lazily loaded tab, then wait for `eda.dmt_EditorControl.waitForDocumentReady(tabId, timeoutMs)` to return true before canvas operations. |
| Schematic netlist, DRC, region query or rendering | Await and inspect each write batch. Activate the schematic and call `eda.sch_Document.waitForAllDocsConsistent({timeoutMs:60000})`. For immediate failure without timeout, check editor activation. Inspect details on timeout. |
| Schematic Source persistence | Check `eda.sch_SourceDocument.waitForPersistReady({projectId})`. Extend the wait once for `PERSIST_TIMEOUT`. Investigate `PERSIST_FAILED`. Cloud `notApplicable` does not verify a local file. |

Schematic waits do not establish PCB persistence or fresh pours. If an API is missing, check supported save, readback, reopen and independent export methods. Inspect expected counts, nets and file contents. Delays or timestamps alone are insufficient.

## Recover after interruption

Read the last receipts, backup and session IDs alongside the current list. Even a CLI-origin session can belong to another task. Keep user windows open and avoid global stop or abort. Compare path, project UUID, board, page and objects. Preserve subsequent user changes. Reconcile any partial effect before resuming only the missing changes.

Save and wait for persistence. If supported, reopen in a task session to inspect critical results. Keep backups, logs, staging and exports outside the synchronized directory. Release only unneeded sessions opened for this task once writes are complete. Recheck the session list and report any uncertainty.
