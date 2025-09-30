# # solutions/redistribute_rents.py
# import os
# import pandas as pd

# # Input: baseline (uncongested) trades and congested trades
# BASE_CSV    = 'results/trades_with_features.csv'
# CONG_CSV    = 'results/trades_with_features(congested).csv'
# OUT_DIR     = 'results/solutions'
# os.makedirs(OUT_DIR, exist_ok=True)

# # Load data
# df_base = pd.read_csv(BASE_CSV)
# df_cong = pd.read_csv(CONG_CSV)

# # Build reference price: uncongested baseline LMP per buyer-hour
# ref = df_base.set_index(['buyer','hour'])['price']

# # Compute trade-level welfare (rent) for congested scenario
# key = df_cong.set_index(['buyer','hour'])
# values = ref.reindex(key.index).values
# welfare = (values - df_cong['price']) * df_cong['qty']

# df_cong = df_cong.copy()
# df_cong['welfare'] = welfare

# # Aggregate surplus by buyer agent
# grouped = df_cong.groupby('buyer')['welfare'].sum()
# agent_surplus = grouped.rename('surplus')

# # Identify gainers and losers
# gainers = agent_surplus[agent_surplus > 0]
# losers  = agent_surplus[agent_surplus < 0]

# # Total tax collected from gainers
# total_tax = gainers.sum()

# # Prepare redistribution series
# redistributed = pd.Series(0.0, index=agent_surplus.index)

# # Proportional rebate: losers receive share based on magnitude of their loss
# if not losers.empty:
#     loss_magnitudes = (-losers)
#     total_losses = loss_magnitudes.sum()
#     # each loser gets rebate = (their loss / total_losses) * total_tax
#     redistributed.loc[losers.index] = (loss_magnitudes / total_losses) * total_tax

# # Gainers get taxed fully (net zero surplus after tax)
# redistributed.loc[gainers.index] = 0.0

# # Combine into DataFrame
# redistribution = pd.DataFrame({
#     'surplus': agent_surplus,
#     'redistributed': redistributed
# })
# redistribution.to_csv(f'{OUT_DIR}/rent_redistribution.csv', index_label='buyer')

# # Write summary report
# with open(f'{OUT_DIR}/rent_report.txt', 'w') as f:
#     f.write('Rent Redistribution Summary (Congested Scenario)\n')
#     f.write('================================================\n')
#     f.write(f'Total tax collected from gainers: {total_tax:.2f}\n')
#     f.write(f'Number of gainers (taxed agents): {len(gainers)}\n')
#     f.write(f'Number of losers (rebate beneficiaries): {len(losers)}\n')
#     if not losers.empty:
#         f.write(f'Total losses to compensate: {total_losses:.2f}\n')
#         f.write(f'Rebate distribution is proportional to loss magnitude.\n')

# print('redistribute_rents.py: proportional redistribution outputs written to results/solutions/')


# import os
# import pandas as pd

# # Configuration
# BASE_CSV = 'results/trades_with_features.csv'  # uncongested trades
# CONGEST_CSV = 'results/trades_with_features(congested).csv'  # congested trades
# TAX_RATE = 0.4  # initial fraction of surplus to collect from gainers

# OUTPUT_DIR = 'results/solutions'
# os.makedirs(OUTPUT_DIR, exist_ok=True)


# def compute_surplus(df_cong, df_base):
#     # Build reference price series from uncongested scenario
#     ref = df_base.set_index(['buyer', 'hour'])['price']
#     df = df_cong.set_index(['buyer', 'hour']).copy()
#     df['ref_price'] = ref.reindex(df.index).values
#     # surplus >0: gains (buy cheaper than reference), <0: losses
#     df['surplus'] = (df['ref_price'] - df['price']) * df['qty']
#     return df.reset_index()


# def redistribute():
#     # Load data
#     df_base = pd.read_csv(BASE_CSV)
#     df_cong = pd.read_csv(CONGEST_CSV)

#     # Compute per-trade surplus
#     df = compute_surplus(df_cong, df_base)

#     # Aggregate per-agent net surplus
#     agent_surplus = df.groupby('buyer')['surplus'].sum()
#     gainers = agent_surplus[agent_surplus > 0].copy()
#     losers = agent_surplus[agent_surplus < 0].copy()

#     total_losses = -losers.sum()
#     raw_tax = gainers * TAX_RATE
#     total_raw_tax = raw_tax.sum()

#     # Cap and scale the tax pool to exactly cover losses if possible
#     if total_raw_tax >= total_losses:
#         tax_pool = total_losses
#         scale = total_losses / total_raw_tax
#         tax = raw_tax * scale
#     else:
#         tax_pool = total_raw_tax
#         scale = 1.0
#         tax = raw_tax
#         print(f"Warning: collected tax ({total_raw_tax:.2f}) < total losses ({total_losses:.2f});"  \
#               "rebates limited by tax pool.")

#     # Compute rebates proportional to loss magnitude
#     # weights sum to 1
#     weights = (-losers / total_losses)
#     rebates = weights * tax_pool

#     # Build results DataFrame
#     results = pd.DataFrame({
#         'agent': agent_surplus.index,
#         'surplus': agent_surplus.values,
#         'tax': agent_surplus.index.map(tax).fillna(0).values,
#         'rebate': agent_surplus.index.map(rebates).fillna(0).values
#     })
#     results['net_payoff'] = results['surplus'] - results['tax'] + results['rebate']

#     # Save per-agent results
#     results.to_csv(os.path.join(OUTPUT_DIR, 'redistribution_results.csv'), index=False)

#     # Write summary
#     summary_txt = os.path.join(OUTPUT_DIR, 'redistribution_summary.txt')
#     with open(summary_txt, 'w') as f:
#         f.write('Rent Redistribution Summary (Congested Scenario)\n')
#         f.write('===============================================\n')
#         f.write(f'Total losses to reimburse: {total_losses:.2f}\n')
#         f.write(f'Initial tax rate: {TAX_RATE:.2%}\n')
#         f.write(f'Total raw tax collected: {total_raw_tax:.2f}\n')
#         f.write(f'Scaled tax pool used: {tax_pool:.2f}\n')
#         f.write(f'Number of gainers (taxed): {len(gainers)}\n')
#         f.write(f'Number of losers (rebate recipients): {len(losers)}\n')
#         f.write(f'Scaling factor applied to tax: {scale:.4f}\n')
#         f.write('Rebate distribution: proportional to loss magnitude\n')
#     print(f"Redistribution complete. Outputs saved in {OUTPUT_DIR}/")


# if __name__ == '__main__':
#     redistribute()



# import os
# import pandas as pd
# import numpy as np

# # Configuration
# BASE_CSV    = 'results/trades_with_features.csv'       # Uncongested trades
# CONG_CSV    = 'results/trades_with_features(congested).csv'  # Congested trades
# OUTPUT_DIR  = 'results/solutions'
# TAX_RATE_MAX = 0.4  # Maximum fraction of surplus to tax (capped if needed)

# # utility
# def gini(array):
#     vals = np.sort(array)
#     n = len(vals)
#     cum = np.cumsum(vals, dtype=float)
#     if cum[-1] == 0:
#         return 0.0
#     return (n + 1 - 2 * (cum / cum[-1]).sum()) / n

# # load and merge data
# os.makedirs(OUTPUT_DIR, exist_ok=True)
# df_base = pd.read_csv(BASE_CSV)
# df_cong = pd.read_csv(CONG_CSV)

# # compute per-trade surplus: (uncongested_price - congested_price)*qty
# df_merge = (
#     df_cong
#     .merge(
#         df_base[['buyer', 'hour', 'price']],
#         on=['buyer', 'hour'],
#         suffixes=('','_base')
#     )
#     .assign(surplus=lambda d: (d['price_base'] - d['price']) * d['qty'])
# )

# # aggregate per-buyer
# agg = df_merge.groupby('buyer').agg(
#     total_surplus=('surplus', 'sum')
# ).reset_index()

# # classify gainers and losers
# gainers = agg[agg['total_surplus'] > 0].copy()
# losers  = agg[agg['total_surplus'] < 0].copy()

# # compute total gains/losses
# total_gain = gainers['total_surplus'].sum()
# # losses as positive number
# total_loss = -losers['total_surplus'].sum()

# # determine effective tax rate to fully cover losses (up to TAX_RATE_MAX)
# if total_gain > 0:
#     dynamic_rate = min(TAX_RATE_MAX, total_loss / total_gain)
# else:
#     dynamic_rate = 0.0

# # collect taxes from gainers
# gainers['tax'] = gainers['total_surplus'] * dynamic_rate

# tax_pool = gainers['tax'].sum()

# # distribute rebates proportionally to each loser’s loss magnitude
# if total_loss > 0:
#     losers['rebate'] = -losers['total_surplus'] / total_loss * tax_pool
# else:
#     losers['rebate'] = 0.0

# # prepare full summary
# summary = pd.concat([gainers, losers], sort=False)
# summary['rebate'] = summary.get('rebate', 0.0).fillna(0.0)
# summary['net_surplus'] = summary['total_surplus'] - summary.get('tax', 0.0).fillna(0.0) + summary['rebate']

# # save detailed per-agent
# summary.to_csv(os.path.join(OUTPUT_DIR, 'redistribution_results.csv'), index=False)

# # write summary text
# with open(os.path.join(OUTPUT_DIR, 'redistribution_summary.txt'), 'w') as f:
#     f.write('Rent Redistribution (Congested Scenario)\n')
#     f.write('=======================================\n')
#     f.write(f'Total gainers (taxed): {len(gainers)}\n')
#     f.write(f'Total losers (rebated): {len(losers)}\n')
#     f.write(f'Total gains before tax: {total_gain:.2f}\n')
#     f.write(f'Total losses to cover: {total_loss:.2f}\n')
#     f.write(f'Applied dynamic tax rate: {dynamic_rate:.4f}\n')
#     f.write(f'Total tax pool: {tax_pool:.2f}\n')
#     f.write(f'Gini coefficient of final net surpluses: {gini(summary['net_surplus'].clip(lower=0).values):.4f}\n')

# print('Redistribution scripts complete. Outputs in results/solutions/')







# -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#

# solutions/redistribute_rents.py

# import pandas as pd
# import numpy as np
# import os

# # files:
# BASELINE_CSV    = 'results/trades_with_features.csv'
# CONGESTED_CSV   = 'results/trades_with_features(congested).csv'
# OUT_CSV         = 'results/solutions/redistribution_results.csv'
# SUMMARY_TXT     = 'results/solutions/redistribution_summary.txt'

# def gini(array):
#     vals = np.sort(array)
#     n = len(vals)
#     cum = np.cumsum(vals, dtype=float)
#     return (n + 1 - 2 * (cum / cum[-1]).sum()) / n


# # ---------- main routine ----------------------------------------------
# def redistribute_rents(
#         baseline_csv, congested_csv,
#         out_csv, summary_txt,
#         p: float   = 3.0,     # progressivity exponent
#         tau: float = 20.0,    # initial tax-free surplus threshold
#         gamma: float = 2.0,   # desired uplift for every loser
#         tau_step: float = 5.0,  # ↓ τ by this amount while searching
#         max_iter: int = 10      # safety cap on iterations
# ):
#     # ---------- 1. build surplus --------------------------------------
#     df_base = pd.read_csv(baseline_csv)
#     df_cong = pd.read_csv(congested_csv)
#     # --- build per-trade surplus -----------------------------
#     ref = df_base.set_index(['buyer', 'hour'])['price']
#     df = df_cong.set_index(['buyer', 'hour']).copy()
#     df['value'] = ref.reindex(df.index).values
#     df['surplus'] = (df['value'] - df['price']) * df['qty']
#     df.reset_index(inplace=True)

#     # ---------- 2. search for τ that raises enough tax ----------------
#     for _ in range(max_iter + 1):
#         losers = df[df['surplus'] < 0].copy()
#         exempt_cutoff = max(tau, gamma)  # always spare gains ≤ γ from tax
#         small_gainers = df[(df['surplus'] >= 0) & (df['surplus'] <= exempt_cutoff)].copy()
#         big_gainers   = df[df['surplus'] > exempt_cutoff].copy()

#         total_losses = -losers['surplus'].sum()
#         n_losers     = len(losers)

#         # tax big gainers (progressive)
#         need_for_gamma = n_losers * gamma + np.clip(gamma - small_gainers['surplus'], 0, None).sum()
#         total_needed = total_losses + need_for_gamma

#         diff = big_gainers['surplus'] - tau
#         if not diff.empty:
#             # Two-tier linear tax: base rate r up to breakpoint B, higher rate r*(1+delta) above B
#             B = diff.median()  # breakpoint – the median surplus above τ
#             delta = 0.5        # 50 % higher rate for the very large pockets – tweak if desired

#             below = diff.clip(upper=B)
#             above = (diff - B).clip(lower=0)
#             denom = below.sum() + (1 + delta) * above.sum()

#             if denom > 0:
#                 r = min(1.0, total_needed / denom)
#                 tax = r * below + r * (1 + delta) * above
#                 # never confiscate more than the available surplus
#                 big_gainers['tax'] = np.minimum(tax, diff)
#             else:
#                 big_gainers['tax'] = 0.0

#             pool_collected = big_gainers['tax'].sum()
#             # If we still came up short (e.g. r hit the 100 % ceiling), fall back to old progressive method
#             if pool_collected + 1e-6 < total_needed:
#                 weights = diff ** p
#                 base_tax = weights / weights.sum() * total_needed
#                 big_gainers['tax'] = np.minimum(base_tax, diff)
#         else:
#             big_gainers['tax'] = 0.0
#         pool_collected = big_gainers['tax'].sum()

#         # re-compute need after actual taxes (may be lower due to capping)
#         need_after_tax = n_losers * gamma + np.clip(gamma - small_gainers['surplus'], 0, None).sum()

#         # success?
#         if pool_collected >= total_losses + need_after_tax or tau <= 0:
#             break
#         tau = max(0, tau - tau_step)

#     # ---------- 3. rebates & uplifts (same logic as before) -----------
#     if pool_collected < total_losses:          # cannot cover losses
#         scale           = pool_collected / total_losses
#         losers['rebate'] = -losers['surplus'] * scale
#         gamma_eff       = 0.0
#     else:
#         losers['rebate'] = -losers['surplus']
#         pool_remaining   = pool_collected - total_losses

#         need_for_gamma  = n_losers * gamma \
#                         + np.clip(gamma - small_gainers['surplus'], 0, None).sum()
#         gamma_scale     = min(1.0, pool_remaining / need_for_gamma) if need_for_gamma else 0.0
#         gamma_eff       = gamma * gamma_scale

#         losers['rebate']          += gamma_eff
#         small_gainers['rebate']    = np.clip(gamma_eff - small_gainers['surplus'], 0, None)
#         used_pool                  = need_for_gamma * gamma_scale
#         if pool_remaining - used_pool > 1e-6:             # shrink everybody’s tax equally
#             shrink = (pool_collected - (pool_remaining - used_pool)) / pool_collected
#             big_gainers['tax'] *= shrink

#     # ---------- 4. final nets & output --------------------------------
#     losers['final_net']        = losers['surplus'] + losers['rebate']
#     small_gainers['tax']       = 0.0
#     small_gainers['final_net'] = small_gainers['surplus'] + small_gainers['rebate']
#     big_gainers['final_net']   = big_gainers['surplus'] - big_gainers['tax']

#     all_agents = pd.concat([
#         big_gainers[['buyer','surplus','tax','final_net']],
#         small_gainers[['buyer','surplus','rebate','final_net']].rename(columns={'rebate':'tax'}),
#         losers[['buyer','surplus','rebate','final_net']].rename(columns={'rebate':'tax'})
#     ], ignore_index=True)

#     os.makedirs(os.path.dirname(out_csv), exist_ok=True)
#     all_agents.to_csv(out_csv, index=False)

#     final_gini = gini(all_agents['final_net'].clip(lower=0).values)

#     with open(summary_txt, "w", encoding="utf-8") as f:
#         f.write("Rent Redistribution (Congested Scenario)\n")
#         f.write("=======================================\n")
#         f.write(f"τ (tax-free threshold found):       {tau}\n")
#         f.write(f"Desired loser uplift γ:            {gamma}\n")
#         f.write(f"Effective γ paid:                  {gamma_eff:.2f}\n")
#         f.write(f"Progressivity exponent p:          {p}\n")
#         f.write(f"Big gainers taxed:                 {len(big_gainers)}\n")
#         f.write(f"Small gainers (rebated):           {len(small_gainers)}\n")
#         f.write(f"Losers:                            {len(losers)}\n")
#         f.write(f"Gini after redistribution:         {final_gini:.4f}\n")

#     print("Done – results written to", out_csv)
#     print("Summary →", summary_txt)

#     return float(final_gini)


# if __name__ == "__main__":
#     redistribute_rents(
#         BASELINE_CSV, CONGESTED_CSV, OUT_CSV, SUMMARY_TXT,
#         #1 p=3.0, tau=20.0, gamma=2.0      # change defaults here if desired
#         #2 p=3.0, tau=10.0, gamma=5.0
#         p=4.0, tau=20.0, gamma=10.0
#     )














# --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------#


# solutions/redistribute_rents.py
import pandas as pd
import numpy as np
import os
from typing import Optional

# files (kept as examples; sweep may call function directly with paths)
BASELINE_CSV    = 'results/trades_with_features.csv'
CONGESTED_CSV   = 'results/trades_with_features(congested).csv'
OUT_CSV         = 'results/solutions/redistribution_results.csv'
SUMMARY_TXT     = 'results/solutions/redistribution_summary.txt'


def gini(array: np.ndarray) -> float:
    """Compute Gini coefficient of array of non-negative values.
    Returns 0.0 if total sum is zero (avoids divide-by-zero)."""
    vals = np.sort(np.asarray(array, dtype=float))
    if vals.size == 0:
        return 0.0
    cum = np.cumsum(vals, dtype=float)
    tot = cum[-1]
    if tot == 0.0:
        return 0.0
    n = len(vals)
    return (n + 1 - 2 * (cum / tot).sum()) / n


def redistribute_rents(
        baseline_csv: str,
        congested_csv: str,
        out_csv: Optional[str] = OUT_CSV,
        summary_txt: Optional[str] = SUMMARY_TXT,
        p: float = 4.0,       # progressivity exponent (default changed to p=4)
        tau: float = 20.0,    # tax-free surplus threshold (default τ=20)
        gamma: float = 10.0,  # desired uplift per loser (default γ=10)
        tau_step: float = 5.0,
        max_iter: int = 10
) -> float:
    """
    Return final_gini. If out_csv/summary_txt provided (not None), write outputs.
    Defaults set to p=4, tau=20, gamma=10 — this is the parameter set that
    produced ~0.3727 Gini in your sweep.
    """
    # ---------- 1. build surplus --------------------------------------
    df_base = pd.read_csv(baseline_csv)
    df_cong = pd.read_csv(congested_csv)

    # Build per-trade surplus using uncongested price as value reference
    ref = df_base.set_index(['buyer', 'hour'])['price']
    df = df_cong.set_index(['buyer', 'hour']).copy()
    df['value'] = ref.reindex(df.index).values
    df['surplus'] = (df['value'] - df['price']) * df['qty']
    df.reset_index(inplace=True)

    # ---------- 2. search for τ that raises enough tax ----------------
    pool_collected = 0.0
    gamma_eff = 0.0
    for _ in range(max_iter + 1):
        losers = df[df['surplus'] < 0].copy()
        exempt_cutoff = max(tau, gamma)  # spare gains ≤ γ from tax
        small_gainers = df[(df['surplus'] >= 0) & (df['surplus'] <= exempt_cutoff)].copy()
        big_gainers = df[df['surplus'] > exempt_cutoff].copy()

        total_losses = -losers['surplus'].sum()
        n_losers = len(losers)

        # tax big gainers (progressive)
        need_for_gamma = n_losers * gamma + np.clip(gamma - small_gainers['surplus'], 0, None).sum()
        total_needed = total_losses + need_for_gamma

        diff = big_gainers['surplus'] - tau
        if not diff.empty:
            # two-tier linear tax with a breakpoint B
            B = diff.median()
            delta = 0.5
            below = diff.clip(upper=B)
            above = (diff - B).clip(lower=0)
            denom = below.sum() + (1 + delta) * above.sum()

            if denom > 0:
                r = min(1.0, total_needed / denom)
                tax = r * below + r * (1 + delta) * above
                big_gainers['tax'] = np.minimum(tax, diff)
            else:
                big_gainers['tax'] = 0.0

            pool_collected = big_gainers['tax'].sum()
            # fallback progressive allocation if still short
            if pool_collected + 1e-9 < total_needed:
                weights = diff.clip(lower=0) ** p
                if weights.sum() > 0:
                    base_tax = weights / weights.sum() * total_needed
                    big_gainers['tax'] = np.minimum(base_tax, diff)
        else:
            big_gainers['tax'] = 0.0
            pool_collected = 0.0

        # recompute need after tax capping
        need_after_tax = n_losers * gamma + np.clip(gamma - small_gainers['surplus'], 0, None).sum()

        if pool_collected >= total_losses + need_after_tax or tau <= 0:
            break
        tau = max(0.0, tau - tau_step)

    # ---------- 3. rebates & uplifts ----------------------------------
    if pool_collected <= 0 or len(losers) == 0:
        # nothing to distribute (no pool or no losers)
        losers['rebate'] = 0.0
        small_gainers['rebate'] = 0.0
        big_gainers['tax'] = big_gainers.get('tax', 0.0)
        gamma_eff = 0.0
    else:
        if pool_collected < -losers['surplus'].sum():  # cannot fully cover losses
            total_losses = -losers['surplus'].sum()
            scale = pool_collected / total_losses if total_losses > 0 else 0.0
            losers['rebate'] = -losers['surplus'] * scale
            gamma_eff = 0.0
        else:
            # fully cover losses first
            losers['rebate'] = -losers['surplus']
            pool_remaining = pool_collected - (-losers['surplus'].sum())

            need_for_gamma = n_losers * gamma + np.clip(gamma - small_gainers['surplus'], 0, None).sum()
            gamma_scale = min(1.0, pool_remaining / need_for_gamma) if need_for_gamma > 0 else 0.0
            gamma_eff = gamma * gamma_scale

            losers['rebate'] += gamma_eff
            small_gainers['rebate'] = np.clip(gamma_eff - small_gainers['surplus'], 0, None)
            used_pool = need_for_gamma * gamma_scale
            # if leftover pool still exists, shrink taxes proportionally (slightly)
            leftover = pool_remaining - used_pool
            if leftover < -1e-9:
                # shouldn't happen, but guard
                pass
            elif leftover > 1e-9:
                # shrink taxes a little so total collected equals consumed pool
                cur_tax_sum = big_gainers['tax'].sum()
                if cur_tax_sum > 0:
                    shrink = (pool_collected - leftover) / pool_collected
                    big_gainers['tax'] = big_gainers['tax'] * shrink

    # ---------- 4. finalize outputs -----------------------------------
    losers['final_net'] = losers['surplus'] + losers['rebate']
    small_gainers['tax'] = small_gainers.get('rebate', 0.0) * 0.0  # zero tax column for uniformity
    small_gainers['final_net'] = small_gainers['surplus'] + small_gainers.get('rebate', 0.0)
    big_gainers['final_net'] = big_gainers['surplus'] - big_gainers.get('tax', 0.0)

    # unify columns: rename rebate -> tax for losers/small_gainers so all rows have 'tax'
    losers_out = losers[['buyer', 'surplus', 'rebate', 'final_net']].rename(columns={'rebate': 'tax'})
    small_out = small_gainers[['buyer', 'surplus', 'rebate', 'final_net']].rename(columns={'rebate': 'tax'})
    big_out = big_gainers[['buyer', 'surplus', 'tax', 'final_net']]

    all_agents = pd.concat([big_out, small_out, losers_out], ignore_index=True, sort=False).fillna(0.0)

    # Write outputs only if paths provided
    if out_csv:
        out_dir = os.path.dirname(out_csv)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        all_agents.to_csv(out_csv, index=False)

    final_gini = gini(all_agents['final_net'].clip(lower=0).values)

    if summary_txt:
        summary_dir = os.path.dirname(summary_txt)
        if summary_dir:
            os.makedirs(summary_dir, exist_ok=True)
        with open(summary_txt, "w", encoding="utf-8") as f:
            f.write("Rent Redistribution (Congested Scenario)\n")
            f.write("=======================================\n")
            f.write(f"τ (tax-free threshold found):       {tau}\n")
            f.write(f"Desired loser uplift γ:            {gamma}\n")
            f.write(f"Effective γ paid:                  {gamma_eff:.2f}\n")
            f.write(f"Progressivity exponent p:          {p}\n")
            f.write(f"Big gainers taxed:                 {len(big_gainers)}\n")
            f.write(f"Small gainers (rebated):           {len(small_gainers)}\n")
            f.write(f"Losers:                            {len(losers)}\n")
            f.write(f"Gini after redistribution:         {final_gini:.4f}\n")

    # return final Gini for programmatic use (sweep etc.)
    return float(final_gini)


if __name__ == "__main__":
    # convenience run (writes results by default)
    g = redistribute_rents(
        BASELINE_CSV,
        CONGESTED_CSV,
        OUT_CSV,
        SUMMARY_TXT,
        p=4.0, tau=20.0, gamma=10.0,
        tau_step=5.0, max_iter=10
    )
    print("Final Gini:", g)
