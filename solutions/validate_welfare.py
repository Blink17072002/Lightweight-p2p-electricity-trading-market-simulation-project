# solutions/validate_welfare.py

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# -- paths (adjust if needed) -----------------------------------------
SWEEP_CSV    = 'results/sweep/parameter_sweep.csv'
OUT_CSV      = 'results/sweep/parameter_sweep_with_welfare.csv'
SCATTER_PNG  = 'results/sweep/welfare_vs_gini.png'

BASE_CSV     = 'results/trades_with_features.csv'
CONG_CSV     = 'results/trades_with_features(congested).csv'

def compute_social_welfare(df_base, df_cong):
    """
    Proxy for social welfare under congestion:
      sum_{trades} (uncongested_price - congested_price) * qty
    """
    # build reference (uncongested) price series indexed by buyer,hour
    ref = df_base.set_index(['buyer','hour'])['price']
    cong = df_cong.set_index(['buyer','hour']).copy()
    cong['value'] = ref.reindex(cong.index).values
    cong['welfare'] = (cong['value'] - cong['price']) * cong['qty']
    return cong['welfare'].sum()

def main():
    # Load the two trade files
    df_base = pd.read_csv(BASE_CSV)
    df_cong = pd.read_csv(CONG_CSV)

    # Compute the single welfare number (constant across sweep)
    total_welfare = compute_social_welfare(df_base, df_cong)
    print(f"Computed social welfare proxy (congested): {total_welfare:.2f}")

    # Load your parameter sweep table
    df_sweep = pd.read_csv(SWEEP_CSV)

    # Add welfare to every row
    df_sweep['total_welfare'] = total_welfare

    # Persist augmented sweep
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    df_sweep.to_csv(OUT_CSV, index=False)
    print(f"Extended sweep saved to {OUT_CSV}")

    # Scatter plot: Welfare vs. Final Gini
    plt.figure()
    plt.scatter(df_sweep['final_gini'], df_sweep['total_welfare'], c='C0')
    for _, r in df_sweep.iterrows():
        plt.text(r['final_gini'], r['total_welfare'], 
                 f"p{int(r['p'])},τ{int(r['tau'])},γ{int(r['gamma'])}",
                 fontsize=6, alpha=0.7)
    plt.xlabel('Final Gini')
    plt.ylabel('Total Welfare')
    plt.title('Welfare vs. Fairness Trade-off')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(SCATTER_PNG)
    print(f"Scatter plot saved to {SCATTER_PNG}")

if __name__ == '__main__':
    main()
