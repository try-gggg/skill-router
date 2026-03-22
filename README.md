# Label Skill Router

Skill routing based on labels for ClawTower — part of the ClawTower project.

## Structure

```
.
├── src/
├── tests/
├── requirements.txt
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
```

## Repository Structure Notes

This repository contains two `LabelSkillRouter` implementations:

- **`src/router.py`** — A standalone reference implementation. It is not installed as part of the package and is intended for reference and experimentation only.
- **`src/skill_router/`** — The installable package. This is the production implementation and the one you should use in any real project.

Both implementations are kept in sync intentionally so that `src/router.py` can serve as a readable, dependency-light reference.

## Design Decisions

### 2026-03-21 — Router Interface is Implementation-Agnostic

All router implementations must satisfy the `BaseSkillRouter` ABC:
```python
class BaseSkillRouter(ABC):
    @abstractmethod
    def route(self, labels: List[str], max_results: int = 10) -> List[Skill]: ...
```

Consumer code must only depend on `BaseSkillRouter` — never on a concrete class directly. This ensures future routers (capability-based, graph-based, etc.) are drop-in replacements.

Note: `RoutingContext` and `RoutingResult` are optional convenience wrappers defined in `src/models.py`. They are not part of the router protocol and are not required by `BaseSkillRouter`.

The CLI accepts `--router-type` (default: `label`) to select the implementation at runtime.

### 2026-03-22 — Initial Label Taxonomy for Workspace Skills

The following label set was approved by Richard on 2026-03-22 and applied to all 23 workspace skills registered in the ClawTower skill registry.

**Label Set (11 labels — controlled vocabulary):**

| Label | Meaning |
|---|---|
| `coding` | Writing, reviewing, or refactoring code |
| `git` | Git/VCS operations, repos, PRs, commits |
| `deploy` | Systemd services, RPM builds, COPR packaging |
| `storage` | Cloud storage (COS), file sync (Syncthing), Dropbox |
| `comms` | Email, messaging, external communication |
| `credential` | Secrets, API keys, tokens, auth |
| `orchestration` | Sub-agent spawning, parallel execution, DAG planning |
| `review` | Code review, audit, quality checks |
| `testing` | Test planning, running, analysis |
| `skill-meta` | Skills about skills — registry, routing, extraction |
| `education` | Learning, revision, spaced repetition |

**Skill → Label Mapping:**

| Skill | Labels | Category |
|---|---|---|
| codeberg-cli | `git` | vcs |
| codeberg-dev-workflow | `git` | vcs |
| coding-principles | `coding`, `review` | coding |
| copr-cli | `deploy` | packaging |
| cos-cmd | `storage` | storage |
| credential-manager | `credential` | infra |
| deploy | `deploy` | infra |
| external-api-scraper | `coding` | data |
| gitea-api | `git` | vcs |
| ib-history-revision | `education` | education |
| mcp-server-setup | `coding`, `deploy` | coding |
| meaningful-tests | `testing`, `review` | testing |
| opencode-controller | `coding`, `orchestration` | coding |
| parallel-subagent-coordinator | `orchestration` | orchestration |
| recommander-test-pipeline | `testing`, `coding` | testing |
| review-timeout-guard | `review`, `orchestration` | review |
| rpm-packaging | `deploy` | packaging |
| sendclaw | `comms` | comms |
| skill-test-analytics | `testing`, `skill-meta` | skill-meta |
| skill-test-planner | `testing`, `skill-meta` | skill-meta |
| skill-test-runner | `testing`, `skill-meta` | skill-meta |
| subagent-spawn | `orchestration` | orchestration |
| syncthing | `storage` | storage |

**Constraints:**
- Each skill gets 1–3 labels maximum. No label inflation.
- Workflow-orchestration skills (alpha-coding-workflow, doc-push, staged-fix-workflow, etc.) are excluded from label routing — they are invoked by name, not by label.
- `workflow` is intentionally not a label — it is expressed via `category` only.
- `git` and `deploy` are not split further until non-Codeberg or non-Linux targets are introduced.

**Validated:** Router tested end-to-end against live SQLite registry on 2026-03-22. `education` returns 1 match; `coding` returns 5 matches. Intersection semantics confirmed correct.

### 2026-03-21 — Label Taxonomy is Human-Managed

Labels are a controlled vocabulary managed by the project owner (Richard). They are not auto-generated or inferred.

**Policy:**
- Any new label, rename, merge, or deprecation requires explicit approval before being applied
- The goal is to keep labels meaningful, concise, and non-redundant
- When a label change is needed, open a proposal describing the change and rationale
- The AI assistant must consult the owner before modifying or extending the label set

**Rationale:** Uncontrolled label growth leads to bloat, duplicates, and loss of routing precision. A small, curated label set is more reliable than a large organic one.
