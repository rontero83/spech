---
name: derive
description: Derive one PRD, user stories, and UAT scenarios independently from an OpenSpec change and its relevant baseline. Check scenario-level coverage and the impact on the product-level stories and acceptance catalogue, and extend the existing tasks.md for GSD planning and mandatory final UAT verification, before human approval.
disable-model-invocation: true
argument-hint: "<change-id>"
---

# Derive Development and Acceptance Specifications

## Purpose

Make an OpenSpec Change understandable and reviewable by humans, then prepare it as an input for GSD development. OpenSpec is the authoritative requirements source. The PRD is the first substantive document for understanding the change. User Stories are a user behavior reference. UAT scenarios are the acceptance specification.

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

Read the repository `CLAUDE.md` and the following artifacts:

- The change's `proposal.md`, `specs/**/spec.md`, and existing `tasks.md`; `design.md` if required by the selected schema or relevant to the change.
- The applicable baseline specifications under `openspec/specs/`, including unchanged behavior and dependencies affected by the delta.
- Relevant approved ADRs under `docs/adr/`, and any documented repository or component map (for example under `docs/system/`). A file listed in `docs/adr/IMPORTED.md` or `docs/system/IMPORTED.md` is an imported input: use an imported ADR as a constraint only when its own status says it is accepted.
- Existing product-level `user-stories/` and `uat/` documents, and `uat/TRACEABILITY.md` when it exists, as references for continuity and regression coverage, not independent requirements sources.

What is **not** a requirements source:

- `bootstrap/`. Evidence records, `bootstrap/DRAFT-SPECS/` and review packages describe what was found in code and what was proposed; only `openspec/specs/` is the approved baseline. Behavior that exists only in a draft or in evidence is not in force unless the delta adds it.
- Application code. Never read code to decide an expected result: code shows what exists, not what is required.

Consult `bootstrap/CONFLICTS.md`, `bootstrap/DEFECTS.md` and `bootstrap/OPEN-QUESTIONS.md`, when they exist, for one purpose: if the change touches a recorded conflict, probable defect or open question, report it, so that a known defect is not encoded as expected behavior and an undecided question is not answered by guessing.

Check that required native change artifacts are present. Use the installed OpenSpec CLI's supported validation command (inspect `openspec validate --help` before choosing flags). If the change cannot be validated, identify the errors and stop rather than inventing missing specifications.

Construct a consistent source snapshot: the applicable baseline plus the delta, proposal, design and ADR constraints. Apply ADDED, MODIFIED, REMOVED and RENAMED requirements according to the installed OpenSpec version. Do not mutate the baseline. In the OpenSpec 2.1.0 profile:

- A requirement is identified by the text of its `### Requirement:` header. A MODIFIED or REMOVED block must name a header that exists in the baseline; a new name needs RENAMED.
- Operations apply in the order RENAMED, REMOVED, MODIFIED, ADDED.
- A MODIFIED block replaces the whole baseline requirement, scenarios included. A MODIFIED block that omits a scenario of the baseline requirement does not remove that scenario: synchronization fails. Report it as a blocker of the change instead of deriving from an inconsistent snapshot.

`openspec show <change-id> --diff`, where the installed CLI offers it, shows the per-requirement differences; use it to confirm the snapshot.

Report other active changes whose delta names the same requirement headers. They are a dependency or ordering risk for this change; do not resolve the overlap here.

Record the source revision and content fingerprints when sources are uncommitted. Use Git so that the record can be reproduced:

```sh
git rev-parse HEAD
git status --porcelain -- openspec/changes/<change-id> openspec/specs docs/adr
git hash-object <each uncommitted source file>
```

Recheck sources before publishing derived files; if they changed, regenerate against the new snapshot.

## 2. Establish scope and authority

- OpenSpec baseline plus the applicable delta determines target functional and non-functional behavior. Delta supersedes only the requirements it explicitly changes; unchanged relevant baseline requirements remain in force.
- Approved ADRs are authoritative for architectural constraints. Proposal and design provide rationale and implementation context; they do not silently override requirements or ADRs.
- PRD, User Stories, and UAT are three independent views of the same source snapshot, not independent sources of functionality.
- If the source materials disagree or essential behavior is missing, report the source locations and open questions. Do not resolve them by guessing or introduce features, priorities, thresholds, or architecture decisions absent from the sources.

Determine affected repositories and dependencies only from documented sources or explicit user instructions. Mark unresolved scope as a blocker to development readiness.

### Identifiers

Follow the identifier scheme the repository already uses; do not introduce a second one.

- Never assume OpenSpec has native REQ IDs. When the baseline was produced by `/spech:bootstrap`, requirement headers start with `REQ-<DOMAIN>-NNN` and scenario headers with `SC-<DOMAIN>-NNN-NN`; cite these IDs together with the header text. Where the baseline has no IDs, cite the exact headers.
- If the delta adds a requirement or scenario to a baseline that uses such IDs, check that the new header carries an ID that continues the numbering of its domain and reuses no number, including numbers of removed items. Report a violation as a defect of the change; do not edit the delta.
- `US-*` and `UAT-*` identifiers inside a change are local to that change. When the product-level catalogue uses `US-<DOMAIN>-NNN` and `UAT-<DOMAIN>-NNN`, a change-local artifact that modifies or replaces a product-level one names it as its counterpart; a new one is marked `new`. Product-level numbers are assigned only when the catalogue is updated after acceptance. IDs are never reused or renumbered.

### Language

Write each artifact in the language its kind already uses in this repository: the language declared in `openspec/config.yaml` for requirement-like text, and the language of the existing product-level `user-stories/` and `uat/` for stories and acceptance scenarios. Where nothing is established, use English unless the user specifies another language. Never translate `SHALL`, `MUST`, identifiers, headers that are cited, or code.

## 3. Generate three independent artifacts

Read the templates from the plugin root (`../../templates/` relative to this skill directory).

Use three independent generation passes. Run them in parallel if the runtime supports delegation with isolated inputs; otherwise run sequentially using the same original source snapshot. No pass may use another pass's generated artifact as its requirements source. Cross-link the results only after generation.

### PRD.md — Development Specification

Use `templates/prd.md`. Produce exactly one `PRD.md` per change, regardless of the number of affected repositories. Explain the objective, business context, current and target behavior, scope, out-of-scope items, functional and non-functional requirements, constraints, affected components, and dependencies. Reference the actual baseline and delta requirement headings and scenario headings wherever they support a statement. Include proposal, design and applicable ADR references. Keep it readable as the first substantive entry point for human review and GSD planning.

List the product-level stories and acceptance cases that the change affects (see section 4). They are the regression scope of the change and the documents to update after acceptance.

### user-stories/ — User Behavior Reference

Use `templates/user-story.md`. Generate individual Markdown files for affected user goals and behavior. Explain actors, actions, outcomes, relevant alternate flows, and changed or removed behavior. Do not manufacture personas or require a user story for an internal-only requirement. Reuse existing story identifiers where applicable. Link each story to the source OpenSpec requirements/scenarios. User Stories do not override requirements and are supporting context during development and acceptance.

- Group by user goal, not one story per requirement. One story may rest on several requirements and one requirement may serve several stories.
- A technical mechanism without a user goal is not a story. Never write "as the system, I want". Leave it to the PRD.
- A story states no behavior, limit or outcome that its source requirements and scenarios do not contain.

### uats/ — Acceptance Specification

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
- Give every source reference as the capability, the exact header text and a relative link. After the change is archived its directory moves one level deeper (`openspec/changes/archive/<date>-<change-id>/`), and relative links to the baseline no longer resolve; the header text keeps the reference findable.
- Verify each source reference, story reference and UAT reference exists. Resolve relative links from the referencing file, not the working directory.
- Check all artifacts for conflicting behavior, omitted requirements, unsupported features, and unverifiable expected outcomes. Preserve explicit priorities and dependencies; do not assign invented business priority or complexity estimates.
- Check for unsupported statements: for every behavior statement in a story and every expected result in a UAT case, name the requirement or scenario it comes from. A statement without a source is removed or moved to the open questions of the PRD. This is the most frequent defect of derived artifacts. Where the runtime supports delegation, give this check to an agent that did not write the artifacts and receives only the snapshot and the artifacts.
- If existing project-specific generators for User Stories or UAT are available, reuse them only after confirming they satisfy this contract. Do not assume they exist or have been inspected.

### Impact on the product-level catalogue

When product-level `user-stories/` and `uat/` exist, find the stories and acceptance cases that reference a requirement or scenario the change modifies, removes or renames. Use `uat/TRACEABILITY.md` when it exists; otherwise search these directories for the requirement and scenario identifiers or headers. Record in the PRD, for each one, whether it stays valid and belongs to the regression scope, has to be updated after acceptance, or is superseded. Do not edit the product-level documents in this skill.

State in the report which checks were made by a command, which by an agent, and which remain for a person. An agent's reading is never described as human review.

## 5. Extend the native tasks.md

Use `templates/tasks.md` as an extension pattern, **not** a replacement file. Keep the original OpenSpec implementation plan, task numbers, task text, checkbox state, and manual edits. Only refine existing tasks where needed and explicitly justified by source requirements; do not silently change their meaning. Do not duplicate GSD's internal planning.

Add a compact managed Development Context section before the implementation groups. It must establish:

- Change identifier, source revision/fingerprint and applicable target repository scope.
- `PRD.md` as the first substantive reading, with links to the authoritative baseline/delta, proposal, design and ADRs.
- Applicable UAT links, including local and cross-component applicability; User Stories as optional supporting references.
- Requirement authority, conflict escalation, dependency ordering, and access to the external specification repository.
- The GSD workflow: read PRD and source requirements; review UAT before planning; derive phases and tasks in the target code repository; implement; run final UAT and record evidence.

Append a **final Verification / UAT** group after the existing tasks. Assign unused group and task numbers without renumbering existing tasks. Include one actionable execution task per applicable UAT scenario, or an explicitly justified grouping. Require preconditions, test data, execution, evidence, `PASS`/`FAIL`/`BLOCKED`, defect correction and retesting. When the PRD lists product-level acceptance cases in the regression scope, include a task to run them. The final acceptance gate requires all applicable mandatory UAT to pass with evidence. No blocked or failed mandatory UAT may be treated as passed. A local repository may be verified separately, but the entire Change is not accepted until cross-component tests and dependencies are satisfied.

Use `SPECH:CONTEXT:BEGIN/END` and `SPECH:UAT:BEGIN/END` markers to identify managed content. If an existing native acceptance group already covers the same work, integrate the missing requirements without duplicating tasks; preserve its original content and numbering. If the merge cannot be done safely, show a proposed diff and request approval. Keep the standard numbered Markdown checkbox format. All newly generated execution tasks must be unchecked.

Do not create a separate GSD-INPUT file. The updated `tasks.md` is the development input. The required context and final gate must be present there because the specification repository's `CLAUDE.md` may not be loaded by GSD in another repository.

## 6. Save and review

Write the proposed artifacts only within the selected active change:

```text
PRD.md
user-stories/US-*.md
uats/UAT-*.md
tasks.md
```

On repeat runs, update only necessary derived content. Preserve identifiers, manual edits, existing checkboxes and completed-task evidence; do not delete or replace files silently. If source changes invalidate completed work, report the stale evidence and request approval for resetting affected tasks. Update the existing managed sections instead of adding duplicates. If the change was already approved, report that modifying the package requires renewed approval.

Do not modify proposal, design, baseline specs, delta specs, ADRs, archive content, or product-level User Stories/UAT in this skill. Do not insert links, anchors or identifiers into specification files. Human corrections to functionality must be made in the OpenSpec change and then re-derived.

After writing, validate the change again with the installed OpenSpec CLI: the derived files and the extended `tasks.md` must not break it. Report the actual result.

Review the resulting diff, source fingerprints, coverage, links, and final UAT group. Confirm no original tasks were lost and all new execution tasks remain unchecked. Report created/updated/preserved files, the coverage counts, uncovered requirements and proposed exceptions, the affected product-level stories and acceptance cases, unresolved conflicts and target repository scope. Mark the package `ready for human review` only when the checks pass; otherwise report the blockers. Never label it approved on the user's behalf, and never state that a person read each requirement, story or scenario.

GSD planning and execution occur later, in the target code repository, using the approved `tasks.md`. Do not start those workflows here. The Markdown contract directs GSD but is not a runtime enforcement guarantee; local integration testing is necessary.
