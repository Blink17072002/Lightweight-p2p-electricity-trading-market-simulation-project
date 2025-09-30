import os
from data_loader import load_household_profiles, load_lmp
from model import MarketModel
import pandas as pd

if __name__ == '__main__':
    os.makedirs('results', exist_ok=True)
    N = 50
    profiles = load_household_profiles(N)
    lmp = load_lmp()
    model = MarketModel(N=N, storage_fraction=0.2, load_profiles=profiles, lmp_dict=lmp)
    for _ in range(24):
        model.step()
    df = pd.DataFrame(model.market.history)
    df.to_csv('results/trades_with_features(congested).csv', index=False)
    print("Finished: trades written to results/trades_with_features(congested).csv")

    df = pd.read_csv("results/trades_with_features(congested).csv")
    df.to_csv("results/trades_with_features(congested).txt", sep="\t", index=False)
    print("Saved to results/trades_with_features.txt")
