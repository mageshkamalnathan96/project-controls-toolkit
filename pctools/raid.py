"""RAID log (Risks, Assumptions, Issues, Dependencies) scoring and checks."""
from __future__ import annotations

import pandas as pd

TYPES = {"Risk", "Assumption", "Issue", "Dependency"}


def score(raid: pd.DataFrame) -> pd.DataFrame:
    """Risk score = probability (1-5) x impact (1-5). High >= 15, Medium 8-14, Low <= 7."""
    out = raid.copy()
    out["score"] = out["probability"].fillna(0) * out["impact"].fillna(0)
    out["rating"] = pd.cut(out["score"], bins=[-1, 7, 14, 25], labels=["Low", "Medium", "High"]).astype(str)
    out.loc[out["type"] != "Risk", "rating"] = out.loc[out["type"] != "Risk", "type"]
    return out


def checks(raid: pd.DataFrame, status_date: pd.Timestamp) -> list[str]:
    """Governance checks: every open item needs an owner, a response and a future review date."""
    problems = []
    for r in raid.itertuples():
        if r.type not in TYPES:
            problems.append(f"{r.raid_id}: unknown type '{r.type}'")
        if r.status == "Open":
            if not isinstance(r.owner, str) or not r.owner.strip():
                problems.append(f"{r.raid_id}: open item has no owner")
            if not isinstance(r.response, str) or not r.response.strip():
                problems.append(f"{r.raid_id}: open item has no response plan")
            if pd.notna(r.review_date) and pd.Timestamp(r.review_date) < status_date:
                problems.append(f"{r.raid_id}: review date {pd.Timestamp(r.review_date).date()} has passed")
        if r.type == "Risk" and not (1 <= r.probability <= 5 and 1 <= r.impact <= 5):
            problems.append(f"{r.raid_id}: probability and impact must be 1-5")
    return problems


def top_risks(raid: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    scored = score(raid)
    return scored[(scored["type"] == "Risk") & (scored["status"] == "Open")] \
        .sort_values("score", ascending=False).head(n)
