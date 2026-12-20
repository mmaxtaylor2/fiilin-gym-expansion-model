# Fiilin: Which Gyms to Open Next

**Skills:** Python (pandas) · Excel · Power BI (DAX) · unit economics · scenario analysis · inventory analysis

**Keywords:** Unit economics · Payback analysis · Budgeting and forecasting · Inventory management · Data-driven recommendations

As a Financial Analyst at **Fiilin**, a Paris sports drink startup that sells through vending fridges in partner gyms, I helped figure out which gyms to open next with the €400K seed raise. This repo rebuilds that work on the company's real revenue and inventory data from January to May 2024 (gym names replaced with Gym 01 to Gym 22).

![Revenue growth](powerbi/screenshots/1_revenue_growth.png)

**What I found**
- Revenue grew 2.25x, from €3,375 in January to €7,579 in May, but 5 of 22 gyms brought in 54% of it. Only 4 gyms ordered every month, and 5 ordered once.
- Opening only gyms that look like the top performers pays back in month 9 and needs €5.7K of cash at the low point. An even 20-gym rollout takes until month 19 and needs €15.9K.
- That ranking holds in all 15 margin and setup-cost combinations I tested (best gyms first is 2-3 months faster every time).
- Chocolate isolate sold 92% of its stock, while chocolate whey sold 43%. Three slow products hold 708 of the 1,052 unsold units.
- At Fiilin, the original model contributed to the €400K fundraising goal and cut projected payback from 18 months to 11 by front-loading the best gyms.

![Gym ordering consistency](charts/4_gym_order_consistency.png)

![Stock vs. sales by product](charts/5_stock_vs_sales.png)

![Payback sensitivity](charts/6_payback_sensitivity.png)

![Product sell-through](powerbi/screenshots/2_sell_through.png)

![Expansion payback](powerbi/screenshots/3_expansion_payback.png)

The dashboard pages are previews drawn from the same data and measures as the Power BI report in [`powerbi/`](powerbi/).

**Run it:** `pip install matplotlib openpyxl`, then `python src/02_payback_model.py` and `python src/04_performance_charts.py`. For Power BI, open the `.pbip` in `powerbi/` and refresh.

**Notes:** Revenue and units are actual. Setup cost (€1,200 per gym), margin (40%), restocking (€25 per gym per month) and opening 2 gyms a month are illustrative, which is why payback months differ from the original model. The mojito pre-workout was only stocked from March 2024.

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
