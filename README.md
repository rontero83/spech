# Spec Harness (spech)

An English-language Claude Code plugin for specification engineering with OpenSpec and GSD Core. It keeps normative requirements in a dedicated `product-spec` repository, reconstructs the baseline of an existing product from its source code, and prepares approved development inputs for GSD in separate application repositories.

## Components

```text
spech/
├── .claude-plugin/
│   ├── plugin.json            # plugin manifest; depends on the plugin gsd-core
│   └── marketplace.json       # lists spech and a pinned GSD Core release
├── skills/
│   ├── init/SKILL.md
│   ├── bootstrap/SKILL.md
│   └── derive/SKILL.md
├── bin/spech                  # helper for the mechanical steps of init and bootstrap
├── templates/
│   ├── CLAUDE.md
│   ├── prd.md
│   ├── user-story.md
│   ├── uat.md
│   ├── tasks.md
│   └── bootstrap/
│       ├── pipeline.json      # the fixed bootstrap pipeline
│       ├── MISSION.md         # project description given to GSD
│       ├── MILESTONE-CONTEXT.md
│       └── RULES.md
├── tests/test_spech.py
└── README.md
```

| Skill | Responsibility |
| --- | --- |
| `/spech:init [product-spec path] [--bootstrap <source-repo-path>...]` | Check OpenSpec and GSD Core installations and skill availability; initialize the specification repository, install repository instructions, and import existing ADRs and system requirements into `docs/adr/` and `docs/system/`. With `--bootstrap`, continue into the bootstrap. |
| `/spech:bootstrap <source-repo-path>` | Reconstruct the baseline of an existing product from a source repository as a GSD Core project with a fixed pipeline: evidence, then an OpenSpec baseline, then product-level User Stories and UAT. Runs `/spech:init` first when the specification repository is not initialized. |
| `/spech:derive <change-id>` | Derive one PRD, User Stories and UAT scenarios from an OpenSpec change; extend its existing `tasks.md` for GSD development and final acceptance. |

## Prerequisites and installation

The target OpenSpec profile is **2.1.0**, with Node.js 22.20.0 or newer for the npm-based installation. Git and network access are required for OpenSpec skill setup. GSD Core is the skill-based `open-gsd/gsd-core` project, not GSD2 or GSD Pi. Claude Code is the target runtime for this plugin. The helper `bin/spech` needs Python 3.9 or newer and nothing beyond the standard library.

If missing, install OpenSpec yourself or approve the installation step proposed by `/spech:init`:

```sh
npm install -g @fission-ai/openspec@2.1.0
```

### Install from the marketplace

This repository is its own Claude Code plugin marketplace:

```text
/plugin marketplace add rontero83/spech
/plugin install spech@spech
```

`spech` declares the plugin `gsd-core` as a dependency. The marketplace lists GSD Core pinned to one commit of the upstream `plugin` branch (the prebuilt tree of release 1.24.0), so Claude Code installs it together with `spech`. As a plugin, the GSD skills carry the plugin namespace (`gsd-core:gsd-new-project`).

To move to another GSD Core release, change the `sha` of the `gsd-core` entry in `.claude-plugin/marketplace.json` after testing the bootstrap against it.

If GSD Core is already installed with its own installer (`npx @opengsd/gsd-core@latest --claude --global`), installing it again as a plugin gives you every GSD command twice. Keep one of the two; `spech preflight` warns about it. The GSD runtime installer writes skills and other integration files; an npm package alone is insufficient. A local GSD installation belongs in the code repository that uses it.

### Load from a directory for local testing

```sh
cd /path/to/product
claude --plugin-dir /absolute/path/to/spech
```

A plugin with a dependency loads only when the dependency is satisfied. Install `gsd-core` from the marketplace first, or pass a local copy of the GSD Core plugin tree with a second `--plugin-dir`. Otherwise Claude Code reports the dependency as not installed and does not load `spech`.

In Claude Code, verify that `/spech:init`, `/spech:bootstrap` and `/spech:derive` are visible. Run slash skills in the Claude Code session, not in the shell.

## Directory layout

```text
<product directory>/             # parent directory; the bootstrap runs here
├── .planning/                   # GSD project of the bootstrap (created by GSD)
├── .spech/                      # bootstrap workspace: config.json, MISSION.md, RULES.md
├── CLAUDE.md                    # imports .spech/RULES.md (bootstrap only)
├── product-spec/                # the specification repository: its own Git
│   ├── CLAUDE.md
│   ├── bootstrap/               # evidence and working registers of the bootstrap
│   ├── docs/adr/                # ADRs, imported or proposed
│   ├── docs/system/             # system requirements, architecture documents, system maps
│   ├── user-stories/            # product-level stories
│   ├── uat/                     # product-level acceptance catalogue
│   └── openspec/
│       ├── config.yaml
│       ├── specs/               # normative baseline
│       └── changes/
│           └── archive/
├── microservice_1/              # source and code repositories, each its own Git
└── frontend/
```

Everyday specification work (`/spech:init`, the OpenSpec skills, `/spech:derive`) runs in a session started inside `product-spec`. The bootstrap is the exception: it runs in a session started in the product directory, because it reads several repositories and keeps its GSD state outside all of them.

## Initialize a specification repository

From the intended `product-spec` Git repository, invoke:

```text
/spech:init
```

For a fresh setup, the skill uses the supported project-scoped initialization command:

```sh
openspec init --scope project --tools claude
```

It checks the expected OpenSpec and GSD skills, preserves existing content, creates the additional directories, and installs `CLAUDE.md` from the plugin template. It then asks, one kind at a time, whether the product already has architecture decision records and system requirements, and copies the documents you name into `docs/adr/` and `docs/system/`. Each of these directories gets an `IMPORTED.md` that records the origin of every file as `repository@commit:path` with its SHA-256. An imported document is an input; copying it does not change its status. A restart may be required before newly installed skills are visible. Store registration is optional and is not needed merely to work from `product-spec`.

Illustrative outcomes, not actual execution logs:

- Fresh init: reports dependency and skill status, initializes OpenSpec, creates missing folders and `CLAUDE.md`, records the answer about existing documents.
- Re-init: reports existing content and makes no changes when the setup is already complete; a recorded answer is not asked again.
- Missing dependency: reports the missing or incompatible item and proposes an installation or repair; waits for approval before changing dependency installations.
- Existing custom `CLAUDE.md`: shows an additive merge or managed-block diff and preserves user-authored content.
- Name conflict during import: copies nothing and asks which file to keep.

## Bootstrap the baseline of an existing product

For a product that already has code, start Claude Code in the product directory and invoke:

```text
/spech:bootstrap microservice_1
```

or, in one step with the initialization:

```text
/spech:init product-spec --bootstrap microservice_1
```

The skill:

1. makes sure the specification repository is initialized (it follows `/spech:init` when it is not);
2. registers the source repository and records its branch, HEAD commit and working-tree state;
3. indexes it with the GSD skill `gsd-map-codebase`;
4. asks about ADRs and system requirements that the repository brings, and imports them;
5. starts the GSD work — `gsd-new-project` for the first repository, `gsd-new-milestone` for a repository added later — with a fixed pipeline;
6. checks the roadmap that GSD wrote against the pipeline before any phase is planned.

### The pipeline

Three stages, eight phases, five owner gates. Each stage references only the one before it.

| Stage | Phases | Written in the specification repository | References |
| --- | --- | --- | --- |
| A. Evidence | 1 Workspace & Governance (G0) · 2 System Discovery (G1) · 3 Behavior Reconstruction | `bootstrap/`, `docs/` | source code as `repository@SHA:path:lines` |
| B. OpenSpec baseline | 4 Draft OpenSpec Baseline · 5 Human Baseline Review & Approval (G2) | `openspec/`, the OpenSpec store | `bootstrap/` |
| C. User Stories and UAT | 6 User Story Distillation · 7 UAT Design (G3) · 8 Traceability & Quality Audit (G4) | `user-stories/`, `uat/` | `openspec/` |

The pipeline is data: `templates/bootstrap/pipeline.json` holds the phases, their 47 requirement IDs, outputs and gates. The mission given to GSD is rendered from it, and `spech verify-roadmap` compares the roadmap GSD wrote with it. The specification repository is registered as an OpenSpec store at the start of stage B, because from then on the CLI validates it from the product directory.

Principles that the mission and the workspace rules enforce:

- Source repositories are read-only. `spech verify-sources` proves it after every phase.
- Behavior found in code is a candidate. It becomes a requirement only by the owner's explicit decision.
- The agent never approves on the owner's behalf; gates are closed only by the owner.
- A formal check (`openspec validate`, GSD verification) is not business acceptance.

A bootstrap is long: expect many sessions. Its state is in `.planning/` and in the specification repository, not in the conversation.

## Prepare a change for development

Inside `product-spec`, use the OpenSpec 2.1 skills:

```text
/openspec-explore
/openspec-propose add-mfa
/spech:derive add-mfa
```

Derivation takes place before human approval. It produces:

```text
openspec/changes/add-mfa/
├── proposal.md
├── design.md
├── specs/
│   └── authentication/spec.md
├── PRD.md
├── user-stories/
│   └── US-001.md
├── uats/
│   ├── UAT-001.md
│   └── UAT-002.md
└── tasks.md
```

The three derived artifacts are generated independently from OpenSpec baseline plus delta, then cross-linked. Coverage is checked scenario by scenario and reported as counts. When the repository has a product-level catalogue, the PRD lists the existing stories and acceptance cases that the change affects: they are the regression scope and the documents to update after acceptance. The existing native `tasks.md` remains the implementation plan and gains a compact development context and a final UAT group. No separate GSD input file is required.

Review the PRD and UAT to validate the intended behavior. If there is a requirements error, revise the OpenSpec change (for example using `/openspec-update-change`) and re-run derivation. Approve the complete package explicitly before development.

### Use with GSD Core

Start GSD in the relevant **code repository**. Provide the approved `tasks.md` path as the development input, for example:

```text
../product-spec/openspec/changes/add-mfa/tasks.md
```

Use the installed GSD Core `/gsd-new-project` or `/gsd-new-milestone` workflow, explicitly asking it to read the input and all linked authoritative documents. The documented GSD new-project workflow supports `--auto @file.md` in versions exposing that option; confirm it in the installed version before using it. Do not assume the same flag exists for new-milestone.

The PRD is the first substantive reading, OpenSpec remains authoritative, and UAT is a required planning input and final verification phase. User Stories clarify behavior when needed. GSD owns phase planning, code and tests. The completion gate requires actual acceptance evidence, not merely a generated plan.

After human acceptance, synchronize the approved specification delta and archive the change using OpenSpec's supported sync/archive workflow; update the product-level derived artifacts separately.

## The helper

`bin/spech` is on the `PATH` of the Bash tool while the plugin is enabled, and can be run by hand as `python3 bin/spech`. `/spech:init` and `/spech:bootstrap` use it for the steps that have to be exact and repeatable; `/spech:derive` does not use it.

| Command | Purpose |
| --- | --- |
| `spech preflight [--json]` | Report Git, Node.js, OpenSpec CLI and GSD Core as installed, missing, incompatible or unverified. Writes nothing. |
| `spech check-spec [path] [--json]` | Report the state of a specification repository and what initialization still has to do. Writes nothing. |
| `spech find-docs <path>` | List directories that look like ADRs or system requirements. |
| `spech import-docs --kind adr\|system <paths> \| --none \| --later` | Copy documents into the specification repository and record their origin, or record the answer. |
| `spech workspace [--spec P] [--language L] [--store-id ID]` | Record the bootstrap workspace in `.spech/config.json`. |
| `spech workspace-git` | Make the product directory a Git repository with an allowlist `.gitignore`. |
| `spech add-source <path> [--name N]` | Register a source repository and snapshot its HEAD and status. |
| `spech verify-sources [--update]` | Compare every source repository with its snapshot (`RESULT: MATCH`). |
| `spech store [--dry-run] [--force]` | Register the specification repository as an OpenSpec store, verify it, save the transcript. |
| `spech render mission\|milestone\|rules` | Render the GSD mission, the milestone context, the workspace rules. |
| `spech verify-roadmap [--mode milestone]` | Check the GSD roadmap against the pipeline (`RESULT: CONFORMS`). |
| `spech status [--json]` | What is done and what is next. |

## Tests

```sh
python3 -B tests/test_spech.py
claude plugin validate .
```

The tests cover the helper and the consistency of the package (manifests, skill front matter, helper commands and files that the skills name). They use a stub of the OpenSpec CLI and temporary Git repositories; the real CLI is never called.

## Smoke-test checklist

Before using on real changes, test in a disposable repository:

- Confirm all three plugin skills are visible under the `spech` namespace. Check dependency versions and actual skill discovery, including the GSD skills in the form that is installed.
- Initialize a fresh repository and run init again. Confirm the second run does not overwrite files, that an existing `CLAUDE.md` is preserved, and that the answer about existing documents is not asked twice.
- Import a small ADR directory. Confirm `IMPORTED.md` names the right commit and that secret-like files are skipped.
- Bootstrap a small disposable source repository from a product directory. Confirm the source repository is unchanged (`spech verify-sources`), that `gsd-map-codebase` accepts the path, that `spech verify-roadmap` reports `CONFORMS` for the roadmap GSD wrote, and that `spech store` registers the store with the installed OpenSpec version.
- Create a small valid OpenSpec change, derive the artifacts before approval, and verify source links and coverage.
- Confirm the original `tasks.md` tasks and checkboxes remain, the final UAT section is present once, and a second derivation does not duplicate it.
- Validate the extended native change with the installed OpenSpec CLI. Test the normal sync/archive workflow only on a disposable accepted change.
- In a sibling code repository, confirm GSD can resolve the external `tasks.md`, PRD, specs and UAT links at the approved revision. Check that UAT is included in planning and final verification. Test that failed/blocked acceptance scenarios prevent the intended completion decision.

## Verification status

Verified:

- `bin/spech` and the package consistency: `tests/test_spech.py`.
- The plugin and marketplace manifests: `claude plugin validate`.
- The store commands of `spech store`, the delta rules quoted in `/spech:derive` and the `openspec init` flags were checked against the command definitions of the OpenSpec 2.1.0 package.
- The bootstrap pipeline (phases, requirement categories, gates, rules) is the one a complete bootstrap of a multi-repository product was run with. That run used an earlier GSD Core release and an earlier OpenSpec release than the ones targeted here.

Not verified yet:

- None of the three skills has been executed end to end in a live Claude Code session in this form.
- Installation from the marketplace, and GSD Core as a plugin dependency, have not been tried.
- `spech store` was run only against the stub, never against a real OpenSpec CLI.
- `gsd-map-codebase --paths` on a repository linked under `sources/` (a repository outside the product directory).
- Actual GSD task import, cross-repository access, and enforcement of acceptance gates.

Not included:

- Checkers and generators for the individual bootstrap artifacts (evidence records, draft specs, story cards, UAT cases, traceability matrix). Each bootstrap run writes its own for its product; the mission describes the fields they have to check.

## Official documentation

- [OpenSpec 2.1.0 release](https://github.com/Fission-AI/OpenSpec/releases/tag/v2.1.0)
- [OpenSpec setup](https://openspec.dev/docs/setup)
- [OpenSpec skills](https://openspec.dev/docs/skills)
- [OpenSpec CLI](https://openspec.dev/docs/cli)
- [GSD Core](https://github.com/open-gsd/gsd-core)
- [GSD Core installation](https://github.com/open-gsd/gsd-core/blob/next/docs/how-to/install-on-your-runtime.md)
- [GSD Core commands](https://github.com/open-gsd/gsd-core/blob/next/docs/COMMANDS.md)
- [Claude Code plugins](https://code.claude.com/docs/en/plugins)
- [Claude Code manifest reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude Code plugin dependencies](https://code.claude.com/docs/en/plugin-dependencies)

The GSD links describe the upstream documentation and may differ from an installed release. Verify commands against that release before execution.
