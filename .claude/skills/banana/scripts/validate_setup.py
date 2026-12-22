#!/usr/bin/env python3
"""
Validate that Banana Claude is ready to generate images.

Required:
1. API key in the GOOGLE_AI_API_KEY (or GOOGLE_API_KEY) environment variable,
   which is where generate.py and edit.py read it
2. At least one readable preset, and none broken, in the skill's presets folder
3. Output directory exists or can be created

Optional (reported, never fails): the nanobanana MCP server in settings.json.

This does not contact Google, so it cannot tell whether the key works.

Usage:
    python3 validate_setup.py
"""

import json
import os
import sys
from pathlib import Path

SETTINGS_PATH = Path.home() / ".claude" / "settings.json"
MCP_NAME = "nanobanana-mcp"
OUTPUT_DIR = Path.home() / "Documents" / "nanobanana_generated"
PRESETS_DIR = Path(__file__).resolve().parent.parent / "presets"
KEY_VARS = ("GOOGLE_AI_API_KEY", "GOOGLE_API_KEY")


def check(label: str, passed: bool, detail: str = "") -> bool:
    status = "PASS" if passed else "FAIL"
    msg = f"  [{status}] {label}"
    if detail:
        msg += f" -- {detail}"
    print(msg)
    return passed


def check_api_key() -> bool:
    """Look for the key in the environment. Never prints any part of it."""
    for var in KEY_VARS:
        if os.environ.get(var):
            return check("API key found", True, f"environment variable {var}")
    return check("API key found", False, "set the GOOGLE_AI_API_KEY environment variable (see README.md)")


def check_presets() -> bool:
    paths = sorted(PRESETS_DIR.glob("*.json"))
    broken = []
    for path in paths:
        try:
            json.loads(path.read_text())
        except (OSError, ValueError):
            broken.append(path.name)
    if broken:
        return check("Presets readable", False, f"broken: {', '.join(broken)}")
    return check("Presets readable", bool(paths),
                 ", ".join(p.stem for p in paths) or f"none in {PRESETS_DIR}")


def check_output_dir() -> bool:
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        return check("Output directory writable", False, str(e))
    return check("Output directory writable", os.access(OUTPUT_DIR, os.W_OK), str(OUTPUT_DIR))


def report_mcp() -> None:
    """Report the optional MCP server without affecting the result."""
    configured = False
    if SETTINGS_PATH.exists():
        try:
            configured = MCP_NAME in json.loads(SETTINGS_PATH.read_text()).get("mcpServers", {})
        except (OSError, ValueError, AttributeError, TypeError) as e:
            print(f"  [INFO] Could not read {SETTINGS_PATH}: {e}")
            return
    state = "configured, but not used by the scripts" if configured else "not configured (not needed)"
    print(f"  [INFO] MCP server: {state}")


def main() -> int:
    print("Banana Claude -- Setup Validation")
    print("=" * 40)
    results = [check_api_key(), check_presets(), check_output_dir()]
    report_mcp()

    passed = sum(results)
    print(f"\n{'=' * 40}")
    print(f"Results: {passed}/{len(results)} checks passed")

    if all(results):
        print("Status: Ready. The key itself is only tested when you make an image.")
        return 0
    print("Status: Not ready. Fix the items marked FAIL above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
