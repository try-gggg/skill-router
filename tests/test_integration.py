"""
test_integration.py - Integration tests for LabelSkillRouter and CLI.

Uses an in-memory SkillRegistry with 5 realistic test skills (varied labels,
some disabled) — no mocking, no external dependencies.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest
from typer.testing import CliRunner

from skill_router.cli import app
from skill_router.router import LabelSkillRouter
from skill_router.schema import Skill, SkillRegistry, SkillSource

# ---------------------------------------------------------------------------
# Shared fixture: 5 realistic skills
# ---------------------------------------------------------------------------

_NOW = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


def _make_registry() -> SkillRegistry:
    """Build a realistic SkillRegistry with 5 skills for testing."""
    skills = [
        Skill(
            id="pytest_helper",
            name="Pytest Helper",
            description="Helps write and run pytest tests",
            labels=["testing", "python", "automation"],
            version="1.0.0",
            enabled=True,
            source=SkillSource.INTERNAL,
            entrypoint="skills/pytest_helper/SKILL.md",
            updated_at=_NOW,
        ),
        Skill(
            id="code_reviewer",
            name="Code Reviewer",
            description="Reviews Python code for quality issues",
            labels=["python", "code-quality", "automation"],
            version="2.1.0",
            enabled=True,
            source=SkillSource.CLAWHUB,
            entrypoint="skills/code_reviewer/SKILL.md",
            updated_at=_NOW,
        ),
        Skill(
            id="doc_generator",
            name="Doc Generator",
            description="Generates documentation from source code",
            labels=["python", "documentation"],
            version="1.3.0",
            enabled=True,
            source=SkillSource.EXTERNAL,
            entrypoint="skills/doc_generator/SKILL.md",
            updated_at=_NOW,
        ),
        Skill(
            id="deploy_helper",
            name="Deploy Helper",
            description="Automates deployment to remote servers",
            labels=["deployment", "automation", "devops"],
            version="3.0.0",
            enabled=True,
            source=SkillSource.CUSTOM,
            entrypoint="skills/deploy_helper/SKILL.md",
            updated_at=_NOW,
        ),
        Skill(
            id="legacy_linter",
            name="Legacy Linter",
            description="Old linting skill, currently disabled",
            labels=["python", "code-quality", "testing"],
            version="0.9.0",
            enabled=False,  # disabled
            source=SkillSource.INTERNAL,
            entrypoint="skills/legacy_linter/SKILL.md",
            updated_at=_NOW,
        ),
    ]
    return SkillRegistry(skills=skills)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

runner = CliRunner()


def _registry_json(registry: SkillRegistry) -> str:
    """Serialise a SkillRegistry as a JSON list of skill dicts."""
    return json.dumps(
        [s.model_dump(mode="json") for s in registry.skills],
        default=str,
    )


# ---------------------------------------------------------------------------
# Integration tests — LabelSkillRouter.route()
# ---------------------------------------------------------------------------


def test_integration_single_label_match() -> None:
    """Label 'python' is present in 3 enabled skills; disabled legacy_linter excluded."""
    registry = _make_registry()
    router = LabelSkillRouter(registry)
    results = router.route(["python"])
    ids = {s.id for s in results}
    # pytest_helper, code_reviewer, doc_generator all have 'python' and are enabled
    assert ids == {"pytest_helper", "code_reviewer", "doc_generator"}
    assert len(results) == 3


def test_integration_multi_label_intersection() -> None:
    """Labels ['python', 'automation'] narrow to exactly 2 enabled skills."""
    registry = _make_registry()
    router = LabelSkillRouter(registry)
    results = router.route(["python", "automation"])
    ids = {s.id for s in results}
    # pytest_helper: python + automation; code_reviewer: python + automation
    assert ids == {"pytest_helper", "code_reviewer"}
    assert len(results) == 2


def test_integration_no_match() -> None:
    """Label not present in any skill returns empty list."""
    registry = _make_registry()
    router = LabelSkillRouter(registry)
    results = router.route(["nonexistent-label-xyz"])
    assert results == []


def test_integration_disabled_skills_excluded() -> None:
    """Disabled skill with matching label is NOT returned."""
    registry = _make_registry()
    router = LabelSkillRouter(registry)
    # legacy_linter has 'testing' label but is disabled
    results = router.route(["testing"])
    ids = {s.id for s in results}
    assert "legacy_linter" not in ids
    # pytest_helper has 'testing' and is enabled
    assert "pytest_helper" in ids


# ---------------------------------------------------------------------------
# Integration tests — CLI via CliRunner
# ---------------------------------------------------------------------------


def test_integration_cli_route_command(tmp_path: Path) -> None:
    """CLI table output contains expected skill id."""
    registry = _make_registry()
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(_registry_json(registry))

    result = runner.invoke(
        app,
        ["route", "--labels", "deployment", "--registry", str(registry_file)],
    )
    assert result.exit_code == 0, result.output
    assert "deploy_helper" in result.output


def test_integration_cli_json_output(tmp_path: Path) -> None:
    """--json flag returns valid JSON containing expected skill_id."""
    registry = _make_registry()
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(_registry_json(registry))

    result = runner.invoke(
        app,
        ["route", "--labels", "devops", "--registry", str(registry_file), "--json"],
    )
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert isinstance(data, list)
    ids = [item["id"] for item in data]
    assert "deploy_helper" in ids


def test_integration_cli_missing_registry_file() -> None:
    """Missing registry file causes exit code 1."""
    result = runner.invoke(
        app,
        [
            "route",
            "--labels",
            "python",
            "--registry",
            "/tmp/definitely-does-not-exist-xyz.json",
        ],
    )
    assert result.exit_code == 1


def test_cli_router_type_label_works(tmp_path: Path) -> None:
    """Passing --router-type label explicitly succeeds with exit code 0."""
    registry = _make_registry()
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(_registry_json(registry))

    result = runner.invoke(
        app,
        ["route", "--labels", "python", "--registry", str(registry_file), "--router-type", "label"],
    )
    assert result.exit_code == 0, result.output


def test_integration_cli_invalid_router_type(tmp_path: Path) -> None:
    """Invalid --router-type causes exit code 1 with an error message."""
    registry = _make_registry()
    registry_file = tmp_path / "registry.json"
    registry_file.write_text(_registry_json(registry))

    strict_runner = CliRunner()
    result = strict_runner.invoke(
        app,
        ["route", "--labels", "python", "--registry", str(registry_file), "--router-type", "invalid"],
    )
    assert result.exit_code == 1
    error_text = (result.output or "") + (result.stderr or "")
    assert "Error" in error_text or "error" in error_text.lower()
