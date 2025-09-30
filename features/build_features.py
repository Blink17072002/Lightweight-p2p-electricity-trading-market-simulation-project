# features/build_features.py

import pandas as pd
import numpy as np

def enrich_trades_with_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Take the raw trades_with_features.csv DataFrame and
    add whatever columns (lags, rolling stats, time‐of‐day flags, etc.) you need.
    """

    df = df.copy()

    # ---- Example feature: time‐of‐day encoding ----
    # convert 'hour' to cyclical features
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)

    # ---- Example feature: peak indicator ----
    # mark 6–9 AM and 5–8 PM as “peak”
    df['is_peak'] = df['hour'].between(6, 9) | df['hour'].between(17, 20)

    # ---- Example feature: node‐level rolling price mean ----
    # rolling over the trades in the same node (window=3 trades)
    df['price_roll_3'] = (
        df
        .groupby('node')['price']
        .transform(lambda x: x.rolling(window=3, min_periods=1).mean())
    )

    # ---- Example feature: cumulative volume by buyer ----
    df['cum_qty_by_buyer'] = (
        df
        .groupby('buyer')['qty']
        .cumsum()
    )

    # ---- (insert any other feature logic here) ----

    return df
