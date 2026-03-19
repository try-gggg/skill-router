"""
schema.py - Pydantic v2 models for agent skill storage and label-based routing.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List

from pydantic import BaseModel, Field


class SkillSource(str, Enum):
    """Enumeration of valid skill source origins."""

    internal = "internal"
    external = "external"
    clawhub = "clawhub"


class Skill(BaseModel):
    """
    Represents a single agent skill entry.

    Attributes:
        id: Unique identifier for the skill (e.g. "pytest_helper").
        name: Human-readable name of the skill.
        description: Short description of what the skill does.
        labels: List of string tags used for label-based filtering and routing.
        version: Semantic version string (e.g. "1.2.0").
        enabled: Whether the skill is active. Defaults to True.
        source: Origin of the skill — one of "internal", "external", or "clawhub".
        entrypoint: Relative path to the skill's entry file (e.g. SKILL.md).
        updated_at: Timestamp of the last update in UTC.
    """

    id: str = Field(..., description="Unique skill identifier")
    name: str = Field(..., description="Human-readable skill name")
    description: str = Field(..., description="Brief description of the skill's purpose")
    labels: List[str] = Field(default_factory=list, description="Tags used for filtering and routing")
    version: str = Field(..., description="Semantic version string (e.g. '1.2.0')")
    enabled: bool = Field(default=True, description="Whether the skill is currently active")
    source: SkillSource = Field(..., description="Origin of the skill")
    entrypoint: str = Field(..., description="Relative path to the skill entry point (e.g. SKILL.md)")
    updated_at: datetime = Field(..., description="UTC timestamp of the last update")

    model_config = {"use_enum_values": True}


class SkillRegistry(BaseModel):
    """
    A registry that holds a collection of Skill entries and supports label-based lookup.

    Attributes:
        skills: List of all registered Skill objects.
    """

    skills: List[Skill] = Field(default_factory=list, description="All registered skills")

    def find_by_label(self, label: str) -> List[Skill]:
        """
        Return all skills that include the given label.

        Args:
            label: The label string to filter by.

        Returns:
            A list of Skill objects whose labels contain the specified label.
        """
        return [skill for skill in self.skills if label in skill.labels]
