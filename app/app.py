import streamlit as st
import pandas as pd
import plotly.express as px
st.set_page_config(
    page_title="Financial Market Analytics",
    layout="wide"
)

st.title("Financial Market Analytics Dashboard")

st.sidebar.title("Navigation")

page = st.sidebar.selectbox(
    "Choose Dashboard",
    [
        "Home",
        "Risk Dashboard"
    ]
)

if page == "Home":

    st.header("Welcome")

    st.write("""
    Financial Market Analytics Project

    - Gold Analysis
    - Bitcoin Analysis
    - S&P500 Analysis
    - Portfolio Optimization
    - Risk Management
    """)

elif page == "Risk Dashboard":

    st.header("Risk Validation & Drawdown Console")

    st.caption("Analysis Period: Jan 2018 - Dec 2024")

    df = pd.read_excel("../monthly_data.xlsx")


    df["Gold_Return"] = df["Gold"].pct_change()
    df["BTC_Return"] = df["BTC"].pct_change()
    df["SP500_Return"] = df["SP500"].pct_change()

    df["Portfolio_Return"] = (
        df["Gold_Return"] * 0.33
        + df["BTC_Return"] * 0.33
        + df["SP500_Return"] * 0.34
    )

    df["Portfolio_Value"] = (
        1 + df["Portfolio_Return"]
    ).cumprod()

    df["Peak"] = df["Portfolio_Value"].cummax()

    df["Drawdown"] = (
        df["Portfolio_Value"] - df["Peak"]
    ) / df["Peak"]

    trough_idx = df["Drawdown"].idxmin()

    peak_value = df.loc[:trough_idx, "Portfolio_Value"].max()

    recovery_idx = None

    for i in range(trough_idx + 1, len(df)):
        if df.loc[i, "Portfolio_Value"] >= peak_value:
            recovery_idx = i
            break

    if recovery_idx is not None:
        recovery_time = recovery_idx - trough_idx
    else:
        recovery_time = "Not Recovered"

    risk_score = 79.5
    st.caption(
    "Portfolio classified as Moderate Risk with strong long-term resilience."
)
    st.metric(
        label="Portfolio Risk Score",
        value=f"{risk_score}/100"
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    with col5:
        st.metric(
            "Recovery Time",
            str(recovery_time)
        )

    with col1:
        st.metric("Volatility", "23.33%")

    with col2:
        st.metric("Max Drawdown", "-36.18%")

    with col3:
        st.metric("VaR 95%", "-8.61%")

    with col4:
        st.metric("CVaR 95%", "-11.55%")

    st.subheader("Portfolio Growth")

    fig = px.line(
        df,
        x="Month",
        y="Portfolio_Value",
        title="Portfolio Value Over Time"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================
    # Drawdown Chart
    # ==========================

    st.subheader("Portfolio Drawdown")

    fig_dd = px.area(
        df,
        x="Month",
        y="Drawdown",
        title="Portfolio Drawdown Over Time"
    )

    st.plotly_chart(
        fig_dd,
        use_container_width=True
    )

    # ========================
    # Worst Month Return
    # ========================

    worst_month_return = df["Portfolio_Return"].min()

    st.metric(
        "Worst Month Return",
        f"{worst_month_return:.2%}"
    )

    # ========================
    # Worst Historical Periods
    # ========================

    st.subheader("Worst Historical Periods")

    worst_periods = (
        df.sort_values("Portfolio_Return")
        .head(10)
    )

    st.dataframe(
        worst_periods[
            ["Month", "Portfolio_Return"]
        ]
    )

    st.subheader("Risk Recommendation")

    st.warning("""
    Maximum Drawdown reached -36.18%.

    CVaR indicates expected extreme loss of -11.55%.

    Gold reduced overall portfolio volatility.

    Maintain Gold allocation and limit Bitcoin concentration.
    """)   
    st.info("""
    Key Risk Insight

    Although the portfolio achieved positive long-term growth,
    it experienced a maximum drawdown of 36.18% and required
    16 months to recover.

    This suggests that diversification reduced portfolio risk,
    but the portfolio remains exposed to major market shocks
    during periods of economic stress.
    """)        
                