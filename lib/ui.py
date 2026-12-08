"""Vizual stil: rənglər, CSS və kiçik HTML komponentləri."""
import streamlit as st

INK, PAPER, PAPER2, MUTED = "#14213D", "#F7F5F0", "#ECE8E0", "#4A5568"
ACCENT, BLUE, ORANGE, RED, GREEN = "#B5541A", "#2457B8", "#E07B39", "#B83A33", "#23784A"
CAT_C = {"Smartfonlar": BLUE, "Məişət texnikası": ORANGE}
LAB_C = {"real": GREEN, "şübhəli": RED, "qeyri-müəyyən": "#9AA3B2", "endirimsiz": "#C9D3E6"}
LAB_ORDER = ["real", "şübhəli", "qeyri-müəyyən", "endirimsiz"]
EVENTS = {"2026-11-11": "11.11", "2026-11-28": "Black Friday"}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stMarkdown, p, li, label, input, button, h1, h2, h3, h4 {{ font-family: 'Inter', sans-serif !important; }}
.stApp {{ background: {PAPER}; }}
.block-container {{ padding-top: 1.4rem; max-width: 1220px; }}
header[data-testid="stHeader"] {{ background: transparent; }}
section[data-testid="stSidebar"] {{ background: {INK}; }}
section[data-testid="stSidebar"] * {{ color: #E6EAF2; }}
section[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: {INK}; }}
section[data-testid="stSidebar"] .sbh {{ font-weight: 800; font-size: 20px; color: {PAPER}; margin-bottom: 2px; }}
section[data-testid="stSidebar"] .sbh span {{ color: #F0A46E; }}
section[data-testid="stSidebar"] .sbs {{ font-size: 13px; color: #AEB8CC; margin-bottom: 18px; }}
section[data-testid="stSidebar"] .sbn {{ font-size: 13px; color: #AEB8CC; border-top: 1px solid #2E3B5A; padding-top: 12px; margin-top: 14px; }}

.nav {{ display:flex; justify-content:space-between; align-items:center; padding: 4px 0 14px; border-bottom: 1px solid #DDD7CC; margin-bottom: 6px; }}
.brand {{ font-weight: 800; font-size: 20px; color: {INK}; letter-spacing: -0.3px; }}
.brand span {{ color: {ACCENT}; }}
.navmeta {{ color: {MUTED}; font-size: 13px; }}
.navmeta b {{ color: {INK}; }}

.hero {{ background: radial-gradient(1200px 400px at 85% -10%, #2C3E6B 0%, {INK} 55%); color: {PAPER};
        border-radius: 22px; padding: 54px 52px 46px; margin: 14px 0 24px; position: relative; overflow: hidden; }}
.hero:after {{ content: "%"; position: absolute; right: 40px; top: -40px; font-size: 300px; font-weight: 800; color: rgba(240,164,110,.10); }}
.hero .eyebrow {{ color: #F0A46E; font-weight: 700; letter-spacing: 2.5px; font-size: 13px; text-transform: uppercase; }}
.hero h1 {{ color: {PAPER}; font-size: 48px; line-height: 1.1; font-weight: 800; margin: 12px 0 16px; letter-spacing: -1px; max-width: 820px; }}
.hero h1 em {{ font-style: normal; color: #F0A46E; }}
.hero p {{ color: #CFD6E4; font-size: 18px; line-height: 1.6; max-width: 760px; margin: 0; }}
.chips {{ margin-top: 24px; display: flex; gap: 10px; flex-wrap: wrap; }}
.chip {{ background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16); color: #E6EAF2; border-radius: 999px; padding: 6px 14px; font-size: 13px; font-weight: 600; }}

.kpis {{ display:grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 6px 0 26px; }}
.kpi {{ background: white; border-radius: 16px; padding: 20px 22px; border: 1px solid #E4DED3; }}
.kpi .n {{ font-size: 34px; font-weight: 800; color: {INK}; line-height: 1.1; letter-spacing: -0.5px; }}
.kpi .l {{ font-size: 14px; color: {MUTED}; margin-top: 6px; line-height: 1.4; }}
.kpi.red .n {{ color: {RED}; }} .kpi.green .n {{ color: {GREEN}; }} .kpi.orange .n {{ color: {ACCENT}; }} .kpi.blue .n {{ color: {BLUE}; }}

.card {{ background: white; border-radius: 16px; padding: 22px 24px; border: 1px solid #E4DED3; height: 100%; }}
.card h4 {{ margin: 0 0 8px; color: {INK}; font-size: 18px; }}
.card p {{ margin: 0; color: {MUTED}; font-size: 15px; line-height: 1.6; }}
.card .num {{ font-size: 13px; font-weight: 800; color: {ACCENT}; letter-spacing: 2px; margin-bottom: 6px; }}

.pipe {{ display:grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin: 8px 0 30px; }}
.step {{ background: white; border: 1px solid #E4DED3; border-radius: 14px; padding: 16px; position: relative; }}
.step .k {{ font-size: 12px; font-weight: 800; color: {ACCENT}; letter-spacing: 1.5px; }}
.step .h {{ font-size: 16px; font-weight: 700; color: {INK}; margin: 4px 0; }}
.step .d {{ font-size: 13px; color: {MUTED}; line-height: 1.45; }}

.story {{ font-size: 13px; font-weight: 800; letter-spacing: 2px; color: {ACCENT}; margin-top: 8px; }}
.storyh {{ font-size: 26px; font-weight: 800; color: {INK}; line-height: 1.2; margin: 6px 0 10px; letter-spacing: -0.4px; }}
.storyp {{ font-size: 16px; color: {MUTED}; line-height: 1.65; }}
.storyp b {{ color: {INK}; }}

.sec {{ font-size: 13px; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase; color: {ACCENT}; margin: 18px 0 2px; }}
h2.t {{ font-size: 30px; font-weight: 800; color: {INK}; margin: 0 0 6px; letter-spacing: -0.5px; padding: 0; }}
p.lead {{ color: {MUTED}; font-size: 16px; line-height: 1.6; max-width: 860px; margin-bottom: 18px; }}
.pill {{ display:inline-block; padding: 7px 16px; border-radius: 999px; font-weight: 800; font-size: 15px; letter-spacing: 1px; }}
.why li {{ color: {INK}; font-size: 15px; line-height: 1.6; margin-bottom: 6px; }}

.pred {{ background: {INK}; color: {PAPER}; border-radius: 18px; padding: 26px 28px; }}
.pred .l {{ color: #AEB8CC; font-size: 14px; }}
.pred .n {{ font-size: 54px; font-weight: 800; letter-spacing: -1px; line-height: 1.05; margin: 6px 0; }}
.pred .s {{ color: #CFD6E4; font-size: 14px; line-height: 1.5; }}
.pred .s b {{ color: #F0A46E; }}

.cta {{ background: {PAPER2}; border-radius: 16px; padding: 22px 26px; margin: 26px 0 0; color: {INK}; font-size: 16px; }}
.foot {{ color: {MUTED}; font-size: 13px; border-top: 1px solid #DDD7CC; margin-top: 40px; padding-top: 14px; display:flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}

.stTabs [data-baseweb="tab-list"] {{ gap: 6px; flex-wrap: wrap; border-bottom: 1px solid #DDD7CC; }}
.stTabs [data-baseweb="tab"] {{ background: transparent; border-radius: 10px; padding: 8px 16px; font-weight: 600; height: auto; }}
.stTabs [aria-selected="true"] {{ background: {INK} !important; }}
.stTabs [aria-selected="true"] p {{ color: {PAPER} !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
[data-testid="stMetricValue"] {{ font-weight: 800; color: {INK}; }}

@media (max-width: 900px) {{
  .kpis {{ grid-template-columns: repeat(2, 1fr); }} .pipe {{ grid-template-columns: 1fr 1fr; }}
  .hero {{ padding: 30px 22px; }} .hero h1 {{ font-size: 32px; }} .hero:after {{ display: none; }}
}}
</style>
"""


def inject():
    st.markdown(CSS, unsafe_allow_html=True)


def style(fig, h=380):
    fig.update_layout(height=h, paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(family="Inter, sans-serif", color=INK, size=13),
                      margin=dict(l=12, r=12, t=46, b=12), legend=dict(orientation="h", y=-0.2, title=None),
                      title_font=dict(size=15), hoverlabel=dict(font_family="Inter"))
    fig.update_xaxes(showgrid=False, linecolor="#DDD7CC")
    fig.update_yaxes(gridcolor="#EEEAE2", zeroline=False)
    return fig


def kpis(items):
    html = "".join(f'<div class="kpi {c}"><div class="n">{n}</div><div class="l">{l}</div></div>' for n, l, c in items)
    st.markdown(f'<div class="kpis">{html}</div>', unsafe_allow_html=True)


def head(eyebrow, title, lead=None):
    st.markdown(f'<div class="sec">{eyebrow}</div><h2 class="t">{title}</h2>' + (f'<p class="lead">{lead}</p>' if lead else ""),
                unsafe_allow_html=True)


def story(k, title, text):
    st.markdown(f'<div class="story">{k}</div><div class="storyh">{title}</div><div class="storyp">{text}</div>',
                unsafe_allow_html=True)


def fmt(x):
    return f"{x:,.0f}".replace(",", " ")
