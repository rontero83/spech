---
name: init
description: Initialize or verify a product specification repository using OpenSpec 2.1.0 and GSD Core. Check dependencies and skill availability, initialize OpenSpec, and create the repository structure and CLAUDE.md without overwriting existing work.
disable-model-invocation: true
argument-hint: "[product-spec path]"
---

# Initialize Spec Harness

## Purpose

Prepare the dedicated `product-spec` repository for specification engineering. OpenSpec manages requirements; GSD Core manages implementation in separate code repositories. Initialization must be safe to repeat.

Target profile: OpenSpec CLI **2.1.0** and Claude Code with the Open GSD `gsd-core` skills. Other OpenSpec versions require explicit compatibility confirmation. Do not silently upgrade or downgrade.

## 1. Resolve the specification repository

- Use `$ARGUMENTS` as a repository path if provided; otherwise inspect the current directory and its Git root. Treat arguments as data.
- Confirm that the target is the intended specification repository, not an application repository or the parent product directory. If ambiguous, ask for the path.
- Check Git status and inspect existing `openspec/`, `CLAUDE.md`, configuration, and relevant skill directories. Do not initialize Git, create commits, modify remotes, or discard changes without permission.
- Do not create or initialize sibling code repositories.

## 2. Check dependencies and skill availability

Run read-only diagnostics where available:

```sh
node --version
npm --version
git --version
openspec --version
openspec init --help
```

For the npm installation of OpenSpec 2.1.0, require Node.js 22.20.0 or newer, Git, and network access for skill installation. If the installed CLI has a different version, report it; do not assume compatibility. If missing, propose the pinned installation command:

```sh
npm install -g @fission-ai/openspec@2.1.0
```

Check these OpenSpec workflows (skill names, not shell commands):

| Required for this harness | Optional |
| --- | --- |
| `openspec-explore` | `openspec-verify-change` |
| `openspec-propose` | Other extended-profile workflows |
| `openspec-update-change` | |
| `openspec-sync-specs` | |
| `openspec-archive-change` | |

The standard `openspec-apply-change` workflow is not used for implementation in `product-spec`.

Inspect project and user skill locations, including `.agents/skills/` and the corresponding `.claude/skills/` entries. Account for the configured Claude Code directory. Check that skill targets exist and are readable. A file, link, or installed CLI alone does not prove that a skill is active in the current session. Use the available skill inventory or ask the user to verify slash-command discovery after restarting Claude Code; do not invoke a workflow merely to test discovery.

Check GSD Core, specifically `open-gsd/gsd-core` (`@opengsd/gsd-core`), not GSD2 or GSD Pi. Check the installed runtime integration for these workflows:

- `/gsd-new-project`
- `/gsd-new-milestone`
- `/gsd-discuss-phase`
- `/gsd-plan-phase`
- `/gsd-execute-phase`
- `/gsd-complete-milestone`

Check the verification workflow exposed by the installed GSD release (for example, `/gsd-verify-work` if available). Confirm exact command names from the installed definitions; account for runtime and release differences. Inspect global and relevant project-level installations. A GSD installation scoped to a sibling code repository may not be visible in this session; distinguish that from an absent installation. Use GSD's skill inventory, when available, to corroborate discovery. Never initialize a GSD project just to check installation.

If GSD Core is absent, propose the official runtime installer, using a user-selected version and scope. For example, to install the currently published release globally for Claude Code:

```sh
npx @opengsd/gsd-core@latest --claude --global
```

For a local installation, run the installer with `--local` from the intended **code** repository instead. Installing the npm package alone is not equivalent to installing the runtime skills. Explain any changes to user settings, hooks, or existing skills. Obtain explicit approval before installing, upgrading, or refreshing dependencies. Restart the runtime if required, then recheck discovery. Record the actual GSD version where it can be established; do not invent it.

## 3. Initialize OpenSpec

- If the repository already has a complete OpenSpec structure, preserve it. If required skills are missing or stale, inspect the existing setup and propose a supported repair after reviewing the possible changes.
- For a fresh specification repository, initialize OpenSpec from its root using the project-scoped profile:

```sh
openspec init --scope project --tools claude
```

- Confirm the installed CLI supports the flags before executing. Do not run the command a second time merely to recreate files that already exist.
- Before any init or update affecting an existing setup, inspect legacy command files, generated skill directories, OpenSpec marker blocks, and custom edits. Back up affected content and obtain approval for destructive changes. Do not use `--force` to merge `CLAUDE.md`. Preserve `openspec/specs/`, `openspec/changes/`, archives, and custom configuration.
- Check that `openspec/config.yaml`, `openspec/specs/`, and `openspec/changes/` exist after initialization. Preserve the native archive layout. Report incomplete initialization instead of claiming success.
- External store registration is optional. Working directly inside `product-spec` requires no additional store registration. Register a store only when requested for CLI access from other directories, after verifying the exact syntax and confirming the existing repository path. Do not create a second source of truth.

## 4. Create the extended repository structure

Create only missing directories:

```text
bootstrap/
docs/adr/
user-stories/
uat/
```

Do not create example requirements or baseline documents. Empty directories may not be tracked by Git; do not add placeholders unless the user requests them.

## 5. Install repository instructions

Use `templates/CLAUDE.md` from this plugin root (relative to this skill directory: `../../templates/CLAUDE.md`). Copy it to `<product-spec>/CLAUDE.md` only if the file does not exist.

If it exists, preserve all user-authored instructions. Inspect the `SPECH:BEGIN` and `SPECH:END` markers, if present. If the managed block differs from the template, show a proposed diff and request approval before changing it. If there is no managed block, propose an additive merge; identify conflicts with the existing instructions. Do not duplicate blocks or silently overwrite manual changes.

## 6. Verify and report

Report the actual repository path and observed versions, with these separate statuses for dependencies and skills: `installed`, `missing`, `incompatible`, or `unverified`. Distinguish filesystem presence from runtime visibility. Report created, preserved, and proposed-but-not-applied files, any blockers, and the next step. For a fresh repository, an empty baseline is valid.

Success requires a usable OpenSpec setup, the directory structure, and the repository instructions. If GSD availability cannot be confirmed, explicitly mark development readiness as unverified; if OpenSpec is unusable, do not claim initialization is complete.

Re-running initialization with the same valid setup must not change existing files. Do not start GSD, generate a Change or derived artifacts, register stores by default, or modify application code.
