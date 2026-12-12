# Project Controls Toolkit: Earned Value, Critical Path & RAID

![CI](https://github.com/YOUR-GITHUB-USERNAME/project-controls-toolkit/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue) ![pytest](https://img.shields.io/badge/tests-43%20passing-brightgreen)
![PMI](https://img.shields.io/badge/method-PMI%20EVM%20%7C%20CPM-1f3a5f)

A Python toolkit that turns a project plan (WBS tasks, dependencies, budgets, progress) and a RAID log into
the **weekly project status pack** a PMO expects: earned value metrics, forecasts, critical path,
variance drivers, a risk heat map, sponsor decisions and data quality checks. The output is a Markdown
report, charts and an Excel workbook.

> Portfolio project. "AP System Upgrade" at "Maple Ridge Distribution Inc." is fictional (`data/generate_data.py`).

## Sample status (Nov 30, 2026, day 60 of 90)
| Area | Status | Detail |
|---|---|---|
| Schedule | 🔴 RED | SPI 0.87, SV –$34,983; forecast finish Jan 28, 2027 vs plan Jan 11, 2027 |
| Cost | 🟠 AMBER | CPI 0.91, CV –$23,650; EAC $371,850 vs BAC $338,000; TCPI 1.30 |
| Risks | 🔴 RED | 5 open risks, 1 High (late ERP API changes) |

![S-curve](sample_output/charts/s_curve.png)
![Gantt](sample_output/charts/gantt.png)

Full sample: [status report](sample_output/status_report.md) · `sample_output/status_pack.xlsx` (EVM summary,
task EVM, CPM schedule, RAID log).

## What it calculates
| Area | Details |
|---|---|
| **Earned value (PMI)** | PV, EV, AC, SV, CV, SPI, CPI, EAC (BAC/CPI), ETC, VAC, TCPI, % complete vs % spent, forecast duration |
| **Critical path (CPM)** | Forward and backward pass, early/late start and finish, total float, critical tasks, finish dates in business days |
| **Variance drivers** | Task-level EVM: which tasks are furthest behind (SV) and most over budget (CV) |
| **RAID log** | Probability × impact scoring (High ≥ 15), heat map, governance checks (owner, response, overdue review dates) |
| **Data quality** | Circular dependencies, missing or self predecessors, duplicate IDs, negative durations or budgets, % complete outside 0–100, cost booked at 0% |
| **RAG and decisions** | SPI/CPI thresholds (≥ 0.95 green, ≥ 0.90 amber), recommended sponsor decisions, `--fail-on red` governance gate |

## Run it
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m data.generate_data                          # sample plan, progress history, RAID log
python -m pctools.cli --start 2026-09-08 --status-date 2026-11-30 --out reports
pytest
```
Bring your own plan by editing the three CSVs in `data/`. `tasks.csv` can be exported from MS Project
(ID, WBS, name, duration, predecessors, cost, % complete, actual cost).

## Tests (43)
| Area | Examples |
|---|---|
| EVM formulas | Worked example: BAC 100k, PV 50k, EV 40k, AC 45k → SPI 0.80, CPI 0.889, EAC 112.5k, VAC –12.5k, TCPI 1.09 |
| Planned value | Linear spend across planned dates checked at 0, 5, 10, 15, 20, 30 days; task roll-up |
| Critical path | Textbook 6-task network: path A-B-E-F, 15 days, float C=2 and D=3, early/late dates; parallel equal paths |
| Validation | Circular dependency, unknown or self predecessor, duplicate IDs, negative duration, progress checks |
| RAID | Rating boundaries (7/8, 14/15), governance checks, closed items not chased |
| RAG boundaries | 0.95 / 0.949, 0.90 / 0.899, missing data |
| CLI | End-to-end outputs, status day 60, RED/AMBER result, `--fail-on` exit code, refuses a circular schedule |

## CI/CD
- **Jenkinsfile:** weekly status pack every Friday; parameters for status date and governance gate; archives the report and workbook.
- **GitHub Actions:** tests and sample status pack on every push.

## Project management documents
- [Project management plan](docs/project-management-plan.md): scope, WBS, governance forums, performance
  thresholds, change control, risk approach, communication plan.

## Project structure
```
pctools/        schedule (CPM + validation), evm, raid, charts, report (Markdown + Excel), cli
data/           sample plan generator and CSVs (tasks, weekly progress, RAID log)
tests/          formula, schedule, RAID and end-to-end tests
sample_output/  example status report, charts and Excel status pack
docs/           project management plan
```

## Author
**Magesh Kamalanathan** · PG Certificate in Project Management · Certified ScrumMaster · Mississauga, ON
