"""
router.py - LabelSkillRouter: intersection filter over a SkillRegistry.

Returns all enabled skills that have ALL of the requested labels.
No scoring, no ranking — pure filter.
"""

from __future__ import annotations

from typing import List

from base_router import BaseSkillRouter
from models import RoutingContext, RoutingResult
from schema import Skill, SkillRegistry


class LabelSkillRouter(BaseSkillRouter):
    """Filters active skills from a SkillRegistry by label intersection.

    Given a list of labels, returns every enabled skill that carries ALL of
    them. Skills are returned in registry insertion order. No ranking or scoring is applied.

    With an empty labels list, all enabled skills are returned.
    """

    def __init__(self, registry: SkillRegistry) -> None:
        self._registry = registry

    def route(self, labels: List[str], max_results: int = 10) -> List[Skill]:
        """Return enabled skills matching ALL given labels.

        Args:
            labels: Labels every returned skill must carry (intersection).
                    Empty list returns all enabled skills.
            max_results: Cap on the number of results returned.

        Returns:
            List of matching Skill objects, length <= max_results.
        """
        if max_results < 1:
            raise ValueError(f"max_results must be >= 1, got {max_results}")
        label_set = set(labels)
        results = [
            skill
            for skill in self._registry.skills
            if skill.enabled and label_set.issubset(skill.labels)
        ]
        return results[:max_results]
