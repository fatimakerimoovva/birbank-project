"""Birmarket endirimləri: nə qədər realdır?
Data Science kurs layihəsinin interaktiv veb tətbiqi.  İşə salmaq:  streamlit run app.py
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Birmarket endirimləri", page_icon="🏷️", layout="wide", initial_sidebar_state="expanded")

from lib import model as mdl  # noqa: E402
from lib.data import load, sidebar_filters  # noqa: E402
from lib.ui import (ACCENT, BLUE, CAT_C, EVENTS, GREEN, INK, LAB_C, LAB_ORDER, MUTED, ORANGE, RED,  # noqa: E402
                    fmt, head, inject, kpis, story, style)

inject()
P, H, CP, R, MD, N = load()
F, HF, (D0, D1) = sidebar_filters(P, H)
bf, ld = N["bf"], N["label_share_disc"]
FEAT = {"age_rank": "Məhsulun yaşı", "log_price": "Qiymət", "ptype": "Məhsul növü", "brand_g": "Brend",
        "price_range": "Qiymət dəyişkənliyi", "disc": "Endirim %", "cat": "Kateqoriya", "real_disc": "Real endirim",
        "badge_premium": "Partner Premium", "disc_share_base": "Endirimli günlərin payı", "badge_new": "Yenilik nişanı",
        "suspicious": "Şübhəli endirim", "badge_official": "Rəsmi satıcı", "badge_bestseller": "Ən çox satılan"}
DISC_FEATS = {"Endirim %", "Real endirim", "Endirimli günlərin payı", "Şübhəli endirim"}

st.markdown(f'<div class="nav"><div class="brand">birmarket<span>.</span>endirim analizi</div>'
            f'<div class="navmeta"><b>{fmt(N["n_products_all"])}</b> məhsul · <b>{N["n_days"]}</b> toplama günü · '
            f'<b>{fmt(N["n_rows_clean"])}</b> qiymət müşahidəsi</div></div>', unsafe_allow_html=True)


# ---------------- köməkçi qrafiklər ----------------
def price_chart(pid, h=400, dates=None):
    hh = H[H.product_id == pid].sort_values("scrape_date")
    if dates:
        hh = hh[hh.scrape_date.dt.date.between(*dates)]
    row = P[P.product_id == pid].iloc[0]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hh.scrape_date, y=hh.old_price, name="“Köhnə qiymət” (üstündən xətt çəkilən)",
                             mode="lines+markers", line=dict(color=RED, dash="dash", width=2), marker=dict(size=8),
                             hovertemplate="%{x|%d.%m}: %{y:.0f} AZN<extra>köhnə qiymət</extra>"))
    fig.add_trace(go.Scatter(x=hh.scrape_date, y=hh.price, name="Real satış qiyməti", mode="lines+markers",
                             line=dict(color=INK, width=3), marker=dict(size=9),
                             hovertemplate="%{x|%d.%m}: %{y:.0f} AZN<extra>real qiymət</extra>"))
    if pd.notna(row.base_med):
        fig.add_hline(y=row.base_med, line=dict(color=GREEN, dash="dot"),
                      annotation_text=f"Oktyabr normal qiyməti: {row.base_med:.0f} AZN", annotation_position="bottom left")
    for d, lab in EVENTS.items():
        if hh.scrape_date.min() <= pd.Timestamp(d) <= hh.scrape_date.max() + pd.Timedelta(days=1):
            fig.add_vline(x=pd.Timestamp(d).timestamp() * 1000, line=dict(color=ACCENT, width=1, dash="dot"),
                          annotation_text=lab, annotation_position="top")
    fig.update_yaxes(title="AZN")
    fig.update_xaxes(tickformat="%d.%m")
    return style(fig, h)


def reasons(r):
    if r.label == "endirimsiz":
        return ["Müşahidə dövründə bu məhsul heç vaxt endirimli göstərilməyib."]
    out = []
    if r.label == "real":
        s = f" Kampaniya günü ən çox {r.cp_max_saving:.1f}% ucuzlaşıb." if pd.notna(r.cp_max_saving) and r.cp_max_saving > 0 else ""
        out.append(f"<b>Real qiymət düşüşü var:</b> ən aşağı qiymət {r.price_min:.0f} AZN, oktyabr normal qiyməti {r.base_med:.0f} AZN.{s}")
    if r.R1_phantom_old:
        out.append(f"<b>R1. Xəyali köhnə qiymət:</b> köhnə qiymət (median {r.old_med:.0f} AZN) heç vaxt real satış qiyməti kimi "
                   f"görünməyib (ən yüksək real qiymət {r.price_max:.0f} AZN).")
    if r.R2_permanent:
        out.append(f"<b>R2. Daimi endirim:</b> məhsul müşahidə günlərinin {r.disc_share * 100:.0f}%-ində endirimli olub.")
    if r.R3_no_saving:
        out.append("<b>R3. Kampaniyada qənaət yoxdur:</b> 11.11 və ya 28.11-də endirim yazılıb, qiymət isə oktyabrdakından aşağı düşməyib.")
    if r.label == "qeyri-müəyyən":
        out.append("Real qiymət düşüşü görünmür, amma şübhəli etiketi üçün kifayət qədər sübut da yoxdur.")
    return out


def bf_chart(h=360):
    rows = []
    for c in ["Smartfonlar", "Məişət texnikası"]:
        rows += [{"cat": c, "ölçü": "Elan olunan endirim", "faiz": bf[c]["adv"]},
                 {"cat": c, "ölçü": "Real qiymət dəyişikliyi", "faiz": bf[c]["real"]}]
    fig = px.bar(pd.DataFrame(rows), x="cat", y="faiz", color="ölçü", barmode="group", text="faiz",
                 color_discrete_map={"Elan olunan endirim": ACCENT, "Real qiymət dəyişikliyi": RED})
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
    fig.update_layout(title="Black Friday həftəsonu (28.11), oktyabra nisbətən")
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="%")
    return style(fig, h)


def importance_chart(h=380, top=10):
    imp = pd.Series(N["importance"]).rename(FEAT).sort_values().tail(top)
    fig = go.Figure(go.Bar(x=imp.values, y=imp.index, orientation="h",
                           marker_color=[RED if k in DISC_FEATS else INK for k in imp.index],
                           text=[f"{v:.2f}" for v in imp.values], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    fig.update_layout(title="Rəy sayına nə təsir edir? (XGBoost, permutation importance)")
    return style(fig, h)


tabs = st.tabs(["Ana səhifə", "Endirimi yoxla", "Kampaniyalar", "Data kəşfiyyatı", "Etiketlər və brendlər",
                "Model və proqnoz", "Metod"])

# ======================= 1. ANA SƏHİFƏ =======================
with tabs[0]:
    st.markdown(f"""<div class="hero"><div class="eyebrow">Data Science final layihəsi</div>
    <h1>Birmarket-də endirim görünəndə, <em>qiymət həqiqətən düşür?</em></h1>
    <p>{fmt(N["n_products_all"])} smartfon və iri məişət texnikasının qiymətini oktyabrdan Black Friday-ə qədər öz scraper-imlə izlədim.
    Hər endirimi məhsulun öz qiymət tarixçəsi ilə yoxladım, sonra isə məhsulun populyarlığını üç ML modeli ilə proqnozlaşdırdım.</p>
    <div class="chips"><span class="chip">Web scraping</span><span class="chip">Qiymət tarixçəsi</span>
    <span class="chip">Qayda əsaslı etiketləmə</span><span class="chip">XGBoost · R² {N["models"]["XGBoost"]["CV R² (5-fold)"]:.2f}</span>
    <span class="chip">11.11 və Black Friday</span></div></div>""", unsafe_allow_html=True)
    kpis([
        ("~80%", "məhsul hər gün endirimli görünür", ""),
        (f'{ld["Məişət texnikası"]["şübhəli"]:.0f}% / {ld["Smartfonlar"]["şübhəli"]:.0f}%', "endirimli məişət texnikası / smartfon şübhəlidir", "red"),
        (f'{bf["Məişət texnikası"]["no_saving"] * 100:.0f}%', "Black Friday-də endirimli məişət texnikasında real qənaət yoxdur", "orange"),
        (f'{N["importance"]["disc"]:.2f}', "endirim faizinin populyarlığa təsiri (məhsulun yaşı: 0.66)", "green"),
    ])

    st.markdown('<div class="sec">Layihə necə qurulub</div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="pipe">
    <div class="step"><div class="k">01</div><div class="h">Toplama</div><div class="d">Python scraper, 10 gün, {fmt(N["n_rows_raw"])} xam sətir, SQLite</div></div>
    <div class="step"><div class="k">02</div><div class="h">Təmizləmə</div><div class="d">Təkrarlar silindi, brend və növ addan çıxarıldı → {fmt(N["n_rows_clean"])} sətir</div></div>
    <div class="step"><div class="k">03</div><div class="h">Etiketləmə</div><div class="d">Oktyabr normal qiyməti + R1, R2, R3 qaydaları → real / şübhəli</div></div>
    <div class="step"><div class="k">04</div><div class="h">Modelləşdirmə</div><div class="d">Linear Regression, Random Forest, XGBoost, 5-fold CV, feature importance</div></div>
    <div class="step"><div class="k">05</div><div class="h">Məhsul</div><div class="d">Bu interaktiv tətbiq: məhsul yoxlayıcısı və canlı proqnoz</div></div>
    </div>""", unsafe_allow_html=True)

    ex = P[P.name == N["example"]["name"]]
    ex_id = int(ex.product_id.iloc[0]) if len(ex) else int(P.sort_values("rc_last").product_id.iloc[-1])
    a, b = st.columns([1, 1.6], gap="large")
    with a:
        story("FAKT 1", "“Köhnə qiymət” dəyişir, real qiymət yox",
              f'{N["example"]["name"].replace("Smartfon ", "")} bütün dövr ərzində <b>{N["example"]["price_min"]:.0f}–{N["example"]["price_max"]:.0f} AZN</b> '
              f'arasında satılıb. Üstündən xətt çəkilən qiymət isə <b>{N["example"]["old_min"]:.0f} AZN-dən {N["example"]["old_max"]:.0f} AZN-ə</b> qədər '
              f'dəyişib, ən yüksək Black Friday-də. Endirim faizi böyüyür, alıcının ödədiyi məbləğ isə dəyişmir.<br><br>'
              f'Köhnə qiymət real qiymətdən median <b>{N["old_markup_median"]["Məişət texnikası"]}×</b> (məişət texnikası) və '
              f'<b>{N["old_markup_median"]["Smartfonlar"]}×</b> (smartfon) yüksəkdir.')
    with b:
        st.plotly_chart(price_chart(ex_id, 360), width="stretch")

    a, b = st.columns([1.6, 1], gap="large")
    with a:
        st.plotly_chart(bf_chart(340), width="stretch")
    with b:
        story("FAKT 2", "Kampaniya günü də real qənaət yoxdur",
              f'Hər məhsulun kampaniya günündəki qiymətini oktyabrdakı öz normal qiyməti ilə müqayisə etdim. '
              f'Black Friday-də endirimli məişət texnikasında orta endirim <b>{bf["Məişət texnikası"]["adv"]}%</b> yazılırdı, '
              f'real qiymət isə cəmi <b>{abs(bf["Məişət texnikası"]["real"])}%</b> fərqlənirdi. '
              f'11.11-də endirimli smartfonların <b>{N["event_no_saving"] * 100:.0f}%-ində</b> real qənaət olmayıb.')

    a, b = st.columns([1, 1.6], gap="large")
    with a:
        story("FAKT 3", "Populyarlığı endirim yox, məhsulun özü müəyyən edir",
              f'XGBoost rəy sayındakı fərqin <b>{N["models"]["XGBoost"]["CV R² (5-fold)"] * 100:.0f}%-ni</b> izah edir. '
              'Ən vacib faktorlar məhsulun yaşı, qiyməti, növü və brendidir. Endirimlə bağlı bütün feature-lər '
              '(qırmızı) birlikdə demək olar sıfır təsir göstərir.')
    with b:
        st.plotly_chart(importance_chart(340, 8), width="stretch")

    st.markdown('<div class="cta"><b>Özünüz yoxlayın.</b> “Endirimi yoxla” bölməsində istənilən məhsulun qiymət tarixçəsinə baxın, '
                '“Model və proqnoz” bölməsində isə öz məhsulunuz üçün populyarlıq proqnozu alın.</div>', unsafe_allow_html=True)

# ======================= 2. ENDİRİMİ YOXLA =======================
with tabs[1]:
    head("Endirim yoxlayıcısı", "Bu məhsulun endirimi realdır?",
         "Məhsulu seçin və ya adını yazın: real qiymət, “köhnə qiymət” və etiketin hansı qaydalara görə verildiyi görünəcək. "
         "Siyahı yan paneldəki filtrlərə uyğundur.")
    if F.empty:
        st.info("Filtrlərə uyğun məhsul yoxdur. Yan paneldə filtrləri genişləndirin.")
    else:
        Q = F.sort_values("rc_last", ascending=False)
        ids = Q.product_id.tolist()
        names = dict(zip(Q.product_id, Q.name))
        idx = ids.index(ex_id) if ex_id in ids else 0
        pid = st.selectbox(f"Məhsul ({fmt(len(ids))} məhsul, rəy sayına görə)", ids, index=idx, format_func=lambda i: names[i])
        r = P[P.product_id == pid].iloc[0]
        left, right = st.columns([2.1, 1], gap="large")
        with left:
            st.plotly_chart(price_chart(pid, 420, (D0, D1)), width="stretch")
        with right:
            fg = "white" if r.label in ("real", "şübhəli") else INK
            st.markdown(f'<span class="pill" style="background:{LAB_C[r.label]};color:{fg}">{r.label.upper()}</span>',
                        unsafe_allow_html=True)
            st.markdown(f'**{r.brand}** · {r["cat"]} · {int(r.n_obs)} müşahidə günü')
            m1, m2 = st.columns(2)
            m1.metric("Ən aşağı qiymət", f"{r.price_min:,.0f} ₼".replace(",", " "))
            m2.metric("Rəy sayı", int(r.rc_last), delta=int(r.rc_last - r.rc_first) or None)
            st.markdown('<ul class="why">' + "".join(f"<li>{x}</li>" for x in reasons(r)) + "</ul>", unsafe_allow_html=True)

# ======================= 3. KAMPANİYALAR =======================
with tabs[2]:
    head("Kampaniyalar", "11.11 və Black Friday: elan olunan endirim və real qiymət",
         "Hər məhsulun kampaniya günündəki qiyməti onun oktyabrdakı öz normal qiyməti (median) ilə müqayisə edilib.")
    kpis([
        (f'{bf["Məişət texnikası"]["adv"]}%', "Black Friday-də məişət texnikasında elan olunan orta endirim", "orange"),
        (f'{bf["Məişət texnikası"]["real"]}%', "real qiymət dəyişikliyi (oktyabra nisbətən)", "red"),
        (f'{N["event_adv_mean"]}%', "11.11-də smartfonlarda elan olunan orta endirim", "orange"),
        (f'{N["event_real_mean"]}%', "real qiymət dəyişikliyi: qiymətlər bir az bahalaşıb", "red"),
    ])
    cp = CP.copy()
    cp["gün"] = pd.to_datetime(cp.scrape_date).dt.strftime("%d.%m") + cp["hadisə"].fillna("").map(lambda s: " · BF" if "Black" in s else "")
    long = cp.melt(id_vars=["gün", "cat"], value_vars=["elan_endirim", "real_qənaət"], var_name="ölçü", value_name="faiz")
    long["ölçü"] = long["ölçü"].map({"elan_endirim": "Elan olunan endirim", "real_qənaət": "Real qənaət"})
    a, b = st.columns([1.6, 1])
    for col, c in zip([a, b], ["Smartfonlar", "Məişət texnikası"]):
        d = long[long["cat"] == c]
        fig = px.bar(d, x="gün", y="faiz", color="ölçü", barmode="group", text="faiz",
                     color_discrete_map={"Elan olunan endirim": CAT_C[c], "Real qənaət": RED}, title=c)
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
        fig.update_yaxes(title="%")
        fig.update_xaxes(title=None, type="category")
        col.plotly_chart(style(fig, 400), width="stretch")
    st.caption("Məişət texnikası yalnız 28.11-də (Black Friday həftəsonu) tam toplanıb, aradakı günlər yalnız smartfonlardır.")

    a, b = st.columns(2)
    with a:
        sh = cp.melt(id_vars=["gün", "cat"], value_vars=["qənaətsiz_endirim_payı", "qiyməti_artan_pay"], var_name="m", value_name="pay")
        sh["m"] = sh.m.map({"qənaətsiz_endirim_payı": "Endirim var, qənaət yox", "qiyməti_artan_pay": "Oktyabrdan bahalı"})
        sh["pay"] *= 100
        fig = px.line(sh[sh["cat"] == "Smartfonlar"], x="gün", y="pay", color="m", markers=True,
                      color_discrete_sequence=[RED, ACCENT], title="Smartfonlar: qənaətsiz endirim və bahalaşma payı")
        fig.update_yaxes(title="%", range=[0, 100])
        fig.update_xaxes(title=None, type="category")
        st.plotly_chart(style(fig, 360), width="stretch")
    with b:
        t = cp[["gün", "cat", "məhsul", "elan_endirim", "real_qənaət", "qənaətsiz_endirim_payı"]].copy()
        t["qənaətsiz_endirim_payı"] = (t["qənaətsiz_endirim_payı"] * 100).round(0).astype(int).astype(str) + "%"
        t.columns = ["Gün", "Kateqoriya", "Məhsul", "Elan endirim, %", "Real qənaət, %", "Qənaətsiz endirim"]
        st.dataframe(t, hide_index=True, width="stretch", height=330)

# ======================= 4. DATA KƏŞFİYYATI =======================
with tabs[3]:
    head("Data kəşfiyyatı", "Bütün data bir baxışda",
         "Qrafiklər yan paneldəki filtrlərə görə yenilənir: kateqoriya, etiket, brend, qiymət və tarix aralığı.")
    if HF.empty:
        st.info("Filtrlərə uyğun data yoxdur.")
    else:
        disc = HF[HF.disc > 0]
        kpis([
            (fmt(F.shape[0]), "məhsul", ""),
            (f"{(HF.disc > 0).mean() * 100:.0f}%", "müşahidələrin endirimli payı", "orange"),
            (f"{disc.disc.mean():.1f}%", "orta elan olunan endirim", "red"),
            (f"{HF.price.median():,.0f} ₼".replace(",", " "), "median qiymət", "blue"),
        ])
        a, b = st.columns(2)
        with a:
            Hc = HF.merge(F[["product_id", "cat"]], on="product_id")
            fig = px.histogram(Hc[Hc.disc > 0], x="disc", color="cat", nbins=50, barmode="overlay", opacity=.75,
                               color_discrete_map=CAT_C, title="Elan olunan endirim faizlərinin paylanması")
            fig.update_xaxes(title="Endirim, %")
            fig.update_yaxes(title="Müşahidə sayı")
            st.plotly_chart(style(fig, 380), width="stretch")
        with b:
            fig = px.scatter(F[F.rc_last > 0], x="price_max", y="rc_last", color="label", log_x=True, log_y=True,
                             color_discrete_map=LAB_C, category_orders={"label": LAB_ORDER}, opacity=.65,
                             hover_name="name", hover_data={"brand": True, "price_max": ":.0f", "rc_last": True, "label": False},
                             title="Qiymət və rəy sayı (log oxlar)")
            fig.update_traces(marker=dict(size=6))
            fig.update_xaxes(title="Qiymət, AZN")
            fig.update_yaxes(title="Rəy sayı")
            st.plotly_chart(style(fig, 380), width="stretch")
        daily = Hc.groupby(["scrape_date", "cat"]).agg(pay=("disc", lambda s: (s > 0).mean() * 100),
                                                         endirim=("disc", lambda s: s[s > 0].mean()),
                                                         n=("disc", "size")).reset_index()
        fig = px.line(daily, x="scrape_date", y="endirim", color="cat", markers=True, color_discrete_map=CAT_C,
                      hover_data={"n": True, "pay": ":.0f"}, title="Gündəlik orta elan olunan endirim (nöqtə ölçüsü = müşahidə sayı)")
        fig.update_traces(marker=dict(size=10))
        fig.update_xaxes(title=None, tickformat="%d.%m")
        fig.update_yaxes(title="Orta endirim, %")
        st.plotly_chart(style(fig, 340), width="stretch")
        bt = F.groupby("brand").agg(məhsul=("name", "size"), median_qiymət=("price_max", "median"),
                                    orta_rəy=("rc_last", "mean"),
                                    şübhəli=("label", lambda s: (s == "şübhəli").mean() * 100)).query("məhsul >= 10")
        bt = bt.sort_values("məhsul", ascending=False).head(20).reset_index()
        fig = px.scatter(bt, x="median_qiymət", y="şübhəli", size="məhsul", text="brand", log_x=True,
                         color_discrete_sequence=[INK], title="Brendlər: median qiymət və şübhəli endirim payı (ölçü = məhsul sayı)")
        fig.update_traces(textposition="top center", marker=dict(opacity=.6))
        fig.update_xaxes(title="Median qiymət, AZN")
        fig.update_yaxes(title="Şübhəli, %")
        st.plotly_chart(style(fig, 420), width="stretch")

# ======================= 5. ETİKETLƏR VƏ BRENDLƏR =======================
with tabs[4]:
    head("Etiketlər", "Endirimlərin neçəsi real, neçəsi şübhəlidir?",
         f'Etiketlər oktyabr tarixçəsi olan {fmt(N["n_products_labeled"])} məhsula verilib. '
         "Real: qiymət həqiqətən düşüb. Şübhəli: real düşüş yoxdur və R3, ya da R1 + R2 qaydaları işləyib.")
    if F.empty:
        st.info("Filtrlərə uyğun məhsul yoxdur.")
    else:
        ls = F.groupby(["cat", "label"]).size().rename("n").reset_index()
        ls["pay"] = ls.n / ls.groupby("cat").n.transform("sum") * 100
        fig = px.bar(ls, y="cat", x="pay", color="label", orientation="h", text="pay", hover_data=["n"],
                     category_orders={"label": LAB_ORDER}, color_discrete_map=LAB_C)
        fig.update_traces(texttemplate="%{text:.0f}%", textposition="inside", insidetextanchor="middle")
        fig.update_xaxes(title=None, range=[0, 100], ticksuffix="%")
        fig.update_yaxes(title=None)
        st.plotly_chart(style(fig, 260), width="stretch")

        rules = F[F.label != "endirimsiz"].groupby("cat")[["R1_phantom_old", "R2_permanent", "R3_no_saving"]].mean() * 100
        rules = rules.rename(columns={"R1_phantom_old": "R1 · xəyali köhnə qiymət", "R2_permanent": "R2 · daimi endirim",
                                      "R3_no_saving": "R3 · kampaniyada qənaət yox"}).reset_index().melt(id_vars="cat")
        fig = px.bar(rules, x="variable", y="value", color="cat", barmode="group", text="value", color_discrete_map=CAT_C,
                     title="Hansı qayda nə qədər işləyir? (endirimli məhsullar içində)")
        fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False)
        fig.update_xaxes(title=None)
        fig.update_yaxes(title="%", range=[0, 110])
        st.plotly_chart(style(fig, 340), width="stretch")

        head("Brendlər", "Hansı brendlərdə şübhəli endirim daha çoxdur?", "Ən az 20 endirimli məhsulu olan brendlər.")
        d = F[F.label != "endirimsiz"]
        d = d.assign(cat=d.groupby("brand")["cat"].transform(lambda s: s.mode().iloc[0]))
        g = d.groupby(["brand", "cat"]).agg(n=("label", "size"), şübhəli=("label", lambda s: (s == "şübhəli").mean() * 100),
                                            real=("label", lambda s: (s == "real").mean() * 100)).query("n >= 20").sort_values("şübhəli").reset_index()
        if len(g):
            fig = px.bar(g, y="brand", x="şübhəli", color="cat", orientation="h", text="şübhəli", hover_data=["n", "real"],
                         color_discrete_map=CAT_C)
            fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside", cliponaxis=False)
            fig.update_xaxes(title="Şübhəli endirim payı, %", range=[0, 108])
            fig.update_yaxes(title=None, categoryorder="total ascending")
            st.plotly_chart(style(fig, max(320, 28 * len(g) + 90)), width="stretch")
        with st.expander("Məhsullar cədvəli və CSV"):
            tbl = F[["name", "cat", "brand", "label", "price_min", "price_max", "old_med", "disc_share", "rc_last"]].rename(columns={
                "name": "Məhsul", "cat": "Kateqoriya", "brand": "Brend", "label": "Etiket", "price_min": "Min qiymət",
                "price_max": "Max qiymət", "old_med": "Köhnə qiymət (median)", "disc_share": "Endirimli günlərin payı", "rc_last": "Rəy sayı"})
            st.dataframe(tbl, hide_index=True, width="stretch", height=420,
                         column_config={"Endirimli günlərin payı": st.column_config.ProgressColumn(format="%.2f", min_value=0, max_value=1)})
            st.download_button("CSV yüklə", tbl.to_csv(index=False).encode("utf-8-sig"), "birmarket_etiketler.csv", "text/csv")

# ======================= 6. MODEL VƏ PROQNOZ =======================
with tabs[5]:
    head("Populyarlıq modeli", "Məhsulun rəy sayını nə müəyyən edir?",
         "Hədəf: log(1 + rəy sayı). Feature-lər oktyabr günlərindən: qiymət, endirim, endirimli günlərin payı, şübhəli/real endirim, "
         "məhsulun yaşı (ID-dən), satıcı nişanları, kateqoriya, brend və məhsul növü. 80/20 bölgü və 5-fold cross-validation.")
    model, test, met = mdl.train(MD)
    a, b = st.columns([1, 1.3], gap="large")
    with a:
        r_ = R.copy()
        fig = px.bar(r_, x="model", y="CV R² (5-fold)", text="CV R² (5-fold)", color="model",
                     color_discrete_sequence=["#C9D3E6", "#9AA3B2", ORANGE, INK], title="Modellərin müqayisəsi (CV R²)")
        fig.update_traces(texttemplate="%{text:.2f}", textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        fig.update_xaxes(title=None)
        fig.update_yaxes(range=[0, .7])
        st.plotly_chart(style(fig, 380), width="stretch")
    with b:
        st.plotly_chart(importance_chart(380), width="stretch")

    a, b = st.columns([1.3, 1], gap="large")
    with a:
        tt = test[test.real >= 1].assign(proqnoz=lambda d: d.proqnoz.clip(lower=1))
        fig = px.scatter(tt, x="real", y="proqnoz", color="cat", color_discrete_map=CAT_C, log_x=True, log_y=True,
                         opacity=.6, hover_name="name", title=f"Test dəsti: real və proqnoz rəy sayı (R² = {met['r2']:.2f})")
        mx = max(test.real.max(), test.proqnoz.max()) + 1
        fig.add_trace(go.Scatter(x=[1, mx], y=[1, mx], mode="lines", line=dict(color=MUTED, dash="dot"), name="ideal", hoverinfo="skip"))
        fig.update_xaxes(title="Real rəy sayı")
        fig.update_yaxes(title="Proqnoz")
        st.plotly_chart(style(fig, 400), width="stretch")
    with b:
        st.dataframe(R, hide_index=True, width="stretch")
        st.markdown(f'<p class="lead" style="font-size:15px">Ən yaxşı model <b>XGBoost</b>-dur. Linear Regression-dan xeyli yaxşıdır, '
                    f'yəni əlaqələr qeyri-xəttidir. Orta xəta log vahidində {met["mae"]:.2f}-dir: proqnoz təxminən '
                    f'{np.exp(met["mae"]):.1f} dəfə yuxarı və ya aşağı yanıla bilər.</p>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    head("Canlı proqnoz", "Öz məhsulunuz üçün populyarlıq proqnozu",
         "Mövcud məhsulu seçin və ya parametrləri özünüz dəyişin. Model tətbiq açılanda notebook-dakı eyni parametrlərlə öyrədilir.")
    mode = st.radio("Rejim", ["Mövcud məhsuldan başla", "Sıfırdan"], horizontal=True, label_visibility="collapsed")
    if mode == "Mövcud məhsuldan başla":
        opts = MD.sort_values("rc", ascending=False)
        exm = opts.index[opts.name == N["example"]["name"]]
        pick = st.selectbox("Məhsul", opts.index, index=int(opts.index.get_loc(exm[0])) if len(exm) else 0,
                            format_func=lambda i: opts.loc[i, "name"])
        base = MD.loc[pick]
    else:
        base = MD[MD["cat"] == "Smartfonlar"].median(numeric_only=True)
        base = pd.concat([base, pd.Series({"cat": "Smartfonlar", "brand_g": "Samsung", "ptype": "Smartfon", "label": "şübhəli", "rc": np.nan})])
    c1, c2, c3 = st.columns(3)
    cat_v = c1.selectbox("Kateqoriya", sorted(MD["cat"].unique()), index=sorted(MD["cat"].unique()).index(base["cat"]))
    sub = MD[MD["cat"] == cat_v]
    brands = sorted(sub.brand_g.unique())
    brand_v = c2.selectbox("Brend", brands, index=brands.index(base["brand_g"]) if base["brand_g"] in brands else 0)
    types = sorted(sub.ptype.unique())
    type_v = c3.selectbox("Məhsul növü", types, index=types.index(base["ptype"]) if base["ptype"] in types else 0)
    c1, c2, c3 = st.columns(3)
    price_v = c1.number_input("Qiymət, AZN", 20.0, 20000.0, float(round(np.exp(base["log_price"]))), step=10.0)
    disc_v = c2.slider("Elan olunan endirim, %", 0, 70, int(round(base["disc"])))
    age_v = c3.slider("Məhsul saytda nə qədər yenidir? (0 = ən köhnə, 100 = ən yeni)", 0, 100, int(round(base["age_rank"] * 100)))
    c1, c2, c3 = st.columns(3)
    labs = ["şübhəli", "real", "qeyri-müəyyən", "endirimsiz"]
    lab_v = c1.selectbox("Endirim növü (tarixçəyə görə)", labs, index=labs.index(base["label"]) if base["label"] in labs else 0)
    share_v = c2.slider("Endirimli günlərin payı, %", 0, 100, int(round(base["disc_share_base"] * 100)))
    off_v = c3.toggle("Rəsmi satıcı nişanı", bool(base["badge_official"]))

    def row(**kw):
        d = {"log_price": np.log(price_v), "disc": 0 if lab_v == "endirimsiz" else disc_v,
             "disc_share_base": 0 if lab_v == "endirimsiz" else share_v / 100, "price_range": base["price_range"],
             "suspicious": int(lab_v == "şübhəli"), "real_disc": int(lab_v == "real"), "age_rank": age_v / 100,
             "badge_official": int(off_v), "badge_bestseller": int(base["badge_bestseller"]), "badge_new": int(base["badge_new"]),
             "badge_premium": int(base["badge_premium"]), "cat": cat_v, "brand_g": brand_v, "ptype": type_v}
        d.update(kw)
        return d

    pred = mdl.predict(model, pd.DataFrame([row()]))[0]
    grid_d = np.arange(0, 71, 5)
    pd_disc = mdl.predict(model, pd.DataFrame([row(disc=x) for x in grid_d]))
    grid_a = np.linspace(0, 1, 21)
    pd_age = mdl.predict(model, pd.DataFrame([row(age_rank=x) for x in grid_a]))
    grid_p = np.exp(np.linspace(np.log(price_v * .4), np.log(price_v * 2.5), 21))
    pd_price = mdl.predict(model, pd.DataFrame([row(log_price=np.log(x)) for x in grid_p]))

    a, b = st.columns([1, 2], gap="large")
    with a:
        lo, hi = pred / np.exp(met["mae"]), pred * np.exp(met["mae"])
        real_txt = f'<br>Bu məhsulun real rəy sayı: <b>{int(base["rc"])}</b>' if mode == "Mövcud məhsuldan başla" else ""
        st.markdown(f'<div class="pred"><div class="l">Proqnoz rəy sayı</div><div class="n">{pred:.0f}</div>'
                    f'<div class="s">Ehtimal olunan aralıq: <b>{lo:.0f} – {hi:.0f}</b>{real_txt}<br><br>'
                    f'Yalnız endirimi 0–70% dəyişəndə proqnoz <b>{pd_disc.min():.0f}–{pd_disc.max():.0f}</b>, '
                    f'yalnız məhsulun yaşını dəyişəndə isə <b>{pd_age.min():.0f}–{pd_age.max():.0f}</b> rəy aralığında olur.</div></div>',
                    unsafe_allow_html=True)
    with b:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=grid_a * 100, y=pd_age, name="Məhsulun yeniliyi, %", line=dict(color=INK, width=3)))
        fig.add_trace(go.Scatter(x=grid_d, y=pd_disc, name="Endirim, %", line=dict(color=RED, width=3)))
        fig.update_layout(title="“Nə olardı?” analizi: yalnız bir parametri dəyişəndə proqnoz necə dəyişir")
        fig.update_xaxes(title="Parametrin dəyəri (0–100)")
        fig.update_yaxes(title="Proqnoz rəy sayı", rangemode="tozero")
        st.plotly_chart(style(fig, 330), width="stretch")
    fig = go.Figure(go.Scatter(x=grid_p, y=pd_price, line=dict(color=ACCENT, width=3), hovertemplate="%{x:.0f} AZN → %{y:.1f} rəy<extra></extra>"))
    fig.add_vline(x=price_v, line=dict(color=MUTED, dash="dot"), annotation_text="seçilmiş qiymət")
    fig.update_layout(title="Qiymət dəyişəndə proqnoz")
    fig.update_xaxes(title="Qiymət, AZN", type="log")
    fig.update_yaxes(title="Proqnoz rəy sayı", rangemode="tozero")
    st.plotly_chart(style(fig, 300), width="stretch")

    head("Brend effekti", f'Eyni qiymətdə hansı brend daha çox rəy toplayır? (baza: {N["base_brand"]})',
         "Linear Regression əmsalları. −1 log vahidi təxminən 2.7 dəfə az rəy deməkdir.")
    bcf = pd.Series(N["brand_coef"]).drop("Digər", errors="ignore").sort_values()
    phones = set(P[P["cat"] == "Smartfonlar"].brand)
    fig = go.Figure(go.Bar(x=bcf.values, y=bcf.index, orientation="h", marker_color=[BLUE if k in phones else ORANGE for k in bcf.index],
                           text=[f"{v:+.2f}" for v in bcf.values], textposition="outside", cliponaxis=False))
    fig.update_xaxes(title=f'{N["base_brand"]}-a nisbətən log(1+rəy) fərqi')
    st.plotly_chart(style(fig, 440), width="stretch")

# ======================= 7. METOD =======================
with tabs[6]:
    head("Metod", "Data necə toplanıb və etiketlər necə verilib")
    a, b = st.columns(2)
    a.markdown(f"""<div class="card"><h4>Data</h4><p>
Öz yazdığım Python scraper-i (requests, BeautifulSoup) ilə birmarket.az-ın açıq kateqoriya səhifələrindən toplanıb,
robots.txt qaydalarına uyğun və sorğular arasında fasilə ilə. Şəxsi məlumat toplanmayıb.<br><br>
• {fmt(N["n_rows_raw"])} xam sətir → {fmt(N["n_rows_clean"])} təmiz sətir (eyni gün təkrarlar silindi)<br>
• {N["n_days"]} toplama günü, {fmt(N["n_products_all"])} unikal məhsul<br>
• Tam günlər: 20, 21, 23, 25 oktyabr (normal qiymət) və 28 noyabr (Black Friday)<br>
• Qismən günlər (yalnız smartfon): 29.10, 31.10, 11.11, 22.11, 26.11</p></div>""", unsafe_allow_html=True)
    b.markdown("""<div class="card"><h4>Etiketləmə qaydaları</h4><p>
<b>Normal qiymət</b> = məhsulun oktyabrın 4 tam günündəki median qiyməti.<br><br>
<b>R1. Xəyali köhnə qiymət:</b> median köhnə qiymət ən yüksək real qiymətdən 5%-dən çox yüksəkdir.<br>
<b>R2. Daimi endirim:</b> günlərin ≥90%-ində endirimli (ən az 4 müşahidə).<br>
<b>R3. Kampaniyada qənaət yoxdur:</b> endirim yazılıb, qiymət isə normal qiymətin 98%-indən aşağı deyil.<br><br>
<b>Real</b>: qiymət normal qiymətdən ≥3% düşüb. <b>Şübhəli</b>: real düşüş yoxdur və R3 və ya R1+R2. <b>Qeyri-müəyyən</b>: qalanlar.</p></div>""",
               unsafe_allow_html=True)
    st.write("")
    a, b = st.columns(2)
    a.markdown("""<div class="card"><h4>Model</h4><p>
Hədəf log(1 + rəy sayı). Rəqəmsal feature-lər: log qiymət, endirim %, endirimli günlərin payı, qiymət dəyişkənliyi,
şübhəli və real endirim bayraqları, məhsulun yaşı (ID-nin persentili), satıcı nişanları. Kateqorial: kateqoriya, brend
(≥25 məhsul), məhsul növü (one-hot). Linear Regression, Random Forest və XGBoost 5-fold CV ilə müqayisə olunub, ən yaxşı
modeldə permutation importance hesablanıb.</p></div>""", unsafe_allow_html=True)
    b.markdown("""<div class="card"><h4>Məhdudiyyətlər</h4><p>
Tam toplama yalnız 5 gündür; aradakı günlər qismən və yalnız smartfonlardır. Köhnə qiymət müşahidədən əvvəl real ola bilərdi,
ona görə etiket “saxta” yox, “şübhəli”dir. Rəy sayı satışın yalnız proksisidir, məhsulun yaşı ID-dən təxmin edilib.
Proqnoz səbəb-nəticə demir: endirimi artırmaq rəyi artırmır deyə bilmərik, yalnız əlaqə görünmür.</p></div>""", unsafe_allow_html=True)

st.markdown('<div class="foot"><span>Data Science final layihəsi · birmarket.az açıq səhifələri, tədris məqsədilə</span>'
            '<span>Python · pandas · scikit-learn · XGBoost · Plotly · Streamlit</span></div>', unsafe_allow_html=True)
