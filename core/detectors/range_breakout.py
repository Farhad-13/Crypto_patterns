import pandas as pd
from dataclasses import dataclass
import pandas_ta as ta

def detect_range_breakout(candles: pd.DataFrame, timeframe: str, lookback=20, atr_len=14):
    df = candles.copy()

    # Indicators: ATR & ADX
    df["ATR"] = df.ta.atr(length=atr_len)
    df["ADX"] = df.ta.adx(length=14)["ADX_14"]

    # Define the range (previous N candles)
    df["range_high_prev"] = df["high"].shift(1).rolling(lookback).max()
    df["range_low_prev"]  = df["low"].shift(1).rolling(lookback).min()

    # Confirmation multiplier for ATR (stricter breakout threshold)
    confirm_atr_mult = 1.5  

    # Volume filter (if volume data exists)
    if "volume" in df.columns:
        df["vol_avg"] = df["volume"].rolling(lookback).mean()
    else:
        df["vol_avg"] = 1  # neutral if no volume column exists

    # Breakout UP conditions
    df["breakout_up"] = (
        (df["close"] > df["range_high_prev"] + df["ATR"].shift(1) * confirm_atr_mult)  # price breaks above the range + ATR buffer
        & (df["close"] > df["open"])                     # bullish candle
        & ((df["close"] - df["open"]) > df["ATR"])       # strong candle body > ATR
        & (df["ADX"] > 25)                               # trending market
        & (df["volume"] > df["vol_avg"])                 # volume confirmation
    )

    # Breakout DOWN conditions
    df["breakout_down"] = (
        (df["close"] < df["range_low_prev"] - df["ATR"].shift(1) * confirm_atr_mult)  # price breaks below the range - ATR buffer
        & (df["close"] < df["open"])                     # bearish candle
        & ((df["open"] - df["close"]) > df["ATR"])       # strong candle body > ATR
        & (df["ADX"] > 25)
        & (df["volume"] > df["vol_avg"])
    )

    # Collect timestamps of signals
    signals_up = df[df["breakout_up"] == True]
    signals_up = list(signals_up["timestamp"])
    signals_down = df[df["breakout_down"] == True]
    signals_down = list(signals_down["timestamp"])

    # Merge both up and down signals
    patterns = list(set(signals_up) | set(signals_down))

    return patterns



################################################################################################################################################


# def detect_range_breakout(candles: pd.DataFrame, timeframe: str, lookback=20, atr_len=14):
#     df = candles.copy()

#     # ATR & ADX
#     df["ATR"] = df.ta.atr(length=atr_len)
#     df["ADX"] = df.ta.adx(length=14)["ADX_14"]

#     # Range (previous N candles)
#     df["range_high_prev"] = df["high"].shift(1).rolling(lookback).max()
#     df["range_low_prev"]  = df["low"].shift(1).rolling(lookback).min()

#     confirm_atr_mult = 1.0  # stricter confirmation

#     # Breakout conditions
#     df["breakout_up"] = (
#         (df["close"] > df["range_high_prev"] + df["ATR"].shift(1) * confirm_atr_mult)
#         & (df["close"] > df["open"])  # bullish candle close
#         & (df["ADX"] > 20)            # ensure trending market
#     )

#     df["breakout_down"] = (
#         (df["close"] < df["range_low_prev"] - df["ATR"].shift(1) * confirm_atr_mult)
#         & (df["close"] < df["open"])  # bearish candle close
#         & (df["ADX"] > 20)
#     )

#     signals_up = df[df["breakout_up"] == True]
#     signals_up = list(signals_up["timestamp"])
#     signals_down = df[df["breakout_down"] == True]
#     signals_down = list(signals_down["timestamp"])

#     patterns = list(set(signals_up) | set(signals_down))

#     return patterns 

################################################################################################################################################


# # This is the initial value and should be determined based on the timeframe
# tol_high = 1.5 # Upper margin of the box as a percentage
# tol_low = 1.5 # Lower margin of the box as a percentage

# @dataclass
# class candle:
#     Open: float
#     High: float
#     Low: float
#     Close: float
#     Volume: float

# def in_the_same_box(Current_candle: candle, Previous_candle: candle, tol_high, tol_low): # This function checks whether two candles are in the same box or not
#     if Current_candle.Close > (Previous_candle.High + ((Previous_candle.High / 100) * tol_high)):
#         return False

#     if Current_candle.Close < (Previous_candle.Low - ((Previous_candle.Low / 100) * tol_low)):
#         return False

#     return True

# def detect_range_breakout(candles: pd.DataFrame, timeframe: str):
#     """
#     Detect range breakout pattern.
#     Returns:
#       - None if not detected
#       - timestamp (in ms) of pattern formation if detected
#     """

#     # These should be determined based on the timeframe
#     tol_high = 1.5 # Upper margin of the box as a percentage
#     tol_low = 1.5 # Lower margin of the box as a percentage

#     tolerances = {
#     "1h": 1,
#     "2h": 1.2,
#     "4h": 1.5
#     }

#     if timeframe in tolerances:
#         tol_high = tol_low = tolerances[timeframe]

#     box_candles = []
#     minbox = 15 # Minimum number of candles for a box
#     patterns = [] # List of range breakouts

#     for index, candle_data in candles.iterrows():
#         if index == 0:
#             box_candles.append(index)
#         else:
#             Current_candle = candle(candle_data["open"], candle_data["high"], candle_data["low"], candle_data["close"], candle_data["volume"])
#             Previous_candle = Previous_candle = candle(candles.loc[index-1, "open"], candles.loc[index-1, "high"], candles.loc[index-1, "low"], candles.loc[index-1, "close"], candles.loc[index-1, "volume"])
#             if in_the_same_box(Current_candle, Previous_candle, tol_high, tol_low): # Are these two candles in the same box?
#                 box_candles.append(index)
#             else:
#                 if len(box_candles) >= minbox: # A range breakout has occurred
#                     patterns.append(candles.loc[index, "timestamp"])
#                     box_candles.clear()
#                     box_candles.append(index)
#                 else:
#                     box_candles.clear()
#                     box_candles.append(index)

#     return patterns
