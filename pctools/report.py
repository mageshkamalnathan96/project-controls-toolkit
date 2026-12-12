"""Weekly project status report (Markdown) and Excel status pack."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from pctools import evm, raid, schedule

ICON = {"GREEN": "🟢 GREEN", "AMBER": "🟠 AMBER", "RED": "🔴 RED", "GREY": "⚪ N/A"}


def overall(*statuses: str) -> str:
    for s in ("RED", "AMBER"):
        if s in statuses:
            return s
    return "GREEN"


def build(project: str, status_date: pd.Timestamp, project_start: pd.Timestamp, cpm: pd.DataFrame,
          status_day: int, raid_log: pd.DataFrame, data_problems: list[str]) -> str:
    r = evm.project_evm(cpm, status_day)
    tasks = evm.task_evm(cpm, status_day)
    dated = schedule.to_dates(cpm, project_start.strftime("%Y-%m-%d"))
    planned_finish = dated["finish_date"].max()
    forecast_finish = project_start + pd.offsets.BDay(int(round(r.forecast_duration_days)) - 1)
    sched_rag, cost_rag = evm.rag_index(r.spi), evm.rag_index(r.cpi)
    top = raid.top_risks(raid_log)
    open_issues = raid_log[(raid_log["type"] == "Issue") & (raid_log["status"] == "Open")]
    behind = tasks[(tasks["sv"] < 0)].sort_values("sv").head(5)
    over = tasks[(tasks["cv"] < 0)].sort_values("cv").head(5)
    crit_open = cpm[cpm["critical"] & (cpm["percent_complete"] < 100)]
    raid_problems = raid.checks(raid_log, status_date)

    def money(x):
        return f"${x:,.0f}"

    lines = [
        f"# Project Status Report: {project}",
        f"**Status date:** {status_date:%B %d, %Y}  ·  **Overall: {ICON[overall(sched_rag, cost_rag)]}**",
        "",
        "| Area | Status | Comment |",
        "|---|---|---|",
        f"| Schedule | {ICON[sched_rag]} | SPI {r.spi:.2f}: {money(abs(r.sv))} of planned work not yet done; forecast finish "
        f"{forecast_finish:%b %d, %Y} vs plan {planned_finish:%b %d, %Y} |",
        f"| Cost | {ICON[cost_rag]} | CPI {r.cpi:.2f}: each $1.00 spent earns ${r.cpi:.2f} of work; EAC {money(r.eac)} vs budget {money(r.bac)} |",
        f"| Risks | {ICON['RED' if (top['score'] >= 15).any() else 'AMBER' if len(top) else 'GREEN']} | "
        f"{len(top)} open risks, {(top['score'] >= 15).sum()} rated High |",
        "",
        "## Earned value summary",
        "| Measure | Value | Measure | Value |",
        "|---|---:|---|---:|",
        f"| Budget at completion (BAC) | {money(r.bac)} | Schedule variance (SV) | {money(r.sv)} |",
        f"| Planned value (PV) | {money(r.pv)} | Cost variance (CV) | {money(r.cv)} |",
        f"| Earned value (EV) | {money(r.ev)} | Schedule performance index (SPI) | {r.spi:.2f} |",
        f"| Actual cost (AC) | {money(r.ac)} | Cost performance index (CPI) | {r.cpi:.2f} |",
        f"| Estimate at completion (EAC) | {money(r.eac)} | Variance at completion (VAC) | {money(r.vac)} |",
        f"| Estimate to complete (ETC) | {money(r.etc)} | To-complete performance index (TCPI) | {r.tcpi:.2f} |",
        f"| % complete (EV/BAC) | {r.percent_complete:.1f}% | % of budget spent (AC/BAC) | {r.percent_spent:.1f}% |",
        "",
        "![S-curve](charts/s_curve.png)",
        "",
        "## Schedule and critical path",
        f"Planned duration **{r.planned_duration_days:.0f} working days**; at the current SPI the forecast is "
        f"**{r.forecast_duration_days:.0f} days**. Critical path: {' → '.join(schedule.critical_path_ids(cpm))}.",
        "",
        "![Gantt](charts/gantt.png)",
        "",
        "**Critical tasks not yet complete:**",
        "",
        "| Task | Owner | % complete | Planned start (day) | Duration |",
        "|---|---|---:|---:|---:|",
        *[f"| {t.wbs} {t.task_name} | {t.owner} | {t.percent_complete}% | {t.early_start:.0f} | {t.duration_days} |"
          for t in crit_open.sort_values("early_start").itertuples()],
        "",
        "## Variance drivers",
        "**Furthest behind schedule (SV):**",
        "",
        "| Task | PV | EV | SV | SPI |",
        "|---|---:|---:|---:|---:|",
        *[f"| {t.wbs} {t.task_name} | {money(t.pv)} | {money(t.ev)} | {money(t.sv)} | {t.spi:.2f} |" for t in behind.itertuples()],
        "",
        "**Largest cost overruns (CV):**",
        "",
        "| Task | EV | AC | CV | CPI |",
        "|---|---:|---:|---:|---:|",
        *[f"| {t.wbs} {t.task_name} | {money(t.ev)} | {money(t.ac)} | {money(t.cv)} | {t.cpi:.2f} |" for t in over.itertuples()],
        "",
        "## Top risks",
        "![Risk heat map](charts/risk_heatmap.png)",
        "",
        "| ID | Risk | P | I | Score | Owner | Response |",
        "|---|---|---:|---:|---:|---|---|",
        *[f"| {t.raid_id} | {t.description} | {t.probability} | {t.impact} | {t.score} ({t.rating}) | {t.owner} | {t.response} |"
          for t in top.itertuples()],
        "",
        "## Open issues, assumptions and dependencies",
        "| ID | Type | Description | Owner | Action |",
        "|---|---|---|---|---|",
        *[f"| {t.raid_id} | {t.type} | {t.description} | {t.owner} | {t.response} |"
          for t in raid_log[(raid_log["type"] != "Risk") & (raid_log["status"] == "Open")].itertuples()],
        "",
        "## Decisions needed from the sponsor",
        *decisions(r, open_issues),
        "",
        "## Data quality checks",
        *([f"- {p}" for p in data_problems + raid_problems] or ["- All schedule and RAID checks passed."]),
    ]
    return "\n".join(lines) + "\n"


def decisions(r: evm.EvmResult, open_issues: pd.DataFrame) -> list[str]:
    out = []
    if r.spi < 0.95:
        out.append(f"1. **Schedule recovery:** approve fast-tracking SIT preparation or extra testing capacity "
                   f"(SPI {r.spi:.2f}), or re-baseline the go-live date.")
    if r.cpi < 0.95:
        out.append(f"1. **Budget:** forecast overrun of ${-r.vac:,.0f}. Remaining work needs a TCPI of {r.tcpi:.2f} "
                   "to finish on budget, which is unlikely; approve contingency or reduce scope.")
    if len(open_issues):
        out.append(f"1. **Issues:** {len(open_issues)} open issue(s) need owners' updates this week.")
    return out or ["1. None this week."]


def excel_pack(path: Path, cpm: pd.DataFrame, status_day: int, raid_log: pd.DataFrame) -> Path:
    r = evm.project_evm(cpm, status_day)
    with pd.ExcelWriter(path, engine="openpyxl") as xl:
        pd.DataFrame([{"Measure": k.upper(), "Value": round(v, 2)} for k, v in r.as_dict().items()]) \
            .to_excel(xl, sheet_name="EVM summary", index=False)
        evm.task_evm(cpm, status_day).to_excel(xl, sheet_name="Task EVM", index=False)
        cpm.to_excel(xl, sheet_name="Schedule (CPM)", index=False)
        raid.score(raid_log).to_excel(xl, sheet_name="RAID log", index=False)
        for ws in xl.book.worksheets:
            for column in ws.columns:
                width = max(len(str(c.value or "")) for c in column)
                ws.column_dimensions[column[0].column_letter].width = min(max(10, width + 2), 60)
    return path
