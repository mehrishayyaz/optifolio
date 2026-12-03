
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import requests

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="OptiFolio | Portfolio Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


# =========================================================
# 2. PREMIUM DARK THEME CSS
# =========================================================

st.markdown("""
<style>

.page-hero {
    background: linear-gradient(115deg, rgba(22,43,75,.96), rgba(12,26,47,.92));
    border: 1px solid rgba(105,153,220,.22);
    border-radius: 18px;
    padding: 28px 30px;
    margin: 4px 0 22px 0;
}
.eyebrow {
    color: #65D6C5;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 10px;
}
.hero-title {
    color: #F4F8FF;
    font-size: clamp(27px, 4vw, 39px);
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -1.2px;
}
.hero-subtitle {
    color: #A9BAD2;
    font-size: 14px;
    line-height: 1.65;
    max-width: 760px;
    margin-top: 12px;
}
.profit-hero {
    background: linear-gradient(120deg, rgba(12,47,60,.98), rgba(14,35,57,.98));
    border: 1px solid rgba(20,184,166,.34);
    border-radius: 18px;
    padding: 24px 26px;
    margin: 8px 0 22px 0;
}
.profit-value {
    color: #5EEAD4;
    font-size: clamp(30px, 4vw, 44px);
    font-weight: 850;
    letter-spacing: -1px;
    margin: 7px 0;
}
.profit-description {
    color: #B7C8D8;
    font-size: 13px;
    line-height: 1.55;
}
.profit-footer {
    display: flex;
    flex-wrap: wrap;
    gap: 28px;
    border-top: 1px solid rgba(148,163,184,.2);
    margin-top: 20px;
    padding-top: 15px;
    color: #8FA6C1;
    font-size: 11px;
}
.profit-footer b {
    display: inline-block;
    color: #F1F5F9;
    font-size: 14px;
    margin-top: 5px;
}

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg: #080F1E;
    --panel: #111C30;
    --panel2: #16243B;
    --line: rgba(148, 163, 184, .16);
    --text: #E8F0FF;
    --muted: #91A4C2;
    --blue: #3B82F6;
    --cyan: #22D3EE;
    --teal: #14B8A6;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background:
        radial-gradient(ellipse at 12% 0%, rgba(37,99,235,.16), transparent 34%),
        radial-gradient(ellipse at 88% 8%, rgba(20,184,166,.10), transparent 30%),
        #080F1E;
    color: var(--text);
}
[data-testid="stHeader"] {
    background: rgba(8,15,30,.78);
}
[data-testid="stToolbar"] { right: 1rem; }
.block-container {
    padding-top: 3.2rem;
    padding-bottom: 2.5rem;
    max-width: 1600px;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D1729 0%, #0A1323 100%);
    border-right: 1px solid rgba(148,163,184,.13);
}
[data-testid="stSidebar"] * { color: #DCE7F8; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 10px;
    padding: 7px 10px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(59,130,246,.12);
}
.main-title {
    font-size: clamp(25px, 2.3vw, 34px);
    line-height: 1.35;
    font-weight: 900;
    letter-spacing: -.9px;
    color: #F1F6FF;
    margin-bottom: 6px;
}
.app-header { padding: 8px 0 6px 0; max-width: 100%; }
.brand-kicker { color: #60A5FA; font-size: 10px; font-weight: 800; letter-spacing: 2px; margin-bottom: 8px; }
.subtitle {
    color: #91A4C2;
    font-size: 13px;
    margin-bottom: 18px;
}
.section-title {
    color: #E8F0FF;
    font-size: 18px;
    font-weight: 750;
    letter-spacing: -.25px;
    margin-top: 20px;
    margin-bottom: 10px;
}
.metric-card {
    position: relative;
    overflow: hidden;
    background: linear-gradient(145deg, rgba(24,42,68,.98), rgba(15,27,46,.98));
    border: 1px solid rgba(96,165,250,.20);
    border-radius: 16px;
    padding: 19px 20px;
    min-height: 125px;
    box-shadow: 0 12px 30px rgba(0,0,0,.16);
}
.metric-card:before {
    content: "";
    position: absolute;
    top: 0; left: 18px; right: 18px;
    height: 2px;
    background: linear-gradient(90deg, #3B82F6, #22D3EE, transparent);
}
.metric-label {
    color: #91A4C2;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.05px;
    margin-bottom: 13px;
}
.metric-value {
    color: #F4F8FF;
    font-size: 27px;
    font-weight: 850;
    letter-spacing: -.7px;
}
.metric-note {
    color: #6F86A8;
    font-size: 10px;
    margin-top: 6px;
}
.info-card {
    background: linear-gradient(145deg, rgba(20,35,58,.98), rgba(14,26,44,.98));
    border: 1px solid rgba(148,163,184,.15);
    border-radius: 15px;
    padding: 17px;
    margin-bottom: 12px;
    box-shadow: 0 10px 25px rgba(0,0,0,.12);
}
.stock-symbol {
    font-size: 13px;
    font-weight: 800;
    letter-spacing: .8px;
    color: #A9C8FF;
}
.stock-price {
    font-size: 23px;
    font-weight: 800;
    color: #F1F6FF;
    margin: 7px 0 3px;
}
.small-muted, .stCaption, [data-testid="stCaptionContainer"] {
    color: #8297B7 !important;
    font-size: 11px;
}
h1, h2, h3, h4, p, label { color: var(--text); }
h2 { font-weight: 800 !important; letter-spacing: -.4px; }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #14243B, #101C30);
    border: 1px solid var(--line);
    padding: 16px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] { color: #91A4C2 !important; }
[data-testid="stMetricValue"] { color: #F1F6FF !important; }

/* Compact stock quote cards: prevent large Streamlit metric text clipping */
.stock-quote-card {
    background: linear-gradient(145deg, #14243B, #101C30);
    border: 1px solid rgba(96,165,250,.22);
    border-radius: 14px;
    padding: 13px 12px;
    min-height: 126px;
    width: 100%;
    box-sizing: border-box;
    overflow: hidden;
}
.stock-quote-label {
    color: #91A4C2;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .25px;
    line-height: 1.35;
    margin-bottom: 5px;
    white-space: normal;
}
.stock-quote-value {
    color: #F1F6FF;
    font-size: clamp(15px, 1.15vw, 19px);
    font-weight: 800;
    line-height: 1.25;
    letter-spacing: -.35px;
    overflow-wrap: anywhere;
}
.stock-quote-change {
    color: #5EE0B5;
    font-size: 10px;
    font-weight: 700;
    margin-top: 5px;
    line-height: 1.3;
    overflow-wrap: anywhere;
}
.stock-quote-divider {
    height: 1px;
    background: rgba(148,163,184,.13);
    margin: 9px 0;
}
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
}
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: #14243B;
    border-color: rgba(148,163,184,.22);
    color: #E8F0FF;
}
.stButton button {
    background: linear-gradient(100deg, #2563EB, #0D9488);
    color: white;
    border: 0;
    border-radius: 10px;
    font-weight: 700;
}
hr { border-color: rgba(148,163,184,.15); }
[data-testid="stAlert"] {
    background: #14243B;
    border: 1px solid rgba(59,130,246,.25);
    color: #DCE7F8;
    border-radius: 12px;
}
[data-testid="stRadio"] p { color: #91A4C2; font-size: 10px; font-weight: 800; letter-spacing: 1px; }
footer { visibility: hidden; }


/* =========================================================
   OPTIFOLIO PREMIUM DARK UI POLISH
   ========================================================= */
.stApp {
    background:
        radial-gradient(ellipse at 8% 0%, rgba(59,130,246,.19), transparent 32%),
        radial-gradient(ellipse at 96% 4%, rgba(20,184,166,.13), transparent 29%),
        linear-gradient(145deg, #070D19 0%, #0A1425 48%, #08111F 100%);
}
.block-container {
    padding-top: 2.25rem;
    padding-bottom: 3rem;
    max-width: 1680px;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D192C 0%, #091322 100%);
    border-right: 1px solid rgba(96,165,250,.18);
    box-shadow: 12px 0 35px rgba(0,0,0,.12);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.1rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: 5px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border: 1px solid transparent;
    border-radius: 11px;
    padding: 9px 11px;
    transition: background .18s ease, border-color .18s ease, transform .18s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(59,130,246,.13);
    border-color: rgba(96,165,250,.18);
    transform: translateX(2px);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: linear-gradient(100deg, rgba(37,99,235,.24), rgba(13,148,136,.16));
    border-color: rgba(96,165,250,.30);
}
.app-header {
    position: relative;
    padding: 18px 22px 17px;
    margin: 0 0 18px;
    border: 1px solid rgba(96,165,250,.19);
    border-radius: 18px;
    background: linear-gradient(115deg, rgba(17,34,58,.92), rgba(13,29,48,.82));
    box-shadow: 0 16px 42px rgba(0,0,0,.16), inset 0 1px 0 rgba(255,255,255,.035);
    overflow: hidden;
}
.app-header:after {
    content: "";
    position: absolute;
    right: -70px;
    top: -125px;
    width: 270px;
    height: 270px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(20,184,166,.16), transparent 68%);
    pointer-events: none;
}
.brand-kicker { color: #67DCCB; letter-spacing: 2.3px; }
.main-title { font-size: clamp(26px, 2.5vw, 36px); letter-spacing: -1.15px; }
.subtitle { max-width: 850px; line-height: 1.7; }
.section-title {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 19px;
    margin-top: 24px;
}
.section-title:before {
    content: "";
    display: inline-block;
    width: 4px;
    height: 19px;
    border-radius: 8px;
    background: linear-gradient(180deg, #3B82F6, #2DD4BF);
}
.metric-card, .info-card, .stock-quote-card {
    transition: transform .18s ease, border-color .18s ease, box-shadow .18s ease;
}
.metric-card:hover, .info-card:hover, .stock-quote-card:hover {
    transform: translateY(-3px);
    border-color: rgba(45,212,191,.38);
    box-shadow: 0 18px 38px rgba(0,0,0,.24);
}
.metric-card {
    background: linear-gradient(145deg, rgba(25,45,73,.98), rgba(13,26,45,.99));
    border-color: rgba(96,165,250,.24);
    box-shadow: 0 14px 32px rgba(0,0,0,.19), inset 0 1px 0 rgba(255,255,255,.035);
}
.metric-card:before { height: 3px; }
.stock-quote-card {
    background: linear-gradient(145deg, rgba(22,41,67,.98), rgba(12,25,43,.99));
    border-color: rgba(96,165,250,.20);
    box-shadow: 0 10px 26px rgba(0,0,0,.15);
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, rgba(19,35,58,.76), rgba(13,25,43,.78));
    border-color: rgba(96,165,250,.17) !important;
    border-radius: 15px !important;
}
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 7px;
    border-bottom: 1px solid rgba(148,163,184,.16);
}
[data-testid="stTabs"] button[role="tab"] {
    border-radius: 10px 10px 0 0;
    padding: 10px 15px;
    color: #9DB0CC;
    transition: background .18s ease, color .18s ease;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: #EAF3FF;
    background: linear-gradient(180deg, rgba(59,130,246,.19), rgba(20,184,166,.07));
    border-bottom: 2px solid #2DD4BF;
}
.stButton button, [data-testid="stDownloadButton"] button {
    min-height: 42px;
    background: linear-gradient(105deg, #2563EB 0%, #0F9F91 100%);
    border: 1px solid rgba(125,211,252,.22);
    border-radius: 11px;
    box-shadow: 0 7px 18px rgba(37,99,235,.17);
    transition: transform .16s ease, box-shadow .16s ease, filter .16s ease;
}
.stButton button:hover, [data-testid="stDownloadButton"] button:hover {
    transform: translateY(-1px);
    filter: brightness(1.08);
    box-shadow: 0 10px 24px rgba(20,184,166,.19);
    border-color: rgba(125,211,252,.38);
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: #13243B;
    border-color: rgba(148,163,184,.24);
    border-radius: 10px;
}
[data-testid="stExpander"] {
    border: 1px solid rgba(148,163,184,.17);
    border-radius: 12px;
    background: rgba(16,30,50,.56);
}
[data-testid="stExpander"] summary:hover { color: #67DCCB; }
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid rgba(96,165,250,.20);
    border-radius: 13px;
    box-shadow: 0 10px 26px rgba(0,0,0,.12);
}
[data-testid="stAlert"] { box-shadow: 0 8px 22px rgba(0,0,0,.10); }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(23,42,68,.98), rgba(13,26,44,.98));
    border-color: rgba(96,165,250,.20);
    border-radius: 14px;
}
hr { border-color: rgba(96,165,250,.15) !important; }
@media (max-width: 900px) {
    .block-container { padding-top: 1.2rem; }
    .app-header { padding: 16px; }
    .metric-value { font-size: 23px; }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. DATA LOADING
# =========================================================

@st.cache_data
def load_csv(filename, index_col=None):

    file_path = DATA_DIR / filename

    if not file_path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(file_path, index_col=index_col)
    except Exception:
        return pd.DataFrame()


quotes = load_csv("latest_quotes.csv")
comparison = load_csv("portfolio_comparison.csv", 0)
allocations = load_csv("portfolio_allocations.csv", 0)
cumulative_returns = load_csv("cumulative_returns.csv", 0)
stock_summary = load_csv("stock_summary.csv", 0)
correlation = load_csv("correlation_matrix.csv", 0)
covariance = load_csv("covariance_matrix.csv", 0)
frontier = load_csv("efficient_frontier.csv")


# =========================================================
# 4. DATA CLEANING HELPERS
# =========================================================

def clean_numeric_dataframe(df):

    if df.empty:
        return df

    result = df.copy()

    for col in result.columns:
        result[col] = pd.to_numeric(
            result[col],
            errors="coerce"
        )

    return result


def find_column(df, possible_names):

    if df.empty:
        return None

    lookup = {
        str(col).strip().lower().replace("_", " "): col
        for col in df.columns
    }

    for name in possible_names:

        key = name.lower().replace("_", " ")

        if key in lookup:
            return lookup[key]

    return None


def format_percent(value):

    if pd.isna(value):
        return "N/A"

    return f"{value * 100:.2f}%"


def format_price(value):

    if pd.isna(value):
        return "N/A"

    return f"${value:,.2f}"


def show_metric(label, value, note=""):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_section(title, description=None):

    st.markdown(
        f'<div class="section-title">{title}</div>',
        unsafe_allow_html=True
    )

    if description:
        st.caption(description)


def empty_message(message):

    st.info(message)


def show_math_explanation(title, concepts, axes, point_meaning, formula, interpretation):
    """Display the mathematical logic behind a visualization."""
    with st.expander(f"📐 Mathematical logic: {title}", expanded=False):
        st.markdown(f"**Mathematical concepts:** {concepts}")
        st.markdown(f"**Axes / dimensions:** {axes}")
        st.markdown(f"**What each point, cell, bar or slice represents:** {point_meaning}")
        st.markdown("**Formula used:**")
        st.latex(formula)
        st.markdown(f"**Interpretation:** {interpretation}")


@st.cache_data(ttl=3600, show_spinner=False)
def get_exchange_rates():
    """
    Rates are quoted as units of each currency per 1 USD.
    """
    response = requests.get(
        "https://open.er-api.com/v6/latest/USD",
        timeout=12
    )
    response.raise_for_status()
    payload = response.json()

    if payload.get("result") != "success" or not payload.get("rates"):
        raise ValueError("Exchange-rate service did not return valid rates.")

    return {
        "rates": payload["rates"],
        "updated": payload.get("time_last_update_utc", "Timestamp unavailable")
    }


def money(value, currency):
    if pd.isna(value):
        return "N/A"
    return f"{currency} {value:,.2f}"


# =========================================================
# 5. PREPARE DATA
# =========================================================

stock_summary = clean_numeric_dataframe(stock_summary)
comparison = clean_numeric_dataframe(comparison)
allocations = clean_numeric_dataframe(allocations)
cumulative_returns = clean_numeric_dataframe(cumulative_returns)
correlation = clean_numeric_dataframe(correlation)
covariance = clean_numeric_dataframe(covariance)
frontier = clean_numeric_dataframe(frontier)

if not quotes.empty:

    for col in quotes.columns:

        if col.lower() in [
            "price",
            "previous_close",
            "change",
            "percent_change"
        ]:
            quotes[col] = pd.to_numeric(
                quotes[col],
                errors="coerce"
            )


# =========================================================
# 6. SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 8px 0 22px 0;">
            <div style="font-size:27px;font-weight:800;color:#8DBBFF;">
                ◈ OptiFolio
            </div>
            <div style="font-size:11px;color:#8297B7;">
                PORTFOLIO INTELLIGENCE
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Executive Overview",
            "Asset Risk Analysis",
            "Portfolio Setup",
            "Optimization Results",
            "Investment & Profit Planner"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    st.markdown("**MARKET UNIVERSE**")
    st.caption("US Equity Market")

    ticker_col = find_column(quotes, ["symbol", "ticker"])
    available_symbols = (
        quotes[ticker_col].dropna().astype(str).tolist()
        if ticker_col and not quotes.empty else
        stock_summary.index.astype(str).tolist()
        if not stock_summary.empty else []
    )

    if available_symbols:
        selected_stocks = st.multiselect(
            "Choose stocks to view details",
            options=available_symbols,
            default=available_symbols,
            max_selections=len(available_symbols),
            help="All five stocks are shown by default. Deselect any stocks you do not want to inspect."
        )
        st.caption(f"{len(selected_stocks)} of {len(available_symbols)} stocks selected")
    else:
        selected_stocks = []
        st.caption("Stock list is unavailable. Check the project data files.")

    st.markdown("---")

    st.caption("OptiFolio | Mathematical Analysis")


# =========================================================
# 7. HEADER
# =========================================================

st.markdown(
    """
    <div class="app-header">
        <div class="brand-kicker">OPTIFOLIO / PORTFOLIO INTELLIGENCE</div>
        <div class="main-title">OptiFolio — Portfolio Intelligence Dashboard</div>
        <div class="subtitle">
            Analyze market performance, understand asset risk,
            and explore optimized investment portfolios.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

now = datetime.now(ZoneInfo("Asia/Karachi"))

st.caption(
    f"Dashboard accessed: {now.strftime('%d %b %Y, %I:%M %p')} PKT"
)

st.markdown("---")


# =========================================================
# 8. EXECUTIVE OVERVIEW
# =========================================================

if page == "Executive Overview":

    st.subheader("Executive Overview")

    st.caption(
        "A consolidated view of portfolio performance and market data."
    )

    # Portfolio comparison metrics

    if not comparison.empty:

        sharpe_col = find_column(
            comparison,
            ["Sharpe Ratio", "sharpe_ratio"]
        )

        return_col = find_column(
            comparison,
            ["Expected Return", "expected_return", "Annual Return"]
        )

        volatility_col = find_column(
            comparison,
            ["Volatility", "annual_volatility"]
        )

        best_portfolio = None

        if sharpe_col:

            valid = comparison[sharpe_col].dropna()

            if not valid.empty:
                best_portfolio = valid.idxmax()

        best_return = (
            comparison[return_col].max()
            if return_col else np.nan
        )

        lowest_risk = (
            comparison[volatility_col].min()
            if volatility_col else np.nan
        )

        best_sharpe = (
            comparison[sharpe_col].max()
            if sharpe_col else np.nan
        )

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            show_metric(
                "BEST SHARPE RATIO",
                f"{best_sharpe:.3f}" if pd.notna(best_sharpe) else "N/A",
                str(best_portfolio or "Not available")
            )

        with c2:
            show_metric(
                "HIGHEST EXPECTED RETURN",
                format_percent(best_return),
                "Across compared portfolios"
            )

        with c3:
            show_metric(
                "LOWEST VOLATILITY",
                format_percent(lowest_risk),
                "Minimum risk portfolio"
            )

        with c4:
            show_metric(
                "ASSETS ANALYZED",
                str(len(stock_summary)),
                "Selected stocks"
            )

    else:

        empty_message(
            "Portfolio comparison data not found. "
            "Run portfolio.py first."
        )

    st.markdown("---")

    # Latest quotes

    show_section(
        "Market Snapshot",
        "Latest available quotes stored in the project data."
    )

    if not quotes.empty:

        ticker_col = find_column(quotes, ["symbol", "ticker"])
        price_col = find_column(quotes, ["price", "close"])
        change_col = find_column(quotes, ["change"])
        percent_col = find_column(
            quotes,
            ["percent_change", "percent change"]
        )

        if ticker_col and price_col:

            columns = st.columns(min(len(quotes), 5))

            for i, (_, row) in enumerate(quotes.iterrows()):

                with columns[i % len(columns)]:

                    symbol = row[ticker_col]
                    price = row[price_col]

                    change = (
                        row[change_col]
                        if change_col else np.nan
                    )

                    percent = (
                        row[percent_col]
                        if percent_col else np.nan
                    )

                    change_text = (
                        f"{percent:+.2f}%"
                        if pd.notna(percent) else "N/A"
                    )

                    color = (
                        "#059669"
                        if pd.notna(change) and change >= 0
                        else "#DC2626"
                    )

                    st.markdown(
                        f"""
                        <div class="info-card">
                            <div class="stock-symbol">{symbol}</div>
                            <div class="stock-price">
                                {format_price(price)}
                            </div>
                            <div style="color:{color};font-size:13px;font-weight:600;">
                                {change_text}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        else:

            st.dataframe(quotes, use_container_width=True)

    else:

        empty_message("Latest quote data is not available.")

    st.markdown("---")

    # Historical performance

    show_section(
        "Historical Portfolio Performance",
        "Growth of $1 invested in each selected stock."
    )

    if not cumulative_returns.empty:

        chart_data = cumulative_returns.copy()

        chart_data.index = pd.to_datetime(
            chart_data.index,
            errors="coerce"
        )

        chart_data = chart_data.sort_index()

        fig = px.line(
            chart_data,
            x=chart_data.index,
            y=chart_data.columns,
            labels={
                "x": "Date",
                "value": "Growth of Investment",
                "variable": "Stock"
            },
            color_discrete_sequence=[
                "#2563EB",
                "#0D9488",
                "#7C3AED",
                "#EA580C",
                "#0891B2"
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
            height=430,
            margin=dict(l=10, r=10, t=25, b=10),
            legend_title="Assets",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
    else:

        empty_message("Historical performance data not found.")

    st.markdown("---")

    # Portfolio comparison

    show_section("Portfolio Comparison")

    if not comparison.empty:

        st.dataframe(
            comparison.style.format("{:.4f}"),
            use_container_width=True
        )

    else:

        empty_message("Portfolio comparison is unavailable.")


# =========================================================
# 9. ASSET RISK ANALYSIS
# =========================================================

elif page == "Asset Risk Analysis":

    st.subheader("Asset Risk & Co-Movement Analysis")

    st.caption(
        "Explore individual stock returns, volatility, "
        "correlation and covariance."
    )

    # Selected stock details (interactive sidebar selection)
    show_section(
        "Your Selected Stocks",
        "All five stocks are shown by default. Use the left sidebar to choose any subset and inspect their market quote and historical risk/return metrics."
    )

    if not selected_stocks:
        st.info("Select one or two stocks from the left sidebar to view their details.")
    else:
        detail_columns = st.columns(len(selected_stocks))

        quote_symbol_col = find_column(quotes, ["symbol", "ticker"])
        quote_price_col = find_column(quotes, ["price", "close"])
        quote_previous_col = find_column(quotes, ["previous_close", "previous close"])
        quote_change_col = find_column(quotes, ["change"])
        quote_percent_col = find_column(quotes, ["percent_change", "percent change"])

        for i, symbol in enumerate(selected_stocks):
            with detail_columns[i]:
                st.markdown(f"### {symbol}")

                quote_row = pd.Series(dtype=object)
                if not quotes.empty and quote_symbol_col:
                    matches = quotes[
                        quotes[quote_symbol_col].astype(str).str.upper() == symbol.upper()
                    ]
                    if not matches.empty:
                        quote_row = matches.iloc[0]

                summary_row = (
                    stock_summary.loc[symbol]
                    if not stock_summary.empty and symbol in stock_summary.index
                    else pd.Series(dtype=float)
                )

                price_value = quote_row.get(quote_price_col, np.nan) if quote_price_col else np.nan
                previous_value = quote_row.get(quote_previous_col, np.nan) if quote_previous_col else np.nan
                change_value = quote_row.get(quote_change_col, np.nan) if quote_change_col else np.nan
                percent_value = quote_row.get(quote_percent_col, np.nan) if quote_percent_col else np.nan

                price_text = format_price(price_value)
                daily_change_text = (
                    f"{percent_value:+.2f}%"
                    if pd.notna(percent_value) else "N/A"
                )
                absolute_change_text = (
                    f"Price change: {change_value:+.2f}"
                    if pd.notna(change_value) else "Price change unavailable"
                )

                st.markdown(
                    f"""
                    <div class="stock-quote-card">
                        <div class="stock-quote-label">LATEST AVAILABLE PRICE</div>
                        <div class="stock-quote-value">{price_text}</div>
                        <div class="stock-quote-change">{absolute_change_text}</div>
                        <div class="stock-quote-divider"></div>
                        <div class="stock-quote-label">DAILY CHANGE</div>
                        <div class="stock-quote-value">{daily_change_text}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                metric_rows = []
                for label, candidates in [
                    ("Annual Return", ["Annual Return", "annual_return"]),
                    ("CAGR", ["CAGR", "cagr"]),
                    ("Annual Volatility", ["Annual Volatility", "annual_volatility"]),
                    ("Return to Volatility", ["Return to Volatility", "return_to_volatility"])
                ]:
                    col_name = find_column(stock_summary, candidates)
                    value = summary_row.get(col_name, np.nan) if col_name else np.nan
                    metric_rows.append({
                        "Metric": label,
                        "Value": format_percent(value) if label != "Return to Volatility" else (f"{value:.4f}" if pd.notna(value) else "N/A")
                    })

                st.dataframe(
                    pd.DataFrame(metric_rows),
                    use_container_width=True,
                    hide_index=True
                )

    if selected_stocks and not cumulative_returns.empty:
        st.markdown("**Historical performance — selected stocks**")
        selected_columns = [
            col for col in cumulative_returns.columns
            if str(col) in selected_stocks
        ]
        if selected_columns:
            selected_history = cumulative_returns[selected_columns].copy()
            selected_history.index = pd.to_datetime(selected_history.index, errors="coerce")
            selected_history = selected_history.sort_index()
            selected_fig = px.line(
                selected_history,
                x=selected_history.index,
                y=selected_history.columns,
                labels={"x": "Date", "value": "Growth of Investment", "variable": "Stock"},
                color_discrete_sequence=["#3B82F6", "#14B8A6"]
            )
            selected_fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#DCE7F8", family="Inter"),
                height=330,
                margin=dict(l=10, r=10, t=25, b=10),
                hovermode="x unified"
            )
            st.plotly_chart(selected_fig, use_container_width=True)
    st.markdown("---")

    # Stock summary

    show_section(
        "Individual Asset Performance",
        "Annualized return, CAGR and annualized volatility."
    )

    if not stock_summary.empty:

        st.dataframe(
            stock_summary.style.format("{:.4f}"),
            use_container_width=True
        )

    else:

        empty_message("Stock summary not found.")

    st.markdown("---")

    # Risk and return scatter

    show_section("Risk vs Return")

    if not stock_summary.empty:

        return_col = find_column(
            stock_summary,
            ["Annual Return", "annual_return"]
        )

        risk_col = find_column(
            stock_summary,
            ["Annual Volatility", "annual_volatility"]
        )

        if return_col and risk_col:

            plot_df = stock_summary.reset_index()

            plot_df.rename(
                columns={plot_df.columns[0]: "Stock"},
                inplace=True
            )

            fig = px.scatter(
                plot_df,
                x=risk_col,
                y=return_col,
                text="Stock",
                color="Stock",
                size_max=18,
                labels={
                    risk_col: "Annualized Volatility",
                    return_col: "Annualized Return"
                }
            )

            fig.update_traces(
                marker=dict(size=15),
                textposition="top center"
            )

            fig.update_layout(
                template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
                height=400,
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
        else:

            empty_message("Return or volatility column not found.")

    st.markdown("---")

    # Correlation matrix

    show_section(
        "Correlation Matrix",
        "Measures the strength and direction of relationships "
        "between asset returns."
    )

    if not correlation.empty:

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
            height=470
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
    else:

        empty_message("Correlation matrix not found.")

    st.markdown("---")

    # Covariance matrix

    show_section(
        "Covariance Matrix",
        "Shows how asset returns move together in absolute terms."
    )

    if not covariance.empty:

        fig = px.imshow(
            covariance,
            text_auto=".4f",
            color_continuous_scale="Blues",
            aspect="auto"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
            height=470
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )
    else:

        empty_message("Covariance matrix not found.")

    st.markdown("---")

    # Mathematical explanation

    show_section("Mathematical Foundations")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Expected Portfolio Return**")

        st.latex(
            r"E(R_p)=\sum_{i=1}^{n}w_iE(R_i)"
        )

        st.markdown("**Portfolio Variance**")

        st.latex(
            r"\sigma_p^2=w^T\Sigma w"
        )

    with col2:

        st.markdown("**Portfolio Volatility**")

        st.latex(
            r"\sigma_p=\sqrt{w^T\Sigma w}"
        )

        st.markdown("**Correlation**")

        st.latex(
            r"\rho_{ij}=\frac{Cov(R_i,R_j)}{\sigma_i\sigma_j}"
        )


# =========================================================
# 10. PORTFOLIO SETUP
# =========================================================

elif page == "Portfolio Setup":

    st.subheader("Data Ingestion & Portfolio Setup")

    st.caption(
        "Review the selected investment universe and "
        "the historical data used for analysis."
    )

    # Selected assets

    show_section("Selected Investment Universe")

    if not stock_summary.empty:

        assets = stock_summary.index.astype(str).tolist()

        columns = st.columns(min(len(assets), 5))

        for i, asset in enumerate(assets):

            with columns[i % len(columns)]:

                st.markdown(
                    f"""
                    <div class="info-card">
                        <div class="stock-symbol">{asset}</div>
                        <div class="small-muted">Selected Asset</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    else:

        empty_message("Selected assets are unavailable.")

    st.markdown("---")

    # Quote data

    show_section("Latest Available Market Quotes")

    if not quotes.empty:

        st.dataframe(
            quotes,
            use_container_width=True,
            hide_index=True
        )

    else:

        empty_message("Quote data is unavailable.")

    st.markdown("---")

    # Historical data dates

    show_section("Historical Data Coverage")

    if not cumulative_returns.empty:

        dates = pd.to_datetime(
            cumulative_returns.index,
            errors="coerce"
        ).dropna()

        if len(dates) > 0:

            start_date = dates.min()
            end_date = dates.max()

            c1, c2, c3 = st.columns(3)

            with c1:
                show_metric(
                    "START DATE",
                    start_date.strftime("%d %b %Y"),
                    "Common historical period"
                )

            with c2:
                show_metric(
                    "END DATE",
                    end_date.strftime("%d %b %Y"),
                    "Latest historical observation"
                )

            with c3:
                show_metric(
                    "OBSERVATIONS",
                    f"{len(dates):,}",
                    "Common date observations"
                )

    else:

        empty_message("Historical date information unavailable.")

    st.markdown("---")

    # Data methodology

    show_section("Data & Methodology")

    st.markdown("""
    <div class="info-card">
        <b>Historical Market Data</b>
        <p class="small-muted">
        Daily stock price history is used to calculate returns,
        volatility, correlation and covariance.
        </p>
    </div>

    <div class="info-card">
        <b>Market Quote Data</b>
        <p class="small-muted">
        Latest available quote information is displayed separately
        from historical portfolio calculations.
        </p>
    </div>

    <div class="info-card">
        <b>Portfolio Constraints</b>
        <p class="small-muted">
        The optimization uses long-only allocations, with portfolio
        weights constrained between 0 and 1 and total weights equal to 1.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 11. OPTIMIZATION RESULTS
# =========================================================

elif page == "Optimization Results":

    st.subheader("Mean-Variance Portfolio Optimization")

    st.caption(
        "Compare portfolio strategies and explore the efficient frontier."
    )

    # Portfolio comparison

    show_section(
        "Strategy Comparison",
        "Comparison of equal-weight, minimum-volatility "
        "and maximum-Sharpe portfolios."
    )

    if not comparison.empty:

        st.dataframe(
            comparison.style.format("{:.4f}"),
            use_container_width=True
        )

        return_col = find_column(
            comparison,
            ["Expected Return", "expected_return"]
        )

        volatility_col = find_column(
            comparison,
            ["Volatility", "annual_volatility"]
        )

        sharpe_col = find_column(
            comparison,
            ["Sharpe Ratio", "sharpe_ratio"]
        )

        if return_col and volatility_col:

            chart_df = comparison.reset_index()

            chart_df.rename(
                columns={chart_df.columns[0]: "Strategy"},
                inplace=True
            )

            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    name="Expected Return",
                    x=chart_df["Strategy"],
                    y=chart_df[return_col],
                    marker_color="#2563EB"
                )
            )

            fig.add_trace(
                go.Bar(
                    name="Volatility",
                    x=chart_df["Strategy"],
                    y=chart_df[volatility_col],
                    marker_color="#0D9488"
                )
            )

            fig.update_layout(
                barmode="group",
                template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
                height=400,
                yaxis_title="Annualized Value"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
    else:

        empty_message("Portfolio comparison data not found.")

    st.markdown("---")

    # Allocation

    show_section(
        "Portfolio Asset Allocation",
        "Percentage allocation of each stock in each strategy."
    )

    if not allocations.empty:

        st.dataframe(
            allocations.style.format("{:.2f}%"),
            use_container_width=True
        )

        strategy = st.selectbox(
            "Select portfolio strategy",
            allocations.columns.tolist()
        )

        selected_allocation = allocations[strategy].dropna()

        if not selected_allocation.empty:

            fig = px.pie(
                names=selected_allocation.index,
                values=selected_allocation.values,
                hole=0.55,
                title=f"{strategy} Allocation",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_layout(
                template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
                height=430
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
    else:

        empty_message("Portfolio allocation data not found.")

    st.markdown("---")

    # Efficient frontier

    show_section(
        "Efficient Frontier",
        "Risk-return combinations generated by the optimizer."
    )

    if not frontier.empty:

        numeric_frontier = frontier.select_dtypes(
            include=np.number
        )

        if numeric_frontier.shape[1] >= 2:

            return_col = find_column(
                frontier,
                [
                    "Return",
                    "Expected Return",
                    "Portfolio Return",
                    "expected_return"
                ]
            )

            risk_col = find_column(
                frontier,
                [
                    "Volatility",
                    "Risk",
                    "Portfolio Volatility",
                    "portfolio_volatility"
                ]
            )

            if return_col is None:
                return_col = numeric_frontier.columns[0]

            if risk_col is None:
                risk_col = next(
                    (
                        col for col in numeric_frontier.columns
                        if col != return_col
                    ),
                    None
                )

            if risk_col:

                fig = px.scatter(
                    frontier,
                    x=risk_col,
                    y=return_col,
                    labels={
                        risk_col: "Portfolio Volatility",
                        return_col: "Expected Portfolio Return"
                    },
                    color=return_col,
                    color_continuous_scale="Blues"
                )

                fig.update_traces(
                    marker=dict(size=9)
                )

                fig.update_layout(
                    template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#DCE7F8", family="Inter"),
                    height=460
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )
            else:

                st.dataframe(frontier)

        else:

            st.dataframe(frontier)

    else:

        empty_message("Efficient frontier data not found.")

    st.markdown("---")

    # Formulas

    show_section("Optimization Mathematics")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Maximum Sharpe Ratio**")

        st.latex(
            r"\max_w\frac{E(R_p)-R_f}{\sigma_p}"
        )

        st.markdown("**Minimum Volatility**")

        st.latex(
            r"\min_w\sqrt{w^T\Sigma w}"
        )

    with col2:

        st.markdown("**Weight Constraint**")

        st.latex(
            r"\sum_{i=1}^{n}w_i=1"
        )

        st.markdown("**Long-only Constraint**")

        st.latex(
            r"0\leq w_i\leq 1"
        )

    st.caption(
        "Note: Optimization results are based on historical estimates "
        "and the assumptions used in the underlying Python model. "
        "They are not guaranteed future returns or investment advice."
    )


# =========================================================
# 12. INVESTMENT & PROFIT PLANNER
# =========================================================

elif page == "Investment & Profit Planner":

    st.markdown(
        """
        <div class="page-hero">
            <div class="eyebrow">INVESTOR WORKSPACE</div>
            <div class="hero-title">Turn your investment budget<br>into a strategy.</div>
            <div class="hero-subtitle">
                Build an allocation plan, estimate fractional shares and explore
                potential one-year outcomes using OptiFolio's portfolio models.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info(
        "Planning estimates only — historical returns and scenario assumptions "
        "do not guarantee future performance. Prices are based on the latest "
        "available quote snapshot stored in the project."
    )

    # Currency rates: API returns units of selected currency per 1 USD.
    fx_data = None
    fx_error = None
    with st.spinner("Preparing currency options..."):
        try:
            fx_data = get_exchange_rates()
        except Exception as exc:
            fx_error = str(exc)

    if fx_data:
        fx_rates = fx_data["rates"]
        supported_currencies = sorted(
            currency for currency, rate in fx_rates.items()
            if isinstance(rate, (int, float)) and rate > 0
        )
        st.caption(
            f"Exchange-rate reference: {fx_data['updated']} · "
            "Rates are cached for approximately one hour."
        )
    else:
        fx_rates = {"USD": 1.0}
        supported_currencies = ["USD"]
        st.warning("Currency service unavailable; USD is available as a fallback.")

    if comparison.empty or allocations.empty:
        st.error("Portfolio comparison or allocation data is missing. Run portfolio.py first.")
    else:
        return_col = find_column(
            comparison, ["Expected Return", "expected_return", "Annual Return"]
        )
        volatility_col = find_column(
            comparison, ["Volatility", "annual_volatility", "Annual Volatility"]
        )
        price_col = find_column(quotes, ["price", "close"])
        symbol_col = find_column(quotes, ["symbol", "ticker"])

        comparison_names = comparison.index.astype(str).tolist()
        strategies = [
            str(name) for name in allocations.columns
            if str(name) in comparison_names
        ] or [str(name) for name in allocations.columns]

        st.markdown("### 01 / Define your investment")
        with st.container(border=True):
            input_a, input_b, input_c = st.columns([1.25, 1, 1.15])
            with input_a:
                budget = st.number_input(
                    "How much do you want to invest?",
                    min_value=0.01,
                    value=10000.0,
                    step=500.0,
                    format="%.2f",
                    help="Enter your total investment budget."
                )
            with input_b:
                currency = st.selectbox(
                    "Investment currency",
                    supported_currencies,
                    index=supported_currencies.index("USD")
                    if "USD" in supported_currencies else 0
                )
            with input_c:
                strategy = st.selectbox(
                    "Choose portfolio strategy",
                    strategies,
                    index=strategies.index("Maximum Sharpe")
                    if "Maximum Sharpe" in strategies else 0
                )

            st.caption(
                "Your selected strategy determines how the investment budget "
                "is distributed across the five stocks."
            )

        fx_per_usd = float(fx_rates.get(currency, 1.0))
        budget_usd = float(budget) / fx_per_usd

        strategy_idx = next(
            (idx for idx in comparison.index if str(idx) == strategy), None
        )
        if strategy_idx is None:
            st.error("Selected strategy could not be matched to optimizer results.")
            st.stop()

        strategy_row = comparison.loc[strategy_idx]
        expected_return = (
            float(strategy_row[return_col])
            if return_col and pd.notna(strategy_row[return_col]) else np.nan
        )
        annual_volatility = (
            float(strategy_row[volatility_col])
            if volatility_col and pd.notna(strategy_row[volatility_col]) else np.nan
        )

        raw_weights = pd.to_numeric(
            allocations[strategy], errors="coerce"
        ).fillna(0).clip(lower=0)
        weight_total = float(raw_weights.sum())
        if weight_total <= 0:
            st.error("No valid allocation weights are available for this strategy.")
            st.stop()
        weights = raw_weights / weight_total

        price_lookup = {}
        if not quotes.empty and symbol_col and price_col:
            for _, row in quotes.iterrows():
                symbol_name = str(row[symbol_col]).upper()
                price_value = pd.to_numeric(row[price_col], errors="coerce")
                if pd.notna(price_value) and float(price_value) > 0:
                    price_lookup[symbol_name] = float(price_value)

        rows = []
        unavailable_prices = []
        for ticker, weight in weights.items():
            weight = float(weight)
            if weight <= 0:
                continue
            ticker = str(ticker)
            allocation_usd = budget_usd * weight
            stock_price = price_lookup.get(ticker.upper())
            shares = allocation_usd / stock_price if stock_price else np.nan
            if not stock_price:
                unavailable_prices.append(ticker)
            rows.append({
                "Stock": ticker,
                "Portfolio Weight": weight,
                "Investment": budget * weight,
                "USD Allocation": allocation_usd,
                "Latest Available Price (USD)": stock_price,
                "Estimated Fractional Shares": shares
            })

        allocation_df = pd.DataFrame(rows)

        st.markdown("### 02 / Your investment blueprint")
        k1, k2, k3 = st.columns(3)
        with k1:
            show_metric("TOTAL BUDGET", money(budget, currency), f"USD {budget_usd:,.2f} equivalent")
        with k2:
            show_metric("EXPECTED ANNUAL RETURN", format_percent(expected_return), strategy)
        with k3:
            show_metric("ANNUALIZED RISK", format_percent(annual_volatility), "Historical volatility")

        if not allocation_df.empty:
            table = allocation_df.copy()
            table["Portfolio Weight"] = table["Portfolio Weight"].map(lambda x: f"{x:.2%}")
            table["Investment"] = table["Investment"].map(lambda x: money(x, currency))
            table["USD Allocation"] = table["USD Allocation"].map(lambda x: money(x, "USD"))
            table["Latest Available Price (USD)"] = table[
                "Latest Available Price (USD)"
            ].map(lambda x: money(x, "USD") if pd.notna(x) else "Unavailable")
            table["Estimated Fractional Shares"] = table[
                "Estimated Fractional Shares"
            ].map(lambda x: f"{x:,.6f}" if pd.notna(x) else "Unavailable")

            st.dataframe(table, use_container_width=True, hide_index=True)

            if unavailable_prices:
                st.warning(
                    "No stored quote was found for: " + ", ".join(unavailable_prices)
                    + ". Share quantities are unavailable for these stocks."
                )

            st.caption(
                "Share quantities are estimates based on stored USD quote snapshots. "
                "Broker fractional-share support, order minimums, fees, taxes and "
                "slippage may change the actual purchase."
            )

            with st.expander("How is the share quantity calculated?"):
                st.latex(r"Allocation_i = Investment\ Budget \times Weight_i")
                st.latex(r"Fractional\ Shares_i = \frac{Allocation_i}{Latest\ Price_i}")
                st.write(
                    "OptiFolio converts the selected-currency budget into USD, "
                    "applies the optimizer's portfolio weights, then divides each "
                    "stock's USD allocation by its latest available USD price."
                )

        st.markdown("### 03 / Explore your profit outlook")
        if pd.isna(expected_return) or pd.isna(annual_volatility):
            st.warning("Expected return or volatility is missing; profit estimates cannot be calculated.")
        else:
            # Method 1: historical expected-return estimate.
            historical_profit_usd = budget_usd * expected_return
            historical_ending_usd = budget_usd + historical_profit_usd

            # Method 2: volatility-based illustrative scenarios.
            scenario_definitions = [
                ("Conservative", expected_return - annual_volatility),
                ("Base case", expected_return),
                ("Optimistic", expected_return + annual_volatility)
            ]
            scenario_rows = []
            for label, assumed_return in scenario_definitions:
                profit = budget_usd * assumed_return * fx_per_usd
                ending = budget_usd * (1 + assumed_return) * fx_per_usd
                scenario_rows.append({
                    "Scenario": label,
                    "Assumed Return": assumed_return,
                    "Estimated Profit": profit,
                    "Estimated Ending Value": ending
                })
            scenario_df = pd.DataFrame(scenario_rows)

            # Main result hero.
            st.markdown(
                f"""
                <div class="profit-hero">
                    <div class="eyebrow">HISTORICAL EXPECTED-PROFIT ESTIMATE · 1 YEAR</div>
                    <div class="profit-value">{money(historical_profit_usd * fx_per_usd, currency)}</div>
                    <div class="profit-description">
                        Estimated profit using the selected portfolio's historical
                        annualized expected return of {expected_return:.2%}.
                    </div>
                    <div class="profit-footer">
                        <span>Starting budget<br><b>{money(budget, currency)}</b></span>
                        <span>Estimated ending value<br><b>{money(historical_ending_usd * fx_per_usd, currency)}</b></span>
                        <span>Strategy<br><b>{strategy}</b></span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown("#### Scenario analysis")
            st.caption(
                "A second method shifts the expected annual return by one annualized "
                "volatility to illustrate a lower, base and higher outcome."
            )

            scols = st.columns(3)
            for col, (_, scenario) in zip(scols, scenario_df.iterrows()):
                return_value = float(scenario["Assumed Return"])
                profit_value = float(scenario["Estimated Profit"])
                with col:
                    with st.container(border=True):
                        st.markdown(f"**{scenario['Scenario']}**")
                        st.metric(
                            "Estimated profit",
                            money(profit_value, currency),
                            delta=f"{return_value:.2%} assumed return"
                        )
                        st.caption(
                            f"Ending value: {money(float(scenario['Estimated Ending Value']), currency)}"
                        )

            chart = go.Figure()
            chart.add_trace(go.Bar(
                x=scenario_df["Scenario"],
                y=scenario_df["Estimated Ending Value"],
                name="Estimated ending value",
                marker_color=["#D6A34A", "#14B8A6", "#3B82F6"],
                text=[money(v, currency) for v in scenario_df["Estimated Ending Value"]],
                textposition="outside"
            ))
            chart.add_hline(
                y=budget,
                line_dash="dot",
                line_color="#94A3B8",
                annotation_text="Initial budget",
                annotation_position="bottom right"
            )
            chart.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#DCE7F8", family="Inter"),
                height=390,
                yaxis_title=f"Estimated ending value ({currency})",
                xaxis_title="Illustrative market scenario",
                margin=dict(l=12, r=12, t=35, b=12),
                showlegend=False
            )
            st.plotly_chart(chart, use_container_width=True)

            with st.expander("Understand the two estimation methods"):
                st.markdown("**Method 1 — Historical expected-return estimate**")
                st.latex(r"Expected\ Profit = Investment \times Expected\ Return")
                st.markdown(
                    "Uses the selected strategy's annualized expected return "
                    "calculated from historical stock returns."
                )
                st.markdown("**Method 2 — Volatility-based scenarios**")
                st.latex(
                    r"r_{low}=\mu_p-\sigma_p,\quad r_{base}=\mu_p,\quad r_{high}=\mu_p+\sigma_p"
                )
                st.latex(r"Scenario\ Profit = Investment \times Scenario\ Return")
                st.markdown(
                    "These are illustrative one-volatility-step scenarios, not "
                    "confidence intervals or guaranteed best/worst outcomes."
                )

        st.caption(
            "All estimates exclude transaction costs, taxes, slippage and dividends "
            "unless reflected in the underlying adjusted historical data. "
            "A negative estimated profit is possible."
        )



# =========================================================
# 13. FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center;padding:10px;color:#8297B7;font-size:11px;">
        <b style="color:#8DBBFF;">OptiFolio</b>
        &nbsp; | &nbsp;
        Portfolio Intelligence & Optimization
        <br>
        Mathematical Analysis for Finance
    </div>
    """,
    unsafe_allow_html=True
)

