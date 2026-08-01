import pandas as pd

df = pd.read_excel("monthly_data.xlsx")

# Date
df["Month"] = pd.to_datetime(df["Month"])

# Returns
df["Gold_Return"] = df["Gold"].pct_change()

df["BTC_Return"] = df["BTC"].pct_change()

df["SP500_Return"] = df["SP500"].pct_change()

print(
    df[
        [
            "Month",
            "Gold_Return",
            "BTC_Return",
            "SP500_Return"
        ]
    ].head(10)
)
# Portfolio Weights

gold_weight = 0.33
btc_weight = 0.33
sp500_weight = 0.34

df["Portfolio_Return"] = (
    df["Gold_Return"] * gold_weight
    +
    df["BTC_Return"] * btc_weight
    +
    df["SP500_Return"] * sp500_weight
)

print(
    df[
        [
            "Month",
            "Portfolio_Return"
        ]
    ].head(10)
)
df["Portfolio_Value"] = (
    1 + df["Portfolio_Return"]
).cumprod()

print(
    df[
        [
            "Month",
            "Portfolio_Value"
        ]
    ].tail()
)
# Running Peak

df["Peak"] = df["Portfolio_Value"].cummax()

# Drawdown

df["Drawdown"] = (
    df["Portfolio_Value"]
    - df["Peak"]
) / df["Peak"]

print(
    df[
        [
            "Month",
            "Portfolio_Value",
            "Peak",
            "Drawdown"
        ]
    ].tail(20)
)

print(
    "\nMaximum Drawdown:",
    df["Drawdown"].min()
)
import numpy as np

volatility = (
    df["Portfolio_Return"]
    .std()
    * np.sqrt(12)
)

max_drawdown = df["Drawdown"].min()

var95 = (
    df["Portfolio_Return"]
    .quantile(0.05)
)

cvar95 = (
    df[
        df["Portfolio_Return"] <= var95
    ]["Portfolio_Return"]
    .mean()
)

print("\nVolatility:", volatility)

print("\nMax Drawdown:", max_drawdown)

print("\nVaR 95%:", var95)

print("\nCVaR 95%:", cvar95)
import plotly.express as px

fig = px.area(
    df,
    x="Month",
    y="Drawdown",
    title="Portfolio Drawdown Timeline"
)

fig.show()
import plotly.graph_objects as go

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=df["Month"],
        y=df["Drawdown"]*100,
        fill="tozeroy",
        mode="lines",
        name="Drawdown"
    )
)

fig.update_layout(
    title="Portfolio Drawdown Timeline",
    template="plotly_dark",
    xaxis_title="Date",
    yaxis_title="Drawdown (%)",
    height=600
)

fig.show()
print("Volatility:", round(volatility*100,2))
print("Max Drawdown:", round(max_drawdown*100,2))
print("VaR95:", round(var95*100,2))
print("CVaR95:", round(cvar95*100,2))
def calculate_metrics(series):

    vol = series.std() * np.sqrt(12)

    var95 = series.quantile(0.05)

    cvar95 = series[
        series <= var95
    ].mean()

    cumulative = (1 + series).cumprod()

    peak = cumulative.cummax()

    drawdown = (
        cumulative - peak
    ) / peak

    max_dd = drawdown.min()

    return [
        round(vol*100,2),
        round(var95*100,2),
        round(cvar95*100,2),
        round(max_dd*100,2)
    ]
risk_table = pd.DataFrame({

    "Metric":[
        "Volatility",
        "VaR 95%",
        "CVaR 95%",
        "Max Drawdown"
    ],

    "Portfolio":
        calculate_metrics(
            df["Portfolio_Return"]
        ),

    "Gold":
        calculate_metrics(
            df["Gold_Return"].dropna()
        ),

    "BTC":
        calculate_metrics(
            df["BTC_Return"].dropna()
        ),

    "SP500":
        calculate_metrics(
            df["SP500_Return"].dropna()
        )

})

print(risk_table)
import plotly.express as px

corr_df = df[
    [
        "Gold_Return",
        "BTC_Return",
        "SP500_Return",
        "Portfolio_Return"
    ]
].corr()

fig = px.imshow(
    corr_df,
    text_auto=True,
    color_continuous_scale="RdYlGn",
    title="Correlation Matrix"
)

fig.update_layout(
    template="plotly_dark",
    height=500
)

fig.show()
df["BTC_RollingVol"] = (
    df["BTC_Return"]
    .rolling(12)
    .std()
    * (12**0.5)
)

df["Gold_RollingVol"] = (
    df["Gold_Return"]
    .rolling(12)
    .std()
    * (12**0.5)
)

df["SP500_RollingVol"] = (
    df["SP500_Return"]
    .rolling(12)
    .std()
    * (12**0.5)
)
df["SP500_RollingVol"] = (
    df["SP500_Return"]
    .rolling(12)
    .std()
    * (12**0.5)
)

df["Gold_RollingVol"] = (
    df["Gold_Return"]
    .rolling(12)
    .std()
    * (12 ** 0.5)
    * 100
)

df["SP500_RollingVol"] = (
    df["SP500_Return"]
    .rolling(12)
    .std()
    * (12 ** 0.5)
    * 100
)

df["Portfolio_RollingVol"] = (
    df["Portfolio_Return"]
    .rolling(12)
    .std()
    * (12 ** 0.5)
    * 100
)
import plotly.graph_objects as go

fig = go.Figure()

fig.add_trace(
    go.Scatter(
        x=df["Month"],
        y=df["Portfolio_RollingVol"],
        name="Portfolio"
    )
)

fig.add_trace(
    go.Scatter(
        x=df["Month"],
        y=df["Gold_RollingVol"],
        name="Gold"
    )
)

fig.add_trace(
    go.Scatter(
        x=df["Month"],
        y=df["BTC_RollingVol"],
        name="Bitcoin"
    )
)

fig.add_trace(
    go.Scatter(
        x=df["Month"],
        y=df["SP500_RollingVol"],
        name="S&P500"
    )
)

fig.update_layout(
    title="Rolling 12-Month Volatility",
    template="plotly_dark",
    height=600
)

fig.show()
stress_tests = pd.DataFrame({

    "Scenario":[
        "Crypto Crash",
        "Inflation Shock",
        "Recession"
    ],

    "Gold Impact":[
        0.05,
        0.15,
        0.08
    ],

    "BTC Impact":[
        -0.40,
        0.05,
        -0.25
    ],

    "SP500 Impact":[
        -0.10,
        -0.08,
        -0.20
    ]
})
stress_tests["Portfolio Impact"] = (

    stress_tests["Gold Impact"] * 0.33 +

    stress_tests["BTC Impact"] * 0.33 +

    stress_tests["SP500 Impact"] * 0.34

) * 100

# تنسيق الأرقام
stress_tests = stress_tests.round(2)

print(stress_tests)

import plotly.graph_objects as go

fig = go.Figure(

    data=[

        go.Table(

            header=dict(

                values=list(stress_tests.columns),

                fill_color="darkblue",

                font=dict(color="white")

            ),

            cells=dict(

                values=[

                    stress_tests[c]

                    for c in stress_tests.columns

                ]

            )

        )

    ]

)

fig.update_layout(

    title="Stress Testing Scenarios",

    template="plotly_dark"

)

fig.show()
drawdown_periods = (
    df["Drawdown"] < 0
).astype(int)

recovery_months = []

count = 0

for value in drawdown_periods:

    if value == 1:
        count += 1

    elif count > 0:
        recovery_months.append(count)
        count = 0

if count > 0:
    recovery_months.append(count)

avg_recovery = round(
    sum(recovery_months) /
    len(recovery_months),
    1
)

print(
    "Average Recovery Time:",
    avg_recovery,
    "Months"
)
risk_summary = pd.DataFrame({

    "Category":[
        "Top Risk Findings",
        "Portfolio Resilience",
        "Capital Preservation",
        "Tail Risk Observation",
        "Risk Recommendation"
    ],

    "Summary":[

        f"Maximum Drawdown reached {round(max_drawdown*100,2)}%",

        f"Portfolio recovered within {avg_recovery} months on average",

        f"Gold reduced overall portfolio volatility",

        f"CVaR indicates expected extreme loss of {round(cvar95*100,2)}%",

        "Maintain Gold allocation and limit Bitcoin concentration"

    ]
})

print(risk_summary)
fig = go.Figure(

    data=[

        go.Table(

            header=dict(

                values=list(risk_summary.columns),

                fill_color="#151B2E",

                font=dict(color="white")

            ),

            cells=dict(

                values=[

                    risk_summary["Category"],
                    risk_summary["Summary"]

                ]

            )

        )

    ]

)

fig.update_layout(

    title="Chief Risk Officer Summary",
    template="plotly_dark",
    height=450

)

fig.show()
worst_months = (
    df[
        ["Month","Portfolio_Return"]
    ]
    .dropna()
    .sort_values(
        by="Portfolio_Return",
        ascending=True
    )
    .head(10)
)

worst_months["Return %"] = (
    worst_months["Portfolio_Return"] * 100
).round(2)

print(worst_months)
worst_months = worst_months.reset_index(
    drop=True
)

worst_months.index += 1

worst_months = worst_months.reset_index()

worst_months.rename(
    columns={"index":"Rank"},
    inplace=True
)
fig = go.Figure(

    data=[

        go.Table(

            header=dict(

                values=[
                    "Rank",
                    "Month",
                    "Return %"
                ],

                fill_color="#151B2E",

                font=dict(
                    color="white"
                )

            ),

            cells=dict(

                values=[

                    worst_months["Rank"],

                    worst_months["Month"],

                    worst_months["Return %"]

                ]

            )

        )

    ]

)

fig.update_layout(

    title="Worst Historical Periods (Top 10 Months)",

    template="plotly_dark",

    height=500

)

fig.show()
fig = go.Figure()

fig.add_trace(

    go.Bar(

        x=worst_months["Return %"],

        y=worst_months["Month"].dt.strftime("%b %Y"),

        orientation="h"

    )

)

fig.update_layout(

    title="Worst Historical Periods",

    template="plotly_dark",

    height=500

)

fig.show()
risk_score = (
    100
    - abs(max_drawdown*100)*0.5
    - volatility*0.3
    - abs(cvar95*100)*0.2
)

risk_score = round(risk_score,1)

print(risk_score)