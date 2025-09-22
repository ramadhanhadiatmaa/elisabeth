import yfinance as yf
from pathlib import Path
TICKERS = ["TLKM.JK","ASII.JK","BBRI.JK","AMRT.JK","MDKA.JK","ANTM.JK","BMRI.JK","UNVR.JK","KLBF.JK","SMGR.JK"]
OUTDIR = Path("data/prices"); OUTDIR.mkdir(parents=True, exist_ok=True)

def fetch_history(ticker, period="10y"):
    t = yf.Ticker(ticker)
    df = t.history(period=period, auto_adjust=True)
    if df.empty:
        print("No data for", ticker); return
    df.to_csv(OUTDIR / f"{ticker}.csv")
    print("Saved", ticker)

if __name__=="__main__":
    for tk in TICKERS:
        fetch_history(tk)
