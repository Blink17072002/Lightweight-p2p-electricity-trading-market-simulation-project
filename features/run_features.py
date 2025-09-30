# features/run_features.py

import os
import pandas as pd
from build_features import enrich_trades_with_features

if __name__ == '__main__':
    os.makedirs('results', exist_ok=True)

    # 1) load raw trades
    raw = pd.read_csv('./results/trades_with_features.csv')

    # 2) build features
    feat = enrich_trades_with_features(raw)

    # 3) write out final CSV
    feat.to_csv('results/trades_with_features_final.csv', index=False)
    print("✔  Written features to features/results/trades_with_features_final.csv")

    df = pd.read_csv("results/trades_with_features_final.csv")
    df.to_csv("results/trades_with_features_final.txt", sep="\t", index=False)
    print("Saved to results/trades_with_features_final.txt")
