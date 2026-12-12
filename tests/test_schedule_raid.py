"""Critical path, schedule validation, RAID checks and the CLI."""
import json

import pandas as pd
import pytest

from data.generate_data import generate
from pctools import cli, raid, schedule


def plan(rows):
    df = pd.DataFrame(rows, columns=["task_id", "duration_days", "predecessors"])
    df["predecessors"] = df["predecessors"].fillna("")
    return df


# Classic textbook network:
#   A(3) -> B(4) -> D(2) -> F(3)
#   A(3) -> C(2) -> E(5) -> F(3)
#   B(4) -> E(5)
TEXTBOOK = plan([("A", 3, ""), ("B", 4, "A"), ("C", 2, "A"), ("D", 2, "B"), ("E", 5, "B,C"), ("F", 3, "D,E")])


def test_critical_path_and_duration():
    cpm = schedule.critical_path(TEXTBOOK)
    assert schedule.critical_path_ids(cpm) == ["A", "B", "E", "F"]
    assert schedule.project_duration(cpm) == 15


def test_float_values():
    f = schedule.critical_path(TEXTBOOK).set_index("task_id")["total_float"].to_dict()
    assert f == {"A": 0, "B": 0, "C": 2, "D": 3, "E": 0, "F": 0}


def test_early_and_late_dates():
    c = schedule.critical_path(TEXTBOOK).set_index("task_id")
    assert (c.at["E", "early_start"], c.at["E", "early_finish"]) == (7, 12)
    assert (c.at["D", "late_start"], c.at["D", "late_finish"]) == (10, 12)


def test_parallel_independent_tasks_are_both_critical_when_equal():
    cpm = schedule.critical_path(plan([("A", 5, ""), ("B", 5, ""), ("C", 1, "A,B")]))
    assert set(schedule.critical_path_ids(cpm)) == {"A", "B", "C"}


def test_predecessor_separators():
    assert schedule.parse_predecessors("T1, T2;T3") == ["T1", "T2", "T3"]
    assert schedule.parse_predecessors("") == []


def test_circular_dependency_detected():
    looped = plan([("A", 1, "C"), ("B", 1, "A"), ("C", 1, "B")])
    with pytest.raises(schedule.ScheduleError, match="Circular"):
        schedule.critical_path(looped)
    assert any("Circular" in p for p in schedule.validate(looped))


@pytest.mark.parametrize("rows,expected", [
    ([("A", 1, "Z")], "does not exist"),
    ([("A", 1, "A")], "depends on itself"),
    ([("A", -2, "")], "negative duration"),
    ([("A", 1, ""), ("A", 2, "")], "Duplicate task IDs"),
])
def test_validation_messages(rows, expected):
    assert any(expected in p for p in schedule.validate(plan(rows)))


def test_progress_checks():
    df = plan([("A", 1, ""), ("B", 1, "")])
    df["budget"] = [100, 100]
    df["percent_complete"] = [120, 0]
    df["actual_cost"] = [50, 30]
    problems = schedule.validate(df)
    assert any("outside 0-100" in p for p in problems)
    assert any("0% complete" in p for p in problems)


def raid_frame(**overrides):
    row = {"raid_id": "R1", "type": "Risk", "description": "d", "probability": 3, "impact": 5,
           "status": "Open", "owner": "PM", "response": "Mitigate", "review_date": pd.Timestamp("2026-12-10")}
    row.update(overrides)
    return pd.DataFrame([row])


@pytest.mark.parametrize("p,i,rating", [(1, 1, "Low"), (2, 3, "Low"), (2, 4, "Medium"), (3, 4, "Medium"),
                                        (3, 5, "High"), (5, 5, "High")])
def test_risk_rating_boundaries(p, i, rating):
    assert raid.score(raid_frame(probability=p, impact=i))["rating"].iloc[0] == rating


@pytest.mark.parametrize("overrides,message", [
    ({"owner": ""}, "no owner"),
    ({"response": None}, "no response plan"),
    ({"review_date": pd.Timestamp("2026-11-01")}, "has passed"),
    ({"probability": 7}, "must be 1-5"),
    ({"type": "Concern"}, "unknown type"),
])
def test_raid_governance_checks(overrides, message):
    assert any(message in p for p in raid.checks(raid_frame(**overrides), pd.Timestamp("2026-11-30")))


def test_closed_items_are_not_chased():
    assert raid.checks(raid_frame(status="Closed", owner="", review_date=pd.Timestamp("2026-01-01")),
                       pd.Timestamp("2026-11-30")) == []


def test_cli_end_to_end(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    generate(data)
    out = tmp_path / "out"
    args = ["--data", str(data), "--out", str(out), "--start", "2026-09-08", "--status-date", "2026-11-30"]
    assert cli.main(args) == 0
    assert cli.main(args + ["--fail-on", "red"]) == 1   # sample project schedule is RED
    summary = json.loads((out / "evm_summary.json").read_text())
    assert summary["status_day"] == 60
    assert (summary["schedule_rag"], summary["cost_rag"]) == ("RED", "AMBER")
    for f in ["status_report.md", "status_pack.xlsx", "charts/s_curve.png", "charts/gantt.png",
              "charts/risk_heatmap.png"]:
        assert (out / f).exists(), f
    report = (out / "status_report.md").read_text()
    assert "Decisions needed from the sponsor" in report and "T01 → T03" in report


def test_cli_refuses_circular_schedule(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    generate(data)
    tasks = pd.read_csv(data / "tasks.csv", dtype=str, keep_default_na=False)
    tasks.loc[tasks["task_id"] == "T01", "predecessors"] = "T19"
    tasks.to_csv(data / "tasks.csv", index=False)
    assert cli.main(["--data", str(data), "--out", str(tmp_path / "o")]) == 2
