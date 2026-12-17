"""Scoring for ladder backtests: Brier, log loss, reliability by probability bin, and the simple baselines the spec requires
(each player's empirical hit rate over his last 8 and last 3 games, and his season-to-date rate), all on the same forecasts.
Usage: python3 ladder/evaluate.py <name> [<name> ...]"""
import sys
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
sys.path.insert(0, '/home/claude/wedger/ladder')
D = '/home/claude/wedger/ladder/'
COL = {'rec': 'rec', 'recyd': 'ryd', 'rushyd': 'rush_yd', 'car': 'carries', 'passyd': 'pyd', 'passatt': 'att'}
_PG = None


def pg():
    global _PG
    if _PG is None:
        P = pd.read_parquet(D + 'data/player_games.parquet')
        P = P[P.played == 1].copy()
        P['rryd'] = P.ryd + P.rush_yd
        _PG = P.sort_values('gidx')
    return _PG


def baselines(df):
    """empirical rates from each player's games before the cut (Laplace-smoothed): last 8, last 3, season to date"""
    P = pg()
    out = {'b8': [], 'b3': [], 'bs': []}
    by = {p: g for p, g in P.groupby('player_id')}
    for r in df[['player_id', 'gidx', 'stat', 'k']].itertuples(index=False):
        g = by.get(r.player_id)
        if g is None: v8 = v3 = vs = np.nan
        else:
            h = g[g.gidx < r.gidx]
            col = 'rryd' if r.stat == 'rryd' else COL[r.stat]
            x = h[col].values
            f = lambda a: (np.sum(a >= r.k) + 1) / (len(a) + 2)
            v8, v3 = f(x[-8:]), f(x[-3:])
            hs = h[(h.gidx // 100) == (r.gidx // 100)][col].values
            vs = f(hs)
        out['b8'].append(v8); out['b3'].append(v3); out['bs'].append(vs)
    for k, v in out.items(): df[k] = v
    return df


def scores(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return {'brier': float(np.mean((p - y) ** 2)), 'logloss': float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))}


def reliability(df, col='p', bins=(0, .1, .2, .3, .4, .5, .6, .7, .75, .8, .85, .9, .95, 1.0)):
    c = pd.cut(df[col], bins, include_lowest=True)
    return df.groupby(c, observed=True).agg(n=('y', 'size'), predicted=(col, 'mean'), observed=('y', 'mean')).round(3)


if __name__ == '__main__':
    for name in sys.argv[1:]:
        df = pd.read_parquet(D + f'bt/{name}.parquet')
        df = baselines(df)
        print(f'== {name}: {len(df)} forecasts, {df.game_id.nunique()} games')
        for c in ('p', 'b8', 'b3', 'bs'):
            d = df.dropna(subset=[c]); s = scores(d.y.values, d[c].values)
            print(f'  {c:3} brier {s["brier"]:.4f} logloss {s["logloss"]:.4f}')
        print(df.groupby('stat').apply(lambda d: pd.Series({'n': len(d), 'model': scores(d.y.values, d.p.values)['brier'], 'last8': scores(d.y.values, d.b8.values)['brier'],
                                                            'mean_p': d.p.mean(), 'hit': d.y.mean()}), include_groups=False).round(4).to_string())
        print(reliability(df).to_string())
