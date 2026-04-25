#!/usr/bin/env python3
"""Package an Alfred workflow directory into a .alfredworkflow file."""

from __future__ import annotations

import os
import plistlib
import sys
import zipfile
from pathlib import Path


def fail(msg: str) -> None:
    print(f"::error::{msg}", file=sys.stderr)
    sys.exit(1)


def set_output(name: str, value: str) -> None:
    out_path = os.environ.get("GITHUB_OUTPUT")
    if not out_path:
        return
    with open(out_path, "a", encoding="utf-8") as f:
        f.write(f"{name}={value}\n")


def main() -> None:
    raw_dir = os.environ.get("INPUT_WORKFLOW_DIR", "").strip()
    if not raw_dir:
        fail("Input 'workflow-dir' is required.")

    workflow_dir = Path(raw_dir).resolve()
    if not workflow_dir.is_dir():
        fail(f"workflow-dir does not exist or is not a directory: {workflow_dir}")

    info_plist_path = workflow_dir / "info.plist"
    if not info_plist_path.is_file():
        fail(
            f"info.plist not found in workflow directory: {info_plist_path}. "
            "An Alfred workflow directory must contain info.plist."
        )

    try:
        with info_plist_path.open("rb") as f:
            info = plistlib.load(f)
    except Exception as e:
        fail(f"Failed to parse info.plist: {e}")

    name = info.get("name")
    if not isinstance(name, str) or not name:
        fail("info.plist is missing a non-empty 'name' key.")

    output_path_input = os.environ.get("INPUT_OUTPUT_PATH", "").strip()
    if output_path_input:
        output_path = Path(output_path_input).resolve()
    else:
        output_path = Path.cwd() / f"{name}.alfredworkflow"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()

    dont_export = info.get("variablesdontexport") or []
    if dont_export:
        variables = info.get("variables") or {}
        for var_name in dont_export:
            if var_name in variables:
                variables[var_name] = ""
        info["variables"] = variables

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("info.plist", plistlib.dumps(info))

        for path in sorted(workflow_dir.rglob("*")):
            if path.is_dir():
                continue
            if path.name == ".DS_Store":
                continue
            rel = path.relative_to(workflow_dir).as_posix()
            if rel == "info.plist" or rel == "prefs.plist":
                continue
            zf.write(path, rel)

    print(f"Built workflow: {output_path}")
    set_output("workflow-file", str(output_path))
    set_output("workflow-name", name)
    set_output("version", str(info.get("version") or ""))
    set_output("bundleid", str(info.get("bundleid") or ""))


if __name__ == "__main__":
    main()
