# Package contract

Required layout:

```text
.project-memory/
  START-HERE.md       # reader bootstrap; scope, order, invariants, command index
  REBUILD.md          # phases, commands, required outputs, acceptance per phase
  SPEC.md             # system boundary and stable facts only
  CURRENT.md          # current short architecture view; links, no duplicated facts
  CHANGELOG.semantic.md
  gaps.md             # Unknown/Inferred facts and unavailable dependencies
  manifest.json       # generated inventory and source revision
  contracts/          # schemas, APIs, state/event definitions, formats
  evidence/           # environment, dependencies, test command evidence
  fixtures/           # minimum representative inputs/resources
  golden/             # expected outputs/snapshots
  verify/             # commands/scripts that compare implementation to contracts
  adr/                # immutable ADR-NNNN-name.md records
  reports/            # audit reports
  proposals/          # unapproved semantic-memory updates
```

Minimum content rules:

- `START-HERE.md` has a reader contract: exact reading order, forbidden assumptions, one rebuild command, acceptance command, and links to gaps.
- `REBUILD.md` divides the work into dependency-ordered phases. Each phase names inputs, deliverables, and a pass/fail command.
- `SPEC.md` records system goal, non-goals, actors, external boundaries, invariants, startup/shutdown, and persistence ownership.
- A contract owns a fact. Examples: event names in `events.yaml`, defaults in `config.schema.json`, state transitions in `state-machine.yaml`.
- A golden output is immutable except when a reviewed behavior change updates its contract and changelog entry.
- An ADR has Context, Decision, Consequences, Status, Date, and supersedes/superseded-by links where applicable.
- Each reconstructed assertion has `Status: Confirmed | Inferred | Unknown` and an evidence path. "Implemented" and "Planned" are project progress states, not evidence states.
- Environment captures are reference baselines. Record version, platform, and
  compatibility range; never present them as mandatory unless the project itself
  has that hard constraint.
- Concurrent capture must not touch runtime/project data outside `.project-memory/`.
  Use the snapshot lock; if occupied, leave a proposal and retry later.

## Inspired patterns used deliberately

- **Spec Kit:** Keep intent, implementation phases, and acceptance checks linked. Use its spec → plan → tasks idea only for work that is not yet implemented; do not copy its full per-feature document tree into the reconstruction core.
- **Repomix:** Generate a compact code/structure map for capture-time navigation and token accounting. It is source context, not reconstruction evidence, and must not replace contracts or tests.
- **codebase-context:** Expose a bounded project map first, then let an agent open one relevant contract or example. `START-HERE.md` and `CURRENT.md` serve this role.
- **Gemini Auto Memory:** Stage LLM-derived memory in `proposals/`; review before promotion. Generated manifests can update automatically, semantic claims cannot.

Token budget guidance:

- START-HERE: <=1,500 tokens; CURRENT: <=1,500; semantic entry: <=300; ADR: <=500.
- Never maintain per-file prose unless a file itself is a public contract or build-critical artifact.
- Prefer a 10-line schema/table or command over a 100-line explanation.

Audit matrix:

| Requirement | Evidence needed |
|---|---|
| Build | exact command + lockfile/toolchain version |
| Behavior | contract + fixture + expected result |
| Persistence | format/schema + migration fixture |
| Integration | endpoint/protocol contract + mock or replay |
| UI | interaction steps + deterministic snapshot/tolerance |
| Decision | ADR only if non-obvious and durable |
