# Project Management Plan: AP System Upgrade (fictional)

## 1. Overview
| Item | Detail |
|---|---|
| Objective | Replace manual invoice entry with automated capture, approval workflow and ERP/GL integration |
| Sponsor | Finance Controller |
| Budget at completion (BAC) | $338,000 |
| Baseline duration | 90 working days (Sep 8, 2026 – Jan 11, 2027) |
| Approach | Hybrid: phase gates for design/go-live, 2-week Agile sprints for build and test |

## 2. Scope (WBS level 1–2)
| WBS | Phase | Key deliverables |
|---|---|---|
| 1 | Initiation | Charter, stakeholder analysis, RACI |
| 2 | Requirements | Current-state process maps, requirements and acceptance criteria, integration requirements |
| 3 | Design | Solution design, architecture sign-off, security and risk assessment |
| 4 | Build | Invoice capture, approval workflow, ERP/GL interface, data migration |
| 5 | Test | Test strategy, regression automation, SIT, UAT |
| 6 | Deploy and close | Training and knowledge base, cutover and go/no-go, hypercare, lessons learned |

The task-level WBS, durations, dependencies and budgets are in `data/tasks.csv`.

## 3. Governance
| Forum | Frequency | Attendees | Inputs | Outputs |
|---|---|---|---|---|
| Steering committee | Monthly | Sponsor, AP Manager, IT lead, PM | Status pack (`status_pack.xlsx`), EAC, top risks | Decisions, change approvals |
| Project status meeting | Weekly | PM, workstream leads | Status report, RAID log | Actions, RAID updates |
| Sprint review / planning | Every 2 weeks | Scrum team, product owner | Sprint backlog, defects | Sprint goal, priorities |
| Go/no-go | Before cutover | Sponsor, AP Manager, QA lead, App Manager | Test summary, open defects, cutover plan | Go / no-go decision |

## 4. Performance measurement
- **Earned value** (weekly): PV from the baseline schedule, EV = budget × % complete, AC from timesheets and invoices.
- **Thresholds:** SPI/CPI ≥ 0.95 GREEN, 0.90–0.95 AMBER, < 0.90 RED. RED needs a recovery plan at the next steering committee.
- **Forecasts:** EAC = BAC / CPI. Forecast duration = planned duration / SPI. TCPI shows whether finishing on budget is realistic.

## 5. Change control
1. The change request is logged with its reason, its impact on scope, schedule and cost, and its effect on risks.
2. The PM assesses the impact using the CPM schedule and EVM forecast.
3. Changes under $5,000 with no critical-path impact are approved by the PM. Anything larger goes to the steering committee.
4. The baseline is updated only after approval, and the change log keeps the history.

## 6. Risk management
Risks are scored as probability (1–5) × impact (1–5): High ≥ 15, Medium 8–14, Low ≤ 7. Every open item needs
an owner, a response and a review date. The toolkit flags any that don't (`pctools/raid.py`).

## 7. Communication plan
| Audience | What | When | Channel |
|---|---|---|---|
| Sponsor | RAG status, EAC, decisions needed | Weekly + monthly SteerCo | Email + meeting |
| AP team | Progress, UAT schedule, training dates | Bi-weekly | Teams / Confluence |
| IT and vendors | Integration milestones, environment bookings | Weekly | Status meeting |
