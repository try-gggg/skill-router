"""
base_router.py - Abstract base interface for all skill router implementations.

Consumers must depend only on BaseSkillRouter + RoutingContext/RoutingResult,
never on concrete implementations like LabelSkillRouter directly.
Future routers (CapabilityRouter, GraphRouter, etc.) are drop-in replacements.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from .schema import Skill


class BaseSkillRouter(ABC):
    """Abstract base for all skill router implementations.

    Consumers must depend only on this interface, not on concrete implementations.
    Future routers (CapabilityRouter, GraphRouter, etc.) are drop-in replacements.
    """

    @abstractmethod
    def route(self, labels: List[str], max_results: int = 10) -> List[Skill]:
        """Filter and return skills matching the given routing context.

        Args:
            labels: Labels every returned skill must carry (intersection).
                    Empty list returns all enabled skills.
            max_results: Cap on the number of results returned.

        Returns:
            List of matching Skill objects, length <= max_results.
        """
        ...
