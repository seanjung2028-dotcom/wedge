"""Probability calibration for the ladder model, fitted only on the calibration period (2025 season, walk-forward forecasts) and
locked before the 2026 test. Candidates: none (raw), Platt (logistic on the logit, one fit per stat family), isotonic (per family).
The choice is made inside 2025 by a time split (fit on weeks 1-9, score on weeks 10-18); the chosen method is then refitted on all of
2025 and saved to ladder/calib.json. Usage: python3 ladder/calib.py cal25"""
import sys, json
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
from sklearn.isotonic import IsotonicRegression
D = '/home/claude/wedger/ladder/'
FAM = {'rec': 'catches', 'recyd': 'yards', 'rushyd': 'yards', 'rryd': 'yards', 'car': 'attempts', 'passatt': 'attempts', 'passyd': 'yards'}
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
ilg = lambda z: 1 / (1 + np.exp(-z))


def fit_platt(p, y):
    """logistic regression of y on logit(p): returns (a, b), calibrated = sigmoid(a + b*logit p)"""
    from sklearn.linear_model import LogisticRegression
    m = LogisticRegression(C=1e4).fit(lg(p).reshape(-1, 1), y)
    return float(m.intercept_[0]), float(m.coef_[0][0])


def fit(df, method):
    out = {}
    for fam, d in df.groupby(df.stat.map(FAM)):
        if method == 'platt': out[fam] = {'platt': fit_platt(d.p.values, d.y.values)}
        elif method == 'iso':
            ir = IsotonicRegression(y_min=0.001, y_max=0.999, out_of_bounds='clip').fit(d.p.values, d.y.values)
            out[fam] = {'iso': [ir.X_thresholds_.round(4).tolist(), ir.y_thresholds_.round(4).tolist()]}
        else: out[fam] = {}
    return out


def apply(C, stat, p):
    c = C.get(FAM.get(stat, 'yards'), {})
    p = np.asarray(p, float)
    if 'platt' in c: a, b = c['platt']; return ilg(a + b * lg(p))
    if 'iso' in c: x, yv = c['iso']; return np.interp(p, x, yv)
    return p


def score(y, p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return float(np.mean((p - y) ** 2)), float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


if __name__ == '__main__':
    df = pd.read_parquet(D + f'bt/{sys.argv[1]}.parquet')
    wk = df.gidx % 100
    tr, va = df[wk <= 9], df[wk >= 10]
    res = {}
    for m in ('raw', 'platt', 'iso'):
        C = fit(tr, m)
        p = np.concatenate([apply(C, s, g.p.values) for s, g in va.groupby('stat')]); y = np.concatenate([g.y.values for s, g in va.groupby('stat')])
        res[m] = score(y, p)
        print(f'{m:6} weeks 10-18 of 2025 (fit on 1-9): brier {res[m][0]:.4f} logloss {res[m][1]:.4f}')
    best = min(res, key=lambda m: res[m][1])
    C = fit(df, best)
    json.dump({'method': best, 'fitted_on': '2025 regular season, walk-forward forecasts (weeks 1-18)', 'n': int(len(df)), 'families': C,
               'selection': {m: {'brier': round(v[0], 4), 'logloss': round(v[1], 4)} for m, v in res.items()}},
              open(D + 'calib.json', 'w'), indent=1)
    print('chosen', best, json.dumps(C)[:400])
