"""Populyarlıq modeli: notebook-dakı XGBoost pipeline-ı ilə eyni qurulur və tətbiq açılanda öyrədilir."""
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBRegressor

NUM = ["log_price", "disc", "disc_share_base", "price_range", "suspicious", "real_disc", "age_rank",
       "badge_official", "badge_bestseller", "badge_new", "badge_premium"]
CAT = ["cat", "brand_g", "ptype"]


def _pipe():
    pre = ColumnTransformer([("num", "passthrough", NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
    return Pipeline([("p", pre), ("m", XGBRegressor(n_estimators=600, learning_rate=.03, max_depth=5, subsample=.8,
                                                    colsample_bytree=.8, min_child_weight=3, random_state=42))])


@st.cache_resource(show_spinner="Model öyrədilir...")
def train(MD: pd.DataFrame):
    X, y = MD[NUM + CAT], MD.y
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=.2, random_state=42)
    ev = _pipe().fit(X_tr, y_tr)
    p = ev.predict(X_te)
    test = pd.DataFrame({"real": np.expm1(y_te), "proqnoz": np.expm1(p), "cat": X_te["cat"].values,
                         "name": MD.loc[X_te.index, "name"].values})
    metrics = {"r2": r2_score(y_te, p), "mae": mean_absolute_error(y_te, p)}
    full = _pipe().fit(X, y)
    return full, test, metrics


def predict(model, rows: pd.DataFrame):
    return np.expm1(model.predict(rows[NUM + CAT])).clip(0)
