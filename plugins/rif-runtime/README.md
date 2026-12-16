# rif-runtime

Governed Claude Code capabilities for the RIF Runtime architecture, execution model, and
PromptIR prompt-compilation layer. The plugin ships 12 skills. They reason about the runtime;
they do not execute it. The runtime itself lives in
[`canstralian/mandare`](https://github.com/canstralian/mandare).

## Installation

### Via the plugin CLI

```bash
claude plugin marketplace add canstralian/rif-runtime-marketplace
claude plugin install rif-runtime@rif-runtime-marketplace
```

### Project configuration (`.claude/settings.json`)

```json
{
  "extraKnownMarketplaces": {
    "rif-runtime-marketplace": {
      "source": {
        "source": "github",
        "repo": "canstralian/rif-runtime-marketplace"
      }
    }
  },
  "enabledPlugins": {
    "rif-runtime@rif-runtime-marketplace": true
  }
}
```

## Included skills

Descriptions are taken from each skill's `SKILL.md` frontmatter.

| Skill | Invocation | Purpose |
| --- | --- | --- |
| `rif-runtime` | `/rif-runtime:rif-runtime` | General RIF Runtime engineering skill: architecture, execution lifecycle, governance, evidence, telemetry, and evolution model. |
| `run-rif-runtime` | `/rif-runtime:run-rif-runtime` | Guide execution of RIF Runtime workflows from intent through validation, governance, execution, evidence capture, telemetry, and replay. |
| `architecture-review` | `/rif-runtime:architecture-review` | Review RIF Runtime architecture for structural integrity, boundaries, coupling, failure modes, and evolution risks. |
| `constitution-guardian` | `/rif-runtime:constitution-guardian` | Evaluate proposed changes against RIF Runtime constitutional principles, invariants, and governance boundaries. |
| `documentation-engine` | `/rif-runtime:documentation-engine` | Turn RIF Runtime implementation and decisions into precise, maintainable technical documentation. |
| `governance-review` | `/rif-runtime:governance-review` | Review runtime policies, authority boundaries, execution controls, evidence requirements, and governance decisions. |
| `knowledge-engine` | `/rif-runtime:knowledge-engine` | Organize, retrieve, reconcile, and synthesize RIF Runtime knowledge while distinguishing evidence from inference. |
| `prompt-audit` | `/rif-runtime:prompt-audit` | Audit a PromptBuild artifact against the RIF PromptIR specification: authority resolution, instruction provenance, context isolation, reasoning justification, and replayability. |
| `prompt-compiler` | `/rif-runtime:prompt-compiler` | Compile intent, resolved policy, selected context, and a reasoning policy into a RIF PromptIR document with instruction provenance and an explicit authority resolution. |
| `provider-review` | `/rif-runtime:provider-review` | Evaluate model/provider integrations for capability fit, reliability, cost, security, and portability. |
| `release-manager` | `/rif-runtime:release-manager` | Review and coordinate RIF Runtime release readiness, versioning, changelogs, regression risk, and release evidence. |
| `replay-analysis` | `/rif-runtime:replay-analysis` | Analyze execution traces and evidence to determine whether RIF Runtime behavior is reproducible, explainable, and auditable. |

## Verification

Validate the plugin manifest and directory rules locally:

```bash
claude plugin validate --profile directory plugins/rif-runtime/.claude-plugin/plugin.json
```

From the repository root, the marketplace's own structure check:

```bash
python3 -E scripts/validate.py
```
