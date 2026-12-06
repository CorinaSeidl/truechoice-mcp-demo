from scripts.operations_kernel import KernelAdapters, ops_run


def base_work(workspace_key="shared"):
    return {
        "work_id": "work-123",
        "workspace_key": workspace_key,
        "objective": "produce verified outcome",
    }


def green_readiness(**overrides):
    value = {
        "deliverable": "verified fixture outcome",
        "required_prerequisites": [
            {
                "name": "fixture source",
                "critical": True,
                "resolved": True,
                "evidence": ["fixture://source-1"],
            }
        ],
        "capabilities": ["fixture_executor"],
        "acceptance_criteria": ["destination state matches requested outcome"],
        "quality": {
            "mode": "objective",
            "references": [],
            "production_method_proven": True,
        },
        "batch_size": 1,
        "pilot": {"validated": False, "validation_evidence": []},
        "substitutions": [],
        "cleanup": {
            "required": False,
            "intermediate_artifacts_possible": False,
        },
    }
    value.update(overrides)
    return value


def make_adapters(
    *,
    authority=None,
    package_readiness=None,
    route=None,
    execution=None,
    verification=None,
    cleanup=None,
    cleanup_result=None,
    writeback=None,
):
    calls = []

    def retrieve(work):
        calls.append("retrieve")
        return {"source": "fixture", "workspace": work["workspace_key"]}

    def resolve_authority(work):
        calls.append("resolve_authority")
        return authority or {
            "resolved": True,
            "system": "fixture",
            "record_id": f"{work['workspace_key']}-rec-1",
        }

    def package(work, resolved):
        calls.append("package")
        return {
            "allowed_side_effects": ["fixture.mutate"],
            "acceptance_tests": ["destination_state_matches"],
            "rollback_or_recovery": "fixture rollback",
            "readiness": package_readiness or green_readiness(),
        }

    def route_fn(work):
        calls.append("route")
        return route or {
            "status": "ready",
            "executor": "$execute-approved-side-effect",
        }

    def execute(work, selected_route):
        calls.append("execute")
        return execution or {
            "status": "succeeded",
            "execution_id": f"{work['workspace_key']}-exec-1",
            "idempotency_outcome": "executed",
            "destination_ref": f"{work['workspace_key']}-dest-1",
        }

    def verify(work, result):
        calls.append("verify")
        return verification or {
            "passed": True,
            "evidence": [f"destination_ref={result['destination_ref']}"],
        }

    def cleanup_fn(work, failure):
        calls.append("cleanup")
        if cleanup is not None:
            return cleanup(work, failure)
        return cleanup_result or {
            "required": True,
            "attempted": True,
            "succeeded": True,
            "evidence": ["experimental artifact removed", "canonical state restored"],
        }

    def writeback_fn(work, terminal):
        calls.append("write_back")
        return writeback or {
            "confirmed": True,
            "record_id": work["authority"]["record_id"],
        }

    def monitor(work):
        calls.append("monitor")
        return {"quiet": work.get("status") == "completed"}

    adapters = KernelAdapters(
        retrieve=retrieve,
        resolve_authority=resolve_authority,
        package=package,
        route=route_fn,
        execute=execute,
        verify=verify,
        writeback=writeback_fn,
        monitor=monitor,
        cleanup=cleanup_fn,
    )
    return adapters, calls


def test_happy_path_runs_canonical_lifecycle_and_completes_only_after_evidence():
    adapters, calls = make_adapters()

    result = ops_run(base_work(), adapters)

    assert result.status == "completed"
    assert result.lifecycle == [
        "retrieve",
        "resolve_authority",
        "package",
        "preflight",
        "route",
        "execute",
        "verify",
        "write_back",
        "monitor",
    ]
    assert calls == [
        "retrieve",
        "resolve_authority",
        "package",
        "route",
        "execute",
        "verify",
        "write_back",
        "monitor",
    ]
    assert result.readiness["classification"] == "green"
    assert result.work["status"] == "completed"
    assert result.verification["passed"] is True
    assert result.writeback["confirmed"] is True


def test_unresolved_authority_fails_closed_before_preflight_or_execution():
    adapters, calls = make_adapters(
        authority={"resolved": False, "system": None, "record_id": None}
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "blocked"
    assert result.blocker == "canonical_authority_unresolved"
    assert calls == ["retrieve", "resolve_authority"]


def test_missing_critical_prerequisite_blocks_before_route_or_execution():
    readiness = green_readiness(
        required_prerequisites=[
            {"name": "validated art direction", "critical": True, "resolved": False}
        ]
    )
    adapters, calls = make_adapters(package_readiness=readiness)

    result = ops_run(base_work(), adapters)

    assert result.status == "blocked"
    assert result.blocker == "critical_prerequisite_missing"
    assert result.readiness["classification"] == "red"
    assert calls == ["retrieve", "resolve_authority", "package"]
    assert "route" not in calls
    assert "execute" not in calls


def test_resolved_prerequisite_without_evidence_blocks_before_route():
    readiness = green_readiness(
        required_prerequisites=[
            {"name": "validated art direction", "critical": True, "resolved": True}
        ]
    )
    adapters, calls = make_adapters(package_readiness=readiness)

    result = ops_run(base_work(), adapters)

    assert result.status == "blocked"
    assert result.blocker == "critical_prerequisite_evidence_missing"
    assert "route" not in calls


def test_subjective_unproven_batch_is_stopped_before_route():
    readiness = green_readiness(
        quality={
            "mode": "subjective",
            "references": ["approved reference"],
            "production_method_proven": False,
        },
        batch_size=3,
    )
    adapters, calls = make_adapters(package_readiness=readiness)

    result = ops_run(base_work(), adapters)

    assert result.status == "blocked"
    assert result.blocker == "pilot_required_before_batch"
    assert result.readiness["classification"] == "yellow"
    assert result.readiness["pilot_only"] is True
    assert "route" not in calls


def test_required_cleanup_without_adapter_blocks_before_route_or_artifact_creation():
    readiness = green_readiness(
        cleanup={
            "required": True,
            "intermediate_artifacts_possible": True,
            "strategy": "remove experimental output and restore canonical state",
        }
    )
    adapters, calls = make_adapters(package_readiness=readiness)
    adapters.cleanup = None

    result = ops_run(base_work(), adapters)

    assert result.status == "blocked"
    assert result.blocker == "cleanup_adapter_unavailable_preflight"
    assert result.readiness["classification"] == "red"
    assert "route" not in calls
    assert "execute" not in calls


def test_blocked_route_never_executes_side_effect():
    adapters, calls = make_adapters(
        route={"status": "blocked", "reason": "approval_required"}
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "blocked"
    assert result.blocker == "approval_required"
    assert "preflight" in result.lifecycle
    assert "execute" not in calls
    assert "verify" not in calls


def test_execution_failure_writes_back_and_monitors_without_false_completion():
    adapters, calls = make_adapters(
        execution={"status": "failed", "error": "destination_rejected"}
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.blocker == "destination_rejected"
    assert "verify" not in calls
    assert calls[-2:] == ["write_back", "monitor"]
    assert result.cleanup is None
    assert result.work["status"] == "failed"


def test_execution_failure_invokes_atomic_cleanup_when_intermediate_artifacts_possible():
    readiness = green_readiness(
        cleanup={
            "required": True,
            "intermediate_artifacts_possible": True,
            "strategy": "remove experimental output and restore canonical state",
        }
    )
    adapters, calls = make_adapters(
        package_readiness=readiness,
        execution={"status": "failed", "error": "render_failed"},
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.blocker == "render_failed"
    assert calls[-3:] == ["cleanup", "write_back", "monitor"]
    assert result.cleanup["succeeded"] is True
    assert "cleanup" in result.lifecycle


def test_cleanup_failure_is_explicit_after_execution_failure():
    readiness = green_readiness(
        cleanup={
            "required": True,
            "intermediate_artifacts_possible": True,
            "strategy": "remove experimental output and restore canonical state",
        }
    )
    adapters, calls = make_adapters(
        package_readiness=readiness,
        execution={"status": "failed", "error": "render_failed"},
        cleanup_result={
            "required": True,
            "attempted": True,
            "succeeded": False,
            "error": "drive_delete_failed",
        },
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.blocker == "cleanup_failed_after_execution_failure"
    assert result.cleanup["error"] == "drive_delete_failed"
    assert calls[-3:] == ["cleanup", "write_back", "monitor"]


def test_verification_failure_prevents_completed_state():
    adapters, calls = make_adapters(
        verification={"passed": False, "evidence": []}
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.blocker == "verification_failed"
    assert result.work["status"] == "failed"
    assert calls[-3:] == ["verify", "write_back", "monitor"]


def subjective_validated_readiness(**overrides):
    value = green_readiness(
        quality={
            "mode": "subjective",
            "references": ["validated brand reference"],
            "production_method_proven": True,
        },
        pilot={
            "validated": True,
            "validation_evidence": ["review://pilot-001/approved"],
        },
    )
    value.update(overrides)
    return value


def test_technical_completeness_cannot_bypass_required_quality_gate():
    adapters, calls = make_adapters(
        package_readiness=subjective_validated_readiness(),
        verification={
            "passed": True,
            "evidence": ["file exists and opens"],
            "quality_passed": False,
            "quality_evidence": [],
        },
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.blocker == "verification_failed"
    assert result.verification["passed"] is True
    assert result.readiness["quality_gate_required"] is True


def test_subjective_quality_passes_only_with_separate_quality_evidence():
    adapters, _ = make_adapters(
        package_readiness=subjective_validated_readiness(),
        verification={
            "passed": True,
            "evidence": ["file exists and opens"],
            "quality_passed": True,
            "quality_evidence": ["matches validated reference and acceptance rubric"],
        },
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "completed"
    assert result.verification["quality_passed"] is True


def test_verification_failure_invokes_cleanup_when_required():
    readiness = green_readiness(
        cleanup={
            "required": True,
            "intermediate_artifacts_possible": True,
            "strategy": "remove rejected output and restore canonical state",
        }
    )
    adapters, calls = make_adapters(
        package_readiness=readiness,
        verification={"passed": False, "evidence": ["artifact exists but is invalid"]},
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.cleanup["succeeded"] is True
    assert calls[-3:] == ["cleanup", "write_back", "monitor"]


def test_unconfirmed_writeback_prevents_success_declaration():
    adapters, calls = make_adapters(writeback={"confirmed": False})

    result = ops_run(base_work(), adapters)

    assert result.status == "failed"
    assert result.blocker == "writeback_unconfirmed"
    assert result.work["status"] == "failed"
    assert calls[-2:] == ["write_back", "monitor"]


def test_duplicate_skipped_is_still_verified_before_completion():
    adapters, calls = make_adapters(
        execution={
            "status": "duplicate_skipped",
            "execution_id": "exec-previous",
            "idempotency_outcome": "duplicate_skipped",
            "destination_ref": "dest-previous",
        },
        verification={
            "passed": True,
            "evidence": ["prior terminal success reconciled"],
        },
    )

    result = ops_run(base_work(), adapters)

    assert result.status == "completed"
    assert result.execution["idempotency_outcome"] == "duplicate_skipped"
    assert "verify" in calls


def test_same_kernel_contract_runs_for_two_workspace_adapters_without_branching_kernel_logic():
    soulcraft_adapters, _ = make_adapters()
    ai_agency_adapters, _ = make_adapters()

    soulcraft = ops_run(base_work("soulcraft"), soulcraft_adapters)
    ai_agency = ops_run(base_work("ai_agency"), ai_agency_adapters)

    assert soulcraft.status == "completed"
    assert ai_agency.status == "completed"
    assert soulcraft.lifecycle == ai_agency.lifecycle
    assert soulcraft.readiness["classification"] == "green"
    assert ai_agency.readiness["classification"] == "green"
    assert soulcraft.work["authority"]["record_id"].startswith("soulcraft-")
    assert ai_agency.work["authority"]["record_id"].startswith("ai_agency-")
