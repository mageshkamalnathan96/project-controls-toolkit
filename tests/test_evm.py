"""EVM formulas checked against worked examples with known answers."""
import math

import pandas as pd
import pytest

from pctools import evm, schedule


def test_textbook_example():
    # BAC 100,000; PV 50,000; EV 40,000; AC 45,000
    r = evm.evm(bac=100_000, pv=50_000, ev=40_000, ac=45_000, planned_duration_days=100)
    assert r.sv == -10_000
    assert r.cv == -5_000
    assert r.spi == pytest.approx(0.80)
    assert r.cpi == pytest.approx(0.8889, abs=1e-4)
    assert r.eac == pytest.approx(112_500)
    assert r.etc == pytest.approx(67_500)
    assert r.vac == pytest.approx(-12_500)
    assert r.tcpi == pytest.approx(60_000 / 55_000)
    assert r.percent_complete == pytest.approx(40)
    assert r.forecast_duration_days == pytest.approx(125)


def test_on_plan_project():
    r = evm.evm(bac=200, pv=100, ev=100, ac=100, planned_duration_days=10)
    assert (r.spi, r.cpi, r.eac, r.vac, r.tcpi) == (1.0, 1.0, 200.0, 0.0, 1.0)


def test_ahead_and_under_budget():
    r = evm.evm(bac=100, pv=40, ev=50, ac=40)
    assert r.spi > 1 and r.cpi > 1 and r.vac > 0


def test_no_actual_cost_does_not_crash():
    r = evm.evm(bac=100, pv=10, ev=0, ac=0)
    assert math.isnan(r.cpi) and math.isnan(r.eac)


@pytest.mark.parametrize("value,expected", [(1.05, "GREEN"), (0.95, "GREEN"), (0.949, "AMBER"),
                                            (0.90, "AMBER"), (0.899, "RED"), (float("nan"), "GREY")])
def test_rag_boundaries(value, expected):
    assert evm.rag_index(value) == expected


def _two_task_plan():
    tasks = pd.DataFrame([
        {"task_id": "A", "wbs": "1", "task_name": "A", "duration_days": 10, "predecessors": "",
         "budget": 1000, "percent_complete": 100, "actual_cost": 1100, "owner": "x"},
        {"task_id": "B", "wbs": "2", "task_name": "B", "duration_days": 10, "predecessors": "A",
         "budget": 2000, "percent_complete": 25, "actual_cost": 400, "owner": "y"},
    ])
    return schedule.critical_path(tasks)


@pytest.mark.parametrize("day,expected_pv", [(0, 0), (5, 500), (10, 1000), (15, 2000), (20, 3000), (30, 3000)])
def test_planned_value_is_linear_over_planned_dates(day, expected_pv):
    assert evm.planned_value_by_task(_two_task_plan(), day).sum() == pytest.approx(expected_pv)


def test_project_evm_rolls_up_tasks():
    r = evm.project_evm(_two_task_plan(), 15)
    assert (r.bac, r.pv, r.ev, r.ac) == (3000, 2000, 1500, 1500)
    assert r.spi == pytest.approx(0.75) and r.cpi == pytest.approx(1.0)


def test_task_evm_identifies_variance_drivers():
    t = evm.task_evm(_two_task_plan(), 15).set_index("task_id")
    assert t.loc["A", "cv"] == -100       # A finished but cost 1,100
    assert t.loc["B", "sv"] == -500       # B should be 50% done, is 25%
