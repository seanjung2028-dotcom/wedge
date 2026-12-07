"""Post-mortem calibration of Wedge % by line type (Sun Dec 6, after Week 13's Sunday daytime games went 21-14 on final lines).

The graded final lines (rh/final_record.csv, Weeks 2-13) show where our number ran hot: for each position x market x side, compare the
hit rate with our average number, shrink the gap toward zero by sample size (empirical Bayes: n / (n + K)), and cap it. The card build
adds the offset to the low / middle / high of our number before the pick rules run (final13/build.py), so a line type that has missed
needs more room to make the card, and one that has hit gets a little credit back. Writes bt/cal_cat.json.
Usage: python3 bt/fit_cat_cal.py"""
import json, re
import numpy as np, pandas as pd
W = '/home/claude/wedger/'
K, CAPP, CAPUP = 20, 5.0, 2.0   # prior strength (lines), max offset down, max offset up (points): credit back is capped tighter than a miss
R = pd.read_csv(W + 'rh/final_record.csv').dropna(subset=['mid'])
S = pd.read_csv(W + 'res1205/stats_player_week_2026.csv', low_memory=False)
POS = S.groupby('player_display_name').position.last().to_dict()
STAT = {'receptions': 'rec', 'receiving yards': 'recyd', 'rushing yards': 'rushyd', 'rush + rec yards': 'rryd'}
R['player'] = R.line.str.extract(r'^(.*?) (?:under \d|\d+\+)')[0]
R['pos'] = R.player.map(POS)
R['stat'] = R.line.str.extract(r'(rush \+ rec yards|rushing yards|receiving yards|receptions)')[0].map(STAT)
R['side'] = np.where(R.line.str.contains(r'\(No\)'), 'No', 'Yes')
R['w'] = (R.outcome == 'Won').astype(float) * 100
R = R.dropna(subset=['pos', 'stat'])
out = {}
for (pos, stat, side), g in R.groupby(['pos', 'stat', 'side']):
    n = len(g); gap = g.w.mean() - g.mid.mean()
    off = float(np.clip(gap * n / (n + K), -CAPP, CAPUP))
    out[f'{pos}|{stat}|{side}'] = {'n': n, 'hit': round(g.w.mean(), 1), 'ours': round(g.mid.mean(), 1), 'offset': round(off, 1)}
json.dump({'built': 'Sun Dec 6 2026, 6:55 PM CT', 'from': f'{len(R)} graded final lines, Weeks 2-13', 'K': K, 'cap_down': CAPP, 'cap_up': CAPUP, 'cells': out},
          open(W + 'bt/cal_cat.json', 'w'), indent=1)
for k, v in sorted(out.items(), key=lambda kv: kv[1]['offset']): print(f"{k:22} n={v['n']:3} hit {v['hit']:5.1f} ours {v['ours']:5.1f} -> {v['offset']:+.1f}")
