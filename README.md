# Sales Pipeline Analytics Dashboard

This is the analytics layer I built on top of my [Mini-CRM](../mini-crm). It takes
a CSV of deals and turns it into the numbers a rep or sales manager actually cares
about: **win rate, average deal size, how long deals take to close, the conversion
funnel, performance by segment, and a stage-weighted forecast.**

I didn't want to stop at "I can make a chart." I wanted to compute the metrics a
sales team actually runs on — and back them up with tests so I know they're right.
It reads the exact CSV my CRM exports, so I can analyse a real pipeline end to end,
or just use the bundled sample data.

## Stack

- **Analysis:** Python + pandas (`analytics.py` — pure, tested functions)
- **UI:** Streamlit
- **Charts:** Plotly
- **Tests:** `test_analytics.py` (runs with plain `python` or `pytest`)

## Run it

```bash
cd projects/sales-analytics-dashboard

# optional virtual environment:
python -m venv .venv
# Windows:        .venv\Scripts\activate
# macOS / Linux:  source .venv/bin/activate

pip install -r requirements.txt
python generate_data.py        # creates data/deals_sample.csv (first run)
streamlit run dashboard.py     # opens in your browser
# (if streamlit isn't found: python -m streamlit run dashboard.py)
```

Then either keep the sample data or, in the sidebar, upload a `deals.csv`
exported from the Mini-CRM (`/export/deals.csv`).

## What it computes

| Metric | Definition |
|--------|------------|
| **Win rate** | Closed Won ÷ (Closed Won + Closed Lost), decided deals only |
| **Avg deal size** | Mean value of Closed Won deals |
| **Sales-cycle length** | Mean days from `created_at` to `closed_at` on won deals |
| **Weighted forecast** | Σ (open deal value × stage probability) |
| **Conversion funnel** | Deal count by stage, in pipeline order |
| **Segment performance** | Win rate and value grouped by industry (or owner) |

Stage probabilities (`analytics.py: STAGE_PROBABILITY`): Lead 10%, Qualified 30%,
Proposal 55%, Negotiation 80% — the same weights the CRM uses, so the two
projects agree on the forecast.

## Tests

```bash
python test_analytics.py
```

The tests run every metric against a five-row dataset whose answers are worked
out by hand in the comments (e.g. win rate = 2 won / 3 decided = 67%, weighted
forecast = 8000×0.55 + 4000×0.10 = $4,800).

## Project layout

```
sales-analytics-dashboard/
├── dashboard.py        # Streamlit UI (cards, funnel, charts, forecast)
├── analytics.py        # pandas metric functions (the testable core)
├── generate_data.py    # writes a reproducible sample CSV
├── test_analytics.py   # hand-checked unit tests
├── requirements.txt
└── data/               # deals_sample.csv lands here
```

## The data is synthetic

`generate_data.py` produces clearly-labelled **sample** data so the charts have
something to show. It is not real customer data. Point the dashboard at a real
CRM export to analyse a real pipeline.
