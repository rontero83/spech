# Spec Harness (spech)

An English-language Claude Code plugin for specification engineering with OpenSpec and GSD Core. It keeps normative requirements in a dedicated `product-spec` repository and prepares approved development inputs for GSD in separate application repositories.

## Components

```text
spech/
├── .claude-plugin/plugin.json
├── skills/
│   ├── init/SKILL.md
│   └── derive/SKILL.md
├── templates/
│   ├── CLAUDE.md
│   ├── prd.md
│   ├── user-story.md
│   ├── uat.md
│   └── tasks.md
└── README.md
```

| Skill | Responsibility |
| --- | --- |
| `/spech:init` | Check OpenSpec and GSD Core installations and skill availability; initialize the specification repository and install repository instructions. |
| `/spech:derive <change-id>` | Derive one PRD, User Stories and UAT scenarios from an OpenSpec change; extend its existing `tasks.md` for GSD development and final acceptance. |

## Prerequisites and installation

The target OpenSpec profile is **2.1.0**, with Node.js 22.20.0 or newer for the npm-based installation. Git and network access are required for OpenSpec skill setup. GSD Core is the skill-based `open-gsd/gsd-core` project, not GSD2 or GSD Pi. Claude Code is the target runtime for this plugin.

If missing, install the required dependencies yourself or approve the installation steps proposed by `/spech:init`:

```sh
npm install -g @fission-ai/openspec@2.1.0
npx @opengsd/gsd-core@latest --claude --global
```

The GSD example uses the published release at installation time; select and pin a specific GSD version for reproducible environments. The GSD runtime installer writes skills and other integration files; an npm package alone is insufficient. Review installation scope and changes before proceeding. A local GSD installation belongs in the code repository that uses it.

Extract the plugin directory, then load it directly for local testing:

```sh
cd /path/to/product/product-spec
claude --plugin-dir /absolute/path/to/spech
```

In Claude Code, verify that `/spech:init` and `/spech:derive` are visible. Run slash skills in the Claude Code session, not in the shell. For persistent distribution, publish through a Claude Code plugin marketplace; this package does not assume an npm publication or a marketplace already exists.

## Initialize a specification repository

From the intended `product-spec` Git repository, invoke:

```text
/spech:init
```

For a fresh setup, the skill uses the supported project-scoped initialization command:

```sh
openspec init --scope project --tools claude
```

It checks the expected OpenSpec and GSD skills, preserves existing content, creates the additional directories, and installs `CLAUDE.md` from the plugin template. A restart may be required before newly installed skills are visible. Store registration is optional and is not needed merely to work from `product-spec`.

An initialized repository has this layout (empty directories may not yet be tracked by Git):

```text
product-spec/
├── CLAUDE.md
├── bootstrap/
├── docs/adr/
├── user-stories/
├── uat/
└── openspec/
    ├── config.yaml
    ├── specs/
    └── changes/
        └── archive/
```

Illustrative outcomes, not actual execution logs:

- Fresh init: reports dependency and skill status, initializes OpenSpec, creates missing folders and `CLAUDE.md`.
- Re-init: reports existing content and makes no changes when the setup is already complete.
- Missing dependency: reports the missing or incompatible item and proposes an installation or repair; waits for approval before changing dependency installations.
- Existing custom `CLAUDE.md`: shows an additive merge or managed-block diff and preserves user-authored content.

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

The three derived artifacts are generated independently from OpenSpec baseline plus delta, then cross-linked. The existing native `tasks.md` remains the implementation plan and gains a compact development context and a final UAT group. No separate GSD input file is required.

Review the PRD and UAT to validate the intended behavior. If there is a requirements error, revise the OpenSpec change (for example using `/openspec-update-change`) and re-run derivation. Approve the complete package explicitly before development.

### Use with GSD Core

Start GSD in the relevant **code repository**. Provide the approved `tasks.md` path as the development input, for example:

```text
../product-spec/openspec/changes/add-mfa/tasks.md
```

Use the installed GSD Core `/gsd-new-project` or `/gsd-new-milestone` workflow, explicitly asking it to read the input and all linked authoritative documents. The documented GSD new-project workflow supports `--auto @file.md` in versions exposing that option; confirm it in the installed version before using it. Do not assume the same flag exists for new-milestone.

The PRD is the first substantive reading, OpenSpec remains authoritative, and UAT is a required planning input and final verification phase. User Stories clarify behavior when needed. GSD owns phase planning, code and tests. The completion gate requires actual acceptance evidence, not merely a generated plan.

After human acceptance, synchronize the approved specification delta and archive the change using OpenSpec's supported sync/archive workflow; update the product-level derived artifacts separately.

## Smoke-test checklist

Before using on real changes, test in a disposable repository:

- Confirm both plugin skills are visible under the `spech` namespace. Check dependency versions and actual skill discovery.
- Initialize a fresh repository and run init again. Confirm the second run does not overwrite files, and that an existing `CLAUDE.md` is preserved.
- Create a small valid OpenSpec change, derive the artifacts before approval, and verify source links and coverage.
- Confirm the original `tasks.md` tasks and checkboxes remain, the final UAT section is present once, and a second derivation does not duplicate it.
- Validate the extended native change with the installed OpenSpec CLI. Test the normal sync/archive workflow only on a disposable accepted change.
- In a sibling code repository, confirm GSD can resolve the external `tasks.md`, PRD, specs and UAT links at the approved revision. Check that UAT is included in planning and final verification. Test that failed/blocked acceptance scenarios prevent the intended completion decision.

## English port notes

This package is based on the Russian-language Spec Harness research report and the previously agreed requirements. All plugin instructions, templates and examples have been rendered in English. The source report was a document, not an existing executable plugin directory. The following corrections and packaging decisions were made explicitly:

- Use `init` and `derive` as skill names beneath the `spech` plugin namespace, with valid YAML front matter and executable Markdown instructions. Use the conventional plugin layout instead of redundant empty component declarations. Remove placeholder author details and leave license selection to the repository owner.
- Target OpenSpec 2.1.0 rather than asserting that every later version is compatible. Check actual skill availability, not only installed packages. Do not use force initialization or deletion to merge instructions.
- Correct the source report's contradictory approval sequence: derivation precedes human approval, and all three artifacts derive independently from OpenSpec, not from each other. Do not assume native REQ IDs or impose an arbitrary number of UAT cases.
- Supply `tasks.md`, not PRD alone, to GSD. Keep the existing native tasks, add an explicit acceptance gate, preserve manual edits, and distinguish local from cross-component verification. These are project conventions, not built-in enforcement guarantees.

The plugin is a declarative instruction package, not a new CLI or an automatic integration. Runtime installation, actual GSD task import, cross-repository access, and enforcement of acceptance gates have not been tested in Claude Code. Review and execute the smoke-test checklist before relying on them. Existing project-specific generators for User Stories and UAT were not supplied; this package provides English generation instructions and templates, not a port of those unavailable implementations.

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
