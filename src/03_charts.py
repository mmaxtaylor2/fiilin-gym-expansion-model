"""Preview charts for the README, in Fiilin's brand colors."""
import csv, collections
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "charts"
NAVY, ORANGE, GOLD, CREAM, GREY = "#001B25", "#F08300", "#DCB34C", "#F9F2E0", "#B8C2C8"
plt.rcParams.update({"font.size": 16, "axes.edgecolor": NAVY, "axes.labelcolor": NAVY, "xtick.color": NAVY,
                     "ytick.color": NAVY, "text.color": NAVY, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.titleweight": "bold", "axes.titlesize": 20, "axes.titlelocation": "left"})
eur = FuncFormatter(lambda v, _: f"€{v:,.0f}")
logo = plt.imread(ROOT / "fiilin_logo.png")

def stamp(fig):
    ax = fig.add_axes([0.86, 0.90, 0.12, 0.09]); ax.imshow(logo); ax.axis("off")

def save(fig, name):
    stamp(fig); fig.savefig(OUT / name, dpi=170, bbox_inches="tight"); plt.close(fig)

rows = list(csv.DictReader(open(DATA / "gym_monthly_revenue.csv")))
by_month = collections.OrderedDict(); by_gym = collections.defaultdict(float)
for r in rows:
    by_month[r["month"]] = by_month.get(r["month"], 0) + float(r["revenue_eur"]); by_gym[r["gym"]] += float(r["revenue_eur"])
total = sum(by_gym.values()); gyms = sorted(by_gym.items(), key=lambda kv: -kv[1])
top5 = sum(v for _, v in gyms[:5]) / total
growth = list(by_month.values())[-1] / list(by_month.values())[0]

# 1. Revenue growth and concentration
fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1, 1.5]})
labels = ["Jan", "Feb", "Mar", "Apr", "May"]
b = a1.bar(labels, list(by_month.values()), color=ORANGE)
a1.bar_label(b, labels=[f"€{v:,.0f}" for v in by_month.values()], padding=3, fontsize=14)
a1.yaxis.set_major_formatter(eur); a1.set_title(f"Monthly revenue grew {growth:.2f}x")
cols = [ORANGE if i < 5 else GREY for i in range(len(gyms))]
a2.bar([g.replace("Gym ", "") for g, _ in gyms], [v for _, v in gyms], color=cols)
a2.yaxis.set_major_formatter(eur); a2.set_xlabel("Partner gym (ranked)")
a2.set_title(f"5 of {len(gyms)} gyms brought in {top5:.0%} of revenue"); a2.tick_params(axis="x", labelsize=13)
fig.suptitle("Fiilin partner gyms, January to May 2024", x=0.01, ha="left", fontsize=22, fontweight="bold", y=1.03)
save(fig, "1_revenue_growth.png")

# 2. Sell-through by product
prods = sorted(csv.DictReader(open(DATA / "product_inventory.csv")), key=lambda r: float(r["sell_through"]))
fig, ax = plt.subplots(figsize=(15, 6.4))
st = [float(r["sell_through"]) for r in prods]
b = ax.barh([r["product"] for r in prods], st, color=[ORANGE if s >= 0.5 else NAVY for s in st])
ax.bar_label(b, labels=[f"{s:.0%}  ({r['units_sold']} of {r['units_ordered']})" for s, r in zip(st, prods)], padding=4, fontsize=14, bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax.axvline(0.5, color=GOLD, ls="--", lw=1.5, zorder=0); ax.xaxis.set_major_formatter(PercentFormatter(1.0)); ax.set_xlim(0, 1.15)
ax.set_title("Chocolate isolate sold 92% of its stock; chocolate whey, the same flavor, only 43%")
ax.set_xlabel("Share of ordered units sold since first stocking (through May 2024)")
save(fig, "2_sell_through.png")

# 3. Expansion payback
scen = collections.defaultdict(list)
for r in csv.DictReader(open(DATA / "rollout_scenarios.csv")): scen[r["scenario"]].append((int(r["month"]), float(r["cumulative_cash_eur"])))
summ = {r["scenario"]: r for r in csv.DictReader(open(DATA / "scenario_summary.csv"))}
fig, ax = plt.subplots(figsize=(15, 6.6))
for name, color in [("Even rollout", GREY), ("Best gyms first", NAVY), ("Top performers only", ORANGE)]:
    xs, ys = zip(*scen[name][:24]); s = summ[name]
    ax.plot(xs, ys, color=color, lw=3, label=f"{name}: {s['gyms_opened']} gyms, pays back in month {s['payback_month']}")
    pb = int(s["payback_month"]); ax.scatter([pb], [dict(scen[name])[pb]], color=color, s=60, zorder=3)
ax.axhline(0, color=NAVY, lw=1); ax.yaxis.set_major_formatter(eur); ax.set_xlabel("Months after the first gym opens")
ax.set_ylabel("Cumulative cash"); ax.legend(frameon=False, loc="lower right", fontsize=15)
ax.set_title("Opening only gyms that look like the top 7 pays back in month 9, not 19")
save(fig, "3_expansion_payback.png")
print("growth", round(growth, 2), "top5", round(top5, 3))
