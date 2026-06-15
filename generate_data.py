"""
generate_data.py — create a clearly-labelled SAMPLE deals CSV.

This is synthetic demo data (not real customers) so the dashboard has something
to chart on first run. It uses the same column schema the Mini-CRM project
exports, so you can swap in a real `deals.csv` export from the CRM at any time.

    python generate_data.py        # writes data/deals_sample.csv
"""

import csv
import datetime as dt
import random
from pathlib import Path

random.seed(7)  # deterministic so the sample is reproducible

OUT = Path(__file__).parent / "data" / "deals_sample.csv"

INDUSTRIES = ["Software", "Healthcare", "Finance", "Logistics", "Manufacturing", "Retail"]
OWNERS = ["Abtin S.", "Jordan M.", "Priya K."]
COMPANIES = {
    "Software": ["Northwind SaaS", "Orbit Analytics", "Cobalt Labs"],
    "Healthcare": ["Brightpath Health", "MedSync Systems", "Vital Care"],
    "Finance": ["Vela Financial", "Summit Capital", "Ledger Co"],
    "Logistics": ["Coastline Logistics", "Harbor Freight Co", "RouteOne"],
    "Manufacturing": ["Granite Manufacturing", "IronWorks", "Pacific Tooling"],
    "Retail": ["Pinecrest Retail", "Maple & Co", "Urban Cart"],
}
STAGES = ["Lead", "Qualified", "Proposal", "Negotiation", "Closed Won", "Closed Lost"]
# Rough share of deals landing in each stage (a real funnel: more open early,
# fewer in late stages, a realistic won/lost split).
STAGE_WEIGHTS = [0.20, 0.18, 0.14, 0.10, 0.22, 0.16]


def random_date(days_back_min, days_back_max):
    days = random.randint(days_back_min, days_back_max)
    return dt.date.today() - dt.timedelta(days=days)


def main(n=80):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(1, n + 1):
        industry = random.choice(INDUSTRIES)
        company = random.choice(COMPANIES[industry])
        owner = random.choice(OWNERS)
        stage = random.choices(STAGES, weights=STAGE_WEIGHTS, k=1)[0]
        value = random.choice([2500, 4000, 5000, 8000, 12000, 15000, 20000, 26000])

        created = random_date(20, 160)
        if stage in ("Closed Won", "Closed Lost"):
            # Closed deals get a closed_at after created_at (realistic cycle length).
            closed = created + dt.timedelta(days=random.randint(14, 90))
            closed = min(closed, dt.date.today())
            expected = closed
            closed_at = closed.isoformat()
        else:
            expected = dt.date.today() + dt.timedelta(days=random.randint(5, 60))
            closed_at = ""

        rows.append({
            "deal_id": i,
            "title": f"{company} — opportunity {i}",
            "contact": f"Contact {i}",
            "company": company,
            "industry": industry,
            "stage": stage,
            "value": value,
            "owner": owner,
            "created_at": created.isoformat(),
            "expected_close": expected.isoformat(),
            "closed_at": closed_at,
        })

    cols = ["deal_id", "title", "contact", "company", "industry", "stage",
            "value", "owner", "created_at", "expected_close", "closed_at"]
    with open(OUT, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} sample deals to {OUT}")


if __name__ == "__main__":
    main()
