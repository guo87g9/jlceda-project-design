# Getting started with the English edition

**Ask in rounds before new designs.** Wait for each answer. Write a [full project-specific prompt and separate budget](references/design-brief.md) with module constraints, sources, tests, original cap, previous cost, new total, delta and unknowns. Obtain explicit approval before design. Preserve existing decisions for read-only work and in-scope continuations.

For automatic schematic generation and arrangement, PCB placement and routing, BGA escape or differential pairs, follow [module drafts](references/draft.md). Use [case studies](references/cases.md) for review and [revision checks](references/relayout.md) after drawing edits. Treat all generated geometry as proposals.

This package teaches a local AI assistant to plan and review schematics, route boards, reconcile revisions and prepare engineering handoffs. It includes small offline tools. The EDA client, libraries, credentials, project files and simulation models are supplied separately. The English and Simplified Chinese editions share one skill name. Install one edition at a time.

## 1. Install

Unzip the release and locate the folder named `jlceda-project-design` containing `SKILL.md`. Choose **either** manual installation **or** the installer. Keep a backup of any previous installation and local rules.

| Client | Copy the entire folder into | Invoke in a new conversation |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills) | `~/.agents/skills/` | `$jlceda-project-design` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `/jlceda-project-design` |
| Project installation | `.agents/skills/` or `.claude/skills/` in the project, depending on client | Use the relevant command above |

On Windows, `~` is your user directory (`%USERPROFILE%` in Explorer). Create the destination as needed. The final path should end with `skills/jlceda-project-design/SKILL.md`. Include the subdirectories and license. Other compatible assistants may have different requirements.

For a personal installation using Python 3.9 or later, open the directory containing `SKILL.md` and choose **one** command:

```sh
python scripts/install.py codex
```

```sh
python scripts/install.py claude
```

Use `py -3` on Windows or `python3` on macOS/Linux if appropriate. Add `--dry-run` to inspect the destination. The installer copies a fixed list of files. An existing installation stops the copy; it does not attempt a merge. For a custom directory, install manually. Start a fresh session. If the skill is missing, check folder nesting and duplicate installations, then restart the client.

## 2. Optional offline self-check

```sh
python scripts/selftest.py
```

The temporary synthetic tests show `PASS 54/54 offline checks` for wiring, exports, assembly, electrical limits, board review, rails, ADC, PWM, USB-C, startup, debug and three-output supply checks. These checks do not test editor connectivity or actual hardware. The guides work without Python.

To upgrade, back up the old skill outside the discovery folders. Move the old version out of discovery before installing. Compare the files and merge any local rules after testing. Activate one language at a time.

## 3. Try a request

Append a task to the invocation above:

- **Connection:** "Check the installed desktop CLI, version and bridge. Do not open a project or change modes."
- **New board:** "I need a temperature sensor board. Ask questions in rounds and show me the complete design prompt for approval."
- **Read-only review:** "Check connector orientation, power connections and pin mapping. Give references and supporting evidence."
- **Assembly:** "Compare this BOM and placement file for missing parts, duplicate references and footprint differences."
- **Power:** "Inspect each layer of the power path and its return. Compare bare copper, solder and an insulated jumper. Mark manual work on front and back views."
- **Silkscreen:** "Keep resistor and capacitor outlines and polarity. Hide printed references and retain them on the assembly drawing."
- **Clock:** "Look up the selected IC and crystal, then review shielding and routing for this stackup."
- [Three outputs and cables](references/multi-output.md) · [USB-C](references/usb-c-sink.md) · [Startup](references/startup.md) · [Debug backfeed](references/debug-power.md)
- **PWM sampling**  Use the [sampling guide](references/sampling.md) to check buck ripple aliases, each acquisition across duty changes and first readings by predecessor.
- **Simulation:** "Run the supplied model with the project inputs and open an offline report." See [simulation](references/simulation.md) for model requirements.

## 4. Edit a native project

Install the appropriate [EasyEDA Pro](https://easyeda.com/page/download) or [JLCEDA Pro](https://lceda.cn/page/download) desktop client with CLI support. The assistant needs access to that desktop and the project files. If a remote assistant can only read attachments, use [offline checks](references/exports.md). See [connection and recovery](references/first-connect.md) before using native commands.

Keep project-specific rules with the project. Share the release package without including private designs, logs, account settings or backups.
