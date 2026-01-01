import pandas as pd
import numpy as np
from scipy.signal import find_peaks

def detect_double_Bottom(candles: pd.DataFrame, timeframe: str):
    """
    Detect Double Bottom patterns.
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

    # For bottoms, invert the price to find minima as peaks
    inv_close = -close_smooth.values
    bottoms, _ = find_peaks(inv_close, distance=5, prominence=np.std(inv_close)*0.5)

    patterns = []

    for i in range(len(bottoms)-1):
        b1, b2 = bottoms[i], bottoms[i+1]
        price1, price2 = close_smooth.iloc[b1], close_smooth.iloc[b2]

        # The two bottoms should be approximately equal (2%)
        if abs(price1 - price2)/max(price1, price2) > 0.02:
            continue

        # The peak (high) between the two bottoms
        peak_idx = np.argmax(close_smooth.iloc[b1:b2+1]) + b1
        peak_price = close_smooth.iloc[peak_idx]

        # Confirmation: the first candle after the second bottom that closes above the peak
        for j in range(b2+1, len(df)):
            if df.iloc[j]['close'] > peak_price:
                patterns.append(df.iloc[j]['timestamp'])
                break

    return patterns
