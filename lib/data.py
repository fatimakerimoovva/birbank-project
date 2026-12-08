"""Data yükləmə və yan panel filtrləri."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def load():
    P = pd.read_csv(DATA / "products.csv", encoding="utf-8-sig")
    H = pd.read_csv(DATA / "history.csv", encoding="utf-8-sig", parse_dates=["scrape_date"])
    CP = pd.read_csv(DATA / "checkpoint_summary.csv", encoding="utf-8-sig")
    R = pd.read_csv(DATA / "model_results.csv", encoding="utf-8-sig")
    MD = pd.read_csv(DATA / "model_data.csv", encoding="utf-8-sig")
    N = json.load(open(DATA / "numbers.json", encoding="utf-8"))
    return P, H, CP, R, MD, N


def sidebar_filters(P, H):
    """Yan paneldəki filtrlər. Filtrlənmiş məhsul və tarixçə cədvəllərini qaytarır."""
    from .ui import LAB_ORDER
    with st.sidebar:
        st.markdown('<div class="sbh">birmarket<span>.</span>analiz</div>'
                    '<div class="sbs">Filtrlər bütün bölmələrə tətbiq olunur</div>', unsafe_allow_html=True)
        cats = st.multiselect("Kateqoriya", sorted(P["cat"].unique()), default=sorted(P["cat"].unique()))
        labs = st.multiselect("Etiket", LAB_ORDER, default=LAB_ORDER)
        pool = P[P["cat"].isin(cats)]
        top = pool.brand.value_counts()
        brands = st.multiselect("Brend (boş = hamısı)", top.index.tolist(), placeholder="Brend seçin")
        lo, hi = float(pool.price_min.min() if len(pool) else 0), float(pool.price_max.max() if len(pool) else 1)
        pr = st.slider("Qiymət aralığı, AZN", 0, int(hi) + 1, (0, int(hi) + 1), step=50)
        dates = sorted(H.scrape_date.dt.date.unique())
        d0, d1 = st.select_slider("Tarix aralığı", options=dates, value=(dates[0], dates[-1]),
                                  format_func=lambda d: d.strftime("%d.%m"))
        F = pool[pool.label.isin(labs) & (pool.price_max >= pr[0]) & (pool.price_min <= pr[1])]
        if brands:
            F = F[F.brand.isin(brands)]
        HF = H[H.product_id.isin(F.product_id) & H.scrape_date.dt.date.between(d0, d1)]
        st.markdown(f'<div class="sbn">Seçilmiş: <b>{len(F):,}</b> məhsul, <b>{len(HF):,}</b> qiymət müşahidəsi'
                    .replace(",", " ") + '<br><br>Data: öz scraper-im, birmarket.az açıq səhifələri, 20.10 – 28.11.2026.</div>',
                    unsafe_allow_html=True)
    return F, HF, (d0, d1)
