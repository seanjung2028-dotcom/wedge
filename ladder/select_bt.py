"""Climb the Ladder — selection-procedure backtest on saved Kalshi pulls (2026 Weeks 10-13: the slates whose full ladders were saved
before kickoff). Each slate is rebuilt from what was known at the pull: the ladders and their prices, ESPN's injury list at that
time, the week's active rosters, the starter from the last game, the Kalshi-implied margin and total. Then:
  1. Model I alone (calibrated) and the market's own price are scored on every listed rung.
  2. The market-informed chance (logit blend of Model I and the market's mid price) is fitted leave-one-week-out, so each week is
     scored with weights fitted on the other three, and the live rules run on it: stage 1 (low end >= 70%), stage 2 (<= 75c and
     not above our number), the anchor (top final) and up to two locks (next finals, one line per player).
  3. Joint chances: for same-game pairs and triples of high-chance lines, the simulated dependence (lift over independence) is
     checked against what actually came in, against assuming independence.
Usage: python3 ladder/select_bt.py  -> ladder/out/select_bt.json, ladder/blend.json (weights fitted on all four weeks, for live use)"""
import sys, json, time, itertools
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, '/home/claude/wedger/ladder')
import model as M, kalshi as K, calib as CAL, slate as SL
W = '/home/claude/wedger/'
PULLS = [('pull1114', 10), ('pull1121', 11), ('pull1128', 12), ('pull1206b', 13), ('pull1213b', 14)]   # Week 14 added Tue Dec 15 (weekly review)
B, I = 30, 300
ACT = {'rec': 'rec', 'recyd': 'ryd', 'rushyd': 'rush_yd', 'car': 'carries', 'passyd': 'pyd', 'passatt': 'att'}
NICK = {'Cardinals': 'ARI', 'Falcons': 'ATL', 'Ravens': 'BAL', 'Bills': 'BUF', 'Panthers': 'CAR', 'Bears': 'CHI', 'Bengals': 'CIN', 'Browns': 'CLE', 'Cowboys': 'DAL',
        'Broncos': 'DEN', 'Lions': 'DET', 'Packers': 'GB', 'Texans': 'HOU', 'Colts': 'IND', 'Jaguars': 'JAX', 'Chiefs': 'KC', 'Raiders': 'LV', 'Chargers': 'LAC',
        'Rams': 'LAR', 'Dolphins': 'MIA', 'Vikings': 'MIN', 'Patriots': 'NE', 'Saints': 'NO', 'Giants': 'NYG', 'Jets': 'NYJ', 'Eagles': 'PHI', 'Steelers': 'PIT',
        '49ers': 'SF', 'Seahawks': 'SEA', 'Buccaneers': 'TB', 'Titans': 'TEN', 'Commanders': 'WAS'}
lg = CAL.lg


def br(y, p): return float(np.mean((np.clip(np.asarray(p, float), 1e-4, 1 - 1e-4) - y) ** 2))


def actual(S, gid, pid, stat):
    r = S.PG[(S.PG.game_id == gid) & (S.PG.player_id == pid)]
    if not len(r) or not r.iloc[0].played: return None, False
    r = r.iloc[0]
    return float(r.ryd + r.rush_yd if stat == 'rryd' else r[ACT[stat]]), True


def fit_blend(D):
    m = LogisticRegression(C=1e4).fit(np.c_[lg(D.pm.values), lg(D.mk.values)], D.y.values)
    return float(m.intercept_[0]), float(m.coef_[0][0]), float(m.coef_[0][1])


if __name__ == '__main__':
    S = M.Store()
    C = json.load(open(W + 'ladder/calib.json'))['families']
    teams = sorted(set(S.PL.team.dropna()))
    games = []   # (week, game, lines with ev)
    t0 = time.time()
    for pull, wk in PULLS:
        cut = 300 + wk
        lad = K.ladders(W + pull, wk, S.PL.reset_index(), teams)
        gls = SL.game_lines(W + pull, wk, teams)
        ij = json.load(open(W + f'{pull}/espn_inj_w{wk}.json'))
        inj = {}
        for r in (ij['rows'] if isinstance(ij, dict) else ij): inj.setdefault(NICK.get(r.split('|')[0].split(' ')[-1]), []).append(r)
        G26 = S.G[(S.G.season == 2026) & (S.G.week == wk)]
        for game in sorted(lad.game.unique()):
            a, h = game.split(' @ ')
            g = G26[(G26.home == h) & (G26.away == a)]
            if not len(g): continue
            gid = g.game_id.iloc[0]
            lines, _ = SL.run_game(S, game, cut, inj, lad, C, B, I, gls.get(game, {}), seed=wk * 100 + len(games), bit_n=8192, blend=None)
            keep = []
            for ln in lines:
                v, played = actual(S, gid, ln['player_id'], ln['stat'])
                if not played: continue
                ln['hit'] = int((v >= ln['k']) if ln['side'] == 'Yes' else (v < ln['k'])); ln['actual'] = v; ln['week'] = wk
                keep.append(ln)
            games.append((wk, game, keep))
        print(pull, wk, f'{time.time() - t0:.0f}s', flush=True)
    # 1. Model I alone and the market alone on every listed rung (Yes events)
    rows = []
    for wk, game, ls in games:
        for l in ls:
            if l['side'] == 'Yes': rows.append({'week': wk, 'stat': l['stat'], 'pm': l['p_model'], 'mk': l['mk'], 'y': l['hit']})
    D = pd.DataFrame(rows)
    out = {'weeks': [w for _, w in PULLS], 'pulls': [p for p, _ in PULLS],
           'rungs': {'n': int(len(D)), 'brier_model': br(D.y.values, D.pm.values), 'brier_market': br(D.y.values, D.mk.values),
                     'by_stat': {s: {'n': int(len(d)), 'model': br(d.y.values, d.pm.values), 'market': br(d.y.values, d.mk.values)} for s, d in D.groupby('stat')}}}
    # 2. leave-one-week-out blend, then the live rules
    lowo = {}
    for wk in out['weeks']:
        a, b, c = fit_blend(D[D.week != wk])
        d = D[D.week == wk]
        pb = 1 / (1 + np.exp(-(a + b * lg(d.pm.values) + c * lg(d.mk.values))))
        lowo[wk] = {'coef': [a, b, c], 'brier_model': br(d.y.values, d.pm.values), 'brier_market': br(d.y.values, d.mk.values), 'brier_blend': br(d.y.values, pb)}
    out['blend_lowo'] = lowo
    allr, picks, pairs = [], [], []
    for wk, game, ls in games:
        SL.blend_lines(ls, lowo[wk]['coef'])
        allr += [{k: v for k, v in l.items() if k != 'ev'} for l in ls]
        fin = sorted([l for l in ls if l['final']], key=lambda l: (-l['p'], l['ask']))
        if fin:
            anc = fin[0]; locks = [l for l in fin[1:] if l['player_id'] != anc['player_id']][:2]
            legs = [anc] + locks
            for n in range(1, len(legs) + 1):
                c = legs[:n]
                picks.append({'week': wk, 'game': game, 'n': n, 'p': SL.joint(c), 'p_ind': float(np.prod([l['p'] for l in c])), 'hit': int(all(l['hit'] for l in c)),
                              'cost': float(np.prod([l['ask'] / 100 for l in c])), 'legs': [SL.label(l) + f" ({l['ask']}¢, {round(l['p'] * 100)}%)" for l in c]})
        # 3. joint check: pairs and triples among the game's 10 highest-chance lines (one per player, under 97%)
        top, seen = [], set()
        for l in sorted(ls, key=lambda l: -l['p']):
            if l['player_id'] in seen or l['p'] > 0.97: continue
            top.append(l); seen.add(l['player_id'])
            if len(top) == 10: break
        for n in (2, 3):
            for c in itertools.combinations(top, n):
                pairs.append({'n': n, 'week': wk, 'p_joint': SL.joint(list(c)), 'p_ind': float(np.prod([l['p'] for l in c])), 'hit': int(all(l['hit'] for l in c))})
    R = pd.DataFrame(allr); P = pd.DataFrame(picks); J = pd.DataFrame(pairs)
    fin = R[R.final]
    out['finals'] = {'n': int(len(fin)), 'hit': float(fin.hit.mean()) if len(fin) else None, 'pred': float(fin.p.mean()) if len(fin) else None,
                     'avg_price': float(fin.ask.mean()) if len(fin) else None,
                     'units': float(((100 - fin.ask) / fin.ask * fin.hit - (1 - fin.hit)).sum()) if len(fin) else 0.0,
                     'by_week': fin.groupby('week').agg(n=('hit', 'size'), hit=('hit', 'mean'), pred=('p', 'mean'), price=('ask', 'mean')).round(3).reset_index().to_dict('records')}
    s1 = R[R.stage1]
    out['stage1_all_prices'] = {'n': int(len(s1)), 'hit': float(s1.hit.mean()), 'pred': float(s1.p.mean()), 'avg_price': float(s1.ask.mean())}
    out['picks'] = {int(n): {'n': int(len(d)), 'hit': float(d.hit.mean()), 'pred': float(d.p.mean()), 'avg_payout': float((1 / d.cost).mean()),
                             'units': float((d.hit / d.cost - 1).sum())} for n, d in P.groupby('n')} if len(P) else {}
    out['pick_rows'] = P.to_dict('records') if len(P) else []
    out['joint'] = {int(n): {'n': int(len(d)), 'hit': float(d.hit.mean()), 'pred_joint': float(d.p_joint.mean()), 'pred_independent': float(d.p_ind.mean()),
                             'brier_joint': br(d.hit.values, d.p_joint.values), 'brier_independent': br(d.hit.values, d.p_ind.values)} for n, d in J.groupby('n')}
    out['reliability_stage1'] = s1.assign(b=pd.cut(s1.p, [0.7, 0.8, 0.85, 0.9, 0.95, 1.0])).groupby('b', observed=True).agg(n=('hit', 'size'), pred=('p', 'mean'), hit=('hit', 'mean'), price=('ask', 'mean')).round(3).reset_index().astype({'b': str}).to_dict('records')
    a, b, c = fit_blend(D)
    json.dump({'coef': [a, b, c], 'fitted_on': 'Kalshi ladders saved before kickoff, 2026 Weeks 10-13 (every listed rung, Yes event)', 'n': int(len(D))}, open(W + 'ladder/blend.json', 'w'), indent=1)
    json.dump(out, open(W + 'ladder/out/select_bt.json', 'w'), indent=1, default=float)
    R.to_parquet(W + 'ladder/bt/select_lines.parquet', index=False)
    print(json.dumps({k: v for k, v in out.items() if k != 'pick_rows'}, indent=1, default=float)[:5000])
    print('blend (all weeks)', a, b, c)
