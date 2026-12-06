#!/usr/bin/env python3
"""Deterministic pre-execution readiness and quality gate for Operations OS.

The gate decides whether a packaged work unit is actually ready to execute. It
separates tool availability from prerequisite readiness, requires evidence for
critical prerequisite and pilot-validation claims, enforces a one-unit pilot for
subjective or unproven production paths, and fails closed rather than silently
substituting for missing critical inputs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Mapping


VALID_QUALITY_MODES = {"objective", "subjective"}


def _text(value: Any) -> str:
    return str(value or "").strip()


def _bool(value: Any) -> bool:
    return value is True


def _has_evidence(value: Any) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple, set)):
        return any(_text(item) for item in value)
    if isinstance(value, Mapping):
        return bool(value)
    return value is not None and value is not False


def evaluate_readiness(package: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate a packaged work unit and return a structured readiness decision."""

    readiness = package.get("readiness")
    if not isinstance(readiness, Mapping):
        return {
            "classification": "red",
            "allowed_to_execute": False,
            "pilot_only": False,
            "quality_gate_required": False,
            "cleanup_required": False,
            "blocker": "readiness_contract_missing",
            "errors": ["package.readiness is required before execution"],
            "missing_prerequisites": [],
            "prerequisites_missing_evidence": [],
            "unauthorized_substitutions": [],
            "capabilities_observed": [],
        }

    errors: list[str] = []
    missing_prerequisites: list[str] = []
    prerequisites_missing_evidence: list[str] = []

    deliverable = _text(readiness.get("deliverable"))
    if not deliverable:
        errors.append("readiness.deliverable is required")

    acceptance = readiness.get("acceptance_criteria")
    if not isinstance(acceptance, list) or not any(_text(item) for item in acceptance):
        errors.append("readiness.acceptance_criteria must contain at least one criterion")

    prerequisites = readiness.get("required_prerequisites")
    if not isinstance(prerequisites, list):
        errors.append("readiness.required_prerequisites must be an array")
        prerequisites = []

    for item in prerequisites:
        if not isinstance(item, Mapping):
            errors.append("each readiness prerequisite must be an object")
            continue
        name = _text(item.get("name")) or "unnamed prerequisite"
        if item.get("critical") is True:
            if item.get("resolved") is not True:
                missing_prerequisites.append(name)
            elif not _has_evidence(item.get("evidence")):
                prerequisites_missing_evidence.append(name)

    substitutions = readiness.get("substitutions") or []
    if not isinstance(substitutions, list):
        errors.append("readiness.substitutions must be an array when provided")
        substitutions = []
    unauthorized_substitutions: list[str] = []
    for item in substitutions:
        if not isinstance(item, Mapping):
            errors.append("each readiness substitution must be an object")
            continue
        if item.get("authorized") is not True:
            unauthorized_substitutions.append(
                _text(item.get("for_prerequisite"))
                or _text(item.get("description"))
                or "unspecified substitution"
            )

    quality = readiness.get("quality")
    if not isinstance(quality, Mapping):
        quality = {}
        errors.append("readiness.quality is required")

    quality_mode = _text(quality.get("mode")).lower()
    if quality_mode not in VALID_QUALITY_MODES:
        errors.append("readiness.quality.mode must be objective or subjective")

    references = quality.get("references") or []
    if not isinstance(references, list):
        errors.append("readiness.quality.references must be an array")
        references = []
    usable_references = [_text(item) for item in references if _text(item)]
    method_proven = _bool(quality.get("production_method_proven"))

    batch_size = readiness.get("batch_size", 1)
    if not isinstance(batch_size, int) or isinstance(batch_size, bool) or batch_size < 1:
        errors.append("readiness.batch_size must be an integer >= 1")
        batch_size = 1

    pilot = readiness.get("pilot") or {}
    if not isinstance(pilot, Mapping):
        errors.append("readiness.pilot must be an object when provided")
        pilot = {}
    pilot_validated = _bool(pilot.get("validated"))
    pilot_validation_evidence = pilot.get("validation_evidence")
    if pilot_validated and not _has_evidence(pilot_validation_evidence):
        errors.append("pilot.validated=true requires pilot.validation_evidence")

    cleanup = readiness.get("cleanup") or {}
    if not isinstance(cleanup, Mapping):
        errors.append("readiness.cleanup must be an object when provided")
        cleanup = {}
    intermediate_artifacts_possible = _bool(cleanup.get("intermediate_artifacts_possible"))
    cleanup_required = _bool(cleanup.get("required")) or intermediate_artifacts_possible
    if cleanup_required and not _text(cleanup.get("strategy")):
        errors.append("a cleanup strategy is required when intermediate artifacts may be created")

    # Capability lists are deliberately observational only. They never waive a
    # prerequisite, evidence requirement, quality reference, or pilot gate.
    capabilities = readiness.get("capabilities") or []
    if not isinstance(capabilities, list):
        errors.append("readiness.capabilities must be an array when provided")
        capabilities = []

    red_reasons: list[str] = []
    if missing_prerequisites:
        red_reasons.append("critical_prerequisite_missing")
    if prerequisites_missing_evidence:
        red_reasons.append("critical_prerequisite_evidence_missing")
    if unauthorized_substitutions:
        red_reasons.append("unauthorized_substitution")
    if quality_mode == "subjective" and not usable_references:
        red_reasons.append("quality_reference_missing")
    if pilot_validated and not _has_evidence(pilot_validation_evidence):
        red_reasons.append("pilot_validation_evidence_missing")
    if errors and not red_reasons:
        red_reasons.append("readiness_contract_invalid")

    common = {
        "cleanup_required": cleanup_required,
        "missing_prerequisites": missing_prerequisites,
        "prerequisites_missing_evidence": prerequisites_missing_evidence,
        "unauthorized_substitutions": unauthorized_substitutions,
        "capabilities_observed": [_text(item) for item in capabilities if _text(item)],
    }

    if red_reasons:
        return {
            "classification": "red",
            "allowed_to_execute": False,
            "pilot_only": False,
            "quality_gate_required": quality_mode == "subjective",
            "blocker": red_reasons[0],
            "errors": errors,
            **common,
        }

    pilot_required = (quality_mode == "subjective" or not method_proven) and not pilot_validated
    if pilot_required:
        if batch_size != 1:
            return {
                "classification": "yellow",
                "allowed_to_execute": False,
                "pilot_only": True,
                "quality_gate_required": True,
                "blocker": "pilot_required_before_batch",
                "errors": [
                    "subjective or unproven work must validate exactly one representative pilot before batch production"
                ],
                **common,
            }
        return {
            "classification": "yellow",
            "allowed_to_execute": True,
            "pilot_only": True,
            "quality_gate_required": True,
            "blocker": None,
            "errors": [],
            **common,
        }

    return {
        "classification": "green",
        "allowed_to_execute": True,
        "pilot_only": False,
        "quality_gate_required": quality_mode == "subjective",
        "blocker": None,
        "errors": [],
        **common,
    }


def main() -> int:
    if len(sys.argv) > 2:
        print("usage: execution_readiness_gate.py [package.json]", file=sys.stderr)
        return 64
    try:
        raw = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) == 2 else sys.stdin.read()
        payload = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        print(
            json.dumps(
                {
                    "classification": "red",
                    "allowed_to_execute": False,
                    "errors": [f"invalid input: {exc}"],
                }
            )
        )
        return 64
    if not isinstance(payload, dict):
        print(
            json.dumps(
                {
                    "classification": "red",
                    "allowed_to_execute": False,
                    "errors": ["payload must be a JSON object"],
                }
            )
        )
        return 64
    result = evaluate_readiness(payload)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["allowed_to_execute"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
