# tasks.md Extension Template

This is a merge pattern, not a complete replacement for the native OpenSpec `tasks.md`. Substitute placeholders and remove these template instructions from the actual change. Preserve existing implementation tasks and numbering. Use unused numbers for appended tasks.

<!-- SPECH:CONTEXT:BEGIN -->
## Development Context

- **Change:** [change-id]
- **Source revision/fingerprint:** [revision and source fingerprint]
- **Target repository / scope:** [documented target repositories and applicable tasks]
- **Dependencies:** [known inter-repository dependencies and ordering]
- **Primary reading:** [PRD](./PRD.md)
- **Authoritative sources:** [Proposal](./proposal.md), [Design](./design.md) when applicable, [actual baseline/delta links and applicable ADR links]
- **Acceptance specification:** [list all applicable UAT files with repository-local or cross-component scope]
- **Supporting context:** [relevant User Stories, consult as needed]

### Requirements and GSD Workflow

Read PRD first. OpenSpec baseline plus delta is authoritative; ADRs define architectural constraints. Report conflicts instead of inventing requirements. Resolve links from this file's directory and verify the approved revision is accessible. Implement only the selected repository's scope; respect documented dependencies. Review UAT before GSD planning and map acceptance scenarios to implementation and verification tasks. Preserve the original implementation plan. After implementation, execute the final UAT phase and record actual evidence. If a required UAT cannot run, report it as BLOCKED. Do not claim final acceptance before all mandatory scenarios pass.
<!-- SPECH:CONTEXT:END -->

[Retain all existing implementation groups and tasks here.]

<!-- SPECH:UAT:BEGIN -->
## [N]. Final Verification / UAT

- [ ] [N].1 Confirm that the applicable implementation tasks are complete, the approved source revision is available, and all local test prerequisites and test data are ready.
- [ ] [N].2 Execute [UAT-ID](./uats/UAT-ID.md) and record its observed results, status (PASS/FAIL/BLOCKED), and evidence. [Repeat with a distinct number for each applicable scenario or justified group.]
- [ ] [N].3 Execute applicable cross-component UAT when all required repositories and environments are ready; record evidence and dependencies. [Include only when applicable, with specific scenario links.]
- [ ] [N].4 Run the product-level acceptance cases that the PRD lists in the regression scope of this change; record status and evidence. [Include only when the PRD lists such cases.]
- [ ] [N].5 Resolve failed tests and rerun affected and relevant regression scenarios; escalate unresolved defects or blocked prerequisites.
- [ ] [N].6 Verify that all mandatory UAT for the applicable scope have passed with evidence. Report any outstanding cross-component scenarios; do not claim the entire Change is accepted until all required scenarios pass and human acceptance is recorded.
<!-- SPECH:UAT:END -->
