# Milestone context: add source repositories to the baseline

Rendered by `spech render milestone` on {{DATE}} for `gsd-new-milestone`. Do not edit by hand.

## Goal

Extend the existing product baseline of this repository with the behaviour found in the newly registered
source repositories: {{NEW_SOURCE_NAMES}}. The mission of the project (`.spech/MISSION.md`) and the
bootstrap rules (`.spech/RULES.md`) stay in force without change; this file only sets the scope of
the milestone.

## New source repositories (the scope of this milestone)

{{NEW_SOURCES_TABLE}}

Each of them carries its own codebase map in `.planning/codebase/`, made in that repository with
`gsd-map-codebase`. The map is navigation only, never evidence, and is never created or refreshed from here.

## Repositories already in the baseline (context, read-only)

{{EXISTING_SOURCES_TABLE}}

## Existing documents

{{DOCS_STATE}}

## Roadmap contract

The milestone has exactly {{PHASE_COUNT}} phases, in this order, with these titles (GSD continues the phase
numbering of the project; a suffix after the title is allowed):
{{PHASE_TITLES}}.

Do not add, merge, split, rename or reorder them. Each phase does for the new repositories what the phase
of the same title did in the first milestone, and has the same outputs. `spech verify-roadmap --mode
milestone` checks `.planning/ROADMAP.md` against this list before any phase is planned.

Requirement IDs of the milestone keep the category prefixes of the pipeline (GOV, DISC, EVID, SPEC, APPR,
STORY, UAT, TRACE) and continue the numbering of the project. Each category covers, for the new
repositories, the same outputs as in the first milestone. The store already exists: its requirement is
closed by a fresh `openspec store doctor {{STORE_ID}}` whose output is recorded.

## Rules specific to an added repository

1. **Extend, do not rewrite.** Registers and maps (`REPOSITORIES.md`, `CAPABILITIES.md`, system map,
   interface, data and event inventories, `JOURNEYS.md`, `CONFLICTS.md`, `DEFECTS.md`, `OPEN-QUESTIONS.md`)
   are extended with new entries. Existing entries change only where the new code proves them incomplete or
   wrong, and each such change is listed in the phase summary.
2. **The approved baseline is frozen.** Text in `openspec/specs/` that the owner approved does not change
   without a new explicit decision of the owner. Behaviour found in the new repositories goes to
   `bootstrap/DRAFT-SPECS/` first - as a new capability, or as additional requirements of an existing one -
   and reaches `openspec/specs/` only through Gate G2 of this milestone.
3. **A contradiction with the approved baseline is a conflict, not an edit.** Record it in
   `bootstrap/CONFLICTS.md` with both pieces of evidence and put a question to the owner.
4. **Stable IDs.** No ID of a requirement, scenario, story, test, question, conflict, defect or decision is
   reused or renumbered. New items take the next free numbers of their blocks.
5. **Cross-repository flows.** Trace how the new repositories call, and are called by, the repositories
   already in the baseline; journeys, stories and UAT cases that now cross the new repositories are extended
   or added, and the affected existing cases are listed for regression review.
6. **Derived documents follow the baseline.** Stories and UAT cases are added or updated only for
   requirements that Gate G2 of this milestone approved; everything else is `PROVISIONAL`.
7. **Read-only check.** `spech verify-sources` covers all registered repositories, old and new, after every
   phase and before every gate.

## Gates

G0 (scope of the added repositories and tools), G1 (updated capability map), G2 (approval of the additions
to the baseline, by exception), G3 (new and changed stories and UAT), G4 (acceptance of the milestone).
Gates are closed only by the owner's words.
