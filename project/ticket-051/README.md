# Ticket 051: Require an exact plan precondition for pinned Polycell execution

- **ID**: ticket-051
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: VALIDATION
- **Created**: 2026-12-21
- **Source issue**: `wellmanifest/polycell#51`

## Goal and scope

Add an explicit exact-plan REST endpoint (`POST /api/process-exact/{name}`) and `expected_plan_hash` precondition in `gateway/core.py` (`PlanChanged`, HTTP `409`) so pinned callers fail closed before any step dispatch or database persistence when the live process snapshot drifts after planning, while preserving legacy unpinned routes and Polycell's current `plan_hash` wire format (`POA-PLAN-002`).

Owned files:
- `gateway/core.py`
- `gateway/app.py`
- `tests/test_process.py`
- `tests/test_gateway.py`

## Acceptance criteria

- [x] AC-01: Expose `POST /api/process-exact/{name}` enforcing `expected_plan_hash` against the execution snapshot in `core.run_process`, rejecting stale hashes with `409` and malformed/duplicate-key payloads with `400` prior to dispatch or writes.
- [x] AC-02: Preserve existing unpinned `/api/process/{name}` compatibility and distinct routing prefix (`/api/process-exact/`) so unupgraded gateways return `404`.
- [x] AC-03: Cover stable execution, drift between plan and execute, malformed inputs, and legacy compatibility in `tests/test_process.py` and `tests/test_gateway.py`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 57 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
