# Project Memory Skill

Create and maintain a compact `.project-memory/` folder so another agent can
rebuild and verify a project without repeatedly reading its entire source tree.

The skill separates machine evidence (hashes, lockfiles, fixtures, tests and
goldens) from the small amount of durable architectural knowledge that needs an
agent's judgment.

## Install

For a local Codex installation on Windows:

```powershell
.\install.ps1
```

The default destination is `%USERPROFILE%\.codex\skills\project-memory`.
Use `-Force` only when intentionally replacing an existing installation.

## Use

Ask an agent to use the skill in one of four modes:

```text
Use $project-memory capture for the current project.
Use $project-memory update for the current project.
Use $project-memory audit using only .project-memory.
Use $project-memory rebuild using only .project-memory.
```

- `capture`: create the first project memory package.
- `update`: inspect the semantic Git diff and update only affected records.
- `audit`: assess whether the package is sufficient for a source-free rebuild.
- `rebuild`: implement from the package in phases and verify each phase.

## What is automatic

The bundled `memoryctl.py` provides deterministic operations:

```powershell
python scripts\memoryctl.py init <project-root>
python scripts\memoryctl.py snapshot <project-root>
python scripts\memoryctl.py check <project-root>
python scripts\memoryctl.py fresh <project-root>
```

`snapshot` records source hashes and Git revision. `fresh` checks whether the
current source tree differs from that record. These are suitable for a Git
pre-push or CI guard.

Architecture explanations, contracts, ADRs, and goldens are intentionally not
rewritten by a background job. Let an agent propose those changes from a
semantic diff, then review them.

## Package layout

```text
.project-memory/
  START-HERE.md       reader bootstrap
  REBUILD.md          phased reconstruction plan
  SPEC.md             boundaries and invariants
  contracts/          APIs, schemas, state machines, formats
  fixtures/           representative inputs and required assets
  golden/             expected outputs and snapshots
  evidence/           toolchain, dependencies, manifests
  adr/                durable design decisions
  gaps.md             confirmed unknowns and recovery work
```

See [SKILL.md](SKILL.md) for the operating rules and
[package contract](references/package-contract.md) for the required evidence.
