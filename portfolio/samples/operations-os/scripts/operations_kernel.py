"""Deterministic coordinator for the shared Operations OS kernel.

The coordinator owns lifecycle sequencing and delegates domain/vendor work through
injected adapters. It intentionally performs no vendor I/O itself.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, MutableMapping, Optional

from scripts.execution_readiness_gate import evaluate_readiness


class KernelError(RuntimeError):
    """Base kernel failure."""


class AuthorityError(KernelError):
    """Raised when canonical authority cannot be resolved safely."""


class VerificationError(KernelError):
    """Raised when execution cannot be independently verified."""


@dataclass
class KernelResult:
    status: str
    work: Dict[str, Any]
    lifecycle: List[str] = field(default_factory=list)
    readiness: Optional[Mapping[str, Any]] = None
    route: Optional[Mapping[str, Any]] = None
    execution: Optional[Mapping[str, Any]] = None
    verification: Optional[Mapping[str, Any]] = None
    cleanup: Optional[Mapping[str, Any]] = None
    writeback: Optional[Mapping[str, Any]] = None
    monitor: Optional[Mapping[str, Any]] = None
    blocker: Optional[str] = None


Resolver = Callable[[MutableMapping[str, Any]], Mapping[str, Any]]
Packager = Callable[[MutableMapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]
Router = Callable[[MutableMapping[str, Any]], Mapping[str, Any]]
Executor = Callable[[MutableMapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]
Verifier = Callable[[MutableMapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]
Cleaner = Callable[[MutableMapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]
Writer = Callable[[MutableMapping[str, Any], Mapping[str, Any]], Mapping[str, Any]]
Monitor = Callable[[MutableMapping[str, Any]], Mapping[str, Any]]
Retriever = Callable[[MutableMapping[str, Any]], Mapping[str, Any]]


@dataclass
class KernelAdapters:
    retrieve: Retriever
    resolve_authority: Resolver
    package: Packager
    route: Router
    execute: Executor
    verify: Verifier
    writeback: Writer
    monitor: Monitor
    cleanup: Optional[Cleaner] = None


TERMINAL_SUCCESS = {"succeeded", "completed", "duplicate_skipped"}


def _require_work_identity(work: Mapping[str, Any]) -> None:
    for key in ("work_id", "workspace_key", "objective"):
        value = work.get(key)
        if not isinstance(value, str) or not value.strip():
            raise KernelError(f"missing required work identity: {key}")


def _authority_is_safe(authority: Mapping[str, Any]) -> bool:
    return bool(
        authority.get("resolved") is True
        and authority.get("system")
        and (authority.get("record_id") or authority.get("record") or authority.get("destination"))
    )


def _verification_passed(
    evidence: Mapping[str, Any], readiness: Mapping[str, Any]
) -> bool:
    if evidence.get("passed") is not True or not bool(evidence.get("evidence")):
        return False
    if readiness.get("quality_gate_required") is True:
        return bool(
            evidence.get("quality_passed") is True
            and evidence.get("quality_evidence")
        )
    return True


def _run_cleanup_if_required(
    state: MutableMapping[str, Any],
    adapters: KernelAdapters,
    failure: Mapping[str, Any],
    readiness: Mapping[str, Any],
) -> Optional[Mapping[str, Any]]:
    if readiness.get("cleanup_required") is not True:
        return None
    if adapters.cleanup is None:
        return {
            "required": True,
            "attempted": False,
            "succeeded": False,
            "error": "cleanup_adapter_unavailable",
        }
    try:
        result = dict(adapters.cleanup(state, failure))
    except Exception as exc:  # cleanup failures must be surfaced, never hidden
        return {
            "required": True,
            "attempted": True,
            "succeeded": False,
            "error": f"cleanup_exception:{type(exc).__name__}:{exc}",
        }
    result.setdefault("required", True)
    result.setdefault("attempted", True)
    result.setdefault("succeeded", False)
    return result


def ops_run(work: Mapping[str, Any], adapters: KernelAdapters) -> KernelResult:
    """Run one work object through the canonical kernel lifecycle.

    Lifecycle:
    Retrieve -> Resolve Authority -> Package -> Preflight -> Route -> Execute ->
    Verify -> Write Back -> Monitor. Cleanup is inserted after execution or
    verification failure when the package declares cleanup is required.

    The function fails closed before side effects if authority or execution
    readiness cannot be resolved. It never marks work completed without
    verification evidence, including separate quality evidence when required.
    """

    state: Dict[str, Any] = dict(work)
    _require_work_identity(state)
    lifecycle: List[str] = []

    retrieved = adapters.retrieve(state)
    state["context"] = dict(retrieved)
    lifecycle.append("retrieve")

    authority = dict(adapters.resolve_authority(state))
    state["authority"] = authority
    lifecycle.append("resolve_authority")
    if not _authority_is_safe(authority):
        return KernelResult(
            status="blocked",
            work=state,
            lifecycle=lifecycle,
            blocker="canonical_authority_unresolved",
        )

    package = dict(adapters.package(state, authority))
    state["package"] = package
    state["status"] = "packaged"
    lifecycle.append("package")

    readiness = dict(evaluate_readiness(package))
    if readiness.get("cleanup_required") is True and adapters.cleanup is None:
        readiness["classification"] = "red"
        readiness["allowed_to_execute"] = False
        readiness["pilot_only"] = False
        readiness["blocker"] = "cleanup_adapter_unavailable_preflight"
        errors = list(readiness.get("errors") or [])
        errors.append("cleanup is required but no cleanup adapter is configured")
        readiness["errors"] = errors
    state["readiness"] = readiness
    lifecycle.append("preflight")
    if readiness.get("allowed_to_execute") is not True:
        state["status"] = "blocked"
        return KernelResult(
            status="blocked",
            work=state,
            lifecycle=lifecycle,
            readiness=readiness,
            blocker=str(readiness.get("blocker") or "execution_readiness_failed"),
        )

    route = dict(adapters.route(state))
    lifecycle.append("route")
    if route.get("status") == "blocked":
        state["status"] = "blocked"
        return KernelResult(
            status="blocked",
            work=state,
            lifecycle=lifecycle,
            readiness=readiness,
            route=route,
            blocker=str(route.get("reason") or "route_blocked"),
        )

    state["status"] = "executing"
    execution = dict(adapters.execute(state, route))
    lifecycle.append("execute")

    execution_status = str(execution.get("status", "")).lower()
    if execution_status not in TERMINAL_SUCCESS:
        state["status"] = "failed"
        failure = {"status": "execution_failed", "execution": execution}
        cleanup = _run_cleanup_if_required(state, adapters, failure, readiness)
        if cleanup is not None:
            state["cleanup"] = dict(cleanup)
            failure["cleanup"] = cleanup
            lifecycle.append("cleanup")
        failure_writeback = dict(adapters.writeback(state, failure))
        lifecycle.append("write_back")
        monitor = dict(adapters.monitor(state))
        lifecycle.append("monitor")
        blocker = str(execution.get("error") or execution.get("reason") or "execution_failed")
        if cleanup is not None and cleanup.get("succeeded") is not True:
            blocker = "cleanup_failed_after_execution_failure"
        return KernelResult(
            status="failed",
            work=state,
            lifecycle=lifecycle,
            readiness=readiness,
            route=route,
            execution=execution,
            cleanup=cleanup,
            writeback=failure_writeback,
            monitor=monitor,
            blocker=blocker,
        )

    state["status"] = "verifying"
    verification = dict(adapters.verify(state, execution))
    lifecycle.append("verify")
    if not _verification_passed(verification, readiness):
        state["status"] = "failed"
        failure = {
            "status": "verification_failed",
            "execution": execution,
            "verification": verification,
        }
        cleanup = _run_cleanup_if_required(state, adapters, failure, readiness)
        if cleanup is not None:
            state["cleanup"] = dict(cleanup)
            failure["cleanup"] = cleanup
            lifecycle.append("cleanup")
        failure_writeback = dict(adapters.writeback(state, failure))
        lifecycle.append("write_back")
        monitor = dict(adapters.monitor(state))
        lifecycle.append("monitor")
        blocker = "verification_failed"
        if cleanup is not None and cleanup.get("succeeded") is not True:
            blocker = "cleanup_failed_after_verification_failure"
        return KernelResult(
            status="failed",
            work=state,
            lifecycle=lifecycle,
            readiness=readiness,
            route=route,
            execution=execution,
            verification=verification,
            cleanup=cleanup,
            writeback=failure_writeback,
            monitor=monitor,
            blocker=blocker,
        )

    state["status"] = "completed"
    terminal = {
        "status": "completed",
        "execution": execution,
        "verification": verification,
        "readiness": readiness,
    }
    writeback = dict(adapters.writeback(state, terminal))
    lifecycle.append("write_back")
    if writeback.get("confirmed") is not True:
        state["status"] = "failed"
        monitor = dict(adapters.monitor(state))
        lifecycle.append("monitor")
        return KernelResult(
            status="failed",
            work=state,
            lifecycle=lifecycle,
            readiness=readiness,
            route=route,
            execution=execution,
            verification=verification,
            writeback=writeback,
            monitor=monitor,
            blocker="writeback_unconfirmed",
        )

    monitor = dict(adapters.monitor(state))
    lifecycle.append("monitor")

    return KernelResult(
        status="completed",
        work=state,
        lifecycle=lifecycle,
        readiness=readiness,
        route=route,
        execution=execution,
        verification=verification,
        writeback=writeback,
        monitor=monitor,
    )
