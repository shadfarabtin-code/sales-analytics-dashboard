"""
test_analytics.py — prove the sales math on a tiny, hand-checked dataset.

Run:
    python test_analytics.py        # plain asserts, no pytest needed
    # or: pytest test_analytics.py
"""

import pandas as pd

import analytics

# Five deals with known outcomes so every metric can be verified by hand.
SAMPLE = pd.DataFrame([
    # won, 30-day cycle
    {"stage": "Closed Won", "value": 10000, "industry": "Software", "owner": "A",
     "created_at": "2026-01-01", "closed_at": "2026-01-31"},
    # won, 10-day cycle
    {"stage": "Closed Won", "value": 20000, "industry": "Finance", "owner": "A",
     "created_at": "2026-02-01", "closed_at": "2026-02-11"},
    # lost
    {"stage": "Closed Lost", "value": 5000, "industry": "Software", "owner": "B",
     "created_at": "2026-01-05", "closed_at": "2026-02-05"},
    # open at Proposal (55%)
    {"stage": "Proposal", "value": 8000, "industry": "Finance", "owner": "B",
     "created_at": "2026-03-01", "closed_at": ""},
    # open at Lead (10%)
    {"stage": "Lead", "value": 4000, "industry": "Retail", "owner": "A",
     "created_at": "2026-03-10", "closed_at": ""},
])


def _df():
    df = SAMPLE.copy()
    for col in ["created_at", "closed_at"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def almost(a, b, tol=0.01):
    return abs(a - b) <= tol


def test_win_rate():
    # 2 won / 3 decided = 0.667
    assert almost(analytics.win_rate(_df()), 2 / 3)


def test_open_pipeline():
    # 8000 (Proposal) + 4000 (Lead) = 12000
    assert almost(analytics.open_pipeline_value(_df()), 12000)


def test_weighted_forecast():
    # 8000*0.55 + 4000*0.10 = 4400 + 400 = 4800
    assert almost(analytics.weighted_forecast(_df()), 4800)


def test_avg_deal_size_won():
    # (10000 + 20000) / 2 = 15000
    assert almost(analytics.avg_deal_size(_df(), won_only=True), 15000)


def test_avg_cycle_days():
    # (30 + 10) / 2 = 20 days (won deals only)
    assert almost(analytics.avg_sales_cycle_days(_df()), 20)


def test_funnel_rows():
    fn = analytics.funnel(_df())
    assert list(fn["stage"]) == analytics.STAGE_ORDER
    assert int(fn.loc[fn["stage"] == "Proposal", "count"].iloc[0]) == 1


def test_performance_by_industry():
    perf = analytics.performance_by(_df(), "industry")
    # Finance: 1 won of 1 decided -> win_rate 1.0
    fin = perf[perf["industry"] == "Finance"].iloc[0]
    assert almost(fin["win_rate"], 1.0)


if __name__ == "__main__":
    passed = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS  {name}")
            passed += 1
    print(f"\n{passed} tests passed.")
