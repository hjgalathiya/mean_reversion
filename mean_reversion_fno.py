import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ===============================
# CONFIG
# ===============================
STOCKS = [
    "ACC.NS","ADANIENT.NS","ADANIPORTS.NS","ALKEM.NS","AMBUJACEM.NS",
    "APOLLOHOSP.NS","APOLLOTYRE.NS","ASHOKLEY.NS","ASIANPAINT.NS","ASTRAL.NS",
    "ATUL.NS","AUBANK.NS","AUROPHARMA.NS","AXISBANK.NS","BAJAJ-AUTO.NS",
    "BAJAJFINSV.NS","BAJFINANCE.NS","BALKRISIND.NS","BALRAMCHIN.NS",
    "BANDHANBNK.NS","BANKBARODA.NS","BATAINDIA.NS","BEL.NS","BERGEPAINT.NS",
    "BHARATFORG.NS","BHARTIARTL.NS","BHEL.NS","BIOCON.NS","BOSCHLTD.NS",
    "BPCL.NS","BRITANNIA.NS","BSOFT.NS","CANBK.NS","CANFINHOME.NS",
    "CHAMBLFERT.NS","CHOLAFIN.NS","CIPLA.NS","COALINDIA.NS","COFORGE.NS",
    "COLPAL.NS","CONCOR.NS","COROMANDEL.NS","CROMPTON.NS","CUB.NS",
    "CUMMINSIND.NS","DABUR.NS","DALBHARAT.NS","DEEPAKNTR.NS","DIVISLAB.NS",
    "DIXON.NS","DLF.NS","DRREDDY.NS","EICHERMOT.NS","ESCORTS.NS",
    "EXIDEIND.NS","FEDERALBNK.NS","GAIL.NS","GLENMARK.NS","GMRINFRA.NS",
    "GNFC.NS","GODREJCP.NS","GODREJPROP.NS","GRANULES.NS","GRASIM.NS",
    "GUJGASLTD.NS","HAL.NS","HAVELLS.NS","HCLTECH.NS","HDFCAMC.NS",
    "HDFCBANK.NS","HDFCLIFE.NS","HEROMOTOCO.NS","HINDALCO.NS",
    "HINDPETRO.NS","HINDUNILVR.NS","ICICIBANK.NS","ICICIGI.NS",
    "ICICIPRULI.NS","IDEA.NS","IDFC.NS","IDFCFIRSTB.NS","IEX.NS",
    "IGL.NS","INDHOTEL.NS","INDIACEM.NS","INDIGO.NS","INDUSINDBK.NS",
    "INFY.NS","INTELLECT.NS","IOC.NS","IPCALAB.NS","IRCTC.NS",
    "ITC.NS","JINDALSTEL.NS","JSWENERGY.NS","JSWSTEEL.NS","JUBLFOOD.NS",
    "KOTAKBANK.NS","LALPATHLAB.NS","LAURUSLABS.NS","LICHSGFIN.NS",
    "LT.NS","LTIM.NS","LTTS.NS","LUPIN.NS","M&M.NS","M&MFIN.NS",
    "MANAPPURAM.NS","MARICO.NS","MARUTI.NS","MCDOWELL-N.NS","MCX.NS",
    "METROPOLIS.NS","MFSL.NS","MGL.NS","MOTHERSON.NS","MPHASIS.NS",
    "MRF.NS","MUTHOOTFIN.NS","NAM-INDIA.NS","NATIONALUM.NS","NAUKRI.NS",
    "NAVINFLUOR.NS","NESTLEIND.NS","NMDC.NS","NTPC.NS","OBEROIRLTY.NS",
    "ONGC.NS","PAGEIND.NS","PEL.NS","PERSISTENT.NS","PETRONET.NS",
    "PFIZER.NS","PIDILITIND.NS","PIIND.NS","PNB.NS","POLYCAB.NS",
    "POWERGRID.NS","PVRINOX.NS","RAIN.NS","RAMCOCEM.NS","RECLTD.NS",
    "RELIANCE.NS","SAIL.NS","SBICARD.NS","SBILIFE.NS","SBIN.NS",
    "SHREECEM.NS","SIEMENS.NS","SRF.NS","SUNPHARMA.NS","SUNTV.NS",
    "SYNGENE.NS","TATACHEM.NS","TATACOMM.NS","TATACONSUM.NS",
    "TATAMOTORS.NS","TATAPOWER.NS","TATASTEEL.NS","TCS.NS","TECHM.NS",
    "TITAN.NS","TORNTPHARM.NS","TORNTPOWER.NS","TRENT.NS",
    "TVSMOTOR.NS","UBL.NS","ULTRACEMCO.NS","UPL.NS","VEDL.NS",
    "VOLTAS.NS","WIPRO.NS","ZEEL.NS","ZYDUSLIFE.NS"
]

INITIAL_CAPITAL = 100000
CAPITAL = INITIAL_CAPITAL

RISK_PER_TRADE = 0.03
CAPITAL_PER_STOCK_PCT = 0.30

# ===============================
# INDICATORS
# ===============================
def RSI(close, period=14):
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    rs = gain.rolling(period).mean() / loss.rolling(period).mean()
    return 100 - (100 / (1 + rs))


def ATR(df, period=14):
    tr = pd.concat([
        df["High"] - df["Low"],
        (df["High"] - df["Close"].shift()).abs(),
        (df["Low"] - df["Close"].shift()).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(period).mean()


def ADX(df, period=14):
    high, low, close = df["High"], df["Low"], df["Close"]

    plus_dm = high.diff()
    minus_dm = low.diff()

    plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
    minus_dm = (-minus_dm).where((minus_dm > plus_dm) & (minus_dm > 0), 0)

    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)

    atr = tr.rolling(period).mean()
    plus_di = 100 * (plus_dm.rolling(period).mean() / atr)
    minus_di = 100 * (minus_dm.rolling(period).mean() / atr)

    dx = abs(plus_di - minus_di) / (plus_di + minus_di) * 100
    return dx.rolling(period).mean()


def Bollinger(df, period=20, std=2):
    mid = df["Close"].rolling(period).mean()
    dev = df["Close"].rolling(period).std()
    df["BB_Upper"] = mid + std * dev
    df["BB_Lower"] = mid - std * dev

# ===============================
# STORAGE
# ===============================
all_trades = []
equity_curve = [CAPITAL]

# ===============================
# MAIN LOOP (MULTI STOCK)
# ===============================
for symbol in STOCKS:
    print(f"Running strategy for {symbol}")

    data_15m = yf.download(symbol, interval="15m", period="60d", progress=False)
    data_4h = yf.download(symbol, interval="4h", period="180d", progress=False)

    if data_15m.empty or data_4h.empty:
        continue

    data_15m.columns = data_15m.columns.get_level_values(0)
    data_4h.columns = data_4h.columns.get_level_values(0)

    data_4h["RSI"] = RSI(data_4h["Close"])
    data_4h["ADX"] = ADX(data_4h)

    data_15m["ATR"] = ATR(data_15m)
    data_15m["ADX"] = ADX(data_15m)
    Bollinger(data_15m)

    data_15m.dropna(inplace=True)
    data_4h.dropna(inplace=True)

    traded_dates = set()

    for i in range(len(data_15m) - 1):
        time = data_15m.index[i]
        trade_date = time.date()

        if trade_date in traded_dates:
            continue

        htf_idx = data_4h.index.get_indexer([time], method="pad")
        if htf_idx[0] == -1:
            continue

        htf = data_4h.iloc[htf_idx[0]]
        row = data_15m.iloc[i]

        trade_type = None

        # LONG
        if (
            htf["RSI"] > 70 and
            htf["ADX"] > 40 and
            row["ADX"] > 20 and
            row["Low"] <= row["BB_Lower"]
        ):
            trade_type = "LONG"
            entry = row["BB_Lower"]
            sl = entry - 6 * row["ATR"]
            tp = row["BB_Upper"]

        # SHORT
        elif (
            htf["RSI"] < 30 and
            htf["ADX"] > 40 and
            row["ADX"] > 20 and
            row["High"] >= row["BB_Upper"]
        ):
            trade_type = "SHORT"
            entry = row["BB_Upper"]
            sl = entry + 6 * row["ATR"]
            tp = row["BB_Lower"]

        if trade_type is None:
            continue

        usable_capital = CAPITAL * CAPITAL_PER_STOCK_PCT
        risk_amt = usable_capital * RISK_PER_TRADE
        qty = risk_amt / abs(entry - sl)

        for j in range(i + 1, len(data_15m)):
            hi, lo = data_15m.iloc[j]["High"], data_15m.iloc[j]["Low"]

            if trade_type == "LONG":
                if lo <= sl or hi >= tp:
                    exit_price = sl if lo <= sl else tp
                    pnl = (exit_price - entry) * qty
                    break
            else:
                if hi >= sl or lo <= tp:
                    exit_price = sl if hi >= sl else tp
                    pnl = (entry - exit_price) * qty
                    break

        CAPITAL += pnl
        equity_curve.append(CAPITAL)
        traded_dates.add(trade_date)

        all_trades.append({
            "Stock": symbol,
            "Entry_Time": time,
            "Exit_Time": data_15m.index[j],
            "Type": trade_type,
            "Entry": entry,
            "Exit": exit_price,
            "Qty": qty,
            "PnL": pnl
        })

# ===============================
# RESULTS
# ===============================
trades_df = pd.DataFrame(all_trades)
trades_df.to_csv("multi_stock_trade_journal.csv", index=False)

equity = pd.Series(equity_curve)
drawdown = equity.cummax() - equity

summary = {
    "Total Trades": len(trades_df),
    "Win Rate %": round((trades_df["PnL"] > 0).mean() * 100, 2),
    "Net PnL": trades_df["PnL"].sum(),
    "Max Drawdown": drawdown.max(),
    "Final Capital": CAPITAL
}

pd.DataFrame([summary]).to_csv("multi_stock_summary.csv", index=False)

# ===============================
# PLOTS
# ===============================
plt.figure(figsize=(14,4))
plt.plot(equity)
plt.title("Portfolio Equity Curve")
plt.grid()
plt.show()

plt.figure(figsize=(14,4))
plt.plot(drawdown)
plt.title("Portfolio Drawdown")
plt.grid()
plt.show()

plt.figure(figsize=(14,4))
plt.bar(range(len(trades_df)), trades_df["PnL"])
plt.title("Trade-wise PnL (All Stocks)")
plt.grid()
plt.show()
