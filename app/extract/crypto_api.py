import yfinance as yf
import pandas as pd

def fetch_crypto():

    cryptos = [
        "BTC-USD",
        "ETH-USD",
        "BNB-USD",
        "SOL-USD",
        "XRP-USD",
        "ADA-USD",
        "DOGE-USD"
    ]

    all_data = []

    for coin in cryptos:

        print(f"Downloading {coin}...")

        df = yf.download(
            coin,
            start="2017-01-01",
            end="2025-01-01",
            progress=False
        )

        if df.empty:
            continue

        df = df.reset_index()

        df = df[["Date", "Close"]]

        df.columns = ["date", "crypto_price"]

        df["symbol"] = coin.replace("-USD", "")

        all_data.append(df)

    final_df = pd.concat(all_data, ignore_index=True)

    return final_df