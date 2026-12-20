"""Expansion payback model: which partner gyms should Fiilin open first?

Expected revenue per new gym comes from real Jan-May 2024 partner gym revenue
(data/gym_monthly_revenue.csv). Costs are illustrative (data/assumptions.csv).

Writes:
  data/gym_economics.csv        payback months for a gym like each real partner
  data/rollout_scenarios.csv    cumulative cash by month for three rollout plans
  data/scenario_summary.csv     payback month and peak cash needed per plan
  data/payback_sensitivity.csv  payback under different margins and setup costs
"""
import csv
import collections
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

A = dict(
    upfront_per_gym=1200,           # fridge, install and launch stock (EUR)
    contribution_margin=0.40,       # after product cost, gym revenue share and waste
    fixed_cost_per_gym_month=25,    # restocking trips (EUR)
    gyms_per_month=2,
    horizon=36,
)


def monthly_revenue_by_gym():
    rev = collections.defaultdict(float)
    months = set()
    for r in csv.DictReader(open(DATA / "gym_monthly_revenue.csv")):
        rev[r["gym"]] += float(r["revenue_eur"])
        months.add(r["month"])
    return {g: v / len(months) for g, v in rev.items()}


def contribution(monthly_rev, a=A):
    return monthly_rev * a["contribution_margin"] - a["fixed_cost_per_gym_month"]


def run(order, a=A):
    """Open gyms in the given order, a['gyms_per_month'] at a time.
    A gym starts earning the month after it opens."""
    rows, opened, cum = [], [], 0.0
    for m in range(1, a["horizon"] + 1):
        new = order[len(opened):len(opened) + a["gyms_per_month"]]
        spend = len(new) * a["upfront_per_gym"]
        contrib = sum(contribution(g, a) for g in opened)
        opened += new
        cum += contrib - spend
        rows.append(dict(month=m, gyms_live=len(opened), spend=spend,
                         contribution=round(contrib, 2), cumulative_cash=round(cum, 2)))
    payback = next((r["month"] for r in rows if r["month"] > 1 and r["cumulative_cash"] >= 0), None)
    peak = -min(r["cumulative_cash"] for r in rows)
    return rows, payback, round(peak, 2)


def payback_months(monthly_rev, a=A):
    c = contribution(monthly_rev, a)
    return round(a["upfront_per_gym"] / c, 1) if c > 0 else None


def main():
    by_gym = monthly_revenue_by_gym()
    pool = sorted(by_gym.values(), reverse=True)

    # Per-gym economics
    with open(DATA / "gym_economics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["gym", "avg_monthly_revenue_eur", "monthly_contribution_eur", "payback_months"])
        for g in sorted(by_gym):
            pb = payback_months(by_gym[g])
            w.writerow([g, round(by_gym[g], 2), round(contribution(by_gym[g]), 2), pb if pb is not None else ""])

    # Three rollout plans
    n = 20
    even = [sum(pool[:n]) / n] * n                      # average gym each time
    best_first = pool[:n]                               # strongest gyms first
    top_only = [m for m in pool if (pb := payback_months(m)) is not None and pb <= 12]
    plans = [("Even rollout", even), ("Best gyms first", best_first), ("Top performers only", top_only)]

    summary, all_rows = [], []
    for name, order in plans:
        rows, pb, peak = run(order)
        summary.append([name, len(order), len(order) * A["upfront_per_gym"], pb, peak])
        all_rows += [[name, r["month"], r["gyms_live"], r["spend"], r["contribution"], r["cumulative_cash"]] for r in rows]
        print(f"{name:20s} gyms={len(order):2d} payback month={pb} peak cash needed=EUR {peak:,.0f}")

    with open(DATA / "rollout_scenarios.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "month", "gyms_live", "spend_eur", "contribution_eur", "cumulative_cash_eur"])
        w.writerows(all_rows)
    with open(DATA / "scenario_summary.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "gyms_opened", "upfront_spend_eur", "payback_month", "peak_cash_needed_eur"])
        w.writerows(summary)

    # Sensitivity: does the ranking hold if the cost assumptions are wrong?
    with open(DATA / "payback_sensitivity.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["contribution_margin", "upfront_per_gym", "even_payback", "best_first_payback"])
        for cm in (0.30, 0.35, 0.40, 0.45, 0.50):
            for up in (900, 1200, 1500):
                b = dict(A, contribution_margin=cm, upfront_per_gym=up)
                w.writerow([cm, up, run(even, b)[1], run(best_first, b)[1]])

    with open(DATA / "assumptions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["assumption", "value", "source"])
        w.writerow(["Expected monthly revenue per new gym", "Jan-May 2024 average of a real partner gym", "Actual"])
        w.writerow(["Upfront cost per new gym (EUR)", A["upfront_per_gym"], "Illustrative"])
        w.writerow(["Contribution margin", f"{A['contribution_margin']:.0%}", "Illustrative"])
        w.writerow(["Restocking cost per gym per month (EUR)", A["fixed_cost_per_gym_month"], "Illustrative"])
        w.writerow(["Gyms opened per month", A["gyms_per_month"], "Illustrative"])

    fast = sum(1 for m in pool if (pb := payback_months(m)) is not None and pb <= 12)
    never = sum(1 for m in pool if (pb := payback_months(m)) is None or pb > 36)
    print(f"Gyms paying back within 12 months: {fast} of {len(pool)}; not within 3 years: {never}")


if __name__ == "__main__":
    main()
