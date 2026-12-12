"""Earned Value Management (EVM), using standard PMI formulas.

  PV  planned value   - budgeted cost of work scheduled to date
  EV  earned value    - budgeted cost of work actually completed (BAC x % complete)
  AC  actual cost     - what the completed work actually cost
  SV = EV - PV        SPI = EV / PV
  CV = EV - AC        CPI = EV / AC
  EAC = BAC / CPI     (typical: current cost performance continues)
  ETC = EAC - AC      VAC = BAC - EAC
  TCPI = (BAC - EV) / (BAC - AC)   cost efficiency needed on remaining work to finish on budget
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


@dataclass
class EvmResult:
    bac: float
    pv: float
    ev: float
    ac: float
    sv: float
    cv: float
    spi: float
    cpi: float
    eac: float
    etc: float
    vac: float
    tcpi: float
    percent_complete: float
    percent_spent: float
    forecast_duration_days: float
    planned_duration_days: float

    def as_dict(self) -> dict:
        return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in asdict(self).items()}


def _safe_div(a: float, b: float) -> float:
    return a / b if b else float("nan")


def evm(bac: float, pv: float, ev: float, ac: float, planned_duration_days: float = 0.0) -> EvmResult:
    spi = _safe_div(ev, pv)
    cpi = _safe_div(ev, ac)
    eac = _safe_div(bac, cpi) if cpi and not np.isnan(cpi) else float("nan")
    return EvmResult(
        bac=bac, pv=pv, ev=ev, ac=ac,
        sv=ev - pv, cv=ev - ac, spi=spi, cpi=cpi,
        eac=eac, etc=eac - ac, vac=bac - eac,
        tcpi=_safe_div(bac - ev, bac - ac),
        percent_complete=_safe_div(ev, bac) * 100,
        percent_spent=_safe_div(ac, bac) * 100,
        planned_duration_days=planned_duration_days,
        forecast_duration_days=_safe_div(planned_duration_days, spi) if planned_duration_days else float("nan"),
    )


def planned_value_by_task(cpm: pd.DataFrame, status_day: float) -> pd.Series:
    """Budget is assumed to be spent evenly across each task's planned (early) dates."""
    dur = cpm["duration_days"].replace(0, np.nan)
    fraction = ((status_day - cpm["early_start"]) / dur).clip(lower=0, upper=1).fillna(
        (status_day >= cpm["early_start"]).astype(float))
    return (cpm["budget"] * fraction).rename("pv")


def task_evm(cpm: pd.DataFrame, status_day: float) -> pd.DataFrame:
    """EVM for every task, so the project manager can see which tasks drive the variance."""
    out = cpm[["task_id", "wbs", "task_name", "owner", "budget", "percent_complete", "actual_cost",
               "critical", "total_float"]].copy()
    out["pv"] = planned_value_by_task(cpm, status_day).round(2)
    out["ev"] = (out["budget"] * out["percent_complete"] / 100).round(2)
    out["ac"] = out["actual_cost"]
    out["sv"] = (out["ev"] - out["pv"]).round(2)
    out["cv"] = (out["ev"] - out["ac"]).round(2)
    out["spi"] = (out["ev"] / out["pv"].replace(0, np.nan)).round(2)
    out["cpi"] = (out["ev"] / out["ac"].replace(0, np.nan)).round(2)
    return out


def project_evm(cpm: pd.DataFrame, status_day: float) -> EvmResult:
    t = task_evm(cpm, status_day)
    return evm(bac=float(cpm["budget"].sum()), pv=float(t["pv"].sum()), ev=float(t["ev"].sum()),
               ac=float(t["ac"].sum()), planned_duration_days=float(cpm["early_finish"].max()))


def planned_value_curve(cpm: pd.DataFrame, days: list[int]) -> pd.Series:
    return pd.Series({d: float(planned_value_by_task(cpm, d).sum()) for d in days})


def rag_index(value: float, green: float = 0.95, amber: float = 0.90) -> str:
    """RAG for SPI/CPI: >= 0.95 GREEN, >= 0.90 AMBER, otherwise RED."""
    if value is None or np.isnan(value):
        return "GREY"
    return "GREEN" if value >= green else "AMBER" if value >= amber else "RED"
