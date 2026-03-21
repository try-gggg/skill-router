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

### 2026-03-21 — Label Taxonomy is Human-Managed

Labels are a controlled vocabulary managed by the project owner (Richard). They are not auto-generated or inferred.

**Policy:**
- Any new label, rename, merge, or deprecation requires explicit approval before being applied
- The goal is to keep labels meaningful, concise, and non-redundant
- When a label change is needed, open a proposal describing the change and rationale
- The AI assistant must consult the owner before modifying or extending the label set

**Rationale:** Uncontrolled label growth leads to bloat, duplicates, and loss of routing precision. A small, curated label set is more reliable than a large organic one.
