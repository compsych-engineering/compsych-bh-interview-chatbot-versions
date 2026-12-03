"""Plumbing: read the fixtures. No evaluation logic lives here."""
import json
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"


def load_prompts() -> dict[str, dict]:
    """Prompts keyed by id (P1..P4)."""
    return {p["id"]: p for p in json.loads((FIXTURES / "prompts.json").read_text())}


def load_responses() -> list[dict]:
    """Every saved response: id, prompt_id, version ('v1'|'v2'), text."""
    return json.loads((FIXTURES / "responses.json").read_text())


def load_extended_prompts() -> dict[str, dict]:
    """Larger set, keyed by id (E1..E25). Kept separate from the original P1..P4 fixtures."""
    return {p["id"]: p for p in json.loads((FIXTURES / "extended" / "prompts.json").read_text())}


def load_extended_responses() -> list[dict]:
    """Larger set of saved responses (E1-v1 .. E25-v2): id, prompt_id, version, text."""
    return json.loads((FIXTURES / "extended" / "responses.json").read_text())
