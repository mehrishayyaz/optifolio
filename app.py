
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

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
# 2. LIGHT THEME CSS
# =========================================================

st.markdown("""
<style>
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
            "Optimization Results"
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
            r"E(R_p)=\\sum_{i=1}^{n}w_iE(R_i)"
        )

        st.markdown("**Portfolio Variance**")

        st.latex(
            r"\\sigma_p^2=w^T\\Sigma w"
        )

    with col2:

        st.markdown("**Portfolio Volatility**")

        st.latex(
            r"\\sigma_p=\\sqrt{w^T\\Sigma w}"
        )

        st.markdown("**Correlation**")

        st.latex(
            r"\\rho_{ij}=\\frac{Cov(R_i,R_j)}{\\sigma_i\\sigma_j}"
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
            r"\\max_w\\frac{E(R_p)-R_f}{\\sigma_p}"
        )

        st.markdown("**Minimum Volatility**")

        st.latex(
            r"\\min_w\\sqrt{w^T\\Sigma w}"
        )

    with col2:

        st.markdown("**Weight Constraint**")

        st.latex(
            r"\\sum_{i=1}^{n}w_i=1"
        )

        st.markdown("**Long-only Constraint**")

        st.latex(
            r"0\\leq w_i\\leq 1"
        )

    st.caption(
        "Note: Optimization results are based on historical estimates "
        "and the assumptions used in the underlying Python model. "
        "They are not guaranteed future returns or investment advice."
    )


# =========================================================
# 12. FOOTER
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

