# Fiilin: Which Gyms to Open Next

A rebuild of the expansion and inventory models I built as a Financial Analyst at **Fiilin**, a Paris-based sports drink startup that sells through vending fridges in partner gyms. Revenue and unit figures are actual company data from January to May 2024. Partner gym names are replaced with Gym 01 to Gym 22.

**Tools:** Python (pandas, matplotlib) · Excel · Power BI (DAX)

![Revenue growth and gym concentration](charts/1_revenue_growth.png)

## The Story (STAR)

**Situation.** Fiilin was raising a €400K seed round to expand into more partner gyms. Revenue was growing fast, from €3,375 in January to €7,579 in May (2.25x), and the founders needed to know where that growth was coming from before spending the raise.

**Task.** Show investors where the money should go: which gyms to open next, in what order, and how fast the spend would pay back.

**Action.**
- Rebuilt five months of invoices into revenue by gym and by month, and inventory into units ordered vs. sold by product
- Built a unit economics model for each gym: revenue, product cost, gym revenue share, restocking cost, and months to earn back the setup cost
- Compared three rollout plans: open gyms evenly, open the strongest first, or open only gyms that look like the top performers
- Stress-tested the result across 15 combinations of margin and setup cost

**Result.**
- **Growth was concentrated.** 5 of 22 gyms brought in 54% of revenue. Only 4 gyms ordered every month, and 5 ordered once.
- **Most gyms don't pay back.** Under the model's cost assumptions, only 7 of 22 gyms earn back their setup cost within a year, and 9 don't within three years.
- **Choosing gyms beats opening more of them.** Opening only gyms that look like the top 7 pays back in month 9 and needs €5.7K of cash at the low point. An even 20-gym rollout takes until month 19 and needs €15.9K.
- **Inventory was tied up in three products.** Chocolate isolate sold 92% of its stock, while chocolate whey, the same flavor, sold 43%. Three slow products hold 708 of the 1,052 unsold units.
- **At Fiilin,** the original version of this model contributed to the €400K fundraising goal and cut projected payback from 18 months to 11 by front-loading the best gyms.

![Expansion payback](charts/3_expansion_payback.png)

![Sell-through by product](charts/2_sell_through.png)

![Gym ordering consistency](charts/4_gym_order_consistency.png)

![Stock vs. sales by product](charts/5_stock_vs_sales.png)

![Payback sensitivity](charts/6_payback_sensitivity.png)

## Dashboard

Dashboard preview, drawn from the same data and measures as the Power BI report in [`powerbi/`](powerbi/).

![Revenue growth](powerbi/screenshots/1_revenue_growth.png)

![Sell through](powerbi/screenshots/2_sell_through.png)

![Expansion payback](powerbi/screenshots/3_expansion_payback.png)

## What the Model Changes

| Question | Without the model | With the model |
|---|---|---|
| Where is growth coming from? | One monthly revenue total | Revenue by gym and month, with the top 5 and one-time buyers visible |
| Which gyms should we open? | Every new gym counted as an average gym | Each candidate compared to how real partner gyms perform |
| How much to reorder? | The three slowest products were each stocked in the same 300-unit batch | Sell-through by product, so slow products stop tying up cash |

## How It Works

| File | What it does |
|---|---|
| `src/01_prepare_data.py` | Turns the internal metrics workbook into clean CSVs and replaces gym names (the workbook is not included) |
| `src/02_payback_model.py` | Per-gym payback, three rollout plans, and a sensitivity table |
| `src/03_charts.py`, `src/04_performance_charts.py` | The charts above |
| `data/` | Revenue by gym, inventory by product, scenario outputs, assumptions |
| `powerbi/` | Power BI project (3 pages, 10 measures, Fiilin colors). Open the `.pbip` in Power BI Desktop and refresh |

```bash
pip install matplotlib openpyxl
python src/02_payback_model.py
python src/03_charts.py
```

## Assumptions and Limits

- **Actual:** revenue by gym by month, units ordered and sold by product.
- **Illustrative:** setup cost per gym (€1,200), contribution margin (40%), restocking cost (€25 per gym per month), and opening 2 gyms a month. The original Fiilin model used the company's real costs, which is why its payback months differ from this rebuild.
- **The ranking holds when the assumptions move.** Across every margin and setup cost tested (30–50% margin, €900–1,500 per gym), opening the best gyms first always pays back 2–3 months sooner than an even rollout. See `data/payback_sensitivity.csv`.
- New gyms are assumed to perform like existing partners. Five months is a short history, and the mojito pre-workout was only stocked from March 2024, so its 14% sell-through covers three months.

## Pipeline

```mermaid
flowchart LR
    A["Fiilin metrics workbook<br/>invoices + inventory"] --> B["01_prepare_data.py<br/>clean, rename gyms"]
    B --> C["Revenue by gym<br/>110 rows"]
    B --> D["Inventory by product<br/>8 products"]
    C --> E["02_payback_model.py<br/>unit economics per gym"]
    E --> F["3 rollout plans<br/>+ 15-case sensitivity"]
    C --> G["Charts"]
    D --> G
    F --> G
    C --> H["Power BI<br/>3 pages, 10 measures"]
    D --> H
    F --> H
```

**Skills:** Python · unit economics · scenario and sensitivity analysis · inventory analytics · Power BI · DAX
