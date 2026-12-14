"""Wedge % v7 calibration (Sun Dec 13 weekly review; owner: "correct any corrections there needs to be ... as we intake more and more data,
the model's accuracy is to be improved week-by-week").

Why: v6's lens weights were fit on Weeks 7-9 only. On every line graded since (Week 11's full ladders and the posted boards of Weeks 12-14),
the lens's move away from the market added nothing on average (beta about 0.1 +/- 0.3) and hurt on rushing unders (beta about -1.2):
the finals it chose hit 68.5% while it said 75.6% and the market said 72.0%.

Model (logistic, offset = the market):
    logit P(side) = logit(market mid) + a[c] + beta[g] * (logit(v6 Wedge %) - logit(market mid))
  g = family x side (receiving, rushing, rush + rec; Yes / No): how much of the lens's move to keep
  c = line type (the same, with quarterback rushing on its own): what the market misprices by line type
Both are ridge-shrunk toward 0 (= the market) with prior sd tau_beta / tau_a, picked by leave-one-week-out log loss over the graded weeks.
Refit every week after grading: python3 bt/fit_v7.py  (reads bt/w12_model/rows_w11_graded.csv and review/pool.csv)
Writes bt/cal_v7.json (coefficients, the CV report). final<N>/build.py applies it in place of bt/cal_cat.json."""
import json, itertools
import numpy as np, pandas as pd
from scipy.optimize import minimize
W = '/home/claude/wedger/'
GROUPS = ['recv|Yes', 'recv|No', 'rush|Yes', 'rush|No', 'rr|Yes', 'rr|No']
CATS = GROUPS + ['qbrush|Yes', 'qbrush|No']
cl = lambda p: np.clip(np.asarray(p, float), 0.5, 99.5) / 100
L = lambda p: np.log(p / (1 - p)); S = lambda z: 1 / (1 + np.exp(-z))


def fam(stat): return 'rush' if stat in ('rushyd', 'rushatt') else 'rr' if stat == 'rryd' else 'recv'


def data():
    a = pd.read_csv(W + 'bt/w12_model/rows_w11_graded.csv'); a = a[a.result.isin(['Won', 'Lost'])]
    A = pd.DataFrame({'week': 11, 'game': a.game, 'player': a.player, 'stat': a.stat, 'side': a.side, 'pos': '', 'mkt': a.kalshi, 'ours': a.v6b,
                      'y': (a.result == 'Won').astype(int), 'decision': a.call})
    p = pd.read_csv(W + 'review/pool.csv')
    B = pd.DataFrame({'week': p.week, 'game': p.game, 'player': p.player, 'stat': p.stat, 'side': p.side, 'pos': p.pos.fillna(''), 'mkt': p.mkt, 'ours': p.mid,
                      'y': p.y, 'decision': p.decision})
    D = pd.concat([A, B], ignore_index=True)
    # Week 11's rows carry no position: quarterbacks from the season's stats
    st = pd.read_csv(W + 'res1211/stats_player_week_2026.csv', usecols=['player_display_name', 'position'], low_memory=False).drop_duplicates('player_display_name', keep='last')
    pos = dict(zip(st.player_display_name, st.position))
    D['pos'] = [p_ or pos.get(n, '') for p_, n in zip(D.pos, D.player)]
    D = D[(D.mkt > 3) & (D.mkt < 97)].copy()
    D['g'] = [f'{fam(s)}|{sd}' for s, sd in zip(D.stat, D.side)]
    D['c'] = [('qbrush|' + sd) if (fam(s) == 'rush' and p_ == 'QB') else f'{fam(s)}|{sd}' for s, sd, p_ in zip(D.stat, D.side, D.pos)]
    D['lm'] = L(cl(D.mkt)); D['d'] = L(cl(D.ours)) - D.lm
    # Week 11 is every rung of every ladder; Weeks 12-14 are one line per player and market. Weight Week 11 down so each week counts about equally.
    n12 = D[D.week >= 12].groupby('week').size().mean()
    D['w'] = np.where(D.week == 11, n12 / max((D.week == 11).sum(), 1), 1.0)
    return D


def design(D):
    Xb = np.column_stack([(D.g == g).values * D.d.values for g in GROUPS])
    Xa = np.column_stack([(D.c == c).values.astype(float) for c in CATS])
    return np.hstack([Xb, Xa])


def fit(D, tb, ta):
    X = design(D); off = D.lm.values; y = D.y.values; w = D.w.values
    pen = np.r_[np.full(len(GROUPS), 1 / (2 * tb ** 2)), np.full(len(CATS), 1 / (2 * ta ** 2))]
    def f(b):
        p = S(off + X @ b)
        nll = -np.sum(w * (y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12)))
        return nll + np.sum(pen * b ** 2), X.T @ (w * (p - y)) + 2 * pen * b
    return minimize(f, np.zeros(X.shape[1]), jac=True, method='L-BFGS-B').x


def predict(D, b): return S(D.lm.values + design(D) @ b)


def ll(y, p): p = np.clip(p, 1e-6, 1 - 1e-6); return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def cv(D, tb, ta):
    out = []
    for wk in sorted(D.week.unique()):
        tr, te = D[D.week != wk], D[D.week == wk]
        b = fit(tr, tb, ta); out.append((wk, len(te), ll(te.y.values, predict(te, b)), ll(te.y.values, cl(te.mkt)), ll(te.y.values, cl(te.ours))))
    return out


if __name__ == '__main__':
    D = data()
    grid = []
    for tb, ta in itertools.product([0.05, 0.15, 0.3, 0.5, 1.0], [0.02, 0.05, 0.1, 0.2]):
        r = cv(D[D.week >= 12], tb, ta)   # scored on the posted boards (the lines the card chooses from); Week 11 only trains
        r11 = cv(D, tb, ta)
        tot = sum(n * a for _, n, a, _, _ in r11 if _ >= 12) / sum(n for wk, n, *_ in r11 if wk >= 12)
        grid.append((tot, tb, ta))
    grid.sort(); best, tb, ta = grid[0]
    rep = cv(D, tb, ta)
    b = fit(D, tb, ta)
    coef = {'beta': {g: round(float(v), 4) for g, v in zip(GROUPS, b[:len(GROUPS)])}, 'a': {c: round(float(v), 4) for c, v in zip(CATS, b[len(GROUPS):])}}
    sc = [x for x in rep if x[0] >= 12]; n = sum(x[1] for x in sc)
    summ = {'v7': round(sum(x[1] * x[2] for x in sc) / n, 5), 'market': round(sum(x[1] * x[3] for x in sc) / n, 5), 'posted': round(sum(x[1] * x[4] for x in sc) / n, 5)}
    out = {'fit_at': pd.Timestamp.now(tz='America/Chicago').strftime('%a %b %-d %Y %-I:%M %p CT'), 'weeks': sorted(int(w) for w in D.week.unique()),
           'n': int(len(D)), 'tau_beta': tb, 'tau_a': ta, **coef,
           'cv_logloss_weeks12plus': summ, 'cv_by_week': [{'week': int(w), 'n': int(n_), 'v7': round(a, 5), 'market': round(m, 5), 'posted': round(o, 5)} for w, n_, a, m, o in rep],
           'grid': [{'tau_beta': t1, 'tau_a': t2, 'cv': round(s, 5)} for s, t1, t2 in grid[:8]],
           'note': 'logit P = logit(mkt) + a[c] + beta[g] * (logit(v6) - logit(mkt)); g = family|side, c = line type (qbrush = QB rushing). Shrunk to the market.'}
    json.dump(out, open(W + 'bt/cal_v7.json', 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('weeks', 'n', 'tau_beta', 'tau_a', 'beta', 'a', 'cv_logloss_weeks12plus', 'cv_by_week')}, indent=1))
