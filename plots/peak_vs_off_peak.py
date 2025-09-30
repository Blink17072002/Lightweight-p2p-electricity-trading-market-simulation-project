import pandas as pd
import matplotlib.pyplot as plt

# Load the two data files
BASE_CSV  = 'results/trades_with_features.csv'
FINAL_CSV = 'results/trades_with_features_final.csv'

def main():
    # Read data
    df_base  = pd.read_csv(BASE_CSV)
    df_final = pd.read_csv(FINAL_CSV)

    # Add a label column
    df_base['scenario']  = 'Baseline'
    df_final['scenario'] = 'Final'

    # Combine
    df = pd.concat([df_base, df_final], ignore_index=True)

    # Group by scenario and is_peak
    summary = (
        df
        .groupby(['scenario', 'is_peak'])
        .agg(avg_price=('price', 'mean'),
             total_qty=('qty',   'sum'))
        .reset_index()
    )

    # Map is_peak to strings
    summary['Period'] = summary['is_peak'].map({False: 'Off-Peak', True: 'Peak'})

    # Plot
    fig, ax = plt.subplots(1, 2, figsize=(10,4), sharey=True)

    for idx, metric in enumerate(['avg_price','total_qty']):
        for scenario, grp in summary.groupby('scenario'):
            ax[idx].bar(
                grp['Period'] + ' ' + scenario,
                grp[metric],
                label=scenario
            )
        ax[idx].set_title({
            'avg_price':  'Avg Clearing Price',
            'total_qty':  'Total Quantity Traded'
        }[metric])
        ax[idx].tick_params(axis='x', rotation=45)
        ax[idx].grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('results/peak_offpeak_comparison.png')

if __name__ == '__main__':
    main()
    print("Peak vs. Off-Peak comparison saved to results/peak_offpeak_comparison.png")
