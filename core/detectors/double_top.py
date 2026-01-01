import pandas as pd
import numpy as np
from scipy.signal import find_peaks

def detect_double_top(candles: pd.DataFrame, timeframe: str):
    """
    Detect Double Top patterns.
    Returns:
      - None if not detected
      - timestamp (in ms) of pattern formation if detected
    """

    df = candles.copy()

    # Making sure of the columns
    for col in ['open','high','low','close','volume']:
        if col not in df.columns:
            df[col.lower()] = df[col] if col.lower() in df else df.iloc[:, df.columns.get_loc(col)]

    # Smoothing the closing price to reduce noise
    close_smooth = df['close'].rolling(3).mean()
    close_smooth = close_smooth.dropna()

    # Finding peaks with distance and prominence
    peaks, _ = find_peaks(close_smooth, distance=5, prominence=np.std(close_smooth)*0.5)

    patterns = []

    for i in range(len(peaks)-1):
        p1, p2 = peaks[i], peaks[i+1]
        price1, price2 = close_smooth[p1], close_smooth[p2]

        # The two peaks should be approximately equal (2%).
        if abs(price1 - price2)/max(price1, price2) > 0.02:
            continue

        # The valley between the two peaks
        valley_idx = np.argmin(close_smooth[p1:p2+1]) + p1
        valley_price = close_smooth[valley_idx]

        # The valley is at least 1% lower than the peaks.
        if (max(price1, price2) - valley_price)/max(price1, price2) < 0.01:
            continue

        # Confirmation: the first candle after the second peak that closes below the valley.
        for j in range(p2+1, len(df)):
            if df.iloc[j]['close'] < valley_price:
                patterns.append(df.iloc[j]['timestamp'])
                break

    return patterns
