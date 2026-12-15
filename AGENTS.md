# AGENTS.md

`AGENTS.md` is the single source of agent instructions for this repository; `CLAUDE.md`
imports it. Guidance for agents working in this repository. Reference material (layout, skill list,
contract details, what `validate.py` does and does not check) lives in
[`docs/agents/REFERENCE.md`](docs/agents/REFERENCE.md). Read the section named below before
the matching task.

## What this repository is

A **Claude Code plugin marketplace** for RIF Runtime: a catalog of JSON manifests and Markdown
skills, plus `web/` (a React 19 + Vite site with its own npm build, deployed to GitHub Pages)
and `schemas/` (PromptIR and PromptBuild). The runtime itself lives in `canstralian/mandare`.
Never import runtime code here or assume its source is available. If you find the old name
`canstralian/rif-runtime`, report it.

## Commands

The four stdlib-only checks `validate.yml` runs (it adds an `actionlint` job), from the
repository root. The scripts are not marked executable, and `test_session_start.py` needs
Python 3.11+ and Bash. CI runs all four with `-E`; locally it matters only for the two that
use `assert`. They validate catalog structure and conformance fixtures, not a product.

```bash
python3 -E scripts/validate.py                     # prints "Marketplace structure: OK (12 skills)"
python3 scripts/validate_prompt_ir.py --strict examples/
python3 scripts/test_validator.py
python3 -E -B scripts/test_session_start.py
```

Never run `validate.py` under `python -O` or with `PYTHONOPTIMIZE` set: it is mostly
`assert`s and then reports a false pass. `-E` guards it against an inherited `PYTHONOPTIMIZE`.
When you change `web/`, also run `npm run build` in `web/`, because none of these checks
touch it.

## Constraints

| Rule | Read first |
|---|---|
| Never factor skill text into a shared include or common file | REFERENCE: "All twelve skills follow the contract shape" |
| Never give a skill a runtime responsibility (contract §11) | REFERENCE: "The Skill Contract" |
| Never report a check as passing unless it ran (contract §5) | — |
| Move both plugin-version fields together | "Versioning" below |
| Run the `scripts/` checks before pushing | "Commands" above |

Before editing any `SKILL.md`, read REFERENCE sections "All twelve skills follow the contract
shape", "The Skill Contract" and "Conventions". Before adding a skill, read "Adding a skill";
before adding a plugin, read "Layout" (a plugin needs a `skills/` directory from its first
commit). Before stating anything about runtime behaviour, read "Working style in this repo":
the runtime lives in another repository, so label such claims as inference unless you
inspected its source.

## Versioning

- **Plugin version**: `plugins/rif-runtime/.claude-plugin/plugin.json` → `version` and
  `.claude-plugin/marketplace.json` → `plugins[0].version`. One value, two fields, which must
  move together. Bump it when distributable behaviour changes: a skill added, removed or
  materially rewritten. Editing a skill is material (contract §14).
- **Marketplace version**: top-level `version` in `marketplace.json`. Bump it when the catalog
  itself changes. Nothing validates it.
- Update `CHANGELOG.md` in the same commit as a bump. Never reuse `1.2.0`. Full rationale:
  REFERENCE, "Versioning".

## Precedence when instructions collide

1. Human gates (below), `docs/spec-kit/PROFILE.md` hard blocks and authority wording
2. `docs/SKILL-CONTRACT.md` (normative for anything under `skills/`)
3. This file, then `docs/agents/REFERENCE.md`
4. Repo-local skills in `.claude/skills/` (the generated `rif-runtime-marketplace-conventions`
   skill is older than this file; where they differ, this file wins)
5. Plugin and global skills and personal style guidance

On a safety or authority conflict the stricter rule wins, whatever its rank; report the
conflict instead of resolving it silently. Skills add procedure, never authority.

## Done criteria

- The four commands above exit 0, run in this session, with output captured. `validate.py`
  prints the expected skill count.
- Checks `validate.py` does not make are verified by hand: skill body structure,
  frontmatter that parses as YAML, the `docs/SKILL-MAPPING.md` entry, and README consistency.
- A plugin version bump touches both plugin fields; any version bump, plugin or marketplace,
  touches `CHANGELOG.md`.
- Commits follow Conventional Commits (`docs:`, `feat:`).

## Human gates

- Merging to `master` (which deploys Pages when `web/` changes) and tagging a release need
  maintainer approval.
- Weakening a hard block or the profile's authority wording is a material `PROFILE.md` change
  for the maintainer to decide. Never do it to fit a task.
- `docs/spec-kit/ASSESSMENT.md` is a self-assessment. Never cite it as an independent verdict,
  and never put its verdict words (`GREENLIGHT`, `CONDITIONAL`, `SECURITY_FAIL`) in a skill's
  output statuses.
