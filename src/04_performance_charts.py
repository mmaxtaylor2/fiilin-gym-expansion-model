"""Gym ordering consistency, product stock vs. sales over time, and payback sensitivity.

Reads the CSVs in data/ and writes three PNGs to charts/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "charts"
NAVY, ORANGE, CREAM, GREY = "#001B25", "#F08300", "#F9F2E0", "#8A99A8"
plt.rcParams.update({"font.size": 15, "axes.titlesize": 20, "axes.titleweight": "bold", "axes.titlecolor": NAVY,
                     "axes.labelcolor": NAVY, "xtick.color": NAVY, "ytick.color": NAVY,
                     "axes.spines.top": False, "axes.spines.right": False})
cmap = LinearSegmentedColormap.from_list("fiilin", ["#FFFFFF", CREAM, "#F6C58A", ORANGE])

# 1. Which gyms order every month
rev = pd.read_csv(DATA / "gym_monthly_revenue.csv", parse_dates=["month"])
grid = rev.pivot_table(index="gym", columns="month", values="revenue_eur", aggfunc="sum", fill_value=0)
months_active = (grid > 0).sum(axis=1)
grid = grid.loc[grid.sum(axis=1).sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(11, 11))
im = ax.imshow(grid.values, cmap=cmap, aspect="auto")
for i in range(grid.shape[0]):
    for j in range(grid.shape[1]):
        v = grid.values[i, j]
        ax.text(j, i, f"€{v:,.0f}" if v else "–", ha="center", va="center", fontsize=12.5,
                color="white" if v > 1150 else NAVY)
ax.set_xticks(range(grid.shape[1]), grid.columns.strftime("%b"))
ax.set_yticks(range(grid.shape[0]), [f"{g}  ({months_active[g]}/5)" for g in grid.index], fontsize=13)
ax.tick_params(length=0); ax.spines[:].set_visible(False)
fig.suptitle(f"Only {(months_active == 5).sum()} gyms ordered every month; {(months_active == 1).sum()} ordered once",
             fontsize=20, fontweight="bold", color=NAVY, x=0.02, ha="left", y=0.985)
fig.text(0.02, 0.932, "Monthly revenue by gym, Jan-May 2024 (months with an order in brackets)", fontsize=13, color=GREY)
fig.tight_layout(rect=(0, 0, 1, 0.92)); fig.savefig(OUT / "4_gym_order_consistency.png", dpi=150); plt.close(fig)

# 2. Cumulative units sold vs. units ordered, by product
inv = pd.read_csv(DATA / "product_inventory.csv").set_index("product")
sales = pd.read_csv(DATA / "product_monthly_sales.csv", parse_dates=["month"])
order = inv.sort_values("sell_through", ascending=False).index
fig, axes = plt.subplots(2, 4, figsize=(18, 8.5), sharey=True)
for ax, prod in zip(axes.flat, order):
    s = sales[sales["product"] == prod].sort_values("month")
    cum = s.units_sold.cumsum()
    ordered = inv.loc[prod, "units_ordered"]
    ax.fill_between(s.month, cum, color=ORANGE, alpha=0.25)
    ax.plot(s.month, cum, color=ORANGE, lw=3)
    ax.axhline(ordered, color=NAVY, ls="--", lw=2)
    ax.set_title(f"{prod}\n{inv.loc[prod, 'sell_through']:.0%} sold", fontsize=14.5, loc="left")
    ax.tick_params(axis="x", labelsize=11, rotation=45)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %y"))
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[9, 12, 3]))
axes[0, 0].set_ylabel("Units"); axes[1, 0].set_ylabel("Units")
fig.suptitle("Three slow products were each ordered in 300-unit batches and are far from selling through",
             fontsize=20, fontweight="bold", color=NAVY, x=0.01, ha="left")
fig.text(0.01, 0.885, "Cumulative units sold (orange) vs. units ordered (dashed line), first order to May 2024",
         fontsize=13, color=GREY)
fig.tight_layout(rect=(0, 0, 1, 0.87)); fig.savefig(OUT / "5_stock_vs_sales.png", dpi=150); plt.close(fig)

# 3. Payback sensitivity
sens = pd.read_csv(DATA / "payback_sensitivity.csv")
best = sens.pivot(index="contribution_margin", columns="upfront_per_gym", values="best_first_payback")
even = sens.pivot(index="contribution_margin", columns="upfront_per_gym", values="even_payback")
fig, ax = plt.subplots(figsize=(10, 7))
ax.imshow(best.values, cmap=LinearSegmentedColormap.from_list("p", [ORANGE, CREAM]), aspect="auto")
for i in range(best.shape[0]):
    for j in range(best.shape[1]):
        ax.text(j, i - 0.1, f"Month {best.values[i, j]}", ha="center", va="center", fontsize=16, fontweight="bold", color=NAVY)
        ax.text(j, i + 0.22, f"even rollout: {even.values[i, j]}", ha="center", va="center", fontsize=12, color=NAVY)
ax.set_xticks(range(best.shape[1]), [f"€{c:,} per gym" for c in best.columns])
ax.set_yticks(range(best.shape[0]), [f"{m:.0%} margin" for m in best.index])
ax.tick_params(length=0); ax.spines[:].set_visible(False)
gap = (even - best).values
ax.set_title(f"Opening the best gyms first pays back {gap.min()}-{gap.max()} months sooner in all {gap.size} cases",
             loc="left", fontsize=17, pad=14)
fig.tight_layout(); fig.savefig(OUT / "6_payback_sensitivity.png", dpi=150); plt.close(fig)
print("charts written")
