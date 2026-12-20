"""Turn Fiilin's internal metrics workbook into clean CSVs.

The original workbook ("Metrics for Fiilin.xlsx") is not included in this repo.
Partner gym names are replaced with Gym 01-22, ranked by total revenue.
Revenue and unit figures are unchanged.
"""
import csv
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
WORKBOOK = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Metrics for Fiilin.xlsx"

MONTHS = ["2024-01", "2024-02", "2024-03", "2024-04", "2024-05"]
INV_MONTHS = ["2023-08", "2023-09", "2023-10", "2023-11", "2023-12",
              "2024-01", "2024-02", "2024-03", "2024-04", "2024-05"]
PRODUCTS = {
    "Protéine Whey fraise": "Whey protein, strawberry",
    "Protéine Whey Vanille": "Whey protein, vanilla",
    "Protéine Whey chocolat": "Whey protein, chocolate",
    "Protéine isolate chocolat": "Isolate protein, chocolate",
    "Carnitine Thé peche": "Carnitine, peach tea",
    "BCAA Fruits Rouges": "BCAA, red berries",
    "Booster Mojito": "Pre-workout, mojito",
    "Vitaminée tropicale": "Vitamin drink, tropical",
}


def main():
    wb = openpyxl.load_workbook(WORKBOOK, data_only=True)

    # Revenue by partner gym by month (first sheet)
    ws = wb.worksheets[0]
    gyms = []
    for r in ws.iter_rows(min_row=2, max_row=23, values_only=True):
        if r[0] is None:
            continue
        gyms.append([float(v) if v else 0.0 for v in r[1:6]])
    gyms.sort(key=lambda v: -sum(v))
    with open(DATA / "gym_monthly_revenue.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["gym", "month", "revenue_eur"])
        for i, vals in enumerate(gyms, 1):
            for m, v in zip(MONTHS, vals):
                w.writerow([f"Gym {i:02d}", m + "-01", round(v, 2)])

    # Inventory drawdown by product (fifth sheet)
    inv = wb.worksheets[4]
    with open(DATA / "product_inventory.csv", "w", newline="") as f, \
         open(DATA / "product_monthly_sales.csv", "w", newline="") as g:
        w = csv.writer(f)
        w.writerow(["product", "stocked_on", "units_ordered", "units_sold", "units_left", "sell_through"])
        w2 = csv.writer(g)
        w2.writerow(["product", "month", "units_sold"])
        for r in inv.iter_rows(values_only=True):
            if not r[1] or r[1].strip() not in PRODUCTS:
                continue
            name, ordered = PRODUCTS[r[1].strip()], r[3]
            sold = sum(-v for v in r[4:14] if v)
            w.writerow([name, r[2].date(), ordered, sold, ordered - sold, round(sold / ordered, 4)])
            for m, v in zip(INV_MONTHS, r[4:14]):
                if v:
                    w2.writerow([name, m + "-01", -v])


if __name__ == "__main__":
    main()
