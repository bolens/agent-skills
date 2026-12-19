#!/usr/bin/env python3
"""Validate skill metadata, hard-fork provenance, and script syntax."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from skill_metadata import read_metadata

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LOCAL_DIRECTORIES = {".git", ".venv", "venv", ".devenv", ".direnv", "__pycache__", "node_modules"}


def fail(message: str) -> None:
    raise SystemExit(message)


manifest = json.loads((ROOT / "PROVENANCE.json").read_text())
upstreams = json.loads((ROOT / "UPSTREAMS.json").read_text())["skills"]
records = {entry["name"]: entry for entry in manifest["skills"]}
directories = {path.name: path for path in SKILLS.iterdir() if path.is_dir()}
if set(records) != set(directories):
    fail("PROVENANCE.json skill names do not match skills/")

for name, directory in sorted(directories.items()):
    if not NAME.fullmatch(name):
        fail(f"invalid skill directory name: {name}")
    skill = directory / "SKILL.md"
    if not skill.is_file():
        fail(f"missing {skill.relative_to(ROOT)}")
    text = skill.read_text()
    try:
        metadata = read_metadata(skill)
    except ValueError as error:
        fail(str(error))
    if metadata['name'] != name:
        fail(f"frontmatter name mismatch: {skill.relative_to(ROOT)}")
    if "[TODO" in text:
        fail(f"unfinished placeholder: {skill.relative_to(ROOT)}")
    if records[name].get("hard_fork") is not True:
        fail(f"skill is not marked as a hard fork: {name}")
    upstream = directory / "UPSTREAM.md"
    if not upstream.is_file() or "hard fork" not in upstream.read_text().lower():
        fail(f"missing hard-fork pointer: {name}")
    origin = records[name]["origin"]
    if origin["type"] == "git":
        if name not in upstreams:
            fail(f"missing upstream tracking record: {name}")
        if not re.fullmatch(r"[0-9a-f]{40}", origin.get("ref", "")):
            fail(f"invalid audited upstream ref: {name}")
        license = upstreams[name].get("license")
        if not isinstance(license, dict) or any(
            not isinstance(license.get(field), str) or not license[field]
            for field in ("spdx", "path", "upstream_path", "sha256")
        ):
            fail(f"missing upstream license metadata: {name}")
        if origin.get("license") != license:
            fail(f"stale generated license metadata: {name}")
        for field in ("path", "upstream_path"):
            relative = Path(license[field])
            if relative.is_absolute() or ".." in relative.parts:
                fail(f"invalid license {field}: {name}")
        license_path = directory / license["path"]
        if (
            not license_path.is_file()
            or license_path.is_symlink()
            or not license_path.resolve().is_relative_to(directory.resolve())
        ):
            fail(f"missing bundled upstream license: {name}")
        if not re.fullmatch(r"[0-9a-f]{64}", license["sha256"]):
            fail(f"invalid upstream license digest: {name}")
        if hashlib.sha256(license_path.read_bytes()).hexdigest() != license["sha256"]:
            fail(f"upstream license copy changed without audit: {name}")

unknown_upstreams = set(upstreams) - set(directories)
if unknown_upstreams:
    fail(f"upstream records without skills: {', '.join(sorted(unknown_upstreams))}")

for directory, children, files in os.walk(ROOT):
    children[:] = sorted(
        name for name in children
        if name not in LOCAL_DIRECTORIES and not name.startswith(".devenv.")
    )
    for filename in sorted(files):
        path = Path(directory) / filename
        # Imported analyzer fixtures include deliberately invalid sources.
        if "fixtures" in path.relative_to(ROOT).parts:
            continue
        if path.suffix == ".py":
            ast.parse(path.read_text(), filename=str(path))
        elif path.suffix == ".sh":
            subprocess.run(["bash", "-n", str(path)], check=True)
        elif path.suffix in {".mjs", ".js"}:
            subprocess.run(["node", "--check", str(path)], check=True, stdout=subprocess.DEVNULL)

print(f"validated {len(directories)} hard-forked skills")
