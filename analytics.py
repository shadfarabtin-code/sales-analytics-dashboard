"""
analytics.py — the sales math, as pure pandas functions.

Kept separate from the Streamlit UI so every metric is unit-testable
(see test_analytics.py) and reusable. Input is a DataFrame of deals with the
same columns the Mini-CRM project exports:

    deal_id, title, contact, company, industry, stage, value, owner,
    created_at, expected_close, closed_at
"""

import pandas as pd

OPEN_STAGES = ["Lead", "Qualified", "Proposal", "Negotiation"]
CLOSED_STAGES = ["Closed Won", "Closed Lost"]
STAGE_ORDER = OPEN_STAGES + CLOSED_STAGES

# Probability a deal in each open stage eventually closes won.
# Used to turn raw open pipeline into an expected-value (weighted) forecast.
STAGE_PROBABILITY = {
    "Lead": 0.10,
    "Qualified": 0.30,
    "Proposal": 0.55,
    "Negotiation": 0.80,
}


def load_deals(path):
    """Read a deals CSV and parse the date columns."""
    df = pd.read_csv(path)
    for col in ["created_at", "expected_close", "closed_at"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce").fillna(0)
    return df


def _open(df):
    return df[df["stage"].isin(OPEN_STAGES)]


def _won(df):
    return df[df["stage"] == "Closed Won"]


def open_pipeline_value(df):
    return float(_open(df)["value"].sum())


def weighted_forecast(df):
    """Sum of (open deal value x stage probability)."""
    open_df = _open(df).copy()
    open_df["prob"] = open_df["stage"].map(STAGE_PROBABILITY).fillna(0)
    return float((open_df["value"] * open_df["prob"]).sum())


def win_rate(df):
    """Closed Won / (Closed Won + Closed Lost), among decided deals only."""
    decided = df[df["stage"].isin(CLOSED_STAGES)]
    if len(decided) == 0:
        return 0.0
    won = (decided["stage"] == "Closed Won").sum()
    return float(won / len(decided))


def avg_deal_size(df, won_only=True):
    subset = _won(df) if won_only else df
    if len(subset) == 0:
        return 0.0
    return float(subset["value"].mean())


def avg_sales_cycle_days(df):
    """Average days from created_at to closed_at for won deals."""
    won = _won(df).dropna(subset=["created_at", "closed_at"])
    if len(won) == 0:
        return 0.0
    cycle = (won["closed_at"] - won["created_at"]).dt.days
    cycle = cycle[cycle >= 0]
    return float(cycle.mean()) if len(cycle) else 0.0


def funnel(df):
    """Count and total value per stage, in pipeline order."""
    rows = []
    for stage in STAGE_ORDER:
        sub = df[df["stage"] == stage]
        rows.append({"stage": stage, "count": int(len(sub)), "value": float(sub["value"].sum())})
    return pd.DataFrame(rows)


def performance_by(df, dimension):
    """
    Group deals by a dimension (e.g. 'industry' or 'owner') and report
    deal count, won count, win rate, and total won value.
    """
    if dimension not in df.columns:
        return pd.DataFrame()
    records = []
    for key, group in df.groupby(dimension):
        decided = group[group["stage"].isin(CLOSED_STAGES)]
        won = group[group["stage"] == "Closed Won"]
        wr = (len(won) / len(decided)) if len(decided) else 0.0
        records.append({
            dimension: key,
            "deals": int(len(group)),
            "won": int(len(won)),
            "win_rate": round(wr, 3),
            "won_value": float(won["value"].sum()),
            "open_value": float(group[group["stage"].isin(OPEN_STAGES)]["value"].sum()),
        })
    out = pd.DataFrame(records).sort_values("won_value", ascending=False)
    return out.reset_index(drop=True)


def summary(df):
    """Headline metrics for the dashboard cards."""
    return {
        "total_deals": int(len(df)),
        "open_deals": int(len(_open(df))),
        "open_pipeline": open_pipeline_value(df),
        "weighted_forecast": weighted_forecast(df),
        "win_rate": win_rate(df),
        "avg_deal_size": avg_deal_size(df, won_only=True),
        "avg_cycle_days": avg_sales_cycle_days(df),
        "won_value": float(_won(df)["value"].sum()),
    }
