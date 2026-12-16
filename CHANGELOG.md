# Changelog

The plugin and the marketplace catalog carry separate versions (`CLAUDE.md`,
"Versioning"). This file records both. Tagging a release requires maintainer
approval; no tag exists, so a baseline is named by commit.

## Pinned baseline

`f2686622972bd484a4bb86f1fe6ee4e29c283e1a` (`master`): plugin `rif-runtime`
`1.1.0`, marketplace catalog `1.0.0`. This is the state a rollback of the
plugin returns to. `master` has since moved to
`83428485590a0e8b2523caa77228b2e7b64bfaae` (pull request #8), which differs from
the baseline only in `.github/workflows/pages.yml` and
`.github/workflows/validate.yml` (checked with
`git diff f268662 8342848 --stat`); plugin and marketplace versions there are
unchanged.

## Unreleased: plugin `1.3.0`, marketplace `1.0.1`

Plugin `1.3.0` (changes to what installers receive):

- All twelve skills adopt the security profile (`docs/spec-kit/PROFILE.md`
  `1.2.0`): `Authority and trust`, `Hard blocks`, and the profile's output,
  failure-mode, and integration lines. Six skills (`run-rif-runtime`,
  `release-manager`, `provider-review`, `replay-analysis`, `prompt-audit`,
  `prompt-compiler`) add a capability-specific hard block 7.
- The ten previously generic skills are specialized. Their shared
  `Operating principles`, `Workflow`, and `Output discipline` block is replaced
  by `Inputs`, `Preconditions`, `Evidence requirements`, `Operating procedure`,
  and `Decision criteria`. Output shape and status vocabulary change with it.
- Result precedence is stated in every skill: a hard block sets the result
  first, then `fail`, `insufficient evidence`, `conditional`, `pass`. `pass`
  requires positive evidence for every applicable mandatory check.
  Independent verification is defined.
- `run-rif-runtime`, `release-manager`, and `architecture-review` carry further
  rules found by running them against representative tasks.

Marketplace `1.0.1` (catalog metadata): `homepage` and `repository` now name
`canstralian/mandare`, the runtime repository, in the catalog and in the plugin
manifest.

Not distributed (repository documentation and tooling): `CLAUDE.md` (reduced to
commands, precedence, done criteria and human gates, with its reference sections
moved verbatim to `docs/agents/REFERENCE.md`), the spec
kit under `docs/spec-kit/`, `docs/adr/0001-agent-permission-policy.md`, contract
§1 (identity table), §7, §10, and §13 changes, and the remote-session
SessionStart hook with its permission rules and fixture tests in `.claude/` and
`scripts/`.

### About `1.2.0`

`1.2.0` was an intermediate version on the pull request branch and was never
merged. It is skipped. Whether anyone installed it from a branch checkout is not
verified. `1.3.0` is used so that a client that cached `1.2.0` still sees an
update.

### What was and was not verified for this release

- Ran: the scripts under `scripts/`, a `yaml.safe_load` of every skill
  frontmatter, a section check over every skill, and `claude plugin validate .`.
- Behavioural cases: three skills were run once each against a representative
  task by fresh subagents, before and after the wording changes. This is not
  coverage of the other nine, and the subagents are the same model family that
  wrote the text. The reports are not kept in the repository.
- Not recorded here: a clean install test and a fresh remote-session run of the
  hook.

## Rollback

To return to the baseline, revert the single squashed commit that carries this
release, `ddb4211` (pull request #5 was squash-merged, so there is no merge
commit to revert). A client that already holds `1.3.0` will not treat a lower
version number as an update. If any installs exist, ship the baseline's content
under a new, higher plugin version (for example `1.3.1`) in both version fields,
rather than re-publishing `1.1.0`. Later commits on `master` (for example pull
request #9) are separate and are not undone by reverting `ddb4211`. The
runtime-owned parts of a rollback (anything the runtime persisted from a run of
these skills) are outside this repository.
