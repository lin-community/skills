#!/usr/bin/env python3
"""Validate lin-community/skills Agent Skills files with the Python stdlib only."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME_LEN = 64
MAX_DESCRIPTION_LEN = 500


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_frontmatter(text: str, skill_path: Path) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        fail(f"{skill_path}: missing opening '---' frontmatter delimiter")
    try:
        end = lines.index("---", 1)
    except ValueError:
        fail(f"{skill_path}: missing closing '---' frontmatter delimiter")
    fields: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            fail(f"{skill_path}: invalid frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            fail(f"{skill_path}: empty frontmatter key")
        if key in fields:
            fail(f"{skill_path}: duplicate frontmatter key: {key}")
        if value.startswith(("'", '"')) and value.endswith(value[0]) and len(value) >= 2:
            value = value[1:-1]
        fields[key] = value
    return fields


def validate_skill(skill_path: Path) -> None:
    raw = skill_path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        fail(f"{skill_path}: UTF-8 BOM is not allowed")
    if b"\r" in raw:
        fail(f"{skill_path}: CRLF line endings are not allowed")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"{skill_path}: invalid UTF-8: {exc}")
    if not text.endswith("\n"):
        print(f"WARNING: {skill_path}: missing trailing newline", file=sys.stderr)

    fields = parse_frontmatter(text, skill_path)
    for required in ("name", "description"):
        if not fields.get(required):
            fail(f"{skill_path}: missing required frontmatter field: {required}")

    name = fields["name"]
    if len(name) > MAX_NAME_LEN:
        fail(f"{skill_path}: name exceeds {MAX_NAME_LEN} chars: {len(name)}")
    if not NAME_RE.fullmatch(name):
        fail(f"{skill_path}: name must be lowercase kebab-case: {name!r}")
    if name != skill_path.parent.name:
        fail(
            f"{skill_path}: frontmatter name {name!r} does not match directory "
            f"{skill_path.parent.name!r}"
        )

    description = fields["description"]
    if len(description) > MAX_DESCRIPTION_LEN:
        fail(
            f"{skill_path}: description exceeds {MAX_DESCRIPTION_LEN} chars: "
            f"{len(description)}"
        )

    body = text.split("---", 2)[2].strip()
    if not body:
        fail(f"{skill_path}: skill body is empty")
    if not any(line.startswith("# ") for line in body.splitlines()):
        fail(f"{skill_path}: skill body must contain a level-1 Markdown heading")


def main() -> int:
    if not SKILLS_DIR.is_dir():
        fail(f"missing skills directory: {SKILLS_DIR}")
    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    if not skill_files:
        fail(f"no skills found under {SKILLS_DIR}")
    for skill_path in skill_files:
        validate_skill(skill_path)
        print(f"OK: {skill_path.relative_to(ROOT)}")
    print(f"Validated {len(skill_files)} skill(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
