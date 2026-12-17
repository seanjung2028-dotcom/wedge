"""Validation report for the ladder model: the untouched 2026 test (Weeks 1-13, walk-forward, calibration locked on 2025), with the
2025 calibration period for reference. Brier, log loss, Brier skill against each player's last-8-game hit rate, reliability by
probability bin, the high-probability band, and game-clustered bootstrap intervals. Writes ladder/out/validation.json."""
import json, sys
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
sys.path.insert(0, '/home/claude/wedger/ladder')
import calib as CAL, evaluate as EV
D = '/home/claude/wedger/ladder/'
C = json.load(open(D + 'calib.json'))


def prep(name):
    df = pd.read_parquet(D + f'bt/{name}.parquet')

    parts = []
    for s, g in df.groupby('stat'):
        g = g.copy(); g['pc'] = CAL.apply(C['families'], s, g.p.values); g['pc_lo'] = CAL.apply(C['families'], s, g.p_lo.values); parts.append(g)
    df = pd.concat(parts).sort_index()
    return EV.baselines(df)


def ll(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
def br(y, p): return float(np.mean((np.asarray(p) - y) ** 2))


def boot_ci(df, f, n=400, seed=3):
    """game-clustered bootstrap of a statistic f(df)"""
    rng = np.random.default_rng(seed); gids = df.game_id.unique(); by = {g: d for g, d in df.groupby('game_id')}
    v = [f(pd.concat([by[g] for g in rng.choice(gids, len(gids))])) for _ in range(n)]
    return [round(float(np.quantile(v, 0.025)), 4), round(float(np.quantile(v, 0.975)), 4)]


def block(df, label):
    d = df.dropna(subset=['b8'])
    y = d.y.values
    out = {'label': label, 'games': int(d.game_id.nunique()), 'forecasts': int(len(d)),
           'brier': {'model': br(y, d.pc), 'raw': br(y, d.p), 'last8': br(y, d.b8), 'last3': br(y, d.b3), 'season': br(y, d.bs)},
           'logloss': {'model': ll(y, d.pc), 'raw': ll(y, d.p), 'last8': ll(y, d.b8)}}
    out['brier_skill_vs_last8'] = 1 - out['brier']['model'] / out['brier']['last8']
    out['brier_skill_ci'] = boot_ci(d, lambda x: 1 - br(x.y.values, x.pc) / br(x.y.values, x.b8), n=200)
    bins = [0, .1, .2, .3, .4, .5, .6, .7, .75, .8, .85, .9, .95, 1.0]
    c = pd.cut(d.pc, bins, include_lowest=True)
    out['reliability'] = [{'bin': str(k), 'n': int(len(g)), 'pred': round(float(g.pc.mean()), 3), 'hit': round(float(g.y.mean()), 3),
                           'last8_pred': round(float(g.b8.mean()), 3)} for k, g in d.groupby(c, observed=True)]
    hi = d[d.pc_lo >= 0.70]
    out['stage1_band'] = {'rule': 'calibrated low end >= 70% (any price)', 'n': int(len(hi)), 'pred': round(float(hi.pc.mean()), 3), 'hit': round(float(hi.y.mean()), 3),
                          'ci_hit': boot_ci(hi, lambda x: float(x.y.mean()), n=200) if len(hi) > 50 else None}
    out['by_stat'] = {s: {'n': int(len(g)), 'model': round(br(g.y.values, g.pc), 4), 'last8': round(br(g.y.values, g.b8), 4),
                          'pred': round(float(g.pc.mean()), 3), 'hit': round(float(g.y.mean()), 3)} for s, g in d.groupby('stat')}
    # calibration slope/intercept on the logit scale
    from sklearn.linear_model import LogisticRegression
    z = CAL.lg(d.pc.values).reshape(-1, 1); m = LogisticRegression(C=1e4).fit(z, y)
    out['calibration_slope'], out['calibration_intercept'] = round(float(m.coef_[0][0]), 3), round(float(m.intercept_[0]), 3)
    return out


if __name__ == '__main__':
    rep = {'calibration': {k: C[k] for k in ('method', 'fitted_on', 'n', 'selection')},
           'test': block(prep('test26'), '2026 Weeks 1-13 (untouched test)'),
           'calib_period': block(prep('cal25'), '2025 Weeks 1-18 (calibration fitted here)')}
    json.dump(rep, open(D + 'out/validation.json', 'w'), indent=1, default=float)
    for k in ('test', 'calib_period'):
        b = rep[k]
        print(f"== {b['label']}: {b['games']} games, {b['forecasts']} forecasts")
        print('  brier', {k2: round(v, 4) for k2, v in b['brier'].items()}, 'skill vs last8', round(b['brier_skill_vs_last8'], 3), b['brier_skill_ci'])
        print('  logloss', {k2: round(v, 4) for k2, v in b['logloss'].items()}, 'slope', b['calibration_slope'], 'int', b['calibration_intercept'])
        print('  stage1', b['stage1_band'])
        print(pd.DataFrame(b['reliability']).to_string(index=False))
