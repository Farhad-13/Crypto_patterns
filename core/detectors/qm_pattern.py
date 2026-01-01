import pandas as pd
import numpy as np
from scipy.signal import find_peaks

def detect_qm(candles: pd.DataFrame, timeframe: str):
    """
    Detect QM (Quasimodo) pattern.
    Returns:
      - None if not detected
      - timestamp (in ms) of pattern formation if detected
    """

    df = candles.copy()

    # Making sure of the columns
    for col in ['open','high','low','close','volume']:
        if col not in df.columns:
            df[col.lower()] = df[col] if col.lower() in df else df.iloc[:, df.columns.get_loc(col)]

    close_smooth = df['close'].rolling(3).mean().dropna()

    patterns = []

    # Finding peaks and valleys (bottoms)
    peaks, _ = find_peaks(close_smooth.values, distance=5, prominence=np.std(close_smooth)*0.5)
    bottoms, _ = find_peaks(-close_smooth.values, distance=5, prominence=np.std(close_smooth)*0.5)

    # Combine and sort all points (peaks and bottoms) based on index
    points = sorted(list(peaks) + list(bottoms))

    # QM detection algorithm: simplified
    for i in range(len(points)-3):
        p1, p2, p3, p4_candidate_start = points[i], points[i+1], points[i+2], points[i+3]

        # Determine pattern type (Up or Down) by comparing prices
        price1, price2, price3 = close_smooth.iloc[p1], close_smooth.iloc[p2], close_smooth.iloc[p3]

        # Initial condition: P3 must be higher than P1 (for bullish QM)
        if price3 <= price1:
            continue

        # Break level: price at P2
        level = price2

        # Find confirmation candle after P3 that closes above level
        for j in range(p3+1, len(df)):
            if df.iloc[j]['close'] > level:
                patterns.append(df.iloc[j]['timestamp'])
                break

    return patterns
