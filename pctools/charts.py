"""Charts for the status report: EVM S-curve, Gantt with critical path, risk heat map."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from pctools import evm, raid  # noqa: E402

NAVY, BLUE, ORANGE, RED, GREY = "#1f3a5f", "#4a90c2", "#e07a2e", "#b42318", "#9aa5b1"


def _style(ax, title):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color="#1d2433")
    ax.spines[["top", "right"]].set_visible(False)


def s_curve(cpm: pd.DataFrame, history: pd.DataFrame, path: Path, days_per_week: int = 5) -> Path:
    total_weeks = int(-(-cpm["early_finish"].max() // days_per_week))
    weeks = list(range(1, total_weeks + 1))
    pv = evm.planned_value_curve(cpm, [w * days_per_week for w in weeks])
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(weeks, pv.values / 1000, color=GREY, linewidth=2, label="Planned value (PV)")
    ax.plot(history["week"], history["ev"] / 1000, color=BLUE, linewidth=2.5, marker="o", label="Earned value (EV)")
    ax.plot(history["week"], history["ac"] / 1000, color=ORANGE, linewidth=2.5, marker="o", label="Actual cost (AC)")
    ax.axhline(cpm["budget"].sum() / 1000, color=NAVY, linestyle="--", alpha=0.6)
    ax.text(total_weeks, cpm["budget"].sum() / 1000 * 1.03, "Budget at completion (BAC)", fontsize=8,
            color=NAVY, ha="right")
    ax.axvline(history["week"].max(), color=RED, linestyle=":", alpha=0.6)
    ax.text(history["week"].max() + 0.2, 10, "Status date", fontsize=8, color=RED)
    ax.set_xlabel("Week")
    ax.set_xticks(weeks)
    ax.set_ylim(0, cpm["budget"].sum() / 1000 * 1.12)
    ax.set_ylabel("Cumulative cost ($000)")
    ax.legend(frameon=False, loc="center right")
    ax.grid(alpha=0.25)
    _style(ax, "Earned value S-curve")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def gantt(cpm: pd.DataFrame, path: Path, status_day: float | None = None) -> Path:
    df = cpm.sort_values("early_start", ascending=False)
    fig, ax = plt.subplots(figsize=(10, 6))
    for i, r in enumerate(df.itertuples()):
        colour = RED if r.critical else BLUE
        ax.barh(i, r.duration_days, left=r.early_start, color=colour, alpha=0.85, height=0.6)
        done = r.duration_days * r.percent_complete / 100
        ax.barh(i, done, left=r.early_start, color=NAVY, height=0.22)
        if r.total_float > 0:
            ax.barh(i, r.total_float, left=r.early_finish, color=GREY, alpha=0.3, height=0.6)
    ax.set_yticks(range(len(df)), [f"{r.wbs}  {r.task_name}" for r in df.itertuples()], fontsize=8)
    if status_day is not None:
        ax.axvline(status_day, color=ORANGE, linestyle="--")
        ax.text(status_day + 0.5, len(df) - 0.6, "Status date", fontsize=8, color=ORANGE)
    ax.set_xlabel("Working days from project start")
    handles = [plt.Rectangle((0, 0), 1, 1, color=c, alpha=a) for c, a in ((RED, .85), (BLUE, .85), (GREY, .3), (NAVY, 1))]
    ax.legend(handles, ["Critical task", "Non-critical task", "Total float", "Progress"],
              frameon=False, loc="upper right", fontsize=8)
    ax.grid(axis="x", alpha=0.25)
    _style(ax, "Schedule (critical path in red)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path


def risk_heatmap(raid_log: pd.DataFrame, path: Path) -> Path:
    risks = raid.score(raid_log)
    risks = risks[(risks["type"] == "Risk") & (risks["status"] == "Open")]
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    for p in range(1, 6):
        for i in range(1, 6):
            s = p * i
            colour = "#f6c7c3" if s >= 15 else "#fde3c8" if s >= 8 else "#d9f0de"
            ax.add_patch(plt.Rectangle((i - 0.5, p - 0.5), 1, 1, color=colour))
    placed: dict[tuple, int] = {}
    for r in risks.itertuples():
        k = (r.impact, r.probability)
        offset = placed.get(k, 0)
        placed[k] = offset + 1
        ax.text(r.impact - 0.3 + 0.3 * (offset % 3), r.probability + 0.15 - 0.3 * (offset // 3), r.raid_id,
                fontsize=9, fontweight="bold", color=NAVY)
    ax.set_xlim(0.5, 5.5)
    ax.set_ylim(0.5, 5.5)
    ax.set_xticks(range(1, 6))
    ax.set_yticks(range(1, 6))
    ax.set_xlabel("Impact")
    ax.set_ylabel("Probability")
    _style(ax, "Open risks (probability x impact)")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return path
