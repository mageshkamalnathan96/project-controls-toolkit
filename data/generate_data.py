"""Sample data for a fictional project: "AP System Upgrade" at Maple Ridge Distribution Inc.

Writes data/tasks.csv, data/progress_history.csv and data/raid_log.csv.
    python -m data.generate_data
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent
PROJECT_START = "2026-09-08"   # Tuesday (Monday Sep 7 is Labour Day)
STATUS_DATE = "2026-11-30"    # 60th working day of the project

# task_id, wbs, name, duration (working days), predecessors, budget, % complete, actual cost, owner
TASKS = [
    ("T01", "1.1", "Project charter and kickoff", 5, "", 8000, 100, 7600, "Project Manager"),
    ("T02", "1.2", "Stakeholder analysis and RACI", 3, "T01", 4000, 100, 4400, "Project Manager"),
    ("T03", "2.1", "Current-state AP process mapping", 10, "T01", 18000, 100, 19500, "Business Analyst"),
    ("T04", "2.2", "Requirements and acceptance criteria", 10, "T03", 22000, 100, 24800, "Business Analyst"),
    ("T05", "2.3", "Vendor and integration requirements", 6, "T03", 12000, 100, 12600, "Solution Architect"),
    ("T06", "3.1", "Solution design and architecture sign-off", 8, "T04,T05", 20000, 100, 21000, "Solution Architect"),
    ("T07", "3.2", "Security and risk assessment", 5, "T06", 9000, 100, 9900, "InfoSec Analyst"),
    ("T08", "4.1", "Configure invoice capture module", 12, "T06", 36000, 100, 38500, "Developer"),
    ("T09", "4.2", "Configure approval workflow", 10, "T08", 28000, 80, 27000, "Developer"),
    ("T10", "4.3", "ERP and GL interface build", 15, "T06", 45000, 75, 39500, "Integration Developer"),
    ("T11", "4.4", "Data migration scripts (vendors, open invoices)", 8, "T06", 16000, 80, 14500, "Data Analyst"),
    ("T12", "5.1", "Test strategy and test plan", 4, "T04", 7000, 100, 6800, "QA Lead"),
    ("T13", "5.2", "Regression test automation", 12, "T12,T08", 30000, 70, 22500, "QA Engineer"),
    ("T14", "5.3", "System integration testing (SIT)", 10, "T09,T10,T13", 26000, 20, 5500, "QA Lead"),
    ("T15", "5.4", "User acceptance testing (UAT)", 8, "T14,T11", 18000, 0, 0, "AP Manager"),
    ("T16", "6.1", "Training and knowledge base", 6, "T09", 10000, 50, 5700, "Business Analyst"),
    ("T17", "6.2", "Cutover plan and go/no-go", 3, "T15,T16", 6000, 0, 0, "Project Manager"),
    ("T18", "6.3", "Go-live and hypercare", 10, "T17", 20000, 0, 0, "Application Manager"),
    ("T19", "6.4", "Project closure and lessons learned", 2, "T18", 3000, 0, 0, "Project Manager"),
]

RAID = [
    ("R01", "Risk", "ERP interface vendor delivers late API changes", 4, 4, "Open", "Integration Developer",
     "Weekly vendor checkpoint; mock API for SIT", "2026-12-04"),
    ("R02", "Risk", "Key AP users unavailable for UAT during month-end", 3, 4, "Open", "AP Manager",
     "Book UAT outside month-end; nominate backups", "2026-12-11"),
    ("R03", "Risk", "Data migration finds duplicate vendor records", 4, 3, "Open", "Data Analyst",
     "Run duplicate checks early; vendor master clean-up", "2026-12-04"),
    ("R04", "Risk", "Security findings delay go-live", 2, 5, "Open", "InfoSec Analyst",
     "Early security review completed (T07); track remediation weekly", "2026-12-18"),
    ("R05", "Risk", "Regression automation behind plan reduces test coverage", 3, 3, "Open", "QA Lead",
     "Prioritise high-risk scenarios first; add QA contractor for 2 sprints", "2026-12-04"),
    ("R06", "Risk", "Budget overrun from integration rework", 3, 4, "Open", "Project Manager",
     "Change control for scope; monthly EAC review with sponsor", "2026-12-11"),
    ("I01", "Issue", "Approval workflow configuration slower than estimated", 0, 0, "Open", "Developer",
     "Pair developer with vendor consultant for 1 week", "2026-12-02"),
    ("I02", "Issue", "Requirements phase overran by 1.8k (rework of acceptance criteria)", 0, 0, "Closed",
     "Business Analyst", "Accepted; lessons learned logged", "2026-10-30"),
    ("A01", "Assumption", "ERP test environment available from SIT start", 0, 0, "Open", "Application Manager",
     "Confirm booking with infrastructure team", "2026-12-04"),
    ("D01", "Dependency", "Finance year-end freeze blocks go-live after Dec 18", 0, 0, "Open", "Project Manager",
     "Plan go-live before freeze or move to January", "2026-12-04"),
]


def generate(out_dir: Path = OUT) -> None:
    tasks = pd.DataFrame(TASKS, columns=["task_id", "wbs", "task_name", "duration_days", "predecessors",
                                         "budget", "percent_complete", "actual_cost", "owner"])
    tasks.to_csv(out_dir / "tasks.csv", index=False)

    # Weekly cumulative EV and AC reported at each status meeting (week 1..12)
    history = pd.DataFrame({
        "week": range(1, 13),
        "ev": [7000, 15500, 28000, 44000, 61000, 80500, 103000, 127500, 153000, 180000, 208000, 236150],
        "ac": [7300, 16400, 30300, 47900, 67000, 88900, 113500, 140000, 168000, 197500, 228000, 259800],
    })
    history.to_csv(out_dir / "progress_history.csv", index=False)

    raid = pd.DataFrame(RAID, columns=["raid_id", "type", "description", "probability", "impact", "status",
                                       "owner", "response", "review_date"])
    raid.to_csv(out_dir / "raid_log.csv", index=False)


if __name__ == "__main__":
    generate()
    print("Wrote data/tasks.csv, data/progress_history.csv, data/raid_log.csv")
