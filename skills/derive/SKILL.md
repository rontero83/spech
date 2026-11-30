---
name: derive
description: Derive one PRD, user stories, and UAT scenarios independently from an OpenSpec change and its relevant baseline. Extend the existing tasks.md for GSD planning and mandatory final UAT verification, before human approval.
disable-model-invocation: true
argument-hint: "<change-id>"
---

# Derive Development and Acceptance Specifications

## Purpose

Make an OpenSpec Change understandable and reviewable by humans, then prepare it as an input for GSD development. OpenSpec is the authoritative requirements source. The PRD is the first substantive document for understanding the change. User Stories are a user behavior reference. UAT scenarios are the acceptance specification.

Run this skill **after the change has been formulated and before human approval**. It does not approve requirements, launch GSD, implement code, or execute tests.

## 1. Resolve the change and read its sources

Use `$ARGUMENTS` as the change identifier. If absent, use an unambiguous active change from the current context; otherwise request a selection. Resolve the path under `openspec/changes/` in the specification repository. Reject archived changes and paths outside the selected repository.

Read the repository `CLAUDE.md` and the following artifacts:

- The change's `proposal.md`, `specs/**/spec.md`, and existing `tasks.md`; `design.md` if required by the selected schema or relevant to the change.
- The applicable baseline specifications under `openspec/specs/`, including unchanged behavior and dependencies affected by the delta.
- Relevant approved ADRs under `docs/adr/`, and any documented repository or component map.
- Existing product-level `user-stories/` and `uat/` documents as references for continuity and regression coverage, not independent requirements sources.

Check that required native change artifacts are present. Use the installed OpenSpec CLI's supported validation command (inspect `openspec validate --help` before choosing flags). If the change cannot be validated, identify the errors and stop rather than inventing missing specifications.

Construct a consistent source snapshot: the applicable baseline plus the delta, proposal, design and ADR constraints. Apply ADDED, MODIFIED, REMOVED and RENAMED requirements according to the installed OpenSpec version. Do not mutate the baseline. Record the source revision and content fingerprints when sources are uncommitted. Recheck sources before publishing derived files; if they changed, regenerate against the new snapshot.

## 2. Establish scope and authority

- OpenSpec baseline plus the applicable delta determines target functional and non-functional behavior. Delta supersedes only the requirements it explicitly changes; unchanged relevant baseline requirements remain in force.
- Approved ADRs are authoritative for architectural constraints. Proposal and design provide rationale and implementation context; they do not silently override requirements or ADRs.
- PRD, User Stories, and UAT are three independent views of the same source snapshot, not independent sources of functionality.
- If the source materials disagree or essential behavior is missing, report the source locations and open questions. Do not resolve them by guessing or introduce features, priorities, thresholds, or architecture decisions absent from the sources.

Determine affected repositories and dependencies only from documented sources or explicit user instructions. Mark unresolved scope as a blocker to development readiness.

## 3. Generate three independent artifacts

Read the templates from the plugin root (`../../templates/` relative to this skill directory). Generate all artifacts in English unless the user explicitly specifies another language.

Use three independent generation passes. Run them in parallel if the runtime supports delegation with isolated inputs; otherwise run sequentially using the same original source snapshot. No pass may use another pass's generated artifact as its requirements source. Cross-link the results only after generation.

### PRD.md — Development Specification

Use `templates/prd.md`. Produce exactly one `PRD.md` per change, regardless of the number of affected repositories. Explain the objective, business context, current and target behavior, scope, out-of-scope items, functional and non-functional requirements, constraints, affected components, and dependencies. Reference the actual baseline and delta requirement headings and scenario headings wherever they support a statement. Include proposal, design and applicable ADR references. Keep it readable as the first substantive entry point for human review and GSD planning.

### user-stories/ — User Behavior Reference

Use `templates/user-story.md`. Generate individual Markdown files for affected user goals and behavior. Explain actors, actions, outcomes, relevant alternate flows, and changed or removed behavior. Do not manufacture personas or require a user story for an internal-only requirement. Reuse existing story identifiers where applicable. Link each story to the source OpenSpec requirements/scenarios. User Stories do not override requirements and are supporting context during development and acceptance.

### uats/ — Acceptance Specification

Use `templates/uat.md`. Generate individual Markdown test cases directly from the same OpenSpec snapshot. Define observable expected results, preconditions, test data, steps, pass criteria, and evidence requirements. Cover affected mandatory behavior, negative cases, removed behavior, and relevant regression scenarios as supported by the sources. Do not impose an arbitrary number of tests per requirement. Distinguish repository-local acceptance from cross-component acceptance. Do not split a cross-component scenario merely to match repository boundaries. Record external prerequisites and whether a scenario needs manual or automated execution, if known. Never mark a test as passed during specification generation.

After all three passes, add traceability links between UAT scenarios and relevant User Stories where useful. User Stories can clarify user behavior, but are not the source used to derive UAT.

## 4. Validate coverage and traceability

- Map each changed requirement and relevant retained requirement to PRD coverage and applicable UAT scenarios, or record why a specific requirement requires a different verification method. User Stories are required only where user behavior is relevant.
- Use real requirement/scenario headings and relative paths. Use existing identifiers when available; never assume OpenSpec has native REQ IDs. `US-*` and `UAT-*` identifiers are local conventions of this harness.
- Verify each source reference, story reference and UAT reference exists. Resolve relative links from the referencing file, not the working directory.
- Check all artifacts for conflicting behavior, omitted requirements, unsupported features, and unverifiable expected outcomes. Preserve explicit priorities and dependencies; do not assign invented business priority or complexity estimates.
- If existing project-specific generators for User Stories or UAT are available, reuse them only after confirming they satisfy this contract. Do not assume they exist or have been inspected.

## 5. Extend the native tasks.md

Use `templates/tasks.md` as an extension pattern, **not** a replacement file. Keep the original OpenSpec implementation plan, task numbers, task text, checkbox state, and manual edits. Only refine existing tasks where needed and explicitly justified by source requirements; do not silently change their meaning. Do not duplicate GSD's internal planning.

Add a compact managed Development Context section before the implementation groups. It must establish:

- Change identifier, source revision/fingerprint and applicable target repository scope.
- `PRD.md` as the first substantive reading, with links to the authoritative baseline/delta, proposal, design and ADRs.
- Applicable UAT links, including local and cross-component applicability; User Stories as optional supporting references.
- Requirement authority, conflict escalation, dependency ordering, and access to the external specification repository.
- The GSD workflow: read PRD and source requirements; review UAT before planning; derive phases and tasks in the target code repository; implement; run final UAT and record evidence.

Append a **final Verification / UAT** group after the existing tasks. Assign unused group and task numbers without renumbering existing tasks. Include one actionable execution task per applicable UAT scenario, or an explicitly justified grouping. Require preconditions, test data, execution, evidence, `PASS`/`FAIL`/`BLOCKED`, defect correction and retesting. The final acceptance gate requires all applicable mandatory UAT to pass with evidence. No blocked or failed mandatory UAT may be treated as passed. A local repository may be verified separately, but the entire Change is not accepted until cross-component tests and dependencies are satisfied.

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

Do not modify proposal, design, baseline specs, delta specs, ADRs, archive content, or product-level User Stories/UAT in this skill. Human corrections to functionality must be made in the OpenSpec change and then re-derived.

Review the resulting diff, source fingerprints, coverage, links, and final UAT group. Confirm no original tasks were lost and all new execution tasks remain unchecked. Report created/updated/preserved files, uncovered requirements, unresolved conflicts and target repository scope. Mark the package `ready for human review` only when the checks pass; otherwise report the blockers. Never label it approved on the user's behalf.

GSD planning and execution occur later, in the target code repository, using the approved `tasks.md`. Do not start those workflows here. The Markdown contract directs GSD but is not a runtime enforcement guarantee; local integration testing is necessary.
