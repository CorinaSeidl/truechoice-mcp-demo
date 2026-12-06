#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "spec-repo.json"

REQUIRED_PATHS = [
    "docs/spec-index.md",
    "docs/product/product-thesis.md",
    "docs/product/v1-scope.md",
    "docs/architecture/technical-architecture.md",
    "docs/product/ui-flow-spec.md",
    "docs/product/visual-design-spec.md",
    "docs/product/analytics-experiment-spec.md",
    "docs/delivery/release-checklist.md",
    "docs/delivery/implementation-plan.md",
    "docs/delivery/build-manifest.json",
    "docs/delivery/production-repo-contract.md",
    "AGENTS.md",
]

def fail(message):
    print(f"ERROR: {message}")
    return 1

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ready", action="store_true", help="enforce ready-to-build requirements")
    args = parser.parse_args()

    errors = []

    if not MANIFEST.exists():
        return fail("spec-repo.json is missing")

    try:
        manifest = json.loads(MANIFEST.read_text())
    except Exception as exc:
        return fail(f"spec-repo.json is invalid JSON: {exc}")

    for rel in REQUIRED_PATHS:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"missing required path: {rel}")
        elif path.is_file() and path.stat().st_size == 0:
            errors.append(f"empty required file: {rel}")

    build_path = ROOT / "docs/delivery/build-manifest.json"
    try:
        build = json.loads(build_path.read_text())
    except Exception as exc:
        errors.append(f"build manifest is invalid JSON: {exc}")
        build = {}

    if args.ready:
        mode = manifest.get("repository_mode")
        if mode not in {"single_repo", "split_repo"}:
            errors.append("repository_mode must be single_repo or split_repo")

        if manifest.get("spec_status") != "ready_to_build":
            errors.append("spec_status must be ready_to_build")

        project = manifest.get("project", {})
        if not project.get("name") or project.get("name") == "CHANGE_ME":
            errors.append("project.name must be set")
        if not project.get("slug") or project.get("slug") == "change-me":
            errors.append("project.slug must be set")

        if mode == "split_repo":
            production = manifest.get("production", {})
            if not production.get("repository"):
                errors.append("production.repository is required in split_repo mode")

        tasks = build.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append("build-manifest.json must contain at least one task")

        if build.get("spec_commit") not in (None, "", "PENDING"):
            # A pinned value is allowed, but the spec repo normally leaves this null
            # until handoff generation. No error is needed.
            pass

        statuses = {}
        for rel in manifest.get("source_of_truth", {}).values():
            if isinstance(rel, str) and rel.endswith(".md"):
                p = ROOT / rel
                if p.exists():
                    head = "\n".join(p.read_text(errors="ignore").splitlines()[:8])
                    if "**Status:** Draft" in head:
                        statuses[rel] = "Draft"
        for rel, status in statuses.items():
            if rel not in {"docs/delivery/production-repo-contract.md"}:
                errors.append(f"{rel} is still marked {status}")

    if errors:
        print("Spec validation failed:")
        for item in errors:
            print(f" - {item}")
        return 1

    print("Spec validation passed" + (" (ready-to-build)" if args.ready else ""))
    return 0

if __name__ == "__main__":
    sys.exit(main())
