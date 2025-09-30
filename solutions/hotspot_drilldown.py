# import pandas as pd
# import os

# # Input
# TRADES_CSV = 'results/trades_with_features.csv'
# OUTPUT_DIR = 'results/solutions'

# # Ensure output folder exists
# def main():
#     os.makedirs(OUTPUT_DIR, exist_ok=True)

#     # Load data
#     df = pd.read_csv(TRADES_CSV)

#     # Aggregate by node and hour
#     summary = (
#         df
#         .groupby(['node','hour'])
#         .agg(
#             total_qty=('qty','sum'),
#             avg_price=('price','mean'),
#             trade_count=('qty','count')
#         )
#         .reset_index()
#         .sort_values(['total_qty'], ascending=False)
#     )

#     # Save full table
#     summary.to_csv(
#         os.path.join(OUTPUT_DIR, 'node_hour_summary.csv'),
#         index=False
#     )

#     # Top 10 busiest (by quantity)
#     top10 = summary.head(10)
#     with open(
#         os.path.join(OUTPUT_DIR, 'top10_node_hours.txt'), 'w'
#     ) as f:
#         f.write("Top 10 Node-Hour Combinations by Total Quantity\n")
#         f.write("================================================\n")
#         for _, row in top10.iterrows():
#             f.write(
#                 f"Node {row['node']}, Hour {row['hour']}: "
#                 f"Qty={row['total_qty']:.2f}, "
#                 f"AvgPrice={row['avg_price']:.2f}, "
#                 f"Trades={int(row['trade_count'])}\n"
#             )

#     print(
#         "Hot-spot drill-down saved to ",
#         OUTPUT_DIR
#     )

# if __name__ == '__main__':
#     main()


import os
import pandas as pd

# Input trades (baseline, not feature-engineered)
TRADES_CSV = 'results/trades_with_features.csv'
OUT_DIR = 'results/solutions'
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
