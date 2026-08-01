from sqlalchemy import create_engine
import pandas as pd
import os
from dotenv import load_dotenv

# =========================================
# IMPORT APIs
# =========================================

from .extract.gold_api import fetch_gold
from .extract.crypto_api import fetch_crypto
from .extract.inflation_api import fetch_inflation
from .extract.market_api import fetch_market_data
from .extract.forex_api import fetch_forex


# =========================================
# LOAD ENV VARIABLES
# =========================================

load_dotenv()

connection_string = os.getenv("DB_CONNECTION_STRING")

assert connection_string, "DB_CONNECTION_STRING not found in .env!"


# =========================================
# EXTRACT DATA
# =========================================

print("Loading Gold Data...")
gold_df = fetch_gold()

print("Loading Crypto Data...")
crypto_df = fetch_crypto()

print("Loading Inflation Data...")
inflation_df = fetch_inflation()

print("Loading Stock Market Data...")
market_df = fetch_market_data()

print("Loading Forex Data...")
forex_df = fetch_forex()

# =========================================
# SHOW COLUMNS
# =========================================

print("\nMARKET COLUMNS:")
print(market_df.columns.tolist())

print("\nCRYPTO COLUMNS:")
print(crypto_df.columns.tolist())

print("\nCRYPTO SYMBOLS:")
print(crypto_df["symbol"].unique().tolist())

print("\nCRYPTO SAMPLE:")
print(crypto_df.head())
print("\nFOREX SAMPLE")
print(forex_df.head())
print("\nGOLD COLUMNS:")
print(gold_df.columns.tolist())

print("\nFOREX COLUMNS:")
print(forex_df.columns.tolist())

print("\nINFLATION COLUMNS:")
print(inflation_df.columns.tolist())


# =========================================
# VALIDATION
# =========================================

assert not gold_df.empty, "Gold data is empty!"
assert not crypto_df.empty, "Crypto data is empty!"
assert not inflation_df.empty, "Inflation data is empty!"
assert not market_df.empty, "Market data is empty!"
assert not forex_df.empty, "Forex data is empty!"


# =========================================
# DATE CONVERSION
# =========================================

gold_df["date"] = pd.to_datetime(gold_df["date"])
crypto_df["date"] = pd.to_datetime(crypto_df["date"])
inflation_df["date"] = pd.to_datetime(inflation_df["date"])
market_df["date"] = pd.to_datetime(market_df["date"])
forex_df["date"] = pd.to_datetime(forex_df["date"])

# =========================================
# PREPARE CRYPTO DATA (BTC + ETH ONLY)
# =========================================

crypto_daily = (
    crypto_df[
        crypto_df["symbol"].isin(["BTC", "ETH"])
    ]
    .pivot(
        index="date",
        columns="symbol",
        values="crypto_price"
    )
    .reset_index()
)

print("\nFIRST 20 ETH VALUES IN CRYPTO_DAILY:")
print(
    crypto_daily[
        ["date", "ETH"]
    ].head(20)
)

print("\nLAST ETH VALUES BEFORE 2017-11-09:")
print(
    crypto_daily[
        crypto_daily["date"] < "2017-11-09"
    ][["date", "ETH"]]
    .tail(20)
)

# =========================================
# MERGE DATA
# =========================================

final_df = (
    market_df
    .merge(gold_df, on="date", how="left")
    .merge(inflation_df, on="date", how="left")
    .merge(crypto_daily, on="date", how="left")
)

print("\nFINAL COLUMNS:")
print(final_df.columns.tolist())

print("\nCRYPTO COLUMNS CHECK:")
print(
    final_df[
        ["date", "BTC", "ETH"]
    ].head()
)
print("\nFINAL COLUMNS:")
print(final_df.columns.tolist())
print(
    final_df[
        final_df["ETH"].notna()
    ][
        ["date","ETH"]
    ].head(10)
)
gold_check = (
    final_df.groupby("date")["gold_price"]
    .nunique()
    .reset_index()
)

print(
    gold_check[
        gold_check["gold_price"] > 1
    ]
)
inflation_check = (
    final_df.groupby("date")["inflation_rate"]
    .nunique()
    .reset_index()
)

print(
    inflation_check[
        inflation_check["inflation_rate"] > 1
    ]
)
# =========================================
# SAVE RAW DATA
# =========================================
print("\nSaving RAW data...")

final_df.to_csv(
    "raw_market_data.csv",
    index=False
)

print("RAW data saved!")


# =========================================
# CLEANING
# =========================================

# Gold
final_df["gold_price"] = (
    final_df["gold_price"]
    .ffill()
    .bfill()
)

# Inflation
final_df["inflation_rate"] = (
    final_df["inflation_rate"]
    .ffill()
    .bfill()
)

# Crypto
final_df["BTC"] = final_df["BTC"].ffill()
final_df["ETH"] = final_df["ETH"].ffill()

# Remove duplicates
final_df.drop_duplicates(inplace=True)

# Sort data
final_df.sort_values(
    by=["symbol", "date"],
    inplace=True
)

# Reset index
final_df.reset_index(
    drop=True,
    inplace=True
)
# =========================================
# FIX PRICE LOGIC ISSUE
# =========================================

mask = final_df["low"] > final_df["open"]

final_df.loc[mask, "low"] = (
    final_df.loc[mask, ["open", "low"]]
    .min(axis=1)
)

print(
    "Rows fixed (low > open):",
    mask.sum()
)

# =========================================
# MACRO DATA CHECK
# =========================================

macro_cols = [
    "gold_price",
    "inflation_rate",
    "BTC",
    "ETH"
]

print("\nMACRO UNIQUENESS CHECK:")

print(
    final_df
    .groupby("date")[macro_cols]
    .nunique()
    .max()
)


# =========================================
# PRICE LOGIC CHECKS
# =========================================

print(
    (final_df["low"] > final_df["open"]).sum()
)

print(
    (final_df["high"] < final_df["low"]).sum()
)

# =========================================
# DATA VALIDATION
# =========================================

print("\nFINAL DATASET INFO:")
print(final_df.shape)

print("\nCOLUMNS:")
print(final_df.columns)

print("\nNULL VALUES:")
print(final_df.isnull().sum())

print("\nDUPLICATES:")
print(final_df.duplicated().sum())

print("\nDATA TYPES:")
print(final_df.dtypes)

print("\nDESCRIBE:")
print(final_df.describe())

print("\nDAILY RETURN STATS:")
print(final_df["daily_return"].describe())

print("\nINFO:")
print(final_df.info())

print("\nINFO:")
print(final_df.info())

print("\nSAMPLE:")
print(final_df.head())

# =========================================
# DATA QUALITY CHECK
# =========================================

print("\nROWS WITH VOLUME = 0:")

print(
    final_df[
        final_df["volume"] == 0
    ][["symbol", "date", "volume"]].head(50)
)

print(
    "\nTotal Rows With Volume = 0:",
    (final_df["volume"] == 0).sum()
)

print("\nSymbols With Volume = 0:")

print(
    final_df.loc[
        final_df["volume"] == 0,
        "symbol"
    ].unique()
)

print("\nROWS WHERE OPEN = HIGH = LOW = CLOSE:")

print(
    final_df[
        (final_df["open"] == final_df["high"])
        &
        (final_df["high"] == final_df["low"])
        &
        (final_df["low"] == final_df["close"])
    ][
        ["symbol", "date", "open", "high", "low", "close", "volume"]
    ].head(50)
)

print(
    "\nTotal Suspicious Rows:",
    len(
        final_df[
            (final_df["open"] == final_df["high"])
            &
            (final_df["high"] == final_df["low"])
            &
            (final_df["low"] == final_df["close"])
        ]
    )
)


# =========================================

# CONNECT TO SQL SERVER

# =========================================

print("\nConnecting to SQL Server...")

engine = create_engine(connection_string)

# =========================================

# SAVE CRYPTO DATA

# =========================================

crypto_df.to_sql(
"crypto_data",
con=engine,
if_exists="replace",
index=False
)

crypto_df.to_csv(
"crypto_data.csv",
index=False
)

print("Crypto data saved successfully!")

# =========================================

# SAVE FOREX DATA

# =========================================

forex_df.to_sql(
"forex_data",
con=engine,
if_exists="replace",
index=False
)

forex_df.to_csv(
"forex_data.csv",
index=False
)

print("Forex data saved successfully!")

print("Uploading data to SQL Server...")

# =========================================

# LOAD MAIN DATASET TO SQL SERVER

# =========================================

final_df.to_sql(
"market_data",
con=engine,
if_exists="replace",
index=False,
chunksize=5000
)

# =========================================

# EXPORT CLEAN CSV FILE

# =========================================

print("\nExporting CLEAN CSV file...")

final_df.to_csv(
"market_data.csv",
index=False
)

print("CLEAN CSV file exported successfully!")

# =========================================

# FINISHED

# =========================================

print("\nDONE SUCCESSFULLY!")
