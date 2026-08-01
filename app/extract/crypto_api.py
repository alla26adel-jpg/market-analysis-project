import requests
import pandas as pd


def fetch_crypto():

    coins = {
        "bitcoin": "BTC",
        "ethereum": "ETH"
    }

    all_data = []

    for coin_id, symbol in coins.items():

        print(f"Downloading {symbol} from CoinGecko...")

        url = (
            f"https://api.coingecko.com/api/v3/coins/"
            f"{coin_id}/market_chart"
        )

        params = {
            "vs_currency": "usd",
            "days": "max"
        }

        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        print("Status Code:", response.status_code)

        data = response.json()

        print("Response Sample:")
        print(data)

        if "prices" not in data:
            raise Exception(
                f"CoinGecko Error for {symbol}: {data}"
            )

        prices = data["prices"]

        df = pd.DataFrame(
            prices,
            columns=[
                "timestamp",
                "crypto_price"
            ]
        )

        df["date"] = pd.to_datetime(
            df["timestamp"],
            unit="ms"
        ).dt.date

        df["date"] = pd.to_datetime(
            df["date"]
        )

        df["symbol"] = symbol

        df = (
            df.groupby(
                "date",
                as_index=False
            )
            .last()
        )

        df = df[
            [
                "date",
                "crypto_price",
                "symbol"
            ]
        ]

        all_data.append(df)

    final_df = pd.concat(
        all_data,
        ignore_index=True
    )

    print("\nCRYPTO SAMPLE:")
    print(final_df.head())

    return final_df