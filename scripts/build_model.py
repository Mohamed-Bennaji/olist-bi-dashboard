"""Build a star schema from the raw Olist CSVs (for Power BI / web dashboard)."""
import sys, os
import pandas as pd
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
r = lambda n: pd.read_csv(os.path.join(src, n + ".csv"))
orders = r("olist_orders_dataset"); items = r("olist_order_items_dataset")
pays = r("olist_order_payments_dataset"); rev = r("olist_order_reviews_dataset")
cust = r("olist_customers_dataset"); prod = r("olist_products_dataset")
sell = r("olist_sellers_dataset"); tr = r("product_category_name_translation")

for c in ["order_purchase_timestamp","order_approved_at","order_delivered_carrier_date",
          "order_delivered_customer_date","order_estimated_delivery_date"]:
    orders[c] = pd.to_datetime(orders[c])

# reviews: one score per order (551 orders have several reviews)
rv = rev.groupby("order_id", as_index=False)["review_score"].mean()
pay = pays.groupby("order_id").agg(payment_value=("payment_value","sum"),
                                   installments=("payment_installments","max")).reset_index()
ptype = (pays.sort_values("payment_value", ascending=False)
             .drop_duplicates("order_id")[["order_id","payment_type"]])
it = items.groupby("order_id").agg(items=("order_item_id","count"), item_value=("price","sum"),
                                   freight_value=("freight_value","sum")).reset_index()

f = orders.merge(cust[["customer_id","customer_unique_id"]], on="customer_id", how="left")
f = f.merge(it, on="order_id", how="left").merge(pay, on="order_id", how="left") \
     .merge(ptype, on="order_id", how="left").merge(rv, on="order_id", how="left")
f["order_date"] = f["order_purchase_timestamp"].dt.date
delivered = f["order_delivered_customer_date"].notna()
f["delivery_days"] = ((f["order_delivered_customer_date"] - f["order_purchase_timestamp"]).dt.total_seconds()/86400).round(1)
f["days_vs_estimate"] = ((f["order_delivered_customer_date"] - f["order_estimated_delivery_date"]).dt.total_seconds()/86400).round(1)
f["is_late"] = (f["order_delivered_customer_date"] > f["order_estimated_delivery_date"]).where(delivered).astype("Int64")
f["is_delivered"] = (f["order_status"] == "delivered").astype(int)
first = f.groupby("customer_unique_id")["order_purchase_timestamp"].transform("min")
f["is_first_order"] = (f["order_purchase_timestamp"] == first).astype(int)
fact_orders = f[["order_id","customer_unique_id","order_date","order_status","is_delivered",
                 "items","item_value","freight_value","payment_value","payment_type","installments",
                 "review_score","delivery_days","days_vs_estimate","is_late","is_first_order"]]
fact_orders.to_csv(f"{out}/fact_orders.csv", index=False)

fi = items.merge(orders[["order_id","order_purchase_timestamp","order_status"]], on="order_id")
fi["order_date"] = fi["order_purchase_timestamp"].dt.date
fi[["order_id","order_item_id","product_id","seller_id","order_date","order_status","price","freight_value"]] \
    .to_csv(f"{out}/fact_order_items.csv", index=False)

c = cust.drop_duplicates("customer_unique_id")[["customer_unique_id","customer_city","customer_state"]]
c.to_csv(f"{out}/dim_customer.csv", index=False)
p = prod.merge(tr, on="product_category_name", how="left")
p["category"] = p["product_category_name_english"].fillna("unknown").str.replace("_"," ")
p[["product_id","category","product_weight_g","product_photos_qty"]].to_csv(f"{out}/dim_product.csv", index=False)
sell[["seller_id","seller_city","seller_state"]].to_csv(f"{out}/dim_seller.csv", index=False)
region = {**dict.fromkeys(["AC","AP","AM","PA","RO","RR","TO"],"North"),
          **dict.fromkeys(["AL","BA","CE","MA","PB","PE","PI","RN","SE"],"North-East"),
          **dict.fromkeys(["DF","GO","MT","MS"],"Center-West"),
          **dict.fromkeys(["ES","MG","RJ","SP"],"South-East"),
          **dict.fromkeys(["PR","RS","SC"],"South")}
pd.DataFrame({"state": list(region), "region": list(region.values())}).to_csv(f"{out}/dim_state.csv", index=False)
d = pd.DataFrame({"date": pd.date_range("2016-09-01","2018-10-31")})
d["year"]=d.date.dt.year; d["month_num"]=d.date.dt.month; d["month"]=d.date.dt.strftime("%b")
d["year_month"]=d.date.dt.strftime("%Y-%m"); d["quarter"]="Q"+d.date.dt.quarter.astype(str)
d["weekday"]=d.date.dt.day_name(); d["date"]=d.date.dt.date
d.to_csv(f"{out}/dim_date.csv", index=False)
for n in os.listdir(out): print(n, len(pd.read_csv(f"{out}/{n}")))
