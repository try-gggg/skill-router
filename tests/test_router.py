"""
test_router.py - Unit tests for LabelSkillRouter.

Uses unittest.mock.MagicMock to isolate the router from SkillRegistry internals.
Stage 2: pure intersection filter, no scoring.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List
from unittest.mock import MagicMock

import pytest

from skill_router.router import LabelSkillRouter
from skill_router.schema import Skill, SkillSource

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_NOW = datetime(2024, 1, 1, tzinfo=timezone.utc)


def _make_skill(
    skill_id: str,
    labels: List[str] = None,
    enabled: bool = True,
) -> Skill:
    """Build a minimal Skill fixture for testing."""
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
    """Build a LabelSkillRouter backed by a mocked SkillRegistry."""
    registry = MagicMock()
    registry.skills = skills
    return LabelSkillRouter(registry)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_route_no_filters_returns_all_active() -> None:
    """Empty labels list returns all enabled skills."""
    skills = [
        _make_skill("alpha"),
        _make_skill("beta"),
        _make_skill("gamma"),
    ]
    router = _make_router(skills)
    results = router.route([])

    ids = {s.id for s in results}
    assert ids == {"alpha", "beta", "gamma"}
    assert len(results) == 3


def test_route_label_filter_returns_matching_skills() -> None:
    """Label filter narrows results to skills that carry the label."""
    skills = [
        _make_skill("s1", labels=["nlp", "search"]),
        _make_skill("s2", labels=["search"]),
        _make_skill("s3", labels=["nlp"]),
    ]
    router = _make_router(skills)
    results = router.route(["nlp"])

    ids = {s.id for s in results}
    assert ids == {"s1", "s3"}


def test_route_capability_filter_returns_matching_skills() -> None:
    """Single-label filter returns only skills carrying that label."""
    skills = [
        _make_skill("s1", labels=["summarize", "translate"]),
        _make_skill("s2", labels=["translate"]),
        _make_skill("s3", labels=["summarize"]),
    ]
    router = _make_router(skills)
    results = router.route(["translate"])

    ids = {s.id for s in results}
    assert ids == {"s1", "s2"}


def test_route_label_and_capability_intersection() -> None:
    """Multiple labels applied as intersection; only skills satisfying ALL returned."""
    skills = [
        _make_skill("s1", labels=["nlp", "summarize"]),
        _make_skill("s2", labels=["nlp", "translate"]),
        _make_skill("s3", labels=["search", "summarize"]),
        _make_skill("s4", labels=["nlp", "search", "summarize"]),
    ]
    router = _make_router(skills)
    results = router.route(["nlp", "summarize"])

    ids = {s.id for s in results}
    # s1: nlp + summarize ✓  |  s4: nlp + summarize ✓
    assert ids == {"s1", "s4"}


def test_route_max_results_respected() -> None:
    """Result count is capped at max_results."""
    skills = [_make_skill(f"s{i}") for i in range(20)]
    router = _make_router(skills)
    results = router.route([], max_results=5)

    assert len(results) == 5


def test_route_no_match_returns_empty() -> None:
    """A label that matches nothing returns an empty list."""
    skills = [
        _make_skill("s1", labels=["nlp"]),
        _make_skill("s2", labels=["search"]),
    ]
    router = _make_router(skills)
    results = router.route(["nonexistent-label"])

    assert results == []


def test_route_disabled_skills_excluded() -> None:
    """Disabled skills are never returned, even if they match the label."""
    skills = [
        _make_skill("active", labels=["python"], enabled=True),
        _make_skill("disabled", labels=["python"], enabled=False),
    ]
    router = _make_router(skills)
    results = router.route(["python"])

    ids = {s.id for s in results}
    assert ids == {"active"}
    assert "disabled" not in ids


def test_route_empty_registry_returns_empty() -> None:
    """Router with no skills returns an empty list for any query."""
    router = _make_router([])
    assert router.route([]) == []
    assert router.route(["any-label"]) == []
