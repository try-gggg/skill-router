"""
cli.py - Typer CLI for label-skill-router.

Usage:
    label-skill-router route --labels l1 --labels l2 [--max-results N] [--json]
    label-skill-router route --labels l1 --router-type label [--max-results N] [--json]
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

import typer
from rich.console import Console
from rich.table import Table

from .base_router import BaseSkillRouter
from .router import LabelSkillRouter
from .schema import Skill, SkillRegistry

app = typer.Typer(
    help="Label-based skill router for ClawTower.",
    no_args_is_help=True,
)
console = Console()

DEFAULT_REGISTRY_PATH = Path("~/.clawtower/skill-registry.json")


def _make_router(router_type: str, registry: SkillRegistry) -> BaseSkillRouter:
    """Factory function to create a router by type.

    Args:
        router_type: The type of router to create. Currently supports "label".
        registry: The SkillRegistry to route against.

    Returns:
        A BaseSkillRouter instance of the requested type.

    Raises:
        ValueError: If the router_type is not recognized.
    """
    if router_type == "label":
        return LabelSkillRouter(registry)
    raise ValueError(f"Unknown router type: {router_type}")


@app.callback()
def main() -> None:
    """Label-based skill router for ClawTower."""


@app.command("route")
def route(
    labels: List[str] = typer.Option(
        ...,
        "--labels",
        help="Label to filter by (repeatable; skills must match ALL labels).",
    ),
    max_results: int = typer.Option(
        10,
        "--max-results",
        min=1,
        help="Maximum number of results to return.",
    ),
    registry: Path = typer.Option(
        DEFAULT_REGISTRY_PATH,
        "--registry",
        help="Path to the skill registry JSON file.",
    ),
    output_json: bool = typer.Option(
        False,
        "--json",
        help="Output raw JSON instead of a table.",
    ),
    router_type: str = typer.Option(
        "label",
        "--router-type",
        help="Router implementation to use. Choices: label.",
    ),
) -> None:
    """Route skills by label intersection."""
    registry_path = registry.expanduser()

    if not registry_path.exists():
        typer.echo(f"Error: registry file not found: {registry_path}", err=True)
        raise typer.Exit(code=1)

    try:
        raw = registry_path.read_text(encoding="utf-8")
        skill_dicts = json.loads(raw)
        skills = [Skill.model_validate(d) for d in skill_dicts]
    except Exception as exc:
        typer.echo(f"Error: failed to load registry: {exc}", err=True)
        raise typer.Exit(code=1)

    skill_registry = SkillRegistry(skills=skills)
    try:
        router: BaseSkillRouter = _make_router(router_type, skill_registry)
    except ValueError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)
    results = router.route(labels, max_results=max_results)

    if not results:
        typer.echo("No skills matched.")
        raise typer.Exit(code=0)

    if output_json:
        typer.echo(json.dumps([s.model_dump(mode="json") for s in results], indent=2))
        return

    table = Table(show_header=True, header_style="bold")
    table.add_column("id")
    table.add_column("name")
    table.add_column("labels")
    table.add_column("version")
    table.add_column("enabled")

    for skill in results:
        table.add_row(
            skill.id,
            skill.name,
            ", ".join(skill.labels),
            skill.version,
            str(skill.enabled),
        )

    console.print(table)
