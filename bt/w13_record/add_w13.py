"""Add Week 13's card finals to the final-line record. Idempotent: drops any Week 13 card rows, then appends every graded final from
the card as posted before each kickoff: Thursday's KC @ LAR from the Thursday re-check (bt/w13_thu_board, prices Thu Dec 3 4:10 AM CT),
Sunday's games from Saturday's card and Monday's from Monday's, once played. Grading: nflverse player stats and snap counts
(a player with offensive snaps and no stat row had no touches: 0). Usage: add_w13.py <folder with stats_player_week_2026.csv>"""
import json, os, re, sys, pandas as pd
W = '/home/claude/wedger/'
sys.path.insert(0, W + 'lens'); import core
STATS = W + (sys.argv[1] if len(sys.argv) > 1 else 'res1205') + '/stats_player_week_2026.csv'
MANUAL = {}   # box-score entries for games nflverse hasn't posted yet
SKIP = [11]
CARDS = [(W + 'bt/w13_thu_board/final_w13.json', {'KC @ LAR'})]   # (posted board, its games); Sunday's and Monday's boards join once played
# Sunday Dec 6: the 8:25 AM CT board was the last posted before the noon and afternoon kickoffs (the 3 PM update kept those cards as posted).
# Its finished games grade from ESPN's final box scores (MANUAL, filled from the saved ESPN box json) until nflverse posts them.
BOX = os.environ.get('W13_ESPN_BOX')
SUN_EARLY = {'DET @ ATL', 'JAX @ CHI', 'CIN @ CLE', 'GB @ NO', 'SF @ NYG', 'LAC @ TB', 'WSH @ TEN', 'MIA @ DEN', 'PHI @ ARI', 'CAR @ MIN', 'BUF @ NE'}
_enm = lambda n: re.sub(r'[^a-z ]', '', re.sub(r'\b(jr|sr|ii|iii|iv|v)\.?$', '', n.lower().strip())).replace('  ', ' ').strip()
_G = pd.read_csv(os.path.join(os.path.dirname(STATS), 'games.csv')); _G = _G[(_G.season == 2026) & (_G.week == 13) & _G.home_score.notna()]
_FINAL = {f"{core.fx(x.away_team)} @ {core.fx(x.home_team)}" for x in _G.itertuples(index=False)}
_BX = {g: b for g, b in (json.load(open(W + BOX))['games'].items() if BOX else []) if b['status'] == 'STATUS_FINAL'}
CARDS.append((W + 'bt/w13_sun_board/final_w13.json', SUN_EARLY & (_FINAL | set(_BX))))
# Sunday night: HOU @ PIT's card as posted at 6:47 PM CT (rules v3.1; bt/w13_sun_night_board), graded once final.
CARDS.append((W + 'bt/w13_sun_night_board/final_w13.json', {'HOU @ PIT'} & (_FINAL | set(_BX))))
# Monday night: DAL @ SEA's card as posted Mon Dec 7 8:02 AM CT (rules v3.2; bt/w13_mon_board), graded once final.
CARDS.append((W + 'bt/w13_mon_board/final_w13.json', {'DAL @ SEA'} & (_FINAL | set(_BX))))
COL = {'rushing yards': ('rushing_yards', 'rush yds'), 'receiving yards': ('receiving_yards', 'rec yds'), 'receptions': ('receptions', 'rec'),
       'rush + rec yards': ('rr', 'rush + rec yds'), 'rushing attempts': ('carries', 'carries')}
s = pd.read_csv(STATS, low_memory=False); s = s[(s.week == 13) & (s.season_type == 'REG')]
cards = [c for f, gs in CARDS for c in json.load(open(f))['cards'] if c['game'] in gs]
for c in cards:
    if c['game'] not in _BX: continue
    E = {_enm(x.split('|')[0]): x.split('|') for x in _BX[c['game']]['players']}
    for p in c.get('plays', []):
        e = E.get(_enm(p['player']))
        if p['decision'] != 'Final line' or e is None: continue
        m = re.search(r'(\d+)\+? (rush \+ rec yards|rushing attempts|rushing yards|receiving yards|receptions)', p['thr'])
        f_ = {'rushing yards': [3], 'receiving yards': [5], 'receptions': [4], 'rushing attempts': [2], 'rush + rec yards': [3, 5]}[m.group(2)]
        MANUAL[p['line']] = (float(sum(float(e[i] or 0) for i in f_)), e[1])
# snap counts beside the stats file (Mon Nov 30): a player who took offensive snaps but has no stat row had no touches, so his value is 0
import os
_SN = os.path.join(os.path.dirname(STATS), 'snap_counts_2026.csv')
PLAYED = {r.player: r.team for r in pd.read_csv(_SN).query('week == 13 and offense_snaps > 0').itertuples(index=False)} if os.path.exists(_SN) else {}
REC = pd.read_csv(W + 'rh/final_record.csv'); REC = REC[~((REC.week == 13) & (REC.source == 'Week 13 card'))]
rows, pending, voided = [], [], []
VOID = json.load(open(W + 'bt/w13_record/voids_w13.json'))['lines']   # dropped for injury reasons (owner, Mon Dec 7): not counted, win or lose
for c in cards:
    for p in c.get('plays', []):
        if p['decision'] != 'Final line': continue
        if f"{c['game']}|{p['line']}" in VOID: voided.append(p['line']); continue
        m = re.search(r'(under )?(\d+)\+? (rush \+ rec yards|rushing attempts|rushing yards|receiving yards|receptions)', p['thr']); k = int(m.group(2)); col, unit = COL[m.group(3)]
        r = s[s.player_display_name == p['player']]
        if len(r): v, team = float((r.iloc[0].rushing_yards or 0) + (r.iloc[0].receiving_yards or 0) if col == 'rr' else (r.iloc[0][col] or 0)), core.fx(r.iloc[0].team)
        elif p['line'] in MANUAL: v, team = MANUAL[p['line']][0], core.fx(MANUAL[p['line']][1])
        elif p['player'] in PLAYED: v, team = 0.0, core.fx(PLAYED[p['player']])   # played (snap counts) with no stat row: no touches
        else: pending.append(p['line']); continue
        if p['line'] in MANUAL and len(r): assert v == MANUAL[p['line']][0], ('box score differs from nflverse', p['line'], v)
        won = v >= k if p['side'] == 'Yes' else v < k
        rows.append({'week': 13, 'source': 'Week 13 card', 'game': c['game'], 'team': team, 'line': p['line'], 'price': int(p['price']), 'mid': p['mid'],
                     'outcome': 'Won' if won else 'Lost', 'result': f"W13: {int(v)} {unit}", 'profit_c': (100 - int(p['price'])) if won else -int(p['price'])})
REC = pd.concat([REC.drop(columns='id'), pd.DataFrame(rows)], ignore_index=True).sort_values(['week', 'source', 'game', 'line']).reset_index(drop=True)
REC.insert(0, 'id', [f'FR{i + 1:03d}' for i in range(len(REC))])
REC.to_csv(W + 'rh/final_record.csv', index=False)
weeks = sorted(int(x) for x in REC.week.unique()); thru = max(weeks)
lab = f"1–{thru}" if not SKIP else '1–' + ', '.join(str(w) for w in range(1, thru + 1) if w not in SKIP).replace('1, 2, 3, 4, 5, 6, 7, 8, 9, 10', '10')
n = len(REC); w_ = int((REC.outcome == 'Won').sum()); cost = float(REC.price.sum()); prof = float(REC.profit_c.sum())
note = 'Backtested, brainstormed, and settled. Week 11 is not counted.' + (f" {len(pending)} Week 13 line{'s' if len(pending) > 1 else ''} still to be graded." if pending else '')
SUM = pd.read_csv(W + 'rh/card_bt_sum.csv', dtype={'skip': str, 'weeks': str, 'note': str, 'label': str}).astype(object)
for c_ in ('weeks', 'skip', 'note'):
    if c_ not in SUM.columns: SUM[c_] = ''
i = SUM.index[SUM.key == 'final_record'][0]
SUM.loc[i, ['label', 'wins', 'losses', 'win_pct', 'avg_price', 'needed', 'profit_c', 'roi_pct', 'thru', 'weeks', 'skip', 'note']] = [
    f'Final lines · Weeks {lab}', w_, n - w_, round(100 * w_ / n, 1), round(cost / n, 1), round(cost / n + 2, 1), int(prof), round(100 * prof / cost, 1), thru, lab, ','.join(map(str, SKIP)), note]
SUM.to_csv(W + 'rh/card_bt_sum.csv', index=False)
pd.DataFrame([{'wins': w_, 'losses': n - w_, 'win_pct': round(100 * w_ / n, 1), 'roi_pct': round(100 * prof / cost, 1), 'profit_c': int(prof), 'thru': thru, 'weeks': lab}]).to_csv(W + 'rh/frec.csv', index=False)
print(f'final record {w_}-{n - w_} ({round(100 * w_ / n, 1)}%), {int(prof):+}c, ROI {round(100 * prof / cost, 1)}%, weeks {lab}; Week 13 added {len(rows)}: '
      f"{sum(r['outcome'] == 'Won' for r in rows)}-{sum(r['outcome'] == 'Lost' for r in rows)} {sum(r['profit_c'] for r in rows):+}c; pending {pending}; void {voided}")
