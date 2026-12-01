# Project Definition: [Change title]

This file defines the GSD Core project of one change. Hand it to GSD Core in the code repository. All paths in this file are relative to the directory that holds it.

- **Change ID:** [change-id]
- **Status:** Draft — pending human approval
- **Source revision/fingerprint:** [Git revision and relevant source content fingerprint]

## What Is Being Built

[Three to six sentences: the outcome of the change for its users and the boundary of the work. No requirement text; the PRD holds it.]

## Documents

Read them in this order.

| Order | Document | Role | Reading |
| --- | --- | --- | --- |
| 1 | [PRD.md](./PRD.md) | Development specification: target behavior, scope, constraints | Required. The source of the project requirements |
| 2 | [uats/](./uats/) | Acceptance specification | Required before planning. Executed at final verification |
| 3 | [user-stories/](./user-stories/) | User behavior reference | Supporting. Consult as needed |

### Acceptance Scenarios

| Scenario | Title | Scope | Applicable components |
| --- | --- | --- | --- |
| [UAT-ID](./uats/UAT-ID.md) | [Scenario title] | [Repository-local / Cross-component] | [Known repositories or system boundary] |

### User Stories

| Story | User goal |
| --- | --- |
| [US-ID](./user-stories/US-ID.md) | [User goal] |

[State "none" when the change has no user-facing behavior.]

## Target Repositories and Dependencies

| Repository | Work of this change in it | Depends on |
| --- | --- | --- |
| [Documented target repository] | [The part of the PRD that belongs to it] | [Documented dependencies and their order, or "none"] |

[Write an unresolved scope here as a blocker. Do not guess a repository.]

## How GSD Core Uses This Package

1. Read `PRD.md` completely, then every file in `uats/`.
2. Take the project requirements from the functional and non-functional requirements of the PRD. Keep the requirement header in each, so that it stays traceable. Add none and drop none.
3. Plan phases and tasks in the code repository. This package prescribes no task breakdown.
4. Make final verification the last step: execute every applicable acceptance scenario and record `PASS`, `FAIL` or `BLOCKED` with evidence in the GSD project.

## Rules

- The PRD and the acceptance scenarios state the behavior to build. They are derived from the OpenSpec change `[change-id]`, which stays the authoritative source of requirements.
- If the package is unclear, contradicts itself, or cannot be implemented as written, stop and report it. Do not decide the behavior. The change is corrected in the specification repository and this package is derived again.
- Do not implement behavior, limits or features that the PRD does not state.
- Implement only the scope of the selected repository. Respect the documented dependencies and their order.
- The files of this package are read-only for development. Results and evidence are recorded in the GSD project of the code repository.

## Definition of Done

- Every requirement of the PRD in the scope of the selected repository is implemented.
- Every acceptance scenario applicable to that scope was executed and has `PASS` with evidence. `FAIL` and `BLOCKED` are not `PASS`: correct and retest, or escalate.
- The product-level acceptance cases that the PRD lists in the regression scope were run, with status and evidence. [Include only when the PRD lists such cases.]
- The whole change is accepted only when the cross-component scenarios pass in every required repository and a person records the acceptance.
