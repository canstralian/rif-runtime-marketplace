# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this repository is

A **Claude Code plugin marketplace** for the RIF Runtime project. Its core is a
distribution catalog — JSON manifests and Markdown skill definitions — and the
RIF Runtime itself does not run here. Two things sit alongside the catalog and
are easy to miss:

- `web/` — "forge-exchange-web", a React 19 + Vite + TypeScript site with a real
  build (`npm run build` → `tsc --noEmit && vite build`) and npm dependencies,
  deployed to GitHub Pages by `.github/workflows/pages.yml`.
- `schemas/` — JSON Schemas for PromptIR and PromptBuild.

So "no build step" is no longer true of the repository, only of the catalog.
What testing exists validates the catalog's structure and the conformance
fixtures, not a product.

The RIF Runtime application lives in a **separate** repository
(`canstralian/mandare`, as the manifests and `docs/PROMPT-IR-CONFORMANCE.md` §4
both say). This separation is intentional: the marketplace
handles catalog and distribution; the application handles execution. Do not
import runtime implementation into this repo, and do not assume the runtime's
source is available when reasoning about a skill.

`canstralian/rif-runtime-marketplace` is **this** repository; do not confuse it
with the runtime's. The manifests used to name `canstralian/rif-runtime`; the
maintainer settled on `canstralian/mandare` and the manifest `homepage` and
`repository` fields now say so. If you find the old name anywhere, report it
rather than assuming either name is right.

The Python code is four stdlib-only scripts in `scripts/`, none marked
executable — run them as `python3 scripts/<name>.py`:

| Script | Purpose |
|---|---|
| `validate.py` | Marketplace, plugin, and skill structure |
| `validate_prompt_ir.py` | PromptIR / PromptBuild conformance over `examples/` |
| `test_validator.py` | Self-test for the conformance checker |
| `test_session_start.py` | Fixture tests for `.claude/hooks/session-start.sh` (needs Python 3.11+ and Bash) |

## Constraints

These five rules change what you do. The rest of this file is reference.

| Rule | Why |
|---|---|
| Never factor skill text into a shared include or common file | Each skill is self-contained; the profile's required wording and the lifecycle block are repeated on purpose — [All twelve skills follow the contract shape](#all-twelve-skills-follow-the-contract-shape) |
| Never give a skill a runtime responsibility | Contract §11 — [The Skill Contract](#the-skill-contract) |
| Never report a check as passing unless it ran | Contract §5 evidence discipline |
| Move both plugin-version fields together | `validate.py` enforces it — [Versioning](#versioning) |
| Run the `scripts/` checks before pushing | `validate.yml` runs them, plus a workflow lint — [Validation](#validation) |

## Layout

```text
.
├── .claude-plugin/
│   └── marketplace.json          # Catalog: marketplace metadata + plugin list
├── plugins/
│   └── rif-runtime/
│       ├── .claude-plugin/
│       │   ├── plugin.json       # Plugin manifest
│       │   └── icon.png          # Plugin icon
│       └── skills/
│           └── <skill-name>/
│               └── SKILL.md      # One directory per skill
├── docs/
│   ├── SKILL-CONTRACT.md         # Normative contract every skill must satisfy
│   ├── SKILL-MAPPING.md          # Per-skill boundaries + planned specialization
│   ├── spec-kit/                 # Security profile, skill template, self-assessment
│   └── adr/                      # Architecture decision records
├── scripts/
│   ├── validate.py               # Marketplace, plugin, and skill structure
│   ├── validate_prompt_ir.py     # PromptIR / PromptBuild conformance
│   ├── test_validator.py         # Self-test for the conformance checker
│   └── test_session_start.py     # SessionStart hook behaviour, in isolated fixtures
├── examples/                     # PromptIR documents the conformance check reads
├── tests/                        # Conformant and non-conformant fixtures
├── schemas/                      # JSON Schemas for PromptIR and PromptBuild
├── web/                          # forge-exchange-web: React + Vite site (has its own build)
├── .github/
│   └── workflows/
│       ├── validate.yml          # CI: the checks in scripts/, plus actionlint
│       └── pages.yml             # CI: builds web/ and deploys to GitHub Pages
├── .claude/                      # Agent config: hooks, permissions, ECC bundle
├── CHANGELOG.md                  # Plugin and marketplace changes, the pinned baseline, rollback
├── LICENSE                       # MIT
└── README.md
```

Three tiers, and the boundary between them is load-bearing:

| Tier | Artifact | Responsibility |
|---|---|---|
| Marketplace | `.claude-plugin/marketplace.json` | Catalog and distribution |
| Plugin | `plugins/<name>/.claude-plugin/plugin.json` | Installable capability boundary |
| Skill | `plugins/<name>/skills/<skill>/SKILL.md` | One bounded reasoning capability |

A new capability *area* means a new plugin, not more skills bolted onto
`rif-runtime`. The README names this explicitly: keeping the marketplace from
becoming a monolith is a design goal. A new plugin needs a `skills/` directory
from its first commit, even one holding nothing but a tracked `.gitkeep`:
`validate.py` iterates that path without checking it exists, so a plugin
without it fails with a `FileNotFoundError` rather than a diagnostic. A plugin
that ships only agents or hooks still needs the directory.

## The twelve skills

All live under `plugins/rif-runtime/skills/` and are invoked namespaced as
`/rif-runtime:<skill-name>`.

| Skill | Role |
|---|---|
| `rif-runtime` | Runtime architectural **understanding** capability |
| `run-rif-runtime` | Runtime **execution entry** capability |
| `architecture-review` | Boundaries, coupling, failure modes, evolution risk |
| `constitution-guardian` | Invariants, authority boundaries, prohibited changes |
| `governance-review` | Policies, authority, controls, evidence requirements |
| `knowledge-engine` | Retrieval, reconciliation, synthesis, provenance |
| `provider-review` | Provider/model capability, reliability, cost, portability |
| `replay-analysis` | Trace reproducibility, explainability, reconciliation |
| `documentation-engine` | Validated implementation/decisions → documentation |
| `release-manager` | Versioning, regression risk, release readiness |
| `prompt-audit` | PromptIR / PromptBuild conformance auditing |
| `prompt-compiler` | PromptIR compilation into PromptBuild output |

`rif-runtime` and `run-rif-runtime` are deliberately distinct — understanding
versus execution — and must not collapse into each other.

## All twelve skills follow the contract shape

**Read this before editing any `SKILL.md`.**

Every skill carries the full reference template from `docs/SKILL-CONTRACT.md`
plus the two security sections from `docs/spec-kit/PROFILE.md`: `## Purpose`,
`## Scope boundary`, `## Authority and trust`, `## Hard blocks`, `## Inputs`,
`## Preconditions`, `## Evidence requirements`, `## Operating procedure`,
`## Decision criteria`, `## Output`, `## Validation`, `## Failure modes`,
`## Concurrency`, and `## RIF integration`. The ten skills other than
`prompt-audit` and `prompt-compiler` were specialized in plugin `1.3.0`: their
generic `Operating principles` / `Workflow` / `Output discipline` block is gone,
and each `## Operating procedure` is built from that skill's checklist in
`docs/SKILL-MAPPING.md`, "Immediate specialization requirements". Two things
repeat across skills on purpose:

- the profile's required wording (`## Authority and trust`, and the first six
  hard blocks), so conformance can be read by eye;
- the `## RIF Runtime mental model` lifecycle block, identical in the ten.

Everything else is capability-specific. Only three procedures (`run-rif-runtime`,
`release-manager`, `architecture-review`) have been run, once each, against a
representative task by subagents of the same model family (`CHANGELOG.md`;
`docs/spec-kit/ASSESSMENT.md` §9). The other nine have not.

- **Do not** factor shared text into an include or a common file. Each skill
  stays self-contained and diverges as its capability does.
- **Do** consult the matching section of `docs/SKILL-MAPPING.md` when asked to
  improve a skill; it lists the checks the procedure should cover.
- **Do** preserve the common contract (evidence discipline, output shape, scope
  boundary) and the profile's sections while changing the analysis.
- **Do not** weaken a hard block or the authority wording to fit a task. That is
  a material change (§14) and a `PROFILE.md` change.

## The Skill Contract

`docs/SKILL-CONTRACT.md` is normative for anything under `skills/`. Well-meaning
edits break these rules most often:

**Evidence discipline (§5).** Every claim must be classifiable as *observed*,
*repository fact*, *derived*, or *inference*. Never assert that a validation,
test, or execution succeeded unless it ran. Report insufficient evidence as
insufficient; do not fill the gap.

**Runtime integration boundary (§11).** The runtime — not a skill — owns
orchestration, mode selection, context construction, governance enforcement,
budget accounting, capability gating, provider/model routing, scheduling,
execution, evidence persistence, telemetry, replay, and durable state. A skill
may *recommend* or *report*. It must never duplicate authoritative runtime state
or bypass runtime governance. Skill text that claims anything on that list
violates the contract.

**Scope boundary (§2).** Each skill must state what it does *not* own.

**Graded outcomes (§7).** Use `pass` / `fail` / `conditional` /
`insufficient evidence` / `not applicable` instead of forcing a binary.

**Evolution (§14).** Changing a capability materially means updating its
contract and version, not silently widening scope.

The "Reference template" section at the end of `SKILL-CONTRACT.md` is the
canonical shape for a specialized skill. Use it verbatim as the section skeleton.

**Spec kit (`docs/spec-kit/`).** `PROFILE.md` adds security requirements on top
of the contract: authority tiers, six hard blocks, and a defense for each of
injection vectors A to I. `TEMPLATE.md` is the contract skeleton plus the two
sections that profile adds (`## Authority and trust`, `## Hard blocks`).
`ASSESSMENT.md` scores the twelve skills strictly. All twelve have adopted the
profile and were then specialized (plugin `1.3.0`). On the assessment's reading
no hard trigger fires, but all still fail the security gate, narrowly and on
runtime-owned criteria.
Three things to remember:

- Editing a skill is a material change (§14) and bumps both plugin-version
  fields. New or changed skill text must keep the profile's sections.
- Its verdict words (`GREENLIGHT`, `CONDITIONAL`, `SECURITY_FAIL`) grade a
  skill's *specification*. The §7 outcomes grade a skill's *subject*. Never
  put the first set in a skill's output statuses.
- It is a self-assessment. Do not cite it as an independent verdict.

## The shared runtime mental model

Every skill body carries this lifecycle as its reference model. Keep the stage
names and ordering consistent if you reproduce it:

```text
Intent → Orchestrator → Mode validation → Memory retrieval →
Context construction → Governance evaluation → Budget accounting →
Capability gates → Execution → Evidence ledger → Telemetry →
Replay → Documentation
```

When a task crosses these boundaries, name the affected stages and invariants.

## Conventions

**Skill frontmatter.** Minimal YAML, exactly two keys today:

```yaml
---
name: architecture-review
description: Review RIF Runtime architecture for structural integrity, boundaries, coupling, failure modes, and evolution risks.
---
```

`name` **must** match the containing directory name exactly, and unquoted —
`validate.py` compares it as raw text. `description` is a single sentence
stating the capability and its decision boundary — it names a capability, never
a model, provider, or implementation detail. Quote the description if it
contains `: `, as `rif-runtime`'s does; unquoted, such a line is invalid YAML
and no check in this repository catches it.

`SKILL-CONTRACT.md` §1 is the normative source for the four identity fields:
which of them live in frontmatter, which lives in the body, which is deferred,
and which two `validate.py` actually checks. It used to read as though all four
belonged in frontmatter; it no longer does.

Every skill carries the sections listed under "All twelve skills follow the
contract shape". Use any of them as the pattern; `prompt-audit` and
`prompt-compiler` were the first and carry the most depth.

`prompt-compiler` reports `complete` / `failed` / `insufficient inputs`, not the
§7 outcomes, because its product is an artifact (`PROFILE.md` §7). Do not
"fix" that.

**Directory naming.** Lowercase kebab-case. The directory name, frontmatter
`name`, and the invocation `/rif-runtime:<name>` are always the same string.

**Output discipline.** Skills instruct: *Assumptions → Decision →
Recommendation → Trade-offs → Validation*. The fuller contract output shape
(§8) is Status / Assumptions / Findings / Evidence / Decision / Recommendation /
Trade-offs / Validation / Unresolved questions.

**Markdown.** Fenced code blocks carry a language tag (`text` for diagrams and
directory trees). Documents lead with a `#` H1.

**Python.** The `scripts/` checks are stdlib-only. Keep them that way — there is
no `requirements.txt` and no Python lockfile. This says nothing about `web/`,
which has its own `package.json` and npm dependencies.

## Adding a skill

1. `mkdir plugins/rif-runtime/skills/<skill-name>/`
2. Write `SKILL.md` with frontmatter whose `name` matches the directory, and a
   body following the reference template in `docs/SKILL-CONTRACT.md`.
3. Add a row to the table in `docs/SKILL-MAPPING.md` — primary role, owns, must
   not own, concurrency, verification. A skill without a mapping entry has no
   declared boundary.
4. Add the `/rif-runtime:<skill-name>` line to the README's skill list and the
   directory to the README's tree.
5. Bump the plugin version — a new skill changes distributable behavior. That
   value lives in **two** fields that must move together:
   `plugins/rif-runtime/.claude-plugin/plugin.json` → `version`, and
   `.claude-plugin/marketplace.json` → `plugins[0].version`. See
   [Versioning](#versioning).
6. Run validation (below). `validate.py` covers **part** of this list: step 2's
   `SKILL.md` existence, frontmatter presence, `name`/directory agreement as
   written, and a `description` field with non-empty raw text — not a decoded
   YAML value; and step 5's version pair. It does **not** cover the
   body structure in step 2, the mapping entry in step 3, or the README edits in
   step 4 — hand-check those.

## Validation

`.github/workflows/validate.yml` runs these scripts from the repository root on
every push and pull request, and on manual dispatch, plus an `actionlint` job over
the workflows. Run them yourself before pushing:

```bash
python3 -E scripts/validate.py                     # prints "Marketplace structure: OK (12 skills)"
python3 scripts/validate_prompt_ir.py --strict examples/
python3 scripts/test_validator.py
python3 -E -B scripts/test_session_start.py       # SessionStart hook, in isolated fixtures
```

CI runs all of these with `-E`: a shell can carry an inherited `PYTHONOPTIMIZE`,
which fakes a pass of `validate.py` — see below. The conformance scripts contain
no `assert` statements, so the flag changes nothing for them, and the commands
above omit it there.

`claude plugin validate .` additionally runs the full Claude Code marketplace
validation, which CI does not.

A second workflow, `.github/workflows/pages.yml`, builds `web/` — `npm install`
then `npm run build` (`tsc --noEmit && vite build`). What it does depends on the
trigger:

| Trigger | Builds | Deploys to GitHub Pages |
|---|---|---|
| Pull request touching `web/**` or the workflow file | Yes | No |
| Push to `master` touching those paths | Yes | Yes |
| Manual `workflow_dispatch`, from `master` | Yes | Yes |
| Manual `workflow_dispatch`, from any other branch | Yes | No — artifact upload and deployment are skipped |

Both Pages artifact upload and the `deploy` job require a non-pull-request
event on `refs/heads/master`. A manual dispatch from a feature branch builds
that branch's `web/` but does not upload a Pages artifact or deploy it. The
`github-pages` environment may impose additional restrictions; those are GitHub
settings this repository does not define, so do not infer them from the workflow.

None of the `scripts/` checks touch `web/`, and the Pages build does not touch
the catalog. If you change `web/`, build it yourself; `validate.py` passing says
nothing about it.

Local install test from inside Claude Code:

```text
/plugin marketplace add .
/plugin install rif-runtime@rif-runtime-marketplace
```

**What `validate.py` checks.** The marketplace name, owner type, and a non-empty
plugin list; that each catalog entry has a non-empty `name`; that each
`plugins[].source` directory exists and contains `.claude-plugin/plugin.json`;
that each plugin manifest's `name` **and `version`** match its catalog entry; and,
for every skill directory, that `SKILL.md` exists, opens with a `---` fenced
frontmatter block, and carries a `name` matching its directory and a
`description` with text after the colon. It prints the skill count it validated.

Those last two are **raw-text** comparisons, not YAML ones: the script matches
`^(\w+):\s*(.+)$` against the frontmatter lines and never parses them. So the
`name` must equal the directory name *as written* — `name: "architecture-review"`
fails against directory `architecture-review`, because the quotes are part of
the matched string. So `name` is always unquoted.

`description` is the opposite case, and the rule is not "unquoted": quote it
whenever its text contains a colon followed by a space, or any other character
YAML reads as structure. `rif-runtime`'s description does (`…engineering
skill: understand…`), and unquoted it is **not valid YAML** — `yaml.safe_load`
raises `ScannerError` on it, because a plain scalar cannot contain `: `. It sat
in the tree that way until master quoted it. `validate.py` never noticed, in
either state, because it does not parse YAML — see below.

**What it still does not check.** Verify these by hand:

- Skill *body* structure. Frontmatter is matched line by line; the body is not
  read at all. Nothing enforces the reference template or the output contract.
- That the frontmatter is valid YAML, or that `description` decodes to anything.
  Confirmed: both `description: ""` and an unterminated `description: "Review…`
  pass, because two quote characters and an unclosed quote are both non-empty
  raw text. This is not hypothetical — `rif-runtime/SKILL.md` carried an
  unquoted description containing `: `, which `yaml.safe_load` rejects, and
  `validate.py` reported `OK` on every run until master quoted it. Read the
  frontmatter yourself, or parse it.
- README consistency with the skill list or directory tree.
- The top-level marketplace `version` — only the plugin version pair is
  compared.

**What failure looks like.** Every failure is an unhandled traceback and a
non-zero exit, never a purpose-built diagnostic. Which exception you get depends
on where the script gives up:

| Broken input | Exception |
|---|---|
| `.claude-plugin/marketplace.json` missing | `FileNotFoundError` — it is read before the first assert |
| A catalog plugin whose source directory has no `skills/` | `FileNotFoundError` — `skills/` is iterated, never existence-checked |
| Malformed JSON in either manifest | `json.decoder.JSONDecodeError` |
| Missing `name`, `owner`, or `plugins` key | `KeyError` |
| Empty plugin list or entry `name`, missing source directory, missing `plugin.json`, name or version mismatch, missing or malformed `SKILL.md` frontmatter | `AssertionError` |

The assertions carrying a message — version mismatch, skill name/directory
disagreement, missing description — print it with the traceback.

**Never run any of them under `python -O`.** That flag strips every assert, and
these scripts are almost entirely asserts. A missing source *directory* or
plugin *manifest* is caught by an assert rather than by a file read, so `-O`
skips those existence checks too. Against a manifest whose `plugin.json` name
disagrees with its catalog entry — which the normal invocation rejects with exit
1 — `python3 -O scripts/validate.py` prints `Marketplace structure: OK` and
exits 0.

**The `PYTHONOPTIMIZE` environment variable does the same thing silently.** It
needs no flag on the command line, so a validator invoked from a script or CI
step inherits it and reports a false pass. Anything that runs these scripts
unattended should invoke `python3 -E`, which ignores `PYTHON*` variables;
`.claude/hooks/session-start.sh` does. Confirmed: with `PYTHONOPTIMIZE=1` a
version desync prints `Marketplace structure: OK (12 skills)` and exits 0, while
`python3 -E` fails it correctly.

## Versioning

The plugin sits at `1.3.0` and the marketplace at `1.0.1`. They are **two
distinct version identities** spread over three fields, not three copies of one
number — and the current values show it.

**Plugin version** — one value, duplicated in two fields that must always match:

- `plugins/rif-runtime/.claude-plugin/plugin.json` → `version`
- `.claude-plugin/marketplace.json` → `plugins[0].version`

Bump it whenever the plugin's distributable behavior changes: a skill added,
removed, or materially rewritten. Updating one field and not the other leaves
the catalog advertising a version the plugin manifest does not claim.
`validate.py` now enforces the pair and fails with a message naming both values,
so a desync breaks CI rather than shipping silently.

**Marketplace version** — the catalog's own version, independent of the plugin:

- `.claude-plugin/marketplace.json` → top-level `version`

Bump it when the catalog itself changes: a plugin added or removed, marketplace
metadata reworked. Adding a skill to an existing plugin does not by itself
require a marketplace bump — which is why the plugin has moved to `1.3.0` while
the marketplace stays at `1.0.1`, which moved only because its `homepage` and
`repository` metadata changed. Nothing validates this field.

`CHANGELOG.md` records each plugin or marketplace change, names the pinned
baseline by commit (no tag exists), and carries the rollback note. Update it in
the same commit as a version bump. `1.2.0` was an unreleased intermediate
version on a branch and was skipped; do not reuse it.

Owner and repo metadata are likewise duplicated across both manifests
(`canstralian`, `https://github.com/canstralian/mandare`, MIT). Change them
in both or neither.

## Working style in this repo

- Keep changes small, documentation-shaped, and reviewable. Match the measured,
  specification-like prose in `docs/` — it is deliberate, not verbose.
- Follow Conventional Commits (`docs:`, `feat:`), as in
  `docs: define RIF skill contract`.
- Nothing here executes at review time. Any statement about runtime behavior is
  a claim about the *other* repository. Label it as inference unless you
  inspected that source.
