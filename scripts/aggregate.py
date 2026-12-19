import sys, json, pandas as pd
m = sys.argv[1]
f = pd.read_csv(f"{m}/fact_orders.csv"); c = pd.read_csv(f"{m}/dim_customer.csv"); s = pd.read_csv(f"{m}/dim_state.csv")
fi = pd.read_csv(f"{m}/fact_order_items.csv"); p = pd.read_csv(f"{m}/dim_product.csv")
f = f[f.is_delivered == 1].merge(c, on="customer_unique_id").merge(s, left_on="customer_state", right_on="state")
f["ym"] = f.order_date.str[:7]
f = f[(f.ym >= "2017-01") & (f.ym <= "2018-08")]
f["has_rev"] = f.review_score.notna().astype(int); f["rs"] = f.review_score.fillna(0)
f["bad"] = (f.review_score <= 2).astype(int)
f["dd"] = f.delivery_days.fillna(0); f["hasd"] = f.delivery_days.notna().astype(int)
f["late"] = f.is_late.fillna(0).astype(int)
f["late_rev"] = f.has_rev * f.late; f["late_rs"] = f.rs * f.late; f["late_bad"] = f.bad * f.late
g = f.groupby(["ym", "state"]).agg(o=("order_id", "count"), r=("payment_value", "sum"), nr=("has_rev", "sum"),
    rs=("rs", "sum"), b=("bad", "sum"), l=("late", "sum"), nd=("hasd", "sum"), dd=("dd", "sum"),
    lr=("late_rev", "sum"), lrs=("late_rs", "sum"), lb=("late_bad", "sum")).reset_index()
g["r"] = g.r.round(2); g["rs"] = g.rs.round(1); g["dd"] = g.dd.round(1); g["lrs"] = g.lrs.round(1)
cube = g.values.tolist()
# repeat customers per (year, region)
rep = {}
for y in ["All", "2017", "2018"]:
    for reg in ["All"] + sorted(s.region.unique()):
        x = f if y == "All" else f[f.ym.str[:4] == y]
        x = x if reg == "All" else x[x.region == reg]
        n = x.groupby("customer_unique_id").size()
        rep[f"{y}|{reg}"] = [int((n > 1).sum()), int(len(n))]
# categories by year-month and state (delivered items)
fi = fi[fi.order_status == "delivered"].merge(p[["product_id", "category"]], on="product_id")
fi = fi.merge(f[["order_id", "ym", "state"]], on="order_id")
top = fi.groupby("category").price.sum().nlargest(12).index
fi["category"] = fi.category.where(fi.category.isin(top), "other")
cg = fi.groupby(["ym", "state", "category"]).price.sum().round(2).reset_index().values.tolist()
out = {"cols": list(g.columns), "cube": cube, "regions": dict(zip(s.state, s.region)), "repeat": rep, "cat": cg}
json.dump(out, open(sys.argv[2], "w"), separators=(",", ":"))
print(len(cube), len(cg), f.payment_value.sum())
