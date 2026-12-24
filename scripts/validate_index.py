#!/usr/bin/env python3
"""Validate index.yaml: schema, categories, repo URL format, README sync."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
URL_RE = re.compile(r"^https://[^\s)]+$")
GITHUB_RE = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+$")


def main() -> int:
    errors = []
    try:
        index = yaml.safe_load((ROOT / "index.yaml").read_text(encoding="utf-8"))
    except Exception as e:
        print(f"index.yaml is not valid YAML: {e}")
        return 1

    categories = set(index.get("categories", []))
    if not categories:
        errors.append("categories is empty")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")

    seen = set()
    for pkg in index.get("packages", []):
        name = pkg.get("name", "?")
        for field in ("name", "repo", "category", "modules", "version"):
            if field not in pkg:
                errors.append(f"{name}: missing field {field}")
        if name in seen:
            errors.append(f"{name}: duplicate entry")
        seen.add(name)
        if pkg.get("category") not in categories:
            errors.append(f"{name}: unknown category {pkg.get('category')!r}")
        repo = pkg.get("repo", "")
        if not URL_RE.match(repo):
            errors.append(f"{name}: malformed repo URL {repo!r}")
        elif "github.com" in repo and not GITHUB_RE.match(repo):
            errors.append(f"{name}: malformed GitHub repo URL {repo!r}")
        if not isinstance(pkg.get("modules"), list) or not pkg["modules"]:
            errors.append(f"{name}: modules must be a non-empty list")
        if repo and repo not in readme:
            errors.append(f"{name}: repo URL missing from README.md")
        if repo and repo not in readme_zh:
            errors.append(f"{name}: repo URL missing from README.zh-CN.md")

    for entry in index.get("official", []):
        repo = entry.get("repo", "")
        if not URL_RE.match(repo):
            errors.append(f"official {entry.get('name')}: malformed URL {repo!r}")

    if errors:
        print("index validation FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"index validation OK: {len(seen)} packages, {len(categories)} categories")
    return 0


if __name__ == "__main__":
    sys.exit(main())
