---
name: derive
description: Derive the development package of an OpenSpec change for GSD Core. From the delta specifications of the change, write a separate gsd/ directory with one PRD, user stories, UAT scenarios, and a project.md that defines the GSD project and links them. Check scenario-level coverage and the impact on the product-level stories and acceptance catalogue, before human approval.
disable-model-invocation: true
argument-hint: "<change-id>"
---

# Derive the Development Package of a Change

## Purpose

An OpenSpec change is written for specification work. Its proposal, design, task list and delta format carry much that development does not need. This skill distills the change into a compact package for GSD Core development and for human review, in a directory of its own:

```text
openspec/changes/<change-id>/
├── proposal.md                  # OpenSpec artifact: read, never modified
├── design.md                    # OpenSpec artifact: read, never modified
├── tasks.md                     # OpenSpec artifact: not an input, never modified
├── specs/
│   └── <capability>/spec.md     # delta specifications: the requirements source
└── gsd/                         # written by this skill
    ├── project.md               # defines the GSD project and links the documents below
    ├── PRD.md                   # development specification
    ├── user-stories/US-*.md     # user behavior reference
    └── uats/UAT-*.md            # acceptance specification
```

OpenSpec stays the authoritative requirements source. `gsd/` is derived from it and is what development reads: `project.md` is the entry point, the PRD states what to build, the UAT scenarios state how the result is accepted, the user stories explain user behavior.

Run this skill **after the change has been formulated and before human approval**. It does not approve requirements, launch GSD, implement code, or execute tests.

## Prerequisites

OpenSpec is installed by the user; this skill installs nothing. It needs two things: the `openspec` CLI, and an active change under `openspec/changes/` of the specification repository. If the CLI is not available, do nothing else. Print the error and stop:

```text
ERROR: required tools or skills are not available.
- OpenSpec CLI: <not installed | version X, target 2.1.0>. Install it: npm install -g @fission-ai/openspec@2.1.0
Run /spech:derive again when this is done.
```

This skill calls no OpenSpec skill and no GSD skill, so it requires none of them. Do not check for them and never stop because one is absent: which OpenSpec skills exist depends on the OpenSpec release and profile that generated the setup. The change may have been written with any of them or by hand. GSD Core is needed later, in the code repository that develops the approved change.

## 1. Resolve the change and read its sources

Use `$ARGUMENTS` as the change identifier. If absent, use an unambiguous active change from the current context; otherwise request a selection. Resolve the path under `openspec/changes/` in the specification repository. Reject archived changes and paths outside the selected repository.

Read the repository `CLAUDE.md`. Then read the sources, each for its own purpose:

- **The delta specifications of the change, `specs/**/spec.md`, are the requirements source.** Everything the package says about behavior comes from them.
- The baseline specifications under `openspec/specs/` for the capabilities the delta touches. They are needed to apply the delta, to describe the current behavior, and to find the unchanged behavior the change depends on.
- Relevant approved ADRs under `docs/adr/`, and any documented repository or component map (for example under `docs/system/`), as constraints. A file listed in `docs/adr/IMPORTED.md` or `docs/system/IMPORTED.md` is an imported input: use an imported ADR as a constraint only when its own status says it is accepted.
- `proposal.md`, and `design.md` when it exists, for the objective, the boundary of the change and the technical constraints. They add no requirement.
- Existing product-level `user-stories/` and `uat/` documents, and `uat/TRACEABILITY.md` when it exists, as references for continuity and regression coverage, not independent requirements sources.

What is **not** a source:

- The native `tasks.md` of the change. It is the OpenSpec implementation plan; GSD Core plans its own work. Do not derive from it, do not copy it into the package, and do not modify it.
- `bootstrap/`. Evidence records, `bootstrap/DRAFT-SPECS/` and review packages describe what was found in code and what was proposed; only `openspec/specs/` is the approved baseline. Behavior that exists only in a draft or in evidence is not in force unless the delta adds it.
- Application code. Never read code to decide an expected result: code shows what exists, not what is required.

Consult `bootstrap/CONFLICTS.md`, `bootstrap/DEFECTS.md` and `bootstrap/OPEN-QUESTIONS.md`, when they exist, for one purpose: if the change touches a recorded conflict, probable defect or open question, report it, so that a known defect is not encoded as expected behavior and an undecided question is not answered by guessing.

Check that the delta specifications are present. Use the installed OpenSpec CLI's supported validation command (inspect `openspec validate --help` before choosing flags). If the change cannot be validated, identify the errors and stop rather than inventing missing specifications.

Construct a consistent source snapshot: the applicable baseline plus the delta, with the ADR constraints. Apply ADDED, MODIFIED, REMOVED and RENAMED requirements according to the installed OpenSpec version. Do not mutate the baseline. In the OpenSpec 2.1.0 profile:

- A requirement is identified by the text of its `### Requirement:` header. A MODIFIED or REMOVED block must name a header that exists in the baseline; a new name needs RENAMED.
- Operations apply in the order RENAMED, REMOVED, MODIFIED, ADDED.
- A MODIFIED block replaces the whole baseline requirement, scenarios included. A MODIFIED block that omits a scenario of the baseline requirement does not remove that scenario: synchronization fails. Report it as a blocker of the change instead of deriving from an inconsistent snapshot.

`openspec show <change-id> --diff`, where the installed CLI offers it, shows the per-requirement differences; use it to confirm the snapshot.

Report other active changes whose delta names the same requirement headers. They are a dependency or ordering risk for this change; do not resolve the overlap here.

Record the source revision and content fingerprints when sources are uncommitted. Use Git so that the record can be reproduced. Fingerprint the sources, not the derived `gsd/` directory:

```sh
git rev-parse HEAD
git status --porcelain -- openspec/changes/<change-id>/specs openspec/changes/<change-id>/proposal.md openspec/changes/<change-id>/design.md openspec/specs docs/adr
git hash-object <each uncommitted source file>
```

Recheck sources before publishing derived files; if they changed, regenerate against the new snapshot.

## 2. Establish scope and authority

- The delta, applied to the baseline, determines the target functional and non-functional behavior. The delta supersedes only the requirements it explicitly changes; unchanged relevant baseline requirements remain in force.
- Approved ADRs are authoritative for architectural constraints. Proposal and design provide the objective and implementation context; they do not silently override requirements or ADRs.
- PRD, User Stories, and UAT are three independent views of the same source snapshot, not independent sources of functionality. `project.md` is an index of the package and states no behavior of its own.
- If the source materials disagree or essential behavior is missing, report the source locations and open questions. Do not resolve them by guessing or introduce features, priorities, thresholds, or architecture decisions absent from the sources.

Determine affected repositories and dependencies only from documented sources or explicit user instructions. Mark unresolved scope as a blocker to development readiness.

### What the package contains and what it leaves out

The package has to be sufficient and lean:

- **Sufficient.** A development agent that reads only `gsd/` must be able to tell what to build and how the result is accepted. Therefore the PRD states every requirement of the change in full, and no document of the package sends the reader to `proposal.md`, `design.md`, `tasks.md` or a delta file for missing detail. Source references stay in the package for traceability; they are not required reading.
- **Lean.** Carry only what development and acceptance need. Leave out the mechanics of OpenSpec (delta operation keywords, synchronization and archive steps), the history of the discussion, rejected alternatives, the OpenSpec task list, and anything the delta does not turn into behavior or a constraint.
- **One place for each fact.** Requirements and constraints live in the PRD, user behavior in the stories, checks in the UAT scenarios. `project.md` links them and repeats none of them.

### Identifiers

Follow the identifier scheme the repository already uses; do not introduce a second one.

- Never assume OpenSpec has native REQ IDs. When the baseline was produced by `/spech:bootstrap`, requirement headers start with `REQ-<DOMAIN>-NNN` and scenario headers with `SC-<DOMAIN>-NNN-NN`; cite these IDs together with the header text. Where the baseline has no IDs, cite the exact headers.
- If the delta adds a requirement or scenario to a baseline that uses such IDs, check that the new header carries an ID that continues the numbering of its domain and reuses no number, including numbers of removed items. Report a violation as a defect of the change; do not edit the delta.
- `US-*` and `UAT-*` identifiers inside a change are local to that change. When the product-level catalogue uses `US-<DOMAIN>-NNN` and `UAT-<DOMAIN>-NNN`, a change-local artifact that modifies or replaces a product-level one names it as its counterpart; a new one is marked `new`. Product-level numbers are assigned only when the catalogue is updated after acceptance. IDs are never reused or renumbered.

### Language

Write each artifact in the language its kind already uses in this repository: the language declared in `openspec/config.yaml` for requirement-like text, and the language of the existing product-level `user-stories/` and `uat/` for stories and acceptance scenarios. Where nothing is established, use English unless the user specifies another language. Never translate `SHALL`, `MUST`, identifiers, headers that are cited, or code.

## 3. Generate three independent artifacts

Read the templates from the plugin root (`../../templates/` relative to this skill directory). All output paths below are inside `openspec/changes/<change-id>/`.

Use three independent generation passes. Run them in parallel if the runtime supports delegation with isolated inputs; otherwise run sequentially using the same original source snapshot. No pass may use another pass's generated artifact as its requirements source. Cross-link the results only after generation.

### gsd/PRD.md — Development Specification

Use `templates/prd.md`. Produce exactly one `gsd/PRD.md` per change, regardless of the number of affected repositories. Explain the objective, business context, current and target behavior, scope, out-of-scope items, functional and non-functional requirements, constraints, affected components, and dependencies. Keep it readable as the first substantive document for human review and GSD planning.

- State every requirement that the change adds, modifies or removes as a requirement of the target state, under its exact header: the normative statement quoted exactly, and each scenario with its conditions and expected outcome. Development works from this document and does not open the delta files.
- Say for each one whether it is new, changed or removed. For a changed requirement, say what differs from the current behavior; for a removed one, the behavior that must no longer exist. Do not reproduce the delta operation syntax.
- List the unchanged baseline requirements the change depends on, with the behavior that must keep working.
- Give the capability and a relative link for every requirement as its source reference. Include the applicable ADRs as constraints, with what each one constrains.

List the product-level stories and acceptance cases that the change affects (see section 4). They are the regression scope of the change and the documents to update after acceptance.

### gsd/user-stories/ — User Behavior Reference

Use `templates/user-story.md`. Generate individual Markdown files for affected user goals and behavior. Explain actors, actions, outcomes, relevant alternate flows, and changed or removed behavior. Do not manufacture personas or require a user story for an internal-only requirement. Reuse existing story identifiers where applicable. Link each story to the source OpenSpec requirements/scenarios. User Stories do not override requirements and are supporting context during development and acceptance.

- Group by user goal, not one story per requirement. One story may rest on several requirements and one requirement may serve several stories.
- A technical mechanism without a user goal is not a story. Never write "as the system, I want". Leave it to the PRD.
- A story states no behavior, limit or outcome that its source requirements and scenarios do not contain.

### gsd/uats/ — Acceptance Specification

Use `templates/uat.md`. Generate individual Markdown test cases directly from the same OpenSpec snapshot. Define observable expected results, preconditions, test data, steps, pass criteria, and evidence requirements. Cover affected mandatory behavior, negative cases, removed behavior, and relevant regression scenarios as supported by the sources. Do not impose an arbitrary number of tests per requirement. Distinguish repository-local acceptance from cross-component acceptance. Do not split a cross-component scenario merely to match repository boundaries. Record external prerequisites and whether a scenario needs manual or automated execution, if known. Never mark a test as passed during specification generation.

- The unit of coverage is the scenario (`#### Scenario:`), not the requirement. One case may cover several scenarios that form one user flow; each covered scenario is named.
- Every expected result is traceable to a requirement or scenario of the snapshot. State the result the user or the calling system can observe, not only a status code.
- Consider these classes, and include a case only where the sources support it: roles and permissions; isolation of data between users or tenants; repeated or concurrent actions; asynchronous processing and its eventual result; failure and recovery of an integration; boundary values that a requirement states.
- Test data is synthetic, with setup and cleanup. Use `example.com` for e-mail addresses. Do not invent URLs, accounts, roles or environment settings; write `TBD` for what the sources do not state.
- Mark a case that needs a manual step, an external party, special rights or a paid service, and give an alternative check and the residual risk.
- Every case starts as `NOT RUN`.

After all three passes, add traceability links between UAT scenarios and relevant User Stories where useful. User Stories can clarify user behavior, but are not the source used to derive UAT.

## 4. Validate coverage and traceability

- Map each changed requirement and relevant retained requirement to PRD coverage and applicable UAT scenarios, or record why a specific requirement requires a different verification method. User Stories are required only where user behavior is relevant.
- Check coverage scenario by scenario: every scenario of an added or modified requirement is covered by at least one UAT case or by a documented exception with its reason; every removed requirement has a check that the behavior is gone, or a documented exception. An exception is a proposal: the agent does not approve it.
- Report coverage as counts — scenarios in scope, covered, excepted, uncovered. Never write "fully covered" or "100% covered".
- Use real requirement/scenario headings and relative paths. Use existing identifiers when available; never assume OpenSpec has native REQ IDs. `US-*` and `UAT-*` identifiers are local conventions of this harness.
- Give every source reference as the capability, the exact header text and a relative link. After the change is archived its directory moves one level deeper (`openspec/changes/archive/<date>-<change-id>/`). Links inside `gsd/` and to the delta files of the change keep working, because the package moves with the change; relative links to the baseline no longer resolve, and the header text keeps the reference findable.
- Verify each source reference, story reference and UAT reference exists. Resolve relative links from the referencing file, not the working directory.
- Check that every requirement header cited by a story or a UAT case is stated in the PRD, and that every requirement of the delta is in the PRD.
- Check the package for sufficiency: read `gsd/` as a reader who has nothing else. Any place where the reader would have to open `proposal.md`, `design.md`, `tasks.md` or a delta file to know what to build or how to accept it is a defect of the package.
- Check all artifacts for conflicting behavior, omitted requirements, unsupported features, and unverifiable expected outcomes. Preserve explicit priorities and dependencies; do not assign invented business priority or complexity estimates.
- Check for unsupported statements: for every behavior statement in a story and every expected result in a UAT case, name the requirement or scenario it comes from. A statement without a source is removed or moved to the open questions of the PRD. This is the most frequent defect of derived artifacts. Where the runtime supports delegation, give this check to an agent that did not write the artifacts and receives only the snapshot and the artifacts.
- If existing project-specific generators for User Stories or UAT are available, reuse them only after confirming they satisfy this contract. Do not assume they exist or have been inspected.

### Impact on the product-level catalogue

When product-level `user-stories/` and `uat/` exist, find the stories and acceptance cases that reference a requirement or scenario the change modifies, removes or renames. Use `uat/TRACEABILITY.md` when it exists; otherwise search these directories for the requirement and scenario identifiers or headers. Record in the PRD, for each one, whether it stays valid and belongs to the regression scope, has to be updated after acceptance, or is superseded. Do not edit the product-level documents in this skill.

State in the report which checks were made by a command, which by an agent, and which remain for a person. An agent's reading is never described as human review.

## 5. Write gsd/project.md

Use `templates/project.md`. Write this file last, from the validated PRD, stories and UAT scenarios. It defines the GSD project of the change: it is the one file handed to GSD Core in the code repository, and from it GSD Core reaches everything else.

It must establish:

- The change identifier, the source revision/fingerprint and the status of the package.
- What is being built, in a few sentences. No requirement text: the PRD holds it.
- The documents of the package with their roles and reading order: `PRD.md` first, as the source of the project requirements; every file in `uats/` before planning, as the acceptance specification; `user-stories/` as supporting reference. List every UAT scenario with its scope and applicable components, and every user story with its goal, as relative links.
- The target repositories, the part of the work that belongs to each, and the documented dependencies and their order. An unresolved scope is written as a blocker, not guessed.
- How GSD Core uses the package: take the project requirements from the PRD, adding none and dropping none; plan phases and tasks in the code repository; make final verification execute every applicable UAT scenario and record `PASS`, `FAIL` or `BLOCKED` with evidence.
- The rules of development: the package is read-only; unclear, contradictory or unimplementable content is reported, never decided by development; corrections are made in the OpenSpec change and the package is derived again.
- The definition of done: all requirements of the PRD in scope are implemented, and every applicable UAT scenario passed with evidence. A failed or blocked scenario is never treated as passed. A single repository may be verified separately, but the whole change is not accepted until the cross-component scenarios and dependencies are satisfied and a person records the acceptance. When the PRD lists product-level acceptance cases in the regression scope, they belong to final verification.

All links in `project.md` are relative to its own directory, and the file says so: GSD Core runs in another repository, where neither the working directory nor the specification repository's `CLAUDE.md` gives the reader any context.

Do not put a task breakdown, phases, estimates or implementation decisions into `project.md`. GSD Core owns planning.

## 6. Save and review

Write only inside the `gsd/` directory of the selected active change:

```text
gsd/project.md
gsd/PRD.md
gsd/user-stories/US-*.md
gsd/uats/UAT-*.md
```

Do not modify `proposal.md`, `design.md`, `tasks.md`, the delta specifications, the baseline, ADRs, archive content, or product-level User Stories/UAT. Do not insert links, anchors or identifiers into specification files. Human corrections to functionality must be made in the OpenSpec change and then re-derived.

On repeat runs, update only necessary derived content. Preserve identifiers and manual edits; do not delete or replace files silently. Remove a story or a UAT scenario whose source no longer exists only after reporting it. If the change was already approved, report that modifying the package requires renewed approval. If development has already started from an earlier version of the package, report which requirements and scenarios changed, so that the GSD project can be brought in line.

A change processed by an earlier version of this skill may have `PRD.md`, `user-stories/` and `uats/` at the root of the change, and sections between `SPECH:CONTEXT` or `SPECH:UAT` markers in its `tasks.md`. Report what is found. Propose moving the files into `gsd/` and removing the marked sections from `tasks.md`, and do it only with the user's approval; never keep two copies of a derived document.

After writing, validate the change again with the installed OpenSpec CLI: the `gsd/` directory must not break it. Report the actual result.

Review the resulting diff, source fingerprints, coverage, and links. Confirm that nothing outside `gsd/` changed. Report created/updated/preserved files, the coverage counts, uncovered requirements and proposed exceptions, the affected product-level stories and acceptance cases, unresolved conflicts and target repository scope. Mark the package `ready for human review` only when the checks pass; otherwise report the blockers. Never label it approved on the user's behalf, and never state that a person read each requirement, story or scenario.

GSD planning and execution occur later, in the target code repository, starting from the approved `gsd/project.md`. Do not start those workflows here. The Markdown contract directs GSD but is not a runtime enforcement guarantee; local integration testing is necessary.
