# TrueChoice Execution Control Plane

The reference implementation uses Temporal to preserve workflow state across interruptions and an approval gate to record a scoped decision before continuing. Provider, review, notification, and decision adapters are injected into the worker.

## Architecture

| Component | Responsibility |
| --- | --- |
| Temporal workflow | Coordinates assignments, waits for approval, and resumes from persisted workflow history. |
| Worker activities | Call execution, review, notification, and decision adapters. |
| SQLite reference store | Records event and delivery receipts, provider-run state, and writer leases for a single host. |
| Acceptance checks | Bind review to the exact artifact revision and check whether a completed effect repeats after recovery. |

## Restart verification

The integration test paused a synthetic assignment while it awaited approval, stopped Temporal, and restarted it with the same on-disk database. The test recovered the same run and approval wait, then completed it with a scoped synthetic decision. The run retained 64 events at recovery and recorded exactly one execution call and one notification call.

The result demonstrates same-run recovery for the local reference implementation. The test used synthetic adapters and did not exercise live provider dispatch, production storage, or external notification delivery.

[Back to the technical portfolio](README.md)
