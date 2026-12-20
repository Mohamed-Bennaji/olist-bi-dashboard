# Olist E-Commerce BI Dashboard (Power BI)

**Where is a Brazilian marketplace losing money and customers, and what should it fix first?**
A business intelligence project on ~100,000 real Olist orders (2016–2018): a star-schema data model, DAX measures, a 3-page Power BI report, and a live web version of the dashboard.

*Companion to my [Olist SQL analysis](https://github.com/Mohamed-Bennaji/olist-sql-analysis) ([video](https://youtu.be/VuQy1TKcB2w)). Author: Mohamed Bennaji · [Analyst to AI on YouTube](https://www.youtube.com/@AnalysttoAI)*

**▶ Live demo:** https://mohamed-bennaji.github.io/olist-bi-dashboard/

**🎬 Video walkthrough:** https://youtu.be/-LNxao6kdrg

![Dashboard preview](docs/dashboard_preview.png)

---

## Key insights

| KPI | Value |
|---|---|
| Revenue (delivered orders) | **R$15.4M** across 96,478 orders, average basket **R$160** |
| Average rating | **4.16 / 5** |
| Late deliveries | **8.1%** of orders arrive after the promised date |
| Rating when late vs on time | **2.57** vs **4.29** stars; 54% of late orders get a 1–2 star review |
| Repeat customers | only **3.0%** of customers ever order twice |
| Slowest states | AM, AL, PA (North / North-East) wait **24–26 days** on average; São Paulo **8.7** |

**Recommendation:** logistics is the cheapest lever. Cutting late deliveries in the North and North-East protects ratings, and ratings drive the repeat business Olist barely has today.

## Data model (star schema)

```
                 dim_date
                    │
dim_state ── dim_customer ──< fact_orders >──┐
                                   │          │
                                   └──< fact_order_items >── dim_product
                                                   └──────── dim_seller
```

| Table | Grain | Rows |
|---|---|---:|
| fact_orders | one row per order (payments summed, reviews averaged, delivery metrics) | 99,441 |
| fact_order_items | one row per item sold | 112,650 |
| dim_customer | one row per real customer (`customer_unique_id`) | 96,096 |
| dim_product | product + English category | 32,951 |
| dim_seller | seller location | 3,095 |
| dim_state | Brazilian state → region | 27 |
| dim_date | calendar Sep 2016 – Oct 2018 | 791 |

Modelling choices:
- **Customers are keyed on `customer_unique_id`**, not `customer_id` (which changes with every order), otherwise every customer looks new.
- **Reviews are averaged per order** (551 orders have several reviews) so ratings are not double-counted.
- **Payments are summed per order** and the main payment type is kept, so revenue is counted once.
- Revenue counts **delivered orders only**; trend charts cover Jan 2017 – Aug 2018 (the other months are incomplete).

## Report pages

1. **Executive overview**: KPI cards, monthly revenue with month-over-month growth, top categories.
2. **Delivery & satisfaction**: late vs on-time ratings, delivery days by state, map, days vs rating scatter.
3. **Customers & sellers**: repeat rate, seller revenue vs rating, payment mix.

## DAX highlights

All measures are in [`powerbi/measures.dax`](powerbi/measures.dax).

```DAX
Repeat Customers =
COUNTROWS (
    FILTER (
        VALUES ( fact_orders[customer_unique_id] ),
        CALCULATE ( COUNTROWS ( fact_orders ), fact_orders[is_delivered] = 1 ) > 1
    )
)

Revenue MoM % = DIVIDE ( [Revenue] - [Revenue PM], [Revenue PM] )

Category Rank = RANKX ( ALL ( dim_product[category] ), [Product Revenue], , DESC, DENSE )
```

Techniques: star schema · relationships and filter direction · date table + time intelligence (`DATEADD`, `TOTALYTD`, `SAMEPERIODLASTYEAR`) · `CALCULATE` filter context · `DIVIDE` · `RANKX` · `TREATAS` · conditional formatting · Top N filters.

## Repository

```
powerbi/   Olist_BI.pbix, measures.dax, olist_theme.json, report PDF
scripts/   build_model.py (raw CSVs → star schema), aggregate.py (data for the web demo)
web/       template.html (web dashboard source)
docs/      index.html (live demo, served by GitHub Pages), screenshots
```

## How to reproduce

1. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into `data/raw/`.
2. `pip install pandas`
3. `python scripts/build_model.py data/raw data/model` builds the 7 star-schema CSVs.
4. Open `powerbi/Olist_BI.pbix` and point the data source to `data/model/` (Transform data → Data source settings).
5. Web demo: `python scripts/aggregate.py data/model web/data.json`, then insert `data.json` into `web/template.html` in place of `__DATA__` and save as `docs/index.html`.
