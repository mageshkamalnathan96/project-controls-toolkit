"""Critical Path Method (CPM): forward and backward pass, float, critical path, schedule data checks.

Durations are in working days. Day 0 is the project start. A task with duration D that starts on
day S finishes at the end of day S + D (finish-to-start dependencies, no lag).
"""
from __future__ import annotations

from collections import deque

import numpy as np
import pandas as pd


class ScheduleError(ValueError):
    """Raised when the schedule cannot be calculated (e.g. circular dependency)."""


def parse_predecessors(value) -> list[str]:
    if value is None or (isinstance(value, float) and np.isnan(value)) or str(value).strip() == "":
        return []
    return [p.strip() for p in str(value).replace(";", ",").split(",") if p.strip()]


def validate(tasks: pd.DataFrame) -> list[str]:
    """Data quality checks a scheduler would do before trusting the plan."""
    problems = []
    ids = set(tasks["task_id"])
    if tasks["task_id"].duplicated().any():
        problems.append(f"Duplicate task IDs: {sorted(tasks.loc[tasks['task_id'].duplicated(), 'task_id'])}")
    for r in tasks.itertuples():
        for p in parse_predecessors(r.predecessors):
            if p not in ids:
                problems.append(f"{r.task_id}: predecessor '{p}' does not exist")
            if p == r.task_id:
                problems.append(f"{r.task_id}: task depends on itself")
        if r.duration_days < 0:
            problems.append(f"{r.task_id}: negative duration")
        if "budget" in tasks.columns and r.budget < 0:
            problems.append(f"{r.task_id}: negative budget")
        if "percent_complete" in tasks.columns and not 0 <= r.percent_complete <= 100:
            problems.append(f"{r.task_id}: percent complete {r.percent_complete} outside 0-100")
        if "actual_cost" in tasks.columns and "percent_complete" in tasks.columns \
                and r.actual_cost > 0 and r.percent_complete == 0:
            problems.append(f"{r.task_id}: has actual cost but 0% complete (check progress update)")
    try:
        topological_order(tasks)
    except ScheduleError as exc:
        problems.append(str(exc))
    return problems


def topological_order(tasks: pd.DataFrame) -> list[str]:
    preds = {r.task_id: [p for p in parse_predecessors(r.predecessors) if p in set(tasks["task_id"])]
             for r in tasks.itertuples()}
    indegree = {t: len(p) for t, p in preds.items()}
    successors: dict[str, list[str]] = {t: [] for t in preds}
    for t, ps in preds.items():
        for p in ps:
            successors[p].append(t)
    queue = deque(t for t, d in indegree.items() if d == 0)
    order = []
    while queue:
        t = queue.popleft()
        order.append(t)
        for s in successors[t]:
            indegree[s] -= 1
            if indegree[s] == 0:
                queue.append(s)
    if len(order) != len(preds):
        stuck = sorted(t for t, d in indegree.items() if d > 0)
        raise ScheduleError(f"Circular dependency between tasks: {stuck}")
    return order


def critical_path(tasks: pd.DataFrame) -> pd.DataFrame:
    """Return tasks with early/late start and finish, total float and a critical flag."""
    df = tasks.copy().set_index("task_id")
    order = topological_order(tasks)
    preds = {t: parse_predecessors(df.at[t, "predecessors"]) for t in df.index}
    succs: dict[str, list[str]] = {t: [] for t in df.index}
    for t, ps in preds.items():
        for p in ps:
            succs[p].append(t)

    es, ef = {}, {}
    for t in order:
        es[t] = max((ef[p] for p in preds[t]), default=0)
        ef[t] = es[t] + df.at[t, "duration_days"]
    project_finish = max(ef.values()) if ef else 0

    ls, lf = {}, {}
    for t in reversed(order):
        lf[t] = min((ls[s] for s in succs[t]), default=project_finish)
        ls[t] = lf[t] - df.at[t, "duration_days"]

    df["early_start"] = pd.Series(es)
    df["early_finish"] = pd.Series(ef)
    df["late_start"] = pd.Series(ls)
    df["late_finish"] = pd.Series(lf)
    df["total_float"] = df["late_start"] - df["early_start"]
    df["critical"] = df["total_float"] == 0
    return df.reset_index()


def critical_path_ids(cpm: pd.DataFrame) -> list[str]:
    return list(cpm.loc[cpm["critical"]].sort_values(["early_start", "early_finish"])["task_id"])


def project_duration(cpm: pd.DataFrame) -> float:
    return float(cpm["early_finish"].max())


def to_dates(cpm: pd.DataFrame, project_start: str) -> pd.DataFrame:
    """Convert day offsets to business dates (Mon-Fri)."""
    start = pd.Timestamp(project_start)
    out = cpm.copy()
    out["start_date"] = [np.busday_offset(start.date(), int(d), roll="forward") for d in out["early_start"]]
    out["finish_date"] = [np.busday_offset(start.date(), int(max(d, 1)) - 1, roll="forward")
                          if dur > 0 else np.busday_offset(start.date(), int(d), roll="forward")
                          for d, dur in zip(out["early_finish"], out["duration_days"])]
    out["start_date"] = pd.to_datetime(out["start_date"])
    out["finish_date"] = pd.to_datetime(out["finish_date"])
    return out
