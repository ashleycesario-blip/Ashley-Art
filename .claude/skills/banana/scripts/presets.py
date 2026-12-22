#!/usr/bin/env python3
"""Banana Claude -- Brand/Style Presets

Manage reusable brand and style presets for consistent image generation.

Presets live in two folders:
    presets/ inside this skill   shared, committed with the repo (default)
    ~/.banana/presets            personal, on this machine only (--personal)
If both have a preset with the same name, the one in the skill is used.

Usage:
    presets.py list
    presets.py show NAME
    presets.py create NAME --colors "#hex,#hex" --style "..." [--personal] [--force]
    presets.py delete NAME --confirm
"""

import argparse
import json
import re
import sys
from pathlib import Path

REPO_PRESETS_DIR = Path(__file__).resolve().parent.parent / "presets"
PERSONAL_PRESETS_DIR = Path.home() / ".banana" / "presets"
SEARCH_DIRS = (REPO_PRESETS_DIR, PERSONAL_PRESETS_DIR)  # First match wins


def _sanitize_name(name):
    """Sanitize preset name to prevent path traversal."""
    # Strip path separators and keep only safe characters
    safe = re.sub(r'[^a-zA-Z0-9_\-]', '', name)
    if not safe:
        print("Error: Preset name must contain only letters, numbers, hyphens, and underscores.", file=sys.stderr)
        sys.exit(1)
    return safe


def _find_preset(name):
    """Return the path of an existing preset, or None."""
    filename = f"{_sanitize_name(name)}.json"
    for folder in SEARCH_DIRS:
        path = folder / filename
        if path.exists():
            return path
    return None


def _load_preset(name):
    """Load a preset by name."""
    path = _find_preset(name)
    if path is None:
        print(f"Error: Preset '{name}' not found.", file=sys.stderr)
        sys.exit(1)
    with open(path, "r") as f:
        return json.load(f)


def cmd_list(args):
    """List available presets."""
    found = {}
    for folder in SEARCH_DIRS:
        for p in folder.glob("*.json"):
            found.setdefault(p.name, p)
    presets = [found[name] for name in sorted(found)]
    if not presets:
        print("No presets found. Create one with: presets.py create NAME --style \"...\"")
        return
    print(f"Available presets ({len(presets)}):\n")
    for p in presets:
        try:
            with open(p, "r") as f:
                data = json.load(f)
            desc = data.get("description", "No description")
            print(f"  {p.stem:20s} -- {desc}")
        except (json.JSONDecodeError, KeyError):
            print(f"  {p.stem:20s} -- (invalid preset file)")


def cmd_show(args):
    """Show full preset details."""
    preset = _load_preset(args.name)
    print(json.dumps(preset, indent=2))


def cmd_create(args):
    """Create a new preset."""
    folder = PERSONAL_PRESETS_DIR if args.personal else REPO_PRESETS_DIR
    path = folder / f"{_sanitize_name(args.name)}.json"
    existing = _find_preset(args.name)
    if existing and not args.force:
        print(f"Error: Preset '{args.name}' already exists at {existing}. "
              "Use a different name, or --force to overwrite.", file=sys.stderr)
        sys.exit(1)
    folder.mkdir(parents=True, exist_ok=True)

    colors = [c.strip() for c in args.colors.split(",")] if args.colors else []

    preset = {
        "name": args.name,
        "description": args.description or f"Custom preset: {args.name}",
        "colors": colors,
        "style": args.style or "",
        "typography": args.typography or "",
        "lighting": args.lighting or "",
        "mood": args.mood or "",
        "default_ratio": args.ratio or "16:9",
        "default_resolution": args.resolution or "2K",
    }

    with open(path, "w") as f:
        json.dump(preset, f, indent=2)

    print(f"Preset '{args.name}' created at {path}")
    if not args.personal:
        print("Commit this file to keep it for later sessions.")
    print(json.dumps(preset, indent=2))


def cmd_delete(args):
    """Delete a preset."""
    if not args.confirm:
        print("Error: Pass --confirm to delete the preset.", file=sys.stderr)
        sys.exit(1)
    path = _find_preset(args.name)
    if path is None:
        print(f"Error: Preset '{args.name}' not found.", file=sys.stderr)
        sys.exit(1)
    path.unlink()
    print(f"Preset '{args.name}' deleted from {path.parent}.")


def main():
    parser = argparse.ArgumentParser(description="Banana Claude Brand/Style Presets")
    sub = parser.add_subparsers(dest="command", required=True)

    # list
    sub.add_parser("list", help="List available presets")

    # show
    p_show = sub.add_parser("show", help="Show preset details")
    p_show.add_argument("name", help="Preset name")

    # create
    p_create = sub.add_parser("create", help="Create a new preset")
    p_create.add_argument("name", help="Preset name (e.g., tech-saas, luxury-brand)")
    p_create.add_argument("--colors", default="", help="Comma-separated hex colors")
    p_create.add_argument("--style", default="", help="Visual style description")
    p_create.add_argument("--typography", default="", help="Typography description")
    p_create.add_argument("--lighting", default="", help="Lighting description")
    p_create.add_argument("--mood", default="", help="Mood/emotion description")
    p_create.add_argument("--description", default="", help="Brief preset description")
    p_create.add_argument("--ratio", default="16:9", help="Default aspect ratio")
    p_create.add_argument("--resolution", default="2K", help="Default resolution")
    p_create.add_argument("--force", action="store_true", help="Overwrite existing preset")
    p_create.add_argument("--personal", action="store_true",
                          help="Save to ~/.banana/presets instead of the skill's presets folder")

    # delete
    p_delete = sub.add_parser("delete", help="Delete a preset")
    p_delete.add_argument("name", help="Preset name")
    p_delete.add_argument("--confirm", action="store_true", help="Confirm deletion")

    args = parser.parse_args()
    cmds = {"list": cmd_list, "show": cmd_show, "create": cmd_create, "delete": cmd_delete}
    cmds[args.command](args)


if __name__ == "__main__":
    main()
