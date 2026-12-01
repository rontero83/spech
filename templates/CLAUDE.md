<!-- SPECH:BEGIN -->
# Product Specification Repository

This repository contains the product's specifications, not its application code. OpenSpec manages normative requirements and their changes. Spec Harness prepares human-readable development and acceptance artifacts. GSD Core manages software development in separate code repositories.

## Repository structure

```text
product-spec/
├── CLAUDE.md
├── .planning/                  # GSD project of the baseline bootstrap, when one was run
├── .spech/                     # State of the baseline bootstrap, when one was run
├── bootstrap/                  # Initial discovery and baseline inputs
├── docs/adr/                   # Architecture decision records
├── docs/system/                # System requirements, architecture documents and system maps
├── user-stories/               # Current product-level user behavior references
├── uat/                        # Current product-level acceptance specifications
└── openspec/
    ├── config.yaml
    ├── specs/                  # Normative baseline specifications
    └── changes/
        ├── <change-id>/
        │   ├── proposal.md
        │   ├── design.md       # When applicable
        │   ├── specs/
        │   │   └── <capability>/spec.md
        │   ├── tasks.md        # Native OpenSpec plan; not the development input
        │   └── gsd/            # Development package, written by /spech:derive
        │       ├── project.md  # Defines the GSD project; links the documents below
        │       ├── PRD.md
        │       ├── user-stories/
        │       └── uats/
        └── archive/
```

The root `uat/` contains product-level acceptance specifications; change-local `gsd/uats/` contains the proposed acceptance scenarios for a particular change. `bootstrap/` contains initial discovery, reverse-engineering and baseline preparation material; it is not a competing normative source after the baseline is established.

Files listed in `docs/adr/IMPORTED.md` and `docs/system/IMPORTED.md` were copied in as inputs by `/spech:init` or `/spech:bootstrap`. An imported ADR is not accepted, and an imported requirement is not normative, merely because it was copied. Do not edit or overwrite imported files.

The parent product directory may contain sibling Git repositories such as `microservice_1/`, `microservice_2/`, `frontend/`, and `db_migrations/`. Each is developed independently. Do not assume a monorepo or a fixed component list.

## Baseline of an existing product

For a product that already has code, the baseline is reconstructed by `/spech:bootstrap`. It runs strictly inside this repository as a GSD Core project: its planning state is `.planning/`, its own state is `.spech/`, and it writes nowhere else. The source repositories are only read; each of them must first be mapped with `gsd-map-codebase`, run in that repository. The bootstrap fills `bootstrap/` with evidence taken from the source repositories, then `openspec/specs/` with the requirements that the owner approved, then the product-level `user-stories/` and `uat/`.

A baseline produced this way carries stable identifiers: requirement headers start with `REQ-<DOMAIN>-NNN`, scenario headers with `SC-<DOMAIN>-NNN-NN`, product-level stories are `US-<DOMAIN>-NNN` and acceptance cases `UAT-<DOMAIN>-NNN`. A change keeps these identifiers and continues their numbering; a number is never reused.

## Requirements authority

- **OpenSpec baseline + delta:** authoritative functional and non-functional requirements. The delta changes only the requirements it addresses.
- **Approved ADRs:** authoritative architectural constraints. `design.md` describes the technical approach within these constraints; `proposal.md` states the objective and scope of the proposed change.
- **gsd/ — Development Package:** derived by `/spech:derive` from the delta specifications of the change. It is what development reads, and it is sufficient without the other artifacts of the change. It never overrides OpenSpec.
- **gsd/PRD.md — Development Specification:** exactly one per change; the first substantive reading for humans and development agents. It states every requirement of the change in full, with source references.
- **User Stories — User Behavior Reference:** supporting user behavior context. They do not define independent functionality.
- **UAT — Acceptance Specification:** mandatory acceptance criteria, defined before development and executed during final verification. UAT may reference User Stories, but must derive from OpenSpec.
- **gsd/project.md — Development Input:** defines the GSD project of the change. It links the PRD, the UAT scenarios and the User Stories, and carries the rules of development and the mandatory final UAT gate.
- **tasks.md:** the native OpenSpec task list. GSD Core plans its own work; `tasks.md` is not the development input and `/spech:derive` does not modify it.

Report contradictions and missing requirements. Do not guess or use a derived document to override OpenSpec or ADRs. Correct the source change before regenerating affected derived artifacts.

## Workflow

1. Use the OpenSpec skills `/openspec-explore` and `/openspec-propose` (OpenSpec 2.1.0 profile) to formulate a change. To revise it, use `/openspec-update-change` where that skill is installed; otherwise edit the change artifacts directly and validate the change.
2. Run `/spech:derive <change-id>` to produce the `gsd/` package of the change: PRD, User Stories and UAT derived independently from the same source snapshot, cross-linked and validated, and `project.md` that defines the GSD project.
3. Request human review of the derived artifacts and source change. Revise the OpenSpec change and regenerate when needed. Do not start development before explicit approval of the package.
4. In the selected code repository, provide the approved `gsd/project.md` to the installed GSD Core new-project or new-milestone workflow. Read the PRD first and review the applicable UAT before planning. GSD owns planning, implementation and test execution; do not modify code from this repository.
5. Execute applicable UAT at the final verification stage. Record evidence and `PASS`, `FAIL` or `BLOCKED`; correct and retest failures. Distinguish component verification from final cross-component acceptance. Do not close the entire change while mandatory UAT remain failed or blocked.
6. After explicit human acceptance, reconcile native task completion with evidence, synchronize the approved delta and archive the change using the supported OpenSpec workflow. Review the sync/archive result and update affected product-level `user-stories/` and `uat/` to reflect the accepted baseline. OpenSpec does not automatically maintain these derived directories.

## Repository and execution rules

- Keep `product-spec` as the single specification repository. Resolve links relative to their containing documents and make the approved revision accessible from code repositories.
- Do not rely on this `CLAUDE.md` being loaded automatically in sibling code repositories. Carry the development instructions and acceptance gate in `gsd/project.md`.
- Do not use `/openspec-apply-change` to implement application code here. Applying implementation tasks is not the same as synchronizing baseline specifications.
- Do not start GSD development workflows here, create unapproved changes, or archive an unaccepted change. The only GSD project of this repository is the baseline bootstrap (`.planning/`).
- OpenSpec and GSD Core are prerequisites that the user installs. If their skills are not available, stop and report it; do not imitate a missing workflow.
- Preserve existing tasks, manual edits, checkboxes and evidence. Never mark work complete without verification.
- Use `/spech:init` to check dependencies and initialize or verify the structure. OpenSpec store registration is optional and not an integration requirement for GSD; `/spech:bootstrap` registers this repository as a store so that other directories can address it.
<!-- SPECH:END -->
