import pandas as pd
import matplotlib.pyplot as plt

# Load the two data files
BASE_CSV  = 'results/trades_with_features.csv'
FINAL_CSV = 'results/trades_with_features_final.csv'

def main():
    # Read data
    df_base  = pd.read_csv(BASE_CSV)
    df_final = pd.read_csv(FINAL_CSV)

    # Compute node summaries
    node_base  = df_base.groupby('node').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()
    node_final = df_final.groupby('node').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()

    # Scatter: avg_price vs total_qty
    plt.figure(figsize=(8,6))
    plt.scatter(node_base['total_qty'], node_base['avg_price'],
                label='Baseline', alpha=0.7, edgecolors='w')
    plt.scatter(node_final['total_qty'], node_final['avg_price'],
                label='Final',  alpha=0.7, edgecolors='w')
    for df, marker in [(node_base, 'o'), (node_final, 's')]:
        for _, row in df.iterrows():
            plt.text(row['total_qty'], row['avg_price'],
                     str(row['node']), fontsize=8,
                     va='bottom', ha='right')

    plt.xlabel('Total Quantity Traded')
    plt.ylabel('Average Clearing Price')
    plt.title('Node‐Level Price vs Quantity')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig('results/node_price_qty_scatter.png')

if __name__ == '__main__':
    main()
    print("Scatter plot saved to results/node_price_qty_scatter.png")
