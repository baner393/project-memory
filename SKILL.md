---
name: project-memory
description: Create, incrementally maintain, or audit a lean `.project-memory/` package that lets another agent rebuild a software project with minimal token use. Use for architecture capture, project handover, incomplete-project continuity, reproducibility documentation, reconstruction from a folder, or when updating documentation from Git diffs instead of rescanning all source.
---

# Project Memory

Maintain a compact, model-agnostic reconstruction package. Treat executable contracts, fixtures, tests, lockfiles, and verification commands as stronger evidence than prose.

## Modes

Select one mode before editing.

| Mode | Use for | Read first | Write |
|---|---|---|---|
| `capture` | First capture from an existing project | source, tests, build files, Git history | all required package files |
| `update` | A changed project | `manifest.json`, `CURRENT.md`, semantic diff, affected tests | only affected facts |
| `audit` | Prove a package can guide a rebuild | package only; do not read source unless comparing afterward | `reports/reconstruction-audit.md` |
| `rebuild` | Reimplement from a package | `START-HERE.md`, then `REBUILD.md` | implementation and verification evidence |

Use `scripts/memoryctl.py init <project-root>` to create the skeleton, `snapshot` after a meaningful source change, and `check` before claiming the package is complete. Read [references/package-contract.md](references/package-contract.md) only when creating or auditing the package.

This skill is not a daemon. It runs only when an agent explicitly invokes it or
when an external Git/CI/scheduler job runs `memoryctl.py`. Skill discovery alone
does not update a project.

## Update cadence

Use two lanes. Never let an LLM silently rewrite durable project memory.

- **Before committing or in CI:** run `snapshot`; refresh hashes, source revision, lockfile fingerprints, and generated maps. A pre-push hook should run non-writing `fresh` and block stale or uncommitted memory. This costs no LLM tokens.
- **After a semantic diff or on a weekly schedule:** draft changes under `.project-memory/proposals/<revision>.md`. A human or a second audit pass promotes only accepted facts into `CURRENT.md`, contracts, ADRs, or `CHANGELOG.semantic.md`.

Treat a semantic diff as a public contract, configuration/default, state/event, persistence format, external integration, dependency, build command, performance budget, or durable design decision change. Do not create a proposal for formatting, renames with no semantic effect, or internal refactors whose externally observed behavior is unchanged.

Automate only `snapshot`, `check`, and `fresh`; they handle generated evidence
and use a snapshot lock. `fresh` is a non-writing source/manifest comparison
for pre-push or CI gates. Do not automate an LLM's promotion of semantic claims.
Prefer a CI freshness check or a scheduled snapshot to a filesystem watcher. A
watcher causes noisy updates during rebases, dependency installation, and
concurrent agent work.

## Non-negotiable rules

1. Keep `.project-memory/START-HERE.md` below 1,500 tokens. It is the sole bootstrap entry for weak models.
2. Store every factual value in one authoritative file. Link to it elsewhere; never duplicate it.
3. Encode interfaces, configuration, state transitions, events, and formats in machine-readable contracts whenever practical.
4. Preserve behavior with tests, fixtures, golden outputs, and one-command verification. A prose claim without evidence is not a reproduction guarantee.
5. Mark each nontrivial statement `Confirmed`, `Inferred`, or `Unknown`; include the evidence path for `Confirmed` and `Inferred` statements.
6. Do not overwrite existing package files during initialization. Do not invent missing behavior. Record it in `gaps.md`.
7. Do not full-rescan or rewrite the package for ordinary edits. Read the semantic Git diff, changed contracts, tests, and dependencies; update only impacted records.
8. For an incomplete project, record implemented behavior separately from intended behavior. Do not turn a plan, TODO, or stub into a `Confirmed` fact.
9. Treat captured runtimes, operating systems, tools, and lockfiles as a
   reference baseline, not a universal requirement. State the compatible range
   and require verification when an agent substitutes an environment.
10. Default to non-interference. Do not start services, invoke external renderers,
    modify project `input/`, `output/`, `config/`, or `logs/`, free ports, or
    terminate processes during capture/update unless the user explicitly asks.
    Put generated evidence in `.project-memory/` or an isolated temporary path.

## Capture workflow

1. Run `memoryctl.py init` and `snapshot`.
2. Identify the build/run/test commands and lockfiles. Put exact commands in `REBUILD.md` and environment facts in `evidence/`.
3. Write the smallest system model in `SPEC.md`: goal, boundary, startup, persistent state, external dependencies, invariants.
4. Extract public contracts into `contracts/`. Use schemas/tables, not descriptions of source files.
5. Add minimal fixtures and expected outputs. Each critical requirement needs a verification command.
6. Write ADRs only for durable, non-obvious tradeoffs. Write unknowns in `gaps.md`.
7. Write `START-HERE.md` as a deterministic reading and implementation order for an agent with no source access.
8. Run `memoryctl.py check`. Then perform `audit` without source access if practical.

## Update workflow

1. Find the last documented revision in `manifest.json`.
2. Inspect only the Git diff since that revision plus affected tests/contracts/build files.
3. Update contracts before prose; update verification evidence before declaring behavior preserved.
4. Append a short semantic change entry only when the change affects rebuilding, behavior, integration, or a decision.
5. Run `snapshot` and `check`. Keep unchanged documents untouched.
6. If another agent may be changing the project, create a proposal only; do not
   run stateful verification or promote the proposal without explicit scope.

## Rebuild workflow for weak models

Read files in this exact order: `START-HERE.md`, then `REBUILD.md`, then `SPEC.md`, then applicable `contracts/`, then `fixtures/` and `golden/`, and finally `gaps.md`.

Implement in REBUILD phases. After each phase run its listed verifier. Never alter a contract, fixture, or golden file merely to make an implementation pass. If blocked by an unknown, preserve the interface, implement an explicit stub, and report the gap.

## Completion standard

Call a package reproducible only if a clean environment can execute the documented build and verification commands and each required observable behavior is covered by a contract, fixture/golden result, or test. Otherwise call it partially reproducible and list the missing evidence in `gaps.md`.
