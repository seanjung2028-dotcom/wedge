"""Compare backtest specs on the same forecasts (the intersection of game, player, stat and rung), so a spec that spreads its
distribution wider and so keeps more rungs in range isn't scored on a different set. Usage: python3 ladder/compare.py name1 name2 ..."""
import sys
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
D = '/home/claude/wedger/ladder/bt/'
K = ['game_id', 'player_id', 'stat', 'k']
dfs = {n: pd.read_parquet(D + n + '.parquet').set_index(K) for n in sys.argv[1:]}
idx = None
for d in dfs.values(): idx = d.index if idx is None else idx.intersection(d.index)
print('common forecasts', len(idx))
rows = []
for n, d in dfs.items():
    x = d.loc[idx]; p = x.p.clip(1e-6, 1 - 1e-6); y = x.y
    ll = -(y * np.log(p) + (1 - y) * np.log(1 - p)).mean()
    hi = x[x.p >= 0.6]
    rows.append({'spec': n, 'brier': ((p - y) ** 2).mean(), 'logloss': ll, 'bias(mean p - hit)': (p - y).mean(),
                 'p>=60: n': len(hi), 'p>=60: pred': hi.p.mean(), 'p>=60: hit': hi.y.mean()})
print(pd.DataFrame(rows).set_index('spec').round(4).sort_values('logloss').to_string())
