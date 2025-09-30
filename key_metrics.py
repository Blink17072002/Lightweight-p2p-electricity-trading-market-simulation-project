# compute_metrics.py

import os
import pandas as pd
import numpy as np

# files
BASE_CSV    = 'results/trades_with_features.csv'
CONGEST_CSV = 'results/trades_with_features(congested).csv'
OUTPUT_TXT  = 'results/metrics.txt'

def gini(array):
    """Compute Gini coefficient of a 1D array of non‐negative values."""
    vals = np.sort(array)
    n = len(vals)
    if n == 0:
        return np.nan
    total = vals.sum()
    if total == 0:
        return 0.0   # no dispersion if everyone has zero payoff
    cumvals = np.cumsum(vals, dtype=float)
    # now safe to divide by cumvals[-1] == total
    return (n + 1 - 2 * (cumvals / total).sum()) / n

def compute_metrics(df_base, df_cong):
    metrics = {}
    # baseline price per (buyer,hour)
    ref = df_base.set_index(['buyer','hour'])['price']

    for name, df in [('baseline', df_base), ('congested', df_cong)]:
        sigma_p = df['price'].std()

        idx = pd.MultiIndex.from_frame(df[['buyer','hour']])
        df2 = df.set_index(['buyer','hour'])
        df2['value'] = ref.reindex(idx).values

        df2['welfare']    = (df2['value'] - df2['price']) * df2['qty']
        payoffs = df2['welfare'].clip(lower=0).values

        total_welfare = df2['welfare'].sum()
        fairness      = gini(payoffs)

        metrics[name] = {
            'price_volatility': sigma_p,
            'total_welfare':    total_welfare,
            'fairness_gini':    fairness
        }

    return pd.DataFrame(metrics).T

def main():
    os.makedirs('results', exist_ok=True)

    df_base = pd.read_csv(BASE_CSV)
    df_cong = pd.read_csv(CONGEST_CSV)

    summary = compute_metrics(df_base, df_cong)

    header = (
        "Key Market Metrics Comparison\n"
        "=============================\n\n"
    )
    body = summary.to_string(float_format="%.4f")

    with open(OUTPUT_TXT, 'w') as f:
        f.write(header)
        f.write(body)

    print(f"Metrics written to {OUTPUT_TXT}")

if __name__ == '__main__':
    main()
