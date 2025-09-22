import argparse
import yfinance as yf
import pandas as pd

# === Composite Scoring ===
def composite_score(f, v, m, s, vol_penalty, w=None):
    if w is None:
        w = {"f": 0.35, "v": 0.20, "m": 0.20, "s": 0.15, "vol": 0.10}
    score = w["f"] * f + w["v"] * v + w["m"] * m + w["s"] * s - w["vol"] * vol_penalty
    return max(0.0, min(1.0, score))

def decide_action(score, price, sma50, max_exposure_pct=0.05):
    if score >= 0.7 and price > sma50:
        return "BUY"
    if score < 0.45:
        return "SELL"
    return "HOLD"

# === Main ===
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticker", required=True, help="Ticker saham, contoh: TLKM.JK")
    parser.add_argument("--date", required=True, help="Tanggal format YYYY-MM-DD")
    args = parser.parse_args()

    # Ambil data harga
    df = yf.download(args.ticker, period="6mo")
    if df.empty:
        print("Data harga tidak ditemukan untuk", args.ticker)
        exit()

    df["SMA50"] = df["Close"].rolling(50).mean()

    # Cari baris berdasarkan tanggal
    mask = df.index.strftime("%Y-%m-%d") == args.date
    if not mask.any():
        print(f"Tanggal {args.date} tidak ada di data {args.ticker}")
        exit()

    row = df.loc[mask]

    # Ambil nilai close & SMA50 sebagai float
    close_price = float(row["Close"].iloc[0])
    sma50 = float(row["SMA50"].iloc[0])

    # Dummy scoring komponen (sementara, bisa dihubungkan ke RAG/berita/pdf)
    f, v, m, s, vol_penalty = 0.7, 0.6, 0.65, 0.55, 0.1
    score = composite_score(f, v, m, s, vol_penalty)
    action = decide_action(score, close_price, sma50)

    # Output
    print("=== Scoring Result ===")
    print(f"Ticker: {args.ticker}")
    print(f"Tanggal: {args.date}")
    print(f"Harga: {close_price:.2f}")
    print(f"SMA50: {sma50:.2f}")
    print(f"Composite Score: {score:.2f}")
    print(f"Action: {action}")
