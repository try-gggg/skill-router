"""
test_router.py - Unit tests for LabelSkillRouter.

Uses unittest.mock.MagicMock to isolate the router from SkillRegistry internals.
Tests cover: no-match, partial match, full match, empty labels returns all,
max_results cap, and disabled skills excluded.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List
from unittest.mock import MagicMock

import pytest

from base_router import BaseSkillRouter
from router import LabelSkillRouter
from models import RoutingContext, RoutingResult
from schema import Skill, SkillRegistry, SkillSource

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_NOW = datetime(2024, 1, 1, tzinfo=timezone.utc)


def _make_skill(
    skill_id: str,
    labels: List[str] = None,
    enabled: bool = True,
) -> Skill:
    """Build a minimal Skill fixture."""
    return Skill(
        id=skill_id,
        name=skill_id.replace("_", " ").title(),
        description=f"Test skill: {skill_id}",
        labels=labels or [],
        version="1.0.0",
        enabled=enabled,
        source=SkillSource.INTERNAL,
        entrypoint=f"skills/{skill_id}/SKILL.md",
        updated_at=_NOW,
    )


def _make_router(skills: List[Skill]) -> LabelSkillRouter:
    """Build a LabelSkillRouter backed by a MagicMock registry."""
    registry = MagicMock(spec=SkillRegistry)
    registry.skills = skills
    return LabelSkillRouter(registry)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_no_match_returns_empty() -> None:
    """A label present in no skill returns an empty list."""
    router = _make_router([
        _make_skill("s1", labels=["nlp"]),
        _make_skill("s2", labels=["search"]),
    ])
    assert router.route(["nonexistent"]) == []


def test_partial_label_match_excluded() -> None:
    """A skill with only some of the requested labels is excluded (intersection)."""
    router = _make_router([
        _make_skill("s1", labels=["nlp", "search"]),
        _make_skill("s2", labels=["nlp"]),           # missing "search"
        _make_skill("s3", labels=["search"]),          # missing "nlp"
    ])
    results = router.route(["nlp", "search"])
    assert [s.id for s in results] == ["s1"]


def test_full_label_match_returned() -> None:
    """Skills carrying ALL requested labels are returned."""
    router = _make_router([
        _make_skill("s1", labels=["nlp", "summarize"]),
        _make_skill("s2", labels=["nlp", "summarize", "translate"]),
        _make_skill("s3", labels=["nlp"]),
    ])
    results = router.route(["nlp", "summarize"])
    ids = {s.id for s in results}
    assert ids == {"s1", "s2"}


def test_empty_labels_returns_all_enabled() -> None:
    """Empty label list returns every enabled skill (no filter applied)."""
    router = _make_router([
        _make_skill("s1"),
        _make_skill("s2"),
        _make_skill("s3", enabled=False),
    ])
    results = router.route([])
    ids = {s.id for s in results}
    assert ids == {"s1", "s2"}


def test_max_results_cap_respected() -> None:
    """Result list is capped at max_results even when more skills match."""
    skills = [_make_skill(f"s{i}") for i in range(20)]
    router = _make_router(skills)
    results = router.route([], max_results=5)
    assert len(results) == 5


def test_max_results_zero_raises() -> None:
    """route() raises ValueError when max_results=0."""
    router = _make_router([_make_skill("s1")])
    with pytest.raises(ValueError, match="max_results must be >= 1"):
        router.route([], max_results=0)


def test_max_results_negative_raises() -> None:
    """route() raises ValueError when max_results is negative."""
    router = _make_router([_make_skill("s1")])
    with pytest.raises(ValueError, match="max_results must be >= 1"):
        router.route([], max_results=-1)


def test_disabled_skills_excluded() -> None:
    """Skills with enabled=False are never returned, even when labels match."""
    router = _make_router([
        _make_skill("active", labels=["python"], enabled=True),
        _make_skill("disabled", labels=["python"], enabled=False),
    ])
    results = router.route(["python"])
    ids = {s.id for s in results}
    assert ids == {"active"}
    assert "disabled" not in ids


def test_single_label_filter() -> None:
    """Single-label filter returns only skills that carry that label."""
    router = _make_router([
        _make_skill("s1", labels=["python", "testing"]),
        _make_skill("s2", labels=["python"]),
        _make_skill("s3", labels=["testing"]),
    ])
    results = router.route(["python"])
    ids = {s.id for s in results}
    assert ids == {"s1", "s2"}


def test_routing_context_and_result_models() -> None:
    """RoutingContext and RoutingResult are usable and hold correct data."""
    skills = [_make_skill("s1", labels=["nlp"])]
    ctx = RoutingContext(labels=["nlp"], max_results=5)
    result = RoutingResult(skills=skills, matched_labels=["nlp"])

    assert ctx.labels == ["nlp"]
    assert ctx.max_results == 5
    assert len(result.skills) == 1
    assert result.matched_labels == ["nlp"]


def test_label_router_implements_base_interface() -> None:
    """LabelSkillRouter must be an instance of BaseSkillRouter (ABC contract)."""
    router = _make_router([_make_skill("s1", labels=["nlp"])])
    assert isinstance(router, BaseSkillRouter)


# ---------------------------------------------------------------------------
# Tests for SkillRegistry.find_by_label()
# ---------------------------------------------------------------------------


def test_find_by_label_returns_matching_skills() -> None:
    """find_by_label returns only skills that carry the requested label."""
    registry = SkillRegistry(skills=[
        _make_skill("s1", labels=["python", "testing"]),
        _make_skill("s2", labels=["python"]),
        _make_skill("s3", labels=["devops"]),
    ])
    results = registry.find_by_label("python")
    ids = {s.id for s in results}
    assert ids == {"s1", "s2"}
    assert "s3" not in ids


def test_find_by_label_includes_disabled_skills_when_opted_in() -> None:
    """find_by_label with enabled_only=False includes disabled skills."""
    registry = SkillRegistry(skills=[
        _make_skill("active", labels=["python"], enabled=True),
        _make_skill("disabled", labels=["python"], enabled=False),
        _make_skill("other", labels=["devops"], enabled=True),
    ])
    # Default (enabled_only=True) excludes disabled
    default_results = registry.find_by_label("python")
    default_ids = {s.id for s in default_results}
    assert "active" in default_ids
    assert "disabled" not in default_ids

    # enabled_only=False includes disabled skills
    all_results = registry.find_by_label("python", enabled_only=False)
    all_ids = {s.id for s in all_results}
    assert "active" in all_ids
    assert "disabled" in all_ids
    assert "other" not in all_ids
