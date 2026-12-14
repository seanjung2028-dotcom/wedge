"""Settle the analysts' Week 14 picks (prices in rh/pick_prices.csv; Sean's, Chris's and Jason's Sunday picks added Mon Dec 14) for the results
dataset, the way Week 7's picks were: rows go in rh/results_w6_w11.csv with week = 14 and group 'Week 14 settled (pick)', so the analyst
standings pick them up and the backtest tables leave them out. Idempotent: drops any Week 14 '(pick)' rows, then re-adds every pick whose
game is final. Source: ESPN's final box scores (W14_ESPN_BOX json, saved from ESPN's summary endpoint) until nflverse posts; with an
nflverse folder that has the game (argv[1], stats_player_week_2026.csv), nflverse is used and must agree with ESPN.
Usage: W14_ESPN_BOX=w14/espn_box/box_1211.json python3 bt/w14_record/add_w14_picks.py [res folder]"""
import csv, json, os, re, sys
import pandas as pd
W = '/home/claude/wedger/'
RES = W + 'rh/results_w6_w11.csv'
GROUP = 'Week 14 settled (pick)'
enm = lambda n: re.sub(r'[^a-z ]', '', re.sub(r'\b(jr|sr|ii|iii|iv|v)\.?$', '', n.lower().strip())).replace('  ', ' ').strip()
BOX = json.load(open(W + os.environ['W14_ESPN_BOX']))['games'] if os.environ.get('W14_ESPN_BOX') else {}
BOX = {g: b for g, b in BOX.items() if b['status'] == 'STATUS_FINAL'}
NV = None
if len(sys.argv) > 1:
    NV = pd.read_csv(W + sys.argv[1] + '/stats_player_week_2026.csv', low_memory=False)
    NV = NV[(NV.week == 14) & (NV.season_type == 'REG')]
# contract text -> box field (index in the ESPN player row name|team|car|rush|rec|recy|tgt|att) and nflverse column
STAT = {'Rush Yards': (3, 'rushing_yards', 'rush yds'), 'Receiving Yards': (5, 'receiving_yards', 'rec yds'), 'Receptions': (4, 'receptions', 'rec')}
TDK = {'Anytime Touchdown': 0.5, '2+ Touchdowns': 1.5}
# touchdowns (rushing + receiving) from ESPN's box scores, Sun Dec 13 (BUF @ GB: Cook 13-yd catch and 34-yd run; Jacobs 3-yd run; Watson 9-yd catch)
ESPN_TD = {('BUF @ GB', 'James Cook III'): 2, ('BUF @ GB', 'Josh Jacobs'): 1, ('BUF @ GB', 'Christian Watson'): 1}
P = [r for r in csv.DictReader(open(W + 'rh/pick_prices.csv')) if r['week'] == '14']
rows = list(csv.DictReader(open(RES)))
cols = list(rows[0].keys())
rows = [r for r in rows if not (r['week'] == '14' and r['group'] == GROUP)]
add, pending = [], []
for i, p in enumerate(P):
    g = p['game']
    # Sun Dec 13 picks (Sean, Chris, Jason; owner Mon Dec 14) add passing yards and touchdown markets: a touchdown pick's contract is the
    # player's name (Anytime Touchdown = 1+, 2+ Touchdowns = 2+); TD counts from ESPN's box score (ESPN_TD) until nflverse has the game.
    if p['market'] in TDK:
        name, side, k, stat = p['contract'], 'Over', TDK[p['market']], 'TD'
    else:
        m = re.match(r'^(.*?): (Over|Under) ([\d.]+) (Rush Yards|Receiving Yards|Receptions|Pass Yards)$', p['contract'])
        name, side, k, stat = m.group(1), m.group(2), float(m.group(3)), m.group(4)
    if g not in BOX: pending.append(p['contract']); continue
    E = {enm(x.split('|')[0]): x.split('|') for x in BOX[g]['players']}
    e = E.get(enm(name))
    if stat == 'Pass Yards': v, col, unit = BOX[g].get('passyd', {}).get(name), 'passing_yards', 'pass yds'
    elif stat == 'TD': v, col, unit = ESPN_TD.get((g, name)), None, 'TD'
    else: ix, col, unit = STAT[stat]; v = float(e[ix] or 0) if e is not None else None
    if v is None: pending.append(p['contract'] + ' (not in the box score)'); continue
    v = float(v)
    if NV is not None:
        r = NV[NV.player_display_name.fillna('').astype(str).map(enm) == enm(name)]
        nv = (float((r.iloc[0].rushing_tds or 0) + (r.iloc[0].receiving_tds or 0)) if col is None else float(r.iloc[0][col] or 0)) if len(r) else None
        if nv is not None: assert nv == v, ('ESPN and nflverse differ', p['contract'], v, nv)
    won = v > k if side == 'Over' else v < k
    price = int(p['yes_price'])
    a, h = g.split(' @ '); b = BOX[g]
    add.append({**{c: '' for c in cols}, 'id': f'W14P{i + 1:03d}', 'game': g, 'market': p['market'], 'group': GROUP, 'contract': p['contract'],
                'yes_price': price, 'outcome': 'Won' if won else 'Lost', 'profit_c': (100 - price) if won else -price,
                'week6_result': f"W14: {v:g} {unit} ({a} {b['away']}, {h} {b['home']})", 'week': 14})
with open(RES, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows + add)
print(f"Week 14 picks settled {len(add)}: {sum(r['outcome'] == 'Won' for r in add)}-{sum(r['outcome'] == 'Lost' for r in add)} "
      f"{sum(r['profit_c'] for r in add):+}c; pending {len(pending)}")
for r in add: print('  ', r['outcome'], r['contract'], '·', r['week6_result'])
