# sweep.py

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from solutions.redistribute_rents import redistribute_rents

# --- Configuration --------------------------------------------------
BASELINE_CSV  = os.path.abspath('results/trades_with_features.csv')
CONGESTED_CSV = os.path.abspath('results/trades_with_features(congested).csv')
OUT_FOLDER    = os.path.abspath('results/sweep')
SWEEP_CSV     = os.path.join(OUT_FOLDER, 'parameter_sweep.csv')
HEATMAP_PNG   = os.path.join(OUT_FOLDER, 'gini_heatmap.png')

# where per-run outputs go (overwritten each iteration)
TMP_REDIS_CSV = os.path.join(OUT_FOLDER, 'tmp_redis.csv')
TMP_SUM_TXT   = os.path.join(OUT_FOLDER, 'tmp_summary.txt')

# Parameter grid
taus   = list(range(0, 21, 5))   # τ ∈ {0,5,10,15,20}
gammas = list(range(0, 11, 5))   # γ ∈ {0,5,10}
ps     = [1, 2, 3, 4]             # p ∈ {1,2,3,4}

os.makedirs(OUT_FOLDER, exist_ok=True)

# --- Run parameter sweep ------------------------------------------------
records = []
for p in ps:
    for tau in taus:
        for gamma in gammas:
            final_gini = redistribute_rents(
                baseline_csv=BASELINE_CSV,
                congested_csv=CONGESTED_CSV,
                out_csv=TMP_REDIS_CSV,    # ensure a real path
                summary_txt=TMP_SUM_TXT,  # ensure a real path
                p=p,
                tau=tau,
                gamma=gamma,
                tau_step=5.0,
                max_iter=10
            )
            # force float (in case of None or other)
            final_gini = float(final_gini) if final_gini is not None else np.nan
            records.append({
                'p': p,
                'tau': tau,
                'gamma': gamma,
                'final_gini': final_gini
            })

# --- Save sweep results -----------------------------------------------
df_sweep = pd.DataFrame(records)
print(df_sweep[df_sweep['p']==4].head(10))
print(df_sweep[df_sweep['p']==4]['final_gini'].unique())

df_sweep.to_csv(SWEEP_CSV, index=False)
print(f"Parameter sweep saved to {SWEEP_CSV}")

# --- Plotting heatmap for p=3 -----------------------------------------
pivot = (
    df_sweep[df_sweep['p'] == 4]
      .pivot(index='tau', columns='gamma', values='final_gini')
      .astype(float)            # <— ensure numeric dtype
)

plt.figure()
plt.imshow(pivot.values, origin='lower', aspect='auto')
plt.colorbar(label='Final Gini')
plt.xticks(range(len(pivot.columns)), pivot.columns)
plt.yticks(range(len(pivot.index)),    pivot.index)
plt.xlabel('Gamma')
plt.ylabel('Tau')
plt.title('Fairness (Gini) Heatmap (p=4)')
plt.tight_layout()
plt.savefig(HEATMAP_PNG)
print(f"Heatmap saved to {HEATMAP_PNG}")



# # paths
# SWEEP_CSV   = 'results/sweep/parameter_sweep.csv'
# HEATMAP_PNG = 'results/sweep/gini_heatmap.png'

# def plot_heatmap(p=4):
#     df = pd.read_csv(SWEEP_CSV)
#     # filter and cast
#     df_p = df[df['p'] == p].copy()
#     df_p['tau'] = df_p['tau'].astype(int)
#     df_p['gamma'] = df_p['gamma'].astype(int)
#     df_p['final_gini'] = df_p['final_gini'].astype(float)

#     # pivot
#     pivot = df_p.pivot(index='tau', columns='gamma', values='final_gini')

#     # reindex to full grid (in case some combos are missing)
#     taus   = sorted(df_p['tau'].unique())
#     gammas = sorted(df_p['gamma'].unique())
#     pivot = pivot.reindex(index=taus, columns=gammas)

#     # convert to numpy and mask NaNs
#     data = pivot.to_numpy(dtype=float)
#     mask = np.isnan(data)

#     plt.figure(figsize=(6,5))
#     # use a colormap that shows NaNs distinctly
#     cmap = plt.cm.viridis
#     cmap.set_bad(color='lightgray')

#     img = plt.imshow(data,
#                      origin='lower',
#                      aspect='auto',
#                      vmin=np.nanmin(data),
#                      vmax=np.nanmax(data),
#                      cmap=cmap)

#     plt.colorbar(img, label='Final Gini')
#     plt.xticks(range(len(gammas)), gammas)
#     plt.yticks(range(len(taus)), taus)
#     plt.xlabel('Gamma (γ)')
#     plt.ylabel('Tau (τ)')
#     plt.title(f'Fairness (Gini) Heatmap (p={p})')
#     os.makedirs(os.path.dirname(HEATMAP_PNG), exist_ok=True)
#     plt.tight_layout()
#     plt.savefig(HEATMAP_PNG)
#     plt.close()
#     print(f"Heatmap for p={p} saved to {HEATMAP_PNG}")

# if __name__ == "__main__":
#     plot_heatmap(p=4)
