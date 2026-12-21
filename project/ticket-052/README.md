# Ticket 052: Run registry policy DSL regression tests under unittest without pytest

- **ID**: ticket-052
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: VALIDATION
- **Created**: 2026-12-21

## Goal and scope

Convert `tests/test_registry_policy_dsl.py` from `pytest` to Python standard-library `unittest.TestCase` + `tempfile.TemporaryDirectory()` so `make test` (`unittest discover`) passes without adding `pytest` to `requirements.txt`.

Owned files:
- `tests/test_registry_policy_dsl.py`

## Acceptance criteria

- [x] AC-01: Remove `pytest` dependency from `tests/test_registry_policy_dsl.py` and keep identical assertion coverage under `unittest`.
- [x] AC-02: Pass `make check`, full `unittest discover -s tests -p 'test_*.py'`, and `./project/governance-check.sh --no-cache --actor ci`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
