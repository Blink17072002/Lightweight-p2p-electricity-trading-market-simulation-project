import pandas as pd
import numpy as np

def load_household_profiles(num_agents=50):
    df = pd.read_csv(
        "data/household_power_consumption.txt",
        sep=';',
        parse_dates=[['Date', 'Time']],
        dayfirst=True,
        na_values=['?']
    )
    df.rename(columns={'Date_Time': 'datetime'}, inplace=True)
    df.set_index('datetime', inplace=True)
    df_hourly = df.resample('h').mean()
    base = df_hourly['Global_active_power'].ffill().iloc[:24].tolist()
    profiles = []
    for _ in range(num_agents):
        noise = np.random.normal(0, 0.05, size=24)
        profiles.append((np.array(base) + noise).clip(min=0).tolist())
    return profiles


def load_lmp():
    df = pd.read_excel('data/LMP(with_line_capacity_limits).xlsx', engine='openpyxl')
    cols = df.columns.tolist()
    key_col, val_col = cols[0], cols[1]
    return dict(zip(df[key_col], df[val_col]))