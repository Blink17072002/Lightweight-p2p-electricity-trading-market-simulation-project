import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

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

    # Ensure same node order
    nodes = sorted(set(node_base['node']) | set(node_final['node']))
    node_base  = node_base.set_index('node').reindex(nodes).fillna(0)
    node_final = node_final.set_index('node').reindex(nodes).fillna(0)

    x = np.arange(len(nodes))
    width = 0.35

    # Bar chart: average clearing price by node
    plt.figure(figsize=(10,6))
    plt.bar(x - width/2, node_base['avg_price'], width, label='Baseline')
    plt.bar(x + width/2, node_final['avg_price'], width, label='Final')
    plt.xticks(x, nodes, rotation=45)
    plt.xlabel('Node')
    plt.ylabel('Average Clearing Price')
    plt.title('Average Clearing Price by Node')
    plt.legend()
    plt.tight_layout()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.savefig('results/node_avg_price_comparison.png')

    # Bar chart: total quantity traded by node
    plt.figure(figsize=(10,6))
    plt.bar(x - width/2, node_base['total_qty'], width, label='Baseline')
    plt.bar(x + width/2, node_final['total_qty'], width, label='Final')
    plt.xticks(x, nodes, rotation=45)
    plt.xlabel('Node')
    plt.ylabel('Total Quantity Traded')
    plt.title('Total Quantity Traded by Node')
    plt.legend()
    plt.tight_layout()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.savefig('results/node_total_qty_comparison.png')


if __name__ == '__main__':
    main()
    print("Node‐level comparison plots saved to results/ (node_avg_price_comparison.png, node_total_qty_comparison.png)")
