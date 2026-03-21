"""
models.py - Routing context and result models for LabelSkillRouter.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field

from schema import Skill


class RoutingContext(BaseModel):
    """Input to the router — what labels to filter by and how many results to return."""

    labels: List[str] = Field(default_factory=list, description="Labels a skill must have ALL of")
    max_results: int = Field(default=10, description="Maximum number of skills to return")


class RoutingResult(BaseModel):
    """Output from the router — matched skills and which labels were applied."""

    skills: List[Skill] = Field(default_factory=list, description="Skills satisfying all requested labels")
    matched_labels: List[str] = Field(default_factory=list, description="Labels that were used for filtering")

    model_config = {"arbitrary_types_allowed": True}
