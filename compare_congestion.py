# compare_congestion.py
import os
import pandas as pd
import matplotlib.pyplot as plt

# Paths to your two scenarios
BASE_CSV      = 'results/trades_with_features.csv'                # uncongested
CONGESTED_CSV = 'results/trades_with_features(congested).csv'      # with capacity limits

OUT_DIR = 'results/congestion_comparison'

def ensure_dir():
    os.makedirs(OUT_DIR, exist_ok=True)

def hourly_plots(df_base, df_cong):
    # aggregate
    hb = df_base.groupby('hour').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()
    hc = df_cong.groupby('hour').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()
    # avg price
    plt.figure()
    plt.plot(hb['hour'], hb['avg_price'],  label='Uncongested')
    plt.plot(hc['hour'], hc['avg_price'],  label='Congested')
    plt.xlabel('Hour of Day'); plt.ylabel('Avg Clearing Price')
    plt.title('Hourly Avg Price: Uncongested vs Congested')
    plt.legend(); plt.grid(True)
    plt.savefig(f'{OUT_DIR}/hourly_avg_price.png')
    plt.close()

    # total qty
    plt.figure()
    plt.plot(hb['hour'], hb['total_qty'],  label='Uncongested')
    plt.plot(hc['hour'], hc['total_qty'],  label='Congested')
    plt.xlabel('Hour of Day'); plt.ylabel('Total Qty Traded')
    plt.title('Hourly Total Qty: Uncongested vs Congested')
    plt.legend(); plt.grid(True)
    plt.savefig(f'{OUT_DIR}/hourly_total_qty.png')
    plt.close()

def node_plots(df_base, df_cong):
    # aggregate per node
    nb = df_base.groupby('node').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()
    nc = df_cong.groupby('node').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()

    # bar chart: total quantity by node
    plt.figure(figsize=(10,6))
    plt.bar(nb['node'] - 0.2, nb['total_qty'], width=0.4, label='Uncongested')
    plt.bar(nc['node'] + 0.2, nc['total_qty'], width=0.4, label='Congested')
    plt.xlabel('Node'); plt.ylabel('Total Qty')
    plt.title('Total Traded Qty by Node')
    plt.legend(); plt.grid(axis='y')
    plt.savefig(f'{OUT_DIR}/node_total_qty.png')
    plt.close()

    # scatter: avg price vs total qty
    plt.figure(figsize=(8,6))
    plt.scatter(nb['total_qty'], nb['avg_price'], label='Uncongested', alpha=0.7)
    plt.scatter(nc['total_qty'], nc['avg_price'], label='Congested', alpha=0.7)
    plt.xlabel('Total Qty'); plt.ylabel('Avg Price')
    plt.title('Avg Price vs Total Qty by Node')
    plt.legend(); plt.grid(True)
    plt.savefig(f'{OUT_DIR}/node_price_vs_qty.png')
    plt.close()

def main():
    ensure_dir()
    df_base  = pd.read_csv(BASE_CSV)
    df_cong  = pd.read_csv(CONGESTED_CSV)

    hourly_plots(df_base, df_cong)
    node_plots(df_base, df_cong)

    print(f"All congestion comparison plots saved in `{OUT_DIR}`")

if __name__ == '__main__':
    main()
