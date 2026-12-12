# Project Status Report: AP System Upgrade
**Status date:** November 30, 2026  ·  **Overall: 🔴 RED**

| Area | Status | Comment |
|---|---|---|
| Schedule | 🔴 RED | SPI 0.87: $34,983 of planned work not yet done; forecast finish Jan 28, 2027 vs plan Jan 11, 2027 |
| Cost | 🟠 AMBER | CPI 0.91: each $1.00 spent earns $0.91 of work; EAC $371,850 vs budget $338,000 |
| Risks | 🔴 RED | 5 open risks, 1 rated High |

## Earned value summary
| Measure | Value | Measure | Value |
|---|---:|---|---:|
| Budget at completion (BAC) | $338,000 | Schedule variance (SV) | $-34,983 |
| Planned value (PV) | $271,133 | Cost variance (CV) | $-23,650 |
| Earned value (EV) | $236,150 | Schedule performance index (SPI) | 0.87 |
| Actual cost (AC) | $259,800 | Cost performance index (CPI) | 0.91 |
| Estimate at completion (EAC) | $371,850 | Variance at completion (VAC) | $-33,850 |
| Estimate to complete (ETC) | $112,050 | To-complete performance index (TCPI) | 1.30 |
| % complete (EV/BAC) | 69.9% | % of budget spent (AC/BAC) | 76.9% |

![S-curve](charts/s_curve.png)

## Schedule and critical path
Planned duration **90 working days**; at the current SPI the forecast is **103 days**. Critical path: T01 → T03 → T04 → T06 → T08 → T13 → T14 → T15 → T17 → T18 → T19.

![Gantt](charts/gantt.png)

**Critical tasks not yet complete:**

| Task | Owner | % complete | Planned start (day) | Duration |
|---|---|---:|---:|---:|
| 5.2 Regression test automation | QA Engineer | 70% | 45 | 12 |
| 5.3 System integration testing (SIT) | QA Lead | 20% | 57 | 10 |
| 5.4 User acceptance testing (UAT) | AP Manager | 0% | 67 | 8 |
| 6.2 Cutover plan and go/no-go | Project Manager | 0% | 75 | 3 |
| 6.3 Go-live and hypercare | Application Manager | 0% | 78 | 10 |
| 6.4 Project closure and lessons learned | Project Manager | 0% | 88 | 2 |

## Variance drivers
**Furthest behind schedule (SV):**

| Task | PV | EV | SV | SPI |
|---|---:|---:|---:|---:|
| 4.3 ERP and GL interface build | $45,000 | $33,750 | $-11,250 | 0.75 |
| 5.2 Regression test automation | $30,000 | $21,000 | $-9,000 | 0.70 |
| 4.2 Configure approval workflow | $28,000 | $22,400 | $-5,600 | 0.80 |
| 6.1 Training and knowledge base | $8,333 | $5,000 | $-3,333 | 0.60 |
| 4.4 Data migration scripts (vendors, open invoices) | $16,000 | $12,800 | $-3,200 | 0.80 |

**Largest cost overruns (CV):**

| Task | EV | AC | CV | CPI |
|---|---:|---:|---:|---:|
| 4.3 ERP and GL interface build | $33,750 | $39,500 | $-5,750 | 0.85 |
| 4.2 Configure approval workflow | $22,400 | $27,000 | $-4,600 | 0.83 |
| 2.2 Requirements and acceptance criteria | $22,000 | $24,800 | $-2,800 | 0.89 |
| 4.1 Configure invoice capture module | $36,000 | $38,500 | $-2,500 | 0.94 |
| 4.4 Data migration scripts (vendors, open invoices) | $12,800 | $14,500 | $-1,700 | 0.88 |

## Top risks
![Risk heat map](charts/risk_heatmap.png)

| ID | Risk | P | I | Score | Owner | Response |
|---|---|---:|---:|---:|---|---|
| R01 | ERP interface vendor delivers late API changes | 4 | 4 | 16 (High) | Integration Developer | Weekly vendor checkpoint; mock API for SIT |
| R02 | Key AP users unavailable for UAT during month-end | 3 | 4 | 12 (Medium) | AP Manager | Book UAT outside month-end; nominate backups |
| R03 | Data migration finds duplicate vendor records | 4 | 3 | 12 (Medium) | Data Analyst | Run duplicate checks early; vendor master clean-up |
| R06 | Budget overrun from integration rework | 3 | 4 | 12 (Medium) | Project Manager | Change control for scope; monthly EAC review with sponsor |
| R04 | Security findings delay go-live | 2 | 5 | 10 (Medium) | InfoSec Analyst | Early security review completed (T07); track remediation weekly |

## Open issues, assumptions and dependencies
| ID | Type | Description | Owner | Action |
|---|---|---|---|---|
| I01 | Issue | Approval workflow configuration slower than estimated | Developer | Pair developer with vendor consultant for 1 week |
| A01 | Assumption | ERP test environment available from SIT start | Application Manager | Confirm booking with infrastructure team |
| D01 | Dependency | Finance year-end freeze blocks go-live after Dec 18 | Project Manager | Plan go-live before freeze or move to January |

## Decisions needed from the sponsor
1. **Schedule recovery:** approve fast-tracking SIT preparation or extra testing capacity (SPI 0.87), or re-baseline the go-live date.
1. **Budget:** forecast overrun of $33,850. Remaining work needs a TCPI of 1.30 to finish on budget, which is unlikely; approve contingency or reduce scope.
1. **Issues:** 1 open issue(s) need owners' updates this week.

## Data quality checks
- All schedule and RAID checks passed.
