# Spec Harness (spech)

An English-language Claude Code plugin for specification engineering with OpenSpec and GSD Core. It keeps normative requirements in a dedicated `product-spec` repository, reconstructs the baseline of an existing product from its source code, and prepares approved development inputs for GSD in separate application repositories.

## Components

```text
spech/
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json       # lets Claude Code install spech from this repository
├── skills/
│   ├── init/SKILL.md
│   ├── bootstrap/SKILL.md
│   └── derive/SKILL.md
├── bin/spech                  # helper for the mechanical steps of init and bootstrap
├── templates/
│   ├── CLAUDE.md
│   ├── project.md             # definition of the GSD project of a change
│   ├── prd.md
│   ├── user-story.md
│   ├── uat.md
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
| `/spech:bootstrap <source-repo-path>` | Reconstruct the baseline of an existing product from a source repository as a GSD Core project with a fixed pipeline: evidence, then an OpenSpec baseline, then product-level User Stories and UAT. Runs strictly inside the specification repository and requires a GSD codebase map in every source repository. Runs `/spech:init` first when the specification repository is not initialized. |
| `/spech:derive <change-id>` | Derive the development package of an OpenSpec change from its delta specifications: a separate `gsd/` directory with one PRD, User Stories, UAT scenarios, and `project.md`, which defines the GSD project and links them. |

## Prerequisites and installation

The target OpenSpec profile is **2.1.0**, with Node.js 22.20.0 or newer for the npm-based installation. Git and network access are required for OpenSpec skill setup. GSD Core is the skill-based `open-gsd/gsd-core` project, not GSD2 or GSD Pi. Claude Code is the target runtime for this plugin. The helper `bin/spech` needs Python 3.9 or newer and nothing beyond the standard library.

OpenSpec and GSD Core are prerequisites that you install yourself. The plugin does not bundle them, does not declare them as plugin dependencies and never installs them:

```sh
npm install -g @fission-ai/openspec@2.1.0
npx @opengsd/gsd-core@latest --claude --global
```

The GSD example uses the published release at installation time; select and pin a specific GSD version for reproducible environments. The GSD runtime installer writes skills and other integration files; an npm package alone is insufficient. Review installation scope and changes before proceeding. A local GSD installation belongs in the repository that uses it. The OpenSpec skills are installed per specification repository by `/spech:init` (`openspec init --scope project --tools claude`).

Each skill of this plugin requires only what it calls itself:

| Skill | Requires |
| --- | --- |
| `/spech:init` | The OpenSpec CLI and the GSD Core skills. After initialization it checks the OpenSpec skills `openspec-propose`, `openspec-sync-specs` and `openspec-archive-change`. |
| `/spech:bootstrap` | The OpenSpec CLI, the GSD Core skills, an initialized specification repository. |
| `/spech:derive` | The OpenSpec CLI. No OpenSpec skill and no GSD skill. |

Other OpenSpec skills, such as `openspec-explore` and `openspec-update-change`, are optional. Which of them exist depends on the OpenSpec release and profile that generated the setup; `openspec update` in the specification repository regenerates the skills of the current profile. Their absence is reported as a note and stops nothing.

When a required tool or skill is missing, the skill stops with a message of this form and changes nothing:

```text
ERROR: required tools or skills are not available.
- OpenSpec CLI: not installed. Install it: npm install -g @fission-ai/openspec@2.1.0
- GSD Core skills: gsd-new-project, gsd-new-milestone. Install GSD Core: npx @opengsd/gsd-core@latest --claude --global, then restart Claude Code.
```

Install the plugin from this repository, which is its own Claude Code plugin marketplace:

```text
/plugin marketplace add rontero83/spech
/plugin install spech@spech
```

or load it directly for local testing:

```sh
cd /path/to/product/product-spec
claude --plugin-dir /absolute/path/to/spech
```

In Claude Code, verify that `/spech:init`, `/spech:bootstrap` and `/spech:derive` are visible. Run slash skills in the Claude Code session, not in the shell.

## Directory layout

```text
<product directory>/
├── product-spec/                # the specification repository: its own Git; all spech skills run here
│   ├── CLAUDE.md
│   ├── .planning/               # GSD project of the baseline bootstrap, when one was run
│   ├── .spech/                  # state of the baseline bootstrap, when one was run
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
│   └── .planning/codebase/      # its GSD codebase map, made in that repository
└── frontend/
```

All three skills run in a session started at the root of `product-spec`. The specification repository is closed: everything the skills write, including the GSD state of the bootstrap, stays inside it. Source repositories are only read.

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
- Missing prerequisite: prints the error with the command to run and stops; it does not install anything.
- Existing custom `CLAUDE.md`: shows an additive merge or managed-block diff and preserves user-authored content.
- Name conflict during import: copies nothing and asks which file to keep.

## Bootstrap the baseline of an existing product

The bootstrap needs a GSD codebase map in every source repository. Make it first, in a session of that repository:

```sh
cd /path/to/product/microservice_1
claude
```

```text
/gsd-map-codebase
```

Then start Claude Code at the root of `product-spec` and invoke:

```text
/spech:bootstrap ../microservice_1
```

or, in one step with the initialization:

```text
/spech:init --bootstrap ../microservice_1
```

The skill:

1. checks that it runs at the root of the specification repository, and that GSD Core and the OpenSpec CLI are available;
2. checks that every source repository has `.planning/` and `.planning/codebase/`; if one has not, it stops and tells you to go to that repository and run `/gsd-map-codebase` there — it never maps the code itself;
3. makes sure the specification repository is initialized (it follows `/spech:init` when it is not);
4. registers the source repository and records its branch, HEAD commit and working-tree state;
5. asks about ADRs and system requirements that the repository brings, and imports them;
6. starts the GSD work — `gsd-new-project` for the first repository, `gsd-new-milestone` for a repository added later — with a fixed pipeline;
7. checks the roadmap that GSD wrote against the pipeline before any phase is planned.

If Claude Code cannot read a source repository because it lies outside the working directory, add it to the session with `/add-dir <path>`.

### The pipeline

Three stages, eight phases, five owner gates. Each stage references only the one before it.

| Stage | Phases | Written in the specification repository | References |
| --- | --- | --- | --- |
| A. Evidence | 1 Workspace & Governance (G0) · 2 System Discovery (G1) · 3 Behavior Reconstruction | `bootstrap/`, `docs/` | source code as `repository@SHA:path:lines` |
| B. OpenSpec baseline | 4 Draft OpenSpec Baseline · 5 Human Baseline Review & Approval (G2) | `openspec/`, the OpenSpec store | `bootstrap/` |
| C. User Stories and UAT | 6 User Story Distillation · 7 UAT Design (G3) · 8 Traceability & Quality Audit (G4) | `user-stories/`, `uat/` | `openspec/` |

The pipeline is data: `templates/bootstrap/pipeline.json` holds the phases, their 47 requirement IDs, outputs and gates. The mission given to GSD is rendered from it, and `spech verify-roadmap` compares the roadmap GSD wrote with it. The specification repository is registered as an OpenSpec store at the start of stage B, so that other directories can address it.

Principles that the mission and the bootstrap rules enforce:

- Source repositories are read-only. `spech verify-sources` proves it after every phase.
- A codebase map is navigation, never evidence. Evidence is a commit, a path and a line range.
- Behavior found in code is a candidate. It becomes a requirement only by the owner's explicit decision.
- The agent never approves on the owner's behalf; gates are closed only by the owner.
- A formal check (`openspec validate`, GSD verification) is not business acceptance.

A bootstrap is long: expect many sessions. Its state is in the specification repository, not in the conversation.

## Prepare a change for development

Inside `product-spec`, use the OpenSpec 2.1 skills:

```text
/openspec-explore
/openspec-propose add-mfa
/spech:derive add-mfa
```

Derivation takes place before human approval. An OpenSpec change is written for specification work, and much of it is not needed to develop the change. The skill distills it into a separate directory, `gsd/`, and touches nothing else in the change:

```text
openspec/changes/add-mfa/
├── proposal.md                  # OpenSpec artifacts: not modified
├── design.md
├── tasks.md
├── specs/
│   └── authentication/spec.md   # delta specifications: the requirements source
└── gsd/                         # written by /spech:derive
    ├── project.md               # defines the GSD project; links the documents below
    ├── PRD.md
    ├── user-stories/
    │   └── US-001.md
    └── uats/
        ├── UAT-001.md
        └── UAT-002.md
```

The requirements source is the delta specifications of the change, applied to the baseline. The PRD, the User Stories and the UAT scenarios are generated independently from that snapshot, then cross-linked. The package is meant to be sufficient and lean: the PRD states every requirement of the change in full, so that development does not have to open the proposal, the design, the task list or the delta files, and nothing is carried over that development and acceptance do not need. Coverage is checked scenario by scenario and reported as counts. When the repository has a product-level catalogue, the PRD lists the existing stories and acceptance cases that the change affects: they are the regression scope and the documents to update after acceptance.

`project.md` is written last. It defines the GSD project: what is being built, the documents and their reading order, the target repositories and dependencies, the rules of development, and the definition of done with the mandatory final UAT. The native `tasks.md` is not the development input and is not modified: GSD Core plans its own work.

Review the PRD and UAT to validate the intended behavior. If there is a requirements error, revise the OpenSpec change (for example with `/openspec-update-change`, where that skill is installed, or by editing the change artifacts) and re-run derivation. Approve the complete package explicitly before development.

### Use with GSD Core

Start GSD in the relevant **code repository**. Provide the approved `project.md` path as the development input, for example:

```text
../product-spec/openspec/changes/add-mfa/gsd/project.md
```

Use the installed GSD Core `/gsd-new-project` or `/gsd-new-milestone` workflow, explicitly asking it to read the input and the documents it links: the PRD, the UAT scenarios and the User Stories. The documented GSD new-project workflow supports `--auto @file.md` in versions exposing that option; confirm it in the installed version before using it. Do not assume the same flag exists for new-milestone.

`project.md` is the entry point, the PRD is the first substantive reading and the source of the project requirements, OpenSpec remains authoritative, and UAT is a required planning input and final verification phase. User Stories clarify behavior when needed. GSD owns phase planning, code and tests. The completion gate requires actual acceptance evidence, not merely a generated plan.

After human acceptance, synchronize the approved specification delta and archive the change using OpenSpec's supported sync/archive workflow; update the product-level derived artifacts separately.

## The helper

`bin/spech` is on the `PATH` of the Bash tool while the plugin is enabled, and can be run by hand as `python3 bin/spech`. `/spech:init` and `/spech:bootstrap` use it for the steps that have to be exact and repeatable; `/spech:derive` does not use it. Commands work on the specification repository in the current directory.

| Command | Purpose |
| --- | --- |
| `spech preflight [--json]` | Report Git, Node.js, the OpenSpec CLI, GSD Core and their skills as installed, missing, incompatible or unverified. Writes nothing. |
| `spech check-spec [path] [--json]` | Report the state of a specification repository and what initialization still has to do. Writes nothing. |
| `spech find-docs <path>` | List directories that look like ADRs or system requirements. |
| `spech import-docs --kind adr\|system <paths> \| --none \| --later` | Copy documents into the specification repository and record their origin, or record the answer. |
| `spech check-map <path>...` | Check that every source repository has `.planning/codebase/`; tell where to run `gsd-map-codebase` when one has not. Writes nothing. |
| `spech workspace [--language L] [--store-id ID]` | Record the bootstrap in `.spech/config.json`. Refuses to run anywhere but at the root of an initialized specification repository. |
| `spech add-source <path> [--name N]` | Register a mapped source repository and snapshot its HEAD and status. |
| `spech verify-sources [--update]` | Compare every source repository with its snapshot (`RESULT: MATCH`). |
| `spech store [--dry-run] [--force]` | Register the specification repository as an OpenSpec store, verify it, save the transcript. |
| `spech render mission\|milestone\|rules` | Render the GSD mission, the milestone context, the bootstrap rules. |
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

- Confirm all three plugin skills are visible under the `spech` namespace. Check dependency versions and actual skill discovery.
- Remove a prerequisite on purpose (for example hide the GSD skills) and confirm that each skill prints the `ERROR: required tools or skills are not available.` message and changes nothing.
- Initialize a fresh repository and run init again. Confirm the second run does not overwrite files, that an existing `CLAUDE.md` is preserved, and that the answer about existing documents is not asked twice.
- Import a small ADR directory. Confirm `IMPORTED.md` names the right commit and that secret-like files are skipped.
- Run the bootstrap against a small source repository that has no codebase map. Confirm it stops and names the repository to map. Map it with `/gsd-map-codebase` in that repository and run the bootstrap again.
- Start the bootstrap one directory above `product-spec` and in a subdirectory of it. Confirm it refuses both.
- Let the bootstrap start. Confirm the source repository is unchanged (`spech verify-sources`), that nothing was written outside `product-spec`, that `spech verify-roadmap` reports `CONFORMS` for the roadmap GSD wrote, and that `spech store` registers the store with the installed OpenSpec version.
- Create a small valid OpenSpec change, derive the package before approval, and verify source links and coverage.
- Confirm that everything was written into `gsd/`, that `proposal.md`, `design.md`, `tasks.md` and the delta files are unchanged, and that a second derivation does not duplicate anything.
- Read `gsd/` alone and confirm it is enough to know what to build and how it is accepted.
- Validate the change with the `gsd/` directory in it, using the installed OpenSpec CLI. Test the normal sync/archive workflow only on a disposable accepted change, and confirm `gsd/` moves with the change.
- In a sibling code repository, confirm GSD can resolve the external `project.md` and the PRD, UAT and User Story links at the approved revision. Check that UAT is included in planning and final verification. Test that failed/blocked acceptance scenarios prevent the intended completion decision.

## Verification status

Verified:

- `bin/spech` and the package consistency: `tests/test_spech.py`.
- The plugin and marketplace manifests: `claude plugin validate`.
- The store commands of `spech store`, the delta rules quoted in `/spech:derive`, the default skill set and the `openspec init` flags were checked against the command definitions of the OpenSpec 2.1.0 package.
- The bootstrap pipeline (phases, requirement categories, gates, rules) is the one a complete bootstrap of a multi-repository product was run with. That run used earlier GSD Core and OpenSpec releases, kept its GSD state one directory above the specification repository, and mapped the code from there.

Not verified yet:

- None of the three skills has been executed end to end in a live Claude Code session in this form. The first live start of `/spech:derive` stopped at its prerequisites because the skill demanded OpenSpec skills it never calls, one of which the repository did not have; version 0.2.1 removes that demand. The run after the fix is still to be made.
- A bootstrap whose GSD project lives inside the specification repository, with source repositories outside the working directory.
- `spech store` was run only against the stub, never against a real OpenSpec CLI.
- Whether GSD Core builds its project from `gsd/project.md` as intended, cross-repository access, and enforcement of acceptance gates.
- That the installed OpenSpec CLI validates, synchronizes and archives a change that has a `gsd/` directory.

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

The GSD links describe the upstream documentation and may differ from an installed release. Verify commands against that release before execution.
