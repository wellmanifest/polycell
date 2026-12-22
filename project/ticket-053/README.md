# Ticket 053: Add canonical .governance/poa.json for wellmanifest/poa (PLF-001)

- **ID**: ticket-053
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-22

## Goal and scope

Resolve `GOV-POA-MISSING` in `wellmanifest/polycell` under Planfile ticket `PLF-001` by adding a canonical `poa.process/v1` contract at `.governance/poa.json` (acyclic two-step registry verification + process contract check).

## Acceptance criteria

- [x] AC-01: Add valid canonical `poa.process/v1` contract at `.governance/poa.json`.
- [x] AC-02: `wellman check` reports zero `GOV-POA-*` errors and `./project/governance-check.sh` passes.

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
