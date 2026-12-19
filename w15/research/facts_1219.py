"""Facts for the Saturday Dec 19 research pass: each final line's game log at its threshold, recent values, snap share, the
team's and opponent's injury designations (ESPN, Sat Dec 19 7:02 AM CT), the kickoff forecast and the market. Read-only."""
import json, re, sys, unicodedata
import pandas as pd
W = '/home/claude/wedger/'
F = json.load(open(W + 'final15/final_w15.json'))
st = pd.read_csv(W + 'res1218/stats_player_week_2026.csv', low_memory=False)
sn = pd.read_csv(W + 'res1218/snap_counts_2026.csv', low_memory=False)
inj = json.load(open(W + 'pull1219/espn_inj_w15.json'))['rows']
wx = json.load(open(W + 'pull1219/weather_w15.json'))
def nn(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?', '', s); return re.sub(r'[^a-z]', '', s)
st = st.copy(); st['k'] = st.player_display_name.map(nn); sn['k'] = sn.player.map(nn)
STAT = {'receptions': ['receptions'], 'receiving yards': ['receiving_yards'], 'rushing yards': ['rushing_yards'], 'rush + rec yards': ['rushing_yards', 'receiving_yards'], 'passing yards': ['passing_yards']}
NICK = {'Cardinals': 'ARI', 'Falcons': 'ATL', 'Ravens': 'BAL', 'Bills': 'BUF', 'Panthers': 'CAR', 'Bears': 'CHI', 'Bengals': 'CIN', 'Browns': 'CLE', 'Cowboys': 'DAL', 'Broncos': 'DEN', 'Lions': 'DET',
        'Packers': 'GB', 'Texans': 'HOU', 'Colts': 'IND', 'Jaguars': 'JAX', 'Chiefs': 'KC', 'Raiders': 'LV', 'Chargers': 'LAC', 'Rams': 'LA', 'Dolphins': 'MIA', 'Vikings': 'MIN', 'Patriots': 'NE',
        'Saints': 'NO', 'Giants': 'NYG', 'Jets': 'NYJ', 'Eagles': 'PHI', 'Steelers': 'PIT', '49ers': 'SF', 'Seahawks': 'SEA', 'Buccaneers': 'TB', 'Titans': 'TEN', 'Commanders': 'WAS'}
def injuries(team):
    out = []
    for r in inj:
        f = r.split('|'); ab = NICK.get(f[0].split(' ')[-1], '')
        if ab == team and f[2] in ('QB', 'RB', 'WR', 'TE', 'FB') and f[3] in ('Out', 'Doubtful', 'Questionable', 'Injured Reserve') and f[7] >= '2026-12-10':
            out.append(f'{f[1]} ({f[2]}) {f[3]}: {f[6][:110]}')
    return out
import importlib.util as _u
_s = _u.spec_from_file_location('b', W + 'final15/brain_layer.py'); _m = _u.module_from_spec(_s); _s.loader.exec_module(_m)
ONLY_NEW = '--new' in sys.argv
games = [g for g in ([a for a in sys.argv[1:] if not a.startswith('--')] or [c['game'] for c in F['cards']])]
for c in F['cards']:
    if c['game'] not in games or c['game'] == 'SF @ LAC': continue
    a, h = [x.strip() for x in c['game'].split('@')]
    key = c['game'].replace(' ', '').replace('LAR', 'LAR')
    print('=' * 110); print(c['game'], '|', c['market'][:160]); print('  weather', wx.get(key, 'indoor' if key in wx.get('indoor', []) else 'n/a'))
    for t in (a, h):
        for x in injuries({'LAR': 'LA', 'WSH': 'WAS'}.get(t, t)): print('  inj', t, x)
    for p in c['plays']:
        if ONLY_NEW and (c['game'], p['line']) in _m.RESEARCH: continue
        m = re.match(r'(.+?) (?:under (\d+)|(\d+)\+) (.+?) \((Yes|No)\)$', p['line'])
        if not m: print('  ??', p['line']); continue
        name, uthr, othr, stat, side = m.groups(); thr = int(uthr or othr)
        cols = STAT.get(stat); lg = st[st.k == nn(name)].sort_values('week')
        if cols is None or lg.empty: print('  ', p['line'], '— no log'); continue
        team = lg.team.iloc[-1]; v = lg[cols].fillna(0).sum(axis=1).astype(int).tolist(); wk = lg.week.tolist()
        hit = [(x < thr) if side == 'No' else (x >= thr) for x in v]
        s3 = sn[(sn.k == nn(name)) & (sn.team == team)].sort_values('week').tail(4)
        snaps = ', '.join(f"W{int(w)} {round(100 * x)}%" for w, x in zip(s3.week, s3.offense_pct))
        miss = [f'W{w} {x}' for w, x, hh in zip(wk, v, hit) if not hh]
        print(f"  {p['line']} | {p['price']}¢ needs {p['be']} ours {p['mid']} | {team} | hit {sum(hit)}/{len(hit)} ({round(100 * sum(hit) / len(hit))}%) | last6 {v[-6:]} (W{wk[-6:][0]}–W{wk[-1]}) | misses {miss[-6:]} | snaps {snaps}")
        print(f"      model: {p.get('sample')} | {p.get('counter')}")
