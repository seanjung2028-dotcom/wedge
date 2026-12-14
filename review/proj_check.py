"""Weekly projection check (Sun Dec 13 review): Bolder Wedge's base projection (the median of its bear/base/bull) against Kalshi's
median (where the Yes price on the player's ladder crosses 50 cents), scored on the week's results.
Usage: python3 review/proj_check.py <ladder json saved before kickoff> <week> <espn box json> [<espn box json> ...]
Writes review/w<week>/projections.csv and prints MAE, how often each median is beaten (50% when unbiased), and the starred gap's record."""
import json, os, re, sys
import numpy as np, pandas as pd
W = '/home/claude/wedger/'


def enm(n): return '' if not isinstance(n, str) else re.sub(r'[^a-z ]', '', re.sub(r'\b(jr|sr|ii|iii|iv|v)\.?$', '', n.lower().strip())).replace('  ', ' ').strip()


def med(rs):
    rs = sorted(rs)
    for (k1, a1), (k2, a2) in zip(rs, rs[1:]):
        if a1 >= 50 >= a2: return k1 + (k2 - k1) * (a1 - 50) / max(a1 - a2, 1e-9)
    return None


def run(lad_file, week, boxes):
    L = json.load(open(W + lad_file))
    act = {}
    for f in boxes:
        for g, b in json.load(open(W + f))['games'].items():
            if b['status'] != 'STATUS_FINAL': continue
            for ln in b['players']:
                n, t, car, rush, rec, recy, tgt, att = ln.split('|'); x = lambda v: float(v or 0)
                act[(g, enm(n))] = {'rushyd': x(rush), 'recyd': x(recy), 'rec': x(rec), 'rryd': x(rush) + x(recy), 'passyd': b.get('passyd', {}).get(n)}
    lad, gm = {}, {}
    for g in L['games']:
        for l in g['lines']:
            gm[(l['pid'], l['stat'])] = g['game']
            if l['side'] == 'Yes': lad.setdefault((l['pid'], l['stat']), []).append((l['k'], l['ask']))
    rows = []
    for key, w in L['why'].items():
        pid, stat = key.split('|'); m = med(lad.get((pid, stat), [])); pr = w.get('proj') or {}; game = gm.get((pid, stat))
        if m is None or pr.get('med') is None or game is None: continue
        a = act.get((game, enm(w['name'])), {}).get(stat)
        if a is None: continue
        rows.append({'name': w['name'], 'pos': w.get('pos', ''), 'stat': stat, 'game': game, 'mkt': round(m, 1), 'ours': pr['med'], 'p10': pr['p10'], 'p90': pr['p90'], 'act': a})
    D = pd.DataFrame(rows)
    D['gap'] = (D.ours - D.mkt) / D.mkt.clip(lower=1)
    D['beat_mkt'] = (D.act > D.mkt).astype(int); D['beat_ours'] = (D.act > D.ours).astype(int)
    D['in_range'] = ((D.act >= D.p10) & (D.act <= D.p90)).astype(int)
    os.makedirs(W + f'review/w{week}', exist_ok=True); D.to_csv(W + f'review/w{week}/projections.csv', index=False)
    rep = {'n': len(D), 'mae_market': round(float(np.mean(np.abs(D.act - D.mkt))), 1), 'mae_ours': round(float(np.mean(np.abs(D.act - D.ours))), 1),
           'beat_market_median': round(float(D.beat_mkt.mean()), 3), 'beat_our_median': round(float(D.beat_ours.mean()), 3), 'in_p10_p90': round(float(D.in_range.mean()), 3),
           'by_stat': {}, 'ours_10pct_above': {}}
    for s, G in D.groupby('stat'):
        rep['by_stat'][s] = {'n': len(G), 'mae_market': round(float(np.mean(np.abs(G.act - G.mkt))), 1), 'mae_ours': round(float(np.mean(np.abs(G.act - G.ours))), 1),
                             'beat_our_median': round(float(G.beat_ours.mean()), 3), 'median_ratio_ours_to_market': round(float(np.median(G.ours / G.mkt.clip(lower=1))), 3)}
    T = D[D.gap >= 0.10]
    rep['ours_10pct_above'] = {'n': len(T), 'beat_market_median': round(float(T.beat_mkt.mean()), 3) if len(T) else None}
    json.dump(rep, open(W + f'review/w{week}/projections.json', 'w'), indent=1)
    return D, rep


if __name__ == '__main__':
    D, rep = run(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
    print(json.dumps(rep, indent=1))
    print(D[D.gap >= 0.10].sort_values('gap', ascending=False)[['name', 'stat', 'game', 'mkt', 'ours', 'act']].to_string())
