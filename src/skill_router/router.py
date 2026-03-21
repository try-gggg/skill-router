"""
router.py - Label-based skill router for ClawTower.

Provides LabelSkillRouter which filters skills from a SkillRegistry
by one or more labels (intersection semantics).

Stage 2: pure intersection filter — no scoring, no ranking.
Returns all enabled skills that satisfy ALL requested labels.
With no labels requested, returns all enabled skills.
"""

from __future__ import annotations

from typing import List

from .base_router import BaseSkillRouter
from .schema import Skill, SkillRegistry


class LabelSkillRouter(BaseSkillRouter):
    """
    Routes skills by label intersection.

    Given a SkillRegistry, filters to skills that have ALL the requested
    labels and are enabled. Skills are returned in registry insertion order. No ranking or scoring is applied.

    With an empty labels list, all enabled skills are returned.
    """

    def __init__(self, registry: SkillRegistry) -> None:
        self._registry = registry

    def route(self, labels: List[str], max_results: int = 10) -> List[Skill]:
        """
        Return enabled skills that match ALL the given labels.

        Args:
            labels: Labels that a skill must have ALL of (intersection).
                    Empty list returns all enabled skills.
            max_results: Maximum number of results to return.

        Returns:
            List of matching Skill objects, up to max_results.
        """
        if max_results < 1:
            raise ValueError(f"max_results must be >= 1, got {max_results}")
        results = [
            skill
            for skill in self._registry.skills
            if skill.enabled and all(label in skill.labels for label in labels)
        ]

        return results[:max_results]
