"""Load and validate content.yaml, then resolve every field into text or its template placeholder."""
from __future__ import annotations

import difflib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from .spec import PLACEHOLDERS, scope_placeholder

S = "text"  # a leaf field: a string (or empty)
ROW = {"need": S, "feature": S, "why": S}
IMG = {"image": S, "caption": S}

SCHEMA: dict[str, Any] = {
    "meta": {"theme": S},
    "slides": {
        "start": {"product_name": S, "tagline": S, "fellow_names": S, "team_name": S, "notes": S},
        "product": {"user": S, "task": S, "product": S, "screenshot": S, "big_win": S, "notes": S},
        "problem": {"who": S, "what_hurts": S, "proof": S, "surprise": S, "notes": S},
        "audience": {
            "user": {"who": S, "need": S},
            "decision_maker": {"who": S, "why": S},
            "moment": {"when": S, "success": S},
            "first_audience": S, "not_yet": S, "notes": S,
        },
        "decide": {
            "option_a": {"idea": S, "why_not": S},
            "option_b": {"idea": S, "why_not": S},
            "pick": {"idea": S, "why_wins": S},
            "trade_off": S, "evidence": S, "notes": S,
        },
        "scope": {"rows": [ROW], "not_in_v1": S, "notes": S},
        "design": {"start": IMG, "do": IMG, "done": IMG, "design_detail": S, "feedback": S, "notes": S},
        "build": {
            "build": {"tools": S, "who": S},
            "test": {"who_what": S, "bug": S},
            "fix": {"changed": S, "retest": S},
            "release_status": S, "notes": S,
        },
        "demo": {"image": S, "link": S, "goal": S, "notes": S},
        "reflect": {"changed_mind": S, "levelled_up": S, "team": S, "start_again": S, "notes": S},
        "next": {"validate": S, "improve": S, "grow": S, "contact": S, "notes": S},
    },
}


class ContentError(Exception):
    pass


def _validate(node: Any, schema: Any, path: str, errors: list[str]) -> Any:
    """Returns a normalised copy (missing keys filled with "" / defaults). Collects readable errors."""
    if schema == S:
        if node is None:
            return ""
        if isinstance(node, bool) or not isinstance(node, (str, int, float)):
            errors.append(f"{path}: expected text, got {type(node).__name__} ({node!r:.60})")
            return ""
        return str(node).strip()
    if isinstance(schema, list):  # scope rows
        if node is None:
            node = [{}, {}, {}]
        if not isinstance(node, list):
            errors.append(f"{path}: expected a list of rows like '- {{ need: \"\", feature: \"\", why: \"\" }}'")
            return [_validate({}, schema[0], f"{path}[{i}]", []) for i in range(3)]
        if not 1 <= len(node) <= 5:
            errors.append(f"{path}: needs 1 to 5 rows, found {len(node)}")
        return [_validate(r, schema[0], f"{path}[{i}]", errors) for i, r in enumerate(node[:5])]
    # mapping
    if node is None:
        node = {}
    if not isinstance(node, dict):
        errors.append(f"{path or 'top level'}: expected a mapping (key: value), got {type(node).__name__}")
        node = {}
    out = {}
    for key in node:
        if key not in schema:
            hint = difflib.get_close_matches(str(key), list(schema), n=1)
            where = f"{path}.{key}" if path else str(key)
            errors.append(f"{where}: unknown key" + (f" (did you mean '{hint[0]}'?)" if hint else f" (allowed: {', '.join(schema)})"))
    for key, sub in schema.items():
        out[key] = _validate(node.get(key), sub, f"{path}.{key}" if path else key, errors)
    return out


def load(path: Path) -> dict:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except FileNotFoundError:
        raise ContentError(f"Content file not found: {path}")
    except yaml.YAMLError as e:
        raise ContentError(f"{path} is not valid YAML:\n{e}")
    errors: list[str] = []
    data = _validate(raw, SCHEMA, "", errors)
    if errors:
        raise ContentError(f"{path} has {len(errors)} problem(s):\n  - " + "\n  - ".join(errors))
    return data


@dataclass
class Field:
    """A resolved text slot: the user's value, or the template placeholder (rendered in 'fill me' style)."""
    value: str
    placeholder: str

    @property
    def empty(self) -> bool:
        return not self.value

    @property
    def text(self) -> str:
        return self.value or self.placeholder


class Resolver:
    def __init__(self, data: dict, base_dir: Path, project_dir: Path):
        self.d = data["slides"]
        self.base_dir, self.project_dir = base_dir, project_dir
        self.expected_placeholders: dict[str, list[str]] = {}
        self.warnings: list[str] = []

    def get(self, dotted: str) -> str:
        node: Any = self.d
        for part in dotted.split("."):
            node = node[part]
        return node

    def f(self, dotted: str, placeholder: str | None = None, default: str = "") -> Field:
        ph = placeholder or PLACEHOLDERS[dotted]
        fld = Field(self.get(dotted) or default, ph)
        if fld.empty:
            self.expected_placeholders.setdefault(dotted.split(".")[0], []).append(ph)
        return fld

    def row(self, i: int, key: str) -> Field:
        ph = scope_placeholder(key, i + 1)
        fld = Field(self.d["scope"]["rows"][i][key], ph)
        if fld.empty:
            self.expected_placeholders.setdefault("scope", []).append(ph)
        return fld

    def image(self, dotted: str, slide_label: str) -> str | None:
        """Absolute file URI for an image path, or None (with a warning) if it is missing."""
        p = self.get(dotted)
        if not p:
            return None
        for base in (self.base_dir, self.project_dir, self.project_dir / "assets"):
            cand = (base / p).resolve()
            if cand.is_file():
                return cand.as_uri()
        self.warnings.append(f"{slide_label}: image not found: '{p}' (showing the placeholder instead)")
        return None
