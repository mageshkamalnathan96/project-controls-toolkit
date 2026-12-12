"""Build the weekly status pack.

    python -m pctools.cli --start 2026-09-08 --status-date 2026-11-30 --out reports
    python -m pctools.cli ... --fail-on red      # exit 1 when schedule or cost is RED (governance gate)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from pctools import charts, evm, report, schedule


def load(data_dir: Path):
    tasks = pd.read_csv(data_dir / "tasks.csv", dtype={"predecessors": str}, keep_default_na=False)
    for col in ("duration_days", "budget", "percent_complete", "actual_cost"):
        tasks[col] = pd.to_numeric(tasks[col])
    history = pd.read_csv(data_dir / "progress_history.csv")
    raid_log = pd.read_csv(data_dir / "raid_log.csv", parse_dates=["review_date"])
    return tasks, history, raid_log


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Project controls status pack (EVM, CPM, RAID)")
    ap.add_argument("--data", default="data")
    ap.add_argument("--project", default="AP System Upgrade")
    ap.add_argument("--start", default="2026-09-08", help="project start date")
    ap.add_argument("--status-date", default="2026-11-30")
    ap.add_argument("--out", default="reports")
    ap.add_argument("--fail-on", choices=["none", "red", "amber"], default="none")
    args = ap.parse_args(argv)

    tasks, history, raid_log = load(Path(args.data))
    problems = schedule.validate(tasks)
    if any("Circular" in p or "does not exist" in p for p in problems):
        print("Schedule cannot be calculated:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 2

    start, status = pd.Timestamp(args.start), pd.Timestamp(args.status_date)
    status_day = int(np.busday_count(start.date(), status.date())) + 1  # working days elapsed incl. status date
    cpm = schedule.critical_path(tasks)

    out = Path(args.out)
    (out / "charts").mkdir(parents=True, exist_ok=True)
    charts.s_curve(cpm, history, out / "charts" / "s_curve.png")
    charts.gantt(cpm, out / "charts" / "gantt.png", status_day)
    charts.risk_heatmap(raid_log, out / "charts" / "risk_heatmap.png")
    md = report.build(args.project, status, start, cpm, status_day, raid_log, problems)
    (out / "status_report.md").write_text(md, encoding="utf-8")
    report.excel_pack(out / "status_pack.xlsx", cpm, status_day, raid_log)

    r = evm.project_evm(cpm, status_day)
    sched, cost = evm.rag_index(r.spi), evm.rag_index(r.cpi)
    (out / "evm_summary.json").write_text(json.dumps({**r.as_dict(), "status_day": status_day,
                                                      "schedule_rag": sched, "cost_rag": cost}, indent=2))
    print(f"{args.project} at {status:%Y-%m-%d} (day {status_day})")
    print(f"  Schedule {sched}: SPI {r.spi:.2f}, SV {r.sv:,.0f}")
    print(f"  Cost     {cost}: CPI {r.cpi:.2f}, CV {r.cv:,.0f}, EAC {r.eac:,.0f} vs BAC {r.bac:,.0f}")
    print(f"  Critical path: {' -> '.join(schedule.critical_path_ids(cpm))}")
    print(f"  Report: {out / 'status_report.md'}")

    failing = {"none": set(), "red": {"RED"}, "amber": {"RED", "AMBER"}}[args.fail_on]
    return 1 if {sched, cost} & failing else 0


if __name__ == "__main__":
    sys.exit(main())
