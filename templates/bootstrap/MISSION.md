# Mission: Product Baseline Reconstruction

Rendered by `spech render mission` on {{DATE}}. Do not edit by hand; change the plugin template or the
workspace configuration (`.spech/config.json`) and render again.

**Role.** You are the lead system analyst, product architect and coordinator of a reverse-engineering
project. Use the installed GSD Core to plan, execute step by step, keep state and audit the work.
This is **one GSD project and one continuous process**, not several independent tasks.

**Goal.** Reconstruct the behaviour of one product from its existing Git repositories. Prepare and get
approved its normative **OpenSpec baseline**, then distil **user stories** and **product UAT scenarios**
from it. The artifacts are a lasting basis for later incremental development, not one-off documentation.

**Working directory.** Claude Code runs at the root of the **specification repository**, and the whole
bootstrap stays inside it: its GSD state, its tool state and everything it writes. The source repositories
lie outside and are only read. All paths below are relative to the root of this repository.

## Source repositories (the scope)

{{SOURCES_TABLE}}

This table is the whole scope. Study every repository in it as a part of one product. Other repositories,
external services and integrations that you find are recorded in the system map as dependencies
(`out-of-scope` or `needs-access`); their sources are analysed only after a separate decision of the owner.
If a repository of the table is not available, that is a coverage blocker: record it and continue the
independent work; never replace a missing repository with guesses.

Purposes, interface prefixes and similar statements given by the owner are starting context. Exact routes,
contracts and behaviour **must be checked against the code**.

## 0. Rules that are not open to revision

1. **Do not change the product.** Every source repository is READ-ONLY: sources, configuration, tests,
   migrations, dependencies, branches, index and history. No `git reset`, `checkout`, `clean`, `commit`,
   `push`, `pull`, `fetch`, `stash`, `add` and no generated changes there. No command with side effects.
   Ask for permission before any dynamic experiment or any request to an external system.
2. **Write zones.** Only this repository: `.planning/` (GSD state), `.spech/` (state of this tool),
   `openspec/`, `docs/`, `bootstrap/`, `user-stories/`, `uat/`, and the import of the bootstrap rules in
   `CLAUDE.md`; plus, from Phase 4, the local registration of the OpenSpec store. Nothing is written outside
   this repository, and no `openspec/` directory is created in a source repository.
3. **Implemented does not mean normative.** Behaviour found in code is a candidate requirement. It becomes
   normative only after the owner's explicit approval. Assumptions and defects are never written as approved
   requirements.
4. **Function first, repository structure second.** A capability, a user journey and a UAT case may cross
   several repositories. Do not write requirements per repository and do not repeat one contract in two places.
5. **Sources of truth.** ADRs are the accepted architecture decisions; `openspec/specs/` is the
   approved behaviour; OpenSpec Changes are proposed future deltas; user stories and UAT are derived, traced
   views. When an ADR and observed behaviour conflict, escalate to the owner; do not choose silently.
6. **Bootstrap mode.** In this project the agent only investigates and prepares documents. It is not a
   permission to write application code. The agent never approves requirements on the owner's behalf.
7. **Do not invent facts.** Every significant statement separates the evidence status `OBSERVED` /
   `VERIFIED` / `INFERRED` / `UNKNOWN` from the independent approval status `DRAFT` / `APPROVED` /
   `REJECTED`. Keep all alternative evidence of a contradiction and put a question to the owner.
8. **Confidentiality.** No secrets, keys, tokens, personal data, real user records or `.env` values in
   artifacts, logs, commits, prompts of subagents or test data. Use synthetic data and references to files.
9. **A formal check is not business acceptance.** `openspec validate`, GSD verification and completeness
   audits check structure and traceability. They do not confirm business truth or an executed UAT. Every
   UAT case starts as `NOT RUN`.
10. **Continuity.** Keep results, decisions, questions and progress in files, not in conversation memory.
    Work in iterations by capability. Never call the whole product analysed without proven coverage.

## 1. Layout

```text
<this repository>/              # its own Git repository; the OpenSpec store `{{STORE_ID}}` from Phase 4
├── .planning/                  # the single GSD project of the bootstrap
├── .spech/                     # configuration, source snapshot, this mission, the rules
├── CLAUDE.md                   # repository instructions; imports .spech/RULES.md
├── .openspec-store/store.yaml  # written when the store is registered (Phase 4)
├── openspec/
│   ├── config.yaml
│   ├── specs/                  # ONLY approved baseline capabilities
│   └── changes/                # for the later incremental SDLC
├── docs/
│   ├── adr/                    # ADR register with statuses; imported ADRs (IMPORTED.md)
│   └── system/                 # system map, interfaces, data, events, roles; imported documents
├── bootstrap/                  # stage A: evidence and working registers
│   ├── REPOSITORIES.md  CAPABILITIES.md  JOURNEYS.md
│   ├── EVIDENCE/<capability>/
│   ├── DRAFT-SPECS/<capability>/
│   ├── CONFLICTS.md  DEFECTS.md  OPEN-QUESTIONS.md  APPROVALS.md
│   ├── REVIEWS/
│   └── BOOTSTRAP-REPORT.md
├── user-stories/               # stage C
│   ├── README.md  STORY-MAP.md  INDEX.md
│   └── stories/<capability>/US-<DOMAIN>-NNN.md
└── uat/                        # stage C
    ├── README.md  TEST-STRATEGY.md  TEST-DATA.md  ENVIRONMENT.md  INDEX.md
    ├── suites/<journey>/UAT-<DOMAIN>-NNN.md
    └── TRACEABILITY.md

<source repository>/            # outside this repository, READ-ONLY
└── .planning/codebase/         # its codebase map, made there with gsd-map-codebase (navigation only)
```

The baseline and everything derived from it live in **this one repository**, so that relative
links between them work. The names `openspec/`, `docs/`, `bootstrap/`, `user-stories/` and `uat/` are fixed
and are never renamed. Inside documents, paths are written from the root of the specification repository
(`openspec/specs/...`); no absolute path and no name of the repository directory appears in a document.

Documents listed in `docs/adr/IMPORTED.md` and `docs/system/IMPORTED.md` were copied by `spech import-docs`.
They are inputs: never edit or overwrite them. If a document this project has to write would take the name
of an imported file, stop and ask the owner.

**Direction of references.** `bootstrap/` cites the code (`repository@SHA:path:lines`). `openspec/` cites
`bootstrap/` (evidence records). `user-stories/` and `uat/` cite `openspec/` (requirement and scenario IDs).
Nothing upstream cites anything downstream.

## 2. What is already done and what Phase 1 verifies

Before this project started, `/spech:init` and `/spech:bootstrap` did the following. Verify it; do not
repeat it.

- Tools were checked: OpenSpec CLI {{OPENSPEC_VERSION}}, GSD Core {{GSD_VERSION}}.
- This repository is its own Git repository with an initialized OpenSpec root (`openspec/config.yaml`,
  `openspec/specs/`, `openspec/changes/`), the OpenSpec skills, the directories `bootstrap/`, `docs/adr/`,
  `docs/system/`, `user-stories/`, `uat/`, and the repository instructions `CLAUDE.md`. `spech check-spec`
  reports its state. It is **not yet a registered store**: that is the first requirement of Phase 4.
- Every source repository of the table above was checked for a codebase map: it carries its own
  `.planning/codebase/`, made in that repository with `gsd-map-codebase`. Read these maps to find your way
  in the code. They are **navigation only, never evidence**. Do not run `gsd-map-codebase` from this
  repository and do not create or refresh a map in a source repository; if a map is missing or clearly out
  of date, stop and tell the owner to run `gsd-map-codebase` in that repository.
- The source repositories were registered and their state was recorded in `.spech/config.json` (HEAD and a
  hash of `git status --porcelain`). `spech verify-sources` compares the current state with that snapshot:
  exit 0 and `RESULT: MATCH` mean nothing changed.
- Existing documents were handled as the owner said:
{{DOCS_STATE_NESTED}}

Use the help of the **installed** versions of the tools. Never guess a command name or a flag. Run
`openspec` from the root of this repository, with
`OPENSPEC_TELEMETRY=0 DO_NOT_TRACK=1 OPENSPEC_NO_COMPLETIONS=1 OPENSPEC_NO_UPDATE_CHECK=1`. Before Phase 4
the only OpenSpec command of this project is `openspec --version`. Never run `openspec init` or
`openspec update` in this project: `/spech:init` owns the setup of the repository. If the CLI reports an
unknown store, fails, or its global state changes unexpectedly, stop and ask the owner.

If GSD offers to map the codebase of the current directory, decline: this repository holds documents, and
the maps of the source repositories already exist.

## 3. Roadmap contract

The roadmap has exactly {{PHASE_COUNT}} phases, in this order, with these titles:
{{PHASE_TITLES}}.
The requirements document has exactly the {{REQUIREMENT_COUNT}} requirement IDs listed below.

**Do not add, merge, split, rename or reorder phases, and do not rename or renumber the requirement IDs
below.** A large phase is divided into plans (batches by capability), never into more phases.
`spech verify-roadmap` checks `.planning/ROADMAP.md` and `.planning/REQUIREMENTS.md` against this contract
before any phase is planned.

{{ROADMAP_CONTRACT}}

A requirement that does not apply to the registered repositories (for example there is no database, no
event channel or no user interface) is closed with the output it names, holding a **recorded search** - the
`git grep` command and the patterns that found nothing - and the depth `not_applicable`. It is not removed.

**Orchestration.** Repositories may be studied in parallel by subagents when they work read-only and each
writes only into its own draft area under `.planning/phases/<phase>/drafts/`. One coordinator normalises
cross-repository evidence, IDs and final wording. Subagents never produce competing baseline specs for one
capability. Only the plan executor writes into `openspec/`, `docs/`, `bootstrap/`, `user-stories/` and
`uat/`.

**Stage order.** Stage A (phases 1-3) fills `bootstrap/` and `docs/` with facts and proofs. Stage B (phases
4-5) builds `openspec/` from that evidence. Stage C (phases 6-8) builds `user-stories/` and `uat/` from the
approved baseline. A stage never starts from material that an earlier stage has not produced.

## 4. Evidence protocol

Follow the whole chain: user entry -> interface -> business rules -> data, events and queues -> downstream
handlers -> external effects -> feedback to the user. Compare descriptions with tests, contracts and error
handling, not only with READMEs and names.

For every candidate requirement keep an evidence record:

```yaml
requirement_id: REQ-<DOMAIN>-NNN
capability: <kebab-case-capability>
behavior: "A short statement of the behaviour actually observed"
evidence_status: observed        # observed | verified | inferred | unknown
approval_status: draft           # draft | approved | rejected
sources:
  - repository: <source name>
    commit: "<full Git SHA>"
    path: "<real path>"
    lines: "<verified line range>"
    symbol: "<real symbol>"
    kind: implementation         # implementation | test | contract | documentation | runtime
contradictions: []
unknowns: []
verified_by: null
approved_by: null
approved_at: null
```

- `observed`: follows from code or tests, not checked on a running system.
- `verified`: confirmed by a reproducible check with a saved result. A test that merely exists in the
  repository does not make a rule `verified`.
- `inferred`: a conclusion from indirect data that needs confirmation.
- `unknown`: not enough data.
- `approved` is a separate human decision and is not a synonym of `verified`.

Every reference must resolve in the checkout of its repository at the recorded SHA. For a `DIRTY`
repository state that the working tree differs from the commit; untracked files are not evidence.

Record discrepancies: the interface promises one thing and the backend does another; the contract contradicts
the tests; components interpret a status differently; the code contradicts an ADR; dead or legacy code;
flags that hide behaviour. Record probable defects and technical debt separately; they never become norm
by default.

For every repository x capability pair record the depth of analysis: `not_scanned`, `inventory_only`,
`interfaces_reviewed`, `behavior_traced`, `verified`, or `not_applicable` (only with a recorded search). Do not
quote a coverage percentage when the denominator is unknown.

## 5. OpenSpec baseline

**The store comes first (SPEC-01).** Run `spech store --dry-run`, compare its commands with
`openspec store register --help` of the installed version, then run `spech store`. It registers this
repository as the store `{{STORE_ID}}`, so that other directories can address it with
`--store {{STORE_ID}}`, verifies the registration and saves the transcript in `.spech/store-setup.log`.
Copy the transcript into `bootstrap/BOOTSTRAP-REPORT.md` and commit `.openspec-store/`. If `spech store`
stops, do not improvise other store commands: ask the owner.

1. Capabilities follow business domains and have stable kebab-case names. `frontend`, `backend` or `worker`
   are not capabilities just because repositories are called so.
2. Use the headings `### Requirement:` and `#### Scenario:`. IDs are stable: `REQ-<DOMAIN>-NNN` and
   `SC-<DOMAIN>-NNN-NN`. The ID is the first token of the header text
   (`### Requirement: REQ-<DOMAIN>-NNN <name>`, `#### Scenario: SC-<DOMAIN>-NNN-NN <name>`); OpenSpec
   identifies a requirement by its whole header, so a header never changes after approval. Requirement and scenario text is in **{{LANGUAGE}}**; the syntax and the words
   `SHALL` / `MUST` are never translated.
3. Describe externally observable behaviour, business invariants, constraints, access rights, states and
   reactions to errors - not the structure of classes and methods.
4. Scenarios are checkable `GIVEN / WHEN / THEN` with a concrete initial state and an observable result.
5. State dependencies between capabilities. A requirement that concerns several components is stored once
   and linked to several evidence sources.
6. Two independent controls: (a) structural validation by the CLI; (b) the owner's review. Without (b) the
   result stays `DRAFT` in `bootstrap/DRAFT-SPECS/`.
7. Do not create an OpenSpec Change for behaviour that already exists. The bootstrap creates the starting
   baseline; later new or changed requirements are Changes.
8. The ADR register reflects documented decisions. A conclusion drawn from the implementation may be filed
   as a `proposed` ADR; it never gets `accepted` without the owner.
9. Do not call `apply` and do not archive Changes in the bootstrap.

**Approval by exception (Gate G2).** The owner does not read every line. Prepare a decision document in
which each item has options and an answer field; everything else is approved as a batch. Every batch record
says: "accepted as a batch on the basis of evidence and the agent's checks; the owner did not read it line by
line". No artifact ever says that a person read each requirement or scenario. An empty answer means "not
decided", and the dependent requirements stay `DRAFT`. Decision records are written only after the owner's
answers are committed and the owner confirmed the "as I understood it" summary.

## 6. User stories

Stories are derived from the **approved baseline** and grouped by user goals, not "one requirement = one
story". Reconstruct confirmed roles, goals, triggers and outcomes; do not invent personas or commercial
value. Build `STORY-MAP.md` as actor -> journey -> activity -> step -> story.

Story card: ID `US-<DOMAIN>-NNN`; title; actor; context or trigger; "As a <role>, I want <action>, so that
<observable result>"; business outcome; preconditions; main flow; relevant alternatives; acceptance
criteria; source REQ and SC; dependencies; provenance; status and unknowns. Acceptance criteria are
measurable and add no behaviour beyond the accepted specification. Future functionality is a
`proposal/backlog candidate`. A technical mechanism without a user goal is an `enabler`, never "as the system
I want". Priorities stay `unassigned`. A story is `approved-source` only when its sources are approved;
otherwise it is `PROVISIONAL`. Stories are written in **{{LANGUAGE}}**.

Every document ID in the stories, the map and the index is a working relative link.

This is the **product-level** catalogue. Stories and UAT scenarios that `/spech:derive` later writes inside
an OpenSpec change (`openspec/changes/<change-id>/gsd/user-stories/`, `gsd/uats/`) are a separate, change-local set;
the product-level catalogue is updated only after a change is accepted.

## 7. UAT

UAT answers: can a real user reach the intended business result in the target system? Create
`uat/TEST-STRATEGY.md` (scope, roles, levels, entry and exit criteria, environments, mocks, risk-based
priority, classes `smoke`, `critical-path`, `full-regression`, `negative`, `boundary`,
`security/authorization`, `integration`, evidence formats, exceptions and re-runs).

Fields of a case `UAT-<DOMAIN>-NNN`: id, title, status (`NOT RUN`), source requirements, source scenarios,
source user stories, source ADRs, actor, priority (`pending-owner-review`), type, mode, preconditions, test
data, numbered steps each with an expected result, final expected outcome, environment dependencies,
evidence requirements, limitations.

1. Expected results come from **approved** requirements and scenarios. Code is evidence of what exists, not
   the test oracle.
2. Cover main paths, negative and boundary conditions, roles and rights, data isolation, repeated actions,
   asynchronous processes, recovery and integration failures - only where applicability is confirmed.
3. One case may cover several stories and requirements and several repositories. State the business
   result, not only a status code.
4. Every step can be executed and every result can be checked. Separate the user-visible outcome from
   technical evidence.
5. Synthetic data only, with setup and cleanup. Do not invent URLs, accounts, rights or environment
   settings; unknown facts are `TBD`. E-mail addresses use `example.com`.
6. Design, do not execute. Every case is `NOT RUN`; an unavailable environment is `BLOCKED` or `TBD`, never
   `PASS`.
7. Suites follow user journeys and form the lasting regression catalogue.
8. Cases are written in **English** in a controlled, unambiguous style oriented to ASD-STE100, with no
   claim of certification. IDs, signatures and technical terms are never changed.
9. Mark cases that need a manual step, an external party, special rights or a paid service, with an
   alternative check and the residual risk.

## 8. Traceability and quality

Build the two-way chain `repository + SHA + file and lines -> evidence -> REQ -> SC -> US -> UAT`. List
separately: requirements without evidence or with contradictory evidence; scenarios without UAT and the
justified exceptions; stories without a normative source; UAT without a source; areas studied only at
interface level; unapproved artifacts; dependencies that block UAT.

Every approved scenario is linked to at least one UAT case or to a documented exception that needs the
owner's approval. Every approved story has UAT coverage. Never write "100% covered" or "fully covered".
Record who checked what in three columns: by a script, by reading of an independent agent, by a person.
Reading by an agent is never called a check by a person.

## 9. Gates and blocked work

- **G0 Scope & Tools** - the scope is the table above. Ask the owner when a repository is missing, a path
  is ambiguous, another repository has to be added, or the store cannot be created correctly.
- **G1 Capability Map** - a short map of functional areas, repository coverage, non-obvious boundaries, main
  unknowns.
- **G2 Baseline Approval** - approval by exception as described in section 5.
- **G3 Stories & UAT Review** - stories, cases, gaps and disputed expected results; no priorities or risk
  waivers are set automatically.
- **G4 Bootstrap Acceptance** - coverage matrix, report, real validation output, open questions, confirmed
  repository revisions, residual risks.

Gates are closed only by the owner's words. At a gate, put items one at a time, record answers verbatim,
confirm the "as I understood it" summary before writing to `bootstrap/APPROVALS.md`. When the owner does not
answer, do not stop all work: continue independent read-only analysis and drafts, and mark what depends on
the decision `PROVISIONAL` or `BLOCKED`. Never treat a gate as passed without the owner.

After every phase and before every gate run `spech verify-sources` and put its output with the date into
`bootstrap/BOOTSTRAP-REPORT.md`. A mismatch is reported to the owner; the agent fixes and deletes nothing in
a source repository.

## 10. Definition of done

1. Every source repository is in the inventory with SHA, branch, dirty state and access limits, and was
   studied to the stated depth or is marked as a blocker.
2. This repository is its own Git repository and the registered store `{{STORE_ID}}`, proven by recorded
   command output.
3. Normative requirements have reviewable evidence and the owner's approval; the baseline is structurally
   valid, with stable IDs.
4. Story map and stories with acceptance criteria and links to requirements exist.
5. UAT strategy, suites, cases, data and environment requirements exist; cases are `NOT RUN`.
6. Two-way traceability exists; uncovered, blocked and unapproved areas are listed.
7. `bootstrap/BOOTSTRAP-REPORT.md` states what was checked, what is unknown, coverage, risks, check results,
   questions and proposals for the next Change.
8. No source repository was changed.
9. The owner accepted the result. Otherwise the honest status is **"ready for review, not accepted"**.

## 11. After the bootstrap

This repository stays the maintained source of truth, and everyday work continues in it (its `CLAUDE.md`
describes the workflow): accepted ADR + current baseline -> OpenSpec change (`/openspec-explore`,
`/openspec-propose`) -> `/spech:derive <change-id>` -> human approval -> implementation with GSD Core in the
code repository -> UAT and human acceptance -> OpenSpec sync and archive -> updated baseline and regression
catalogue. When code and specification differ, start a reconciliation; do not rewrite normative
requirements to fit the code.

Adding another source repository later is a new GSD milestone of this project. It is started here with
`/spech:bootstrap <path>`, after `gsd-map-codebase` was run in that repository.
