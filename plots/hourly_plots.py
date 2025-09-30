import pandas as pd
import matplotlib.pyplot as plt

# Load the two data files
# Adjust paths if needed
BASE_CSV  = 'results/trades_with_features.csv'
FINAL_CSV = 'results/trades_with_features_final.csv'

def main():
    # Read data
    df_base  = pd.read_csv(BASE_CSV)
    df_final = pd.read_csv(FINAL_CSV)

    # Compute hourly summaries
    hour_base  = df_base.groupby('hour').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()
    hour_final = df_final.groupby('hour').agg(
        avg_price=('price','mean'),
        total_qty=('qty','sum')
    ).reset_index()

    # Plot average clearing price by hour
    plt.figure()
    plt.plot(hour_base['hour'],  hour_base['avg_price'],  label='Baseline')
    plt.plot(hour_final['hour'], hour_final['avg_price'], label='Final')
    plt.xlabel('Hour of Day')
    plt.ylabel('Average Clearing Price')
    plt.title('Average Clearing Price by Hour')
    plt.legend()
    plt.grid(True)
    plt.savefig('results/hourly_avg_price_comparison.png')

    # Plot total traded quantity by hour
    plt.figure()
    plt.plot(hour_base['hour'],  hour_base['total_qty'],  label='Baseline')
    plt.plot(hour_final['hour'], hour_final['total_qty'], label='Final')
    plt.xlabel('Hour of Day')
    plt.ylabel('Total Quantity Traded')
    plt.title('Total Quantity Traded by Hour')
    plt.legend()
    plt.grid(True)
    plt.savefig('results/hourly_total_qty_comparison.png')




    # # 1. Load & aggregate
    # base = pd.read_csv('results/trades_with_features.csv')
    # final = pd.read_csv('results/trades_with_features_final.csv')

    # b = base.groupby('hour').agg(avg_price=('price','mean'), total_qty=('qty','sum'))
    # f = final.groupby('hour').agg(avg_price=('price','mean'), total_qty=('qty','sum'))

    # hours = b.index

    # # 2a. Total quantity
    # plt.figure(figsize=(8,4))
    # plt.plot(hours, b['total_qty'], '--o', label='Baseline', alpha=0.7)
    # plt.plot(hours, f['total_qty'], '-s', label='Final', alpha=0.7)
    # plt.xlabel('Hour of Day')
    # plt.ylabel('Total Quantity Traded')
    # plt.title('Total Quantity Traded by Hour')
    # plt.legend()
    # plt.grid(True)
    # plt.savefig('hourly_total_qty_comparison.png', dpi=150)
    # plt.close()

    # # 2b. Average price
    # plt.figure(figsize=(8,4))
    # plt.plot(hours, b['avg_price'], '--o', label='Baseline', alpha=0.7)
    # plt.plot(hours, f['avg_price'], '-s', label='Final', alpha=0.7)
    # plt.xlabel('Hour of Day')
    # plt.ylabel('Average Clearing Price')
    # plt.title('Average Clearing Price by Hour')
    # plt.legend()
    # plt.grid(True)
    # plt.savefig('hourly_avg_price_comparison.png', dpi=150)
    # plt.close()


if __name__ == '__main__':
    main()
    print("Hourly comparison plots saved to results/ (hourly_avg_price_comparison.png, hourly_total_qty_comparison.png)")
