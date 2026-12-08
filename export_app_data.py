"""Run notebook code and export compact data files for the Streamlit app. Run inside the data folder."""
import json, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, nbformat, pandas as pd
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
nb = nbformat.read("birmarket_analysis.ipynb", 4)
ns = {"display": lambda *a, **k: None}; plt.show = lambda *a, **k: plt.close("all")
for c in nb.cells:
    if c.cell_type == "code": exec(c.source, ns)
df, P = ns["df"], ns["P"].reset_index()
h = df[["product_id", "scrape_date", "price", "old_price", "disc", "rating_count"]].copy()
h = h[h.product_id.isin(P.product_id)]
h.to_csv(out / "history.csv", index=False)
cols = ["product_id","cat","brand","ptype","name","n_obs","first_seen","last_seen","price_min","price_max","base_med","old_med","disc_share","rc_first","rc_last","cp_max_saving","R1_phantom_old","R2_permanent","R3_no_saving","label","old_markup"]
P[cols].to_csv(out / "products.csv", index=False)
print(len(h), len(P))
Mx = ns["M"].copy()
Mx.index.name = "product_id"
Mx = Mx.reset_index().merge(P[["product_id", "name"]], on="product_id", how="left")
keep = ["product_id", "name", "y", "rc", "price", "label"] + ns["num"] + ns["cat_f"] + ["brand"]
Mx[keep].to_csv(out / "model_data.csv", index=False)
print("model_data", len(Mx))
