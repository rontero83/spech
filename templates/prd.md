# PRD: [Change title]

- **Change ID:** [change-id]
- **Status:** Draft — pending human approval
- **Source revision/fingerprint:** [Git revision and relevant source content fingerprint]

## Objective

[What outcome the change delivers and why.]

## Business Context

[Motivation and problem, based on the proposal and source requirements.]

## Current State (AS-IS)

[Relevant behavior from the baseline; link to source requirements.]

## Target State (TO-BE)

[Expected behavior after the delta, including additions, modifications and removals.]

## Scope

[What is included.]

## Out of Scope

[Explicit exclusions or boundaries; mark unknowns rather than inventing them.]

## Functional Requirements

[One subsection for every requirement that the change adds, modifies or removes, stated as a requirement of the target state. State it completely: development works from this document and does not open the delta files.]

### [Exact requirement header from the specification]

- **Change:** [New / Changed / Removed]
- **Source:** [Capability and relative link to the specification]

[The normative statement, quoted exactly. `SHALL` and `MUST` stay as written.]

[For a changed requirement: what differs from the current behavior. For a removed one: the behavior that must no longer exist.]

Scenarios:

- **[Exact scenario header]** — [its conditions and its expected outcome, as the specification states them]

### Unchanged Behavior the Change Depends On

| Requirement that stays in force | Behavior that must keep working | Source |
| --- | --- | --- |
| [Exact requirement header] | [Summary] | [Capability and relative link to the baseline] |

[State "none" when the change depends on no unchanged requirement.]

## Non-Functional Requirements

[Documented quality, security, performance or other constraints, with source links. Do not invent thresholds.]

## Affected Components and Repositories

[Responsibilities, integration boundaries and known target repositories.]

## Dependencies and Architectural Constraints

[Documented dependencies, design decisions and approved ADR references.]

## Affected Product-Level Stories and Acceptance Cases

| Product-level document | Affected by | After acceptance |
| --- | --- | --- |
| [Existing story or acceptance case, with a relative link] | [Requirement or scenario the change modifies, removes or renames] | [Stays valid: regression scope / Update / Superseded] |

[Omit the table and state "none found" when no product-level document references the changed requirements, or when the repository has no product-level catalogue yet.]

## Open Questions

[Unresolved source gaps or contradictions that must be addressed before approval; omit if none.]

## Source Specifications

For traceability. Development does not need to read them: this document states the requirements in full.

- [Relevant delta specifications and headings, as relative links such as `../specs/<capability>/spec.md`]
- [Relevant baseline specifications and headings]
- [Applicable ADRs]
- [Proposal](../proposal.md)
- [Design](../design.md) — if applicable
