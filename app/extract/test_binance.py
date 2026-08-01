import requests
import pandas as pd

url = "https://api.binance.com/api/v3/klines"

params = {
    "symbol": "ETHUSDT",
    "interval": "1d",
    "limit": 5
}

response = requests.get(url, params=params)

print(response.status_code)

data = response.json()

for row in data:
    print(row)