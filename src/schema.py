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

    INTERNAL = "internal"
    EXTERNAL = "external"
    CLAWHUB = "clawhub"
    CUSTOM = "custom"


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
        source: Origin of the skill — one of "internal", "external", "clawhub", or "custom".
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
    """In-memory registry of skills. Loading from DB or file is handled by a separate loader/repository layer.

    See cli.py for JSON file loading. For DB-backed registries, implement a separate loader
    that returns ``SkillRegistry(skills=[...])``.
    """

    skills: List[Skill] = Field(default_factory=list, description="All registered skills")

    def find_by_label(self, label: str, enabled_only: bool = True) -> List["Skill"]:
        """Return all skills that have the given label (exact match).

        Args:
            label: The label to search for.
            enabled_only: If True (default), only return enabled skills.
        """
        return [
            s for s in self.skills
            if label in s.labels and (not enabled_only or s.enabled)
        ]
