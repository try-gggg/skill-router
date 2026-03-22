"""Custom exception hierarchy for skill-router."""

from __future__ import annotations


class SkillRouterError(Exception):
    """Base exception for all skill-router errors."""


class RoutingError(SkillRouterError):
    """Raised when routing fails to produce a result."""


class StrategyError(SkillRouterError):
    """Raised when a strategy encounters an unrecoverable error."""


class RegistryError(SkillRouterError):
    """Raised when the skill registry is unavailable or returns invalid data."""


class ConfigurationError(SkillRouterError):
    """Raised when the router or strategy is misconfigured."""
