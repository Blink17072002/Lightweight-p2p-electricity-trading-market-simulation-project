import os
import pandas as pd

# Input trades (baseline, not feature-engineered)
TRADES_CSV = 'results/trades_with_features(congested).csv'
OUT_DIR = 'results/solutions/congested'
os.makedirs(OUT_DIR, exist_ok=True)

# 1) Node-hour summary
df = pd.read_csv(TRADES_CSV)
node_hour = (
    df.groupby(['node', 'hour'])
      .agg(total_qty=('qty','sum'), avg_price=('price','mean'), trades=('qty','count'))
      .reset_index()
)
node_hour.to_csv(f'{OUT_DIR}/node_hour_summary.csv', index=False)

# 2) Top-10 hotspots by total quantity
top10 = node_hour.nlargest(10, 'total_qty')
top10.to_csv(f'{OUT_DIR}/top10_hotspots.csv', index=False)

# 3) Write text report
with open(f'{OUT_DIR}/top10_hotspots.txt', 'w') as f:
    f.write('Top 10 Node-Hour Combinations by Total Quantity\n')
    f.write('================================================\n')
    for _, row in top10.iterrows():
        f.write(f"Node {row['node']}, Hour {row['hour']}: "
                f"Qty={row['total_qty']:.2f}, AvgPrice={row['avg_price']:.2f}, "
                f"Trades={int(row['trades'])}\n")

print('hotspot_drilldown.py: outputs written to results/solutions/')
