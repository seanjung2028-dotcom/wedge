"""Grade Week 12 as posted before each kickoff (bt/w12_posted: Tuesday's card for Wed-Fri, Saturday's for Sunday, Monday's re-priced
CAR @ TB): finals, leans and every 'considered and passed' line, from nflverse stats and snap counts (res1201b, pulled Tue Dec 1).
Passed lines are scored at the price their card showed: the price in the pass reason when it names one, else the card's Kalshi pull
(Tuesday pull1124, Saturday pull1128, Monday pull1130). Writes bt/w12_grade/graded.csv."""
import json, re, sys, unicodedata, pandas as pd
W = '/home/claude/wedger/'; R = W + (sys.argv[1] if len(sys.argv) > 1 else 'res1201b') + '/'
def nn(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?', '', s); return re.sub(r'[^a-z]', '', s)
FIX = {'LA': 'LAR', 'WAS': 'WSH', 'JAC': 'JAX'}; fx = lambda t: FIX.get(t, t)
st = pd.read_csv(R + 'stats_player_week_2026.csv', low_memory=False); st = st[(st.week == 12) & (st.season_type == 'REG')].copy(); st['team'] = st.team.map(fx)
for c in ['receptions', 'receiving_yards', 'rushing_yards', 'passing_yards', 'passing_tds', 'carries', 'attempts', 'targets']:
    st[c] = pd.to_numeric(st[c], errors='coerce').fillna(0)
P = {}
for r in st.itertuples(index=False): P.setdefault(nn(r.player_display_name), []).append(r)
sn = pd.read_csv(R + 'snap_counts_2026.csv'); sn = sn[sn.week == 12]
PLAYED = {nn(r.player): r.offense_pct for r in sn.itertuples(index=False) if (r.offense_snaps or 0) > 0}
SNAPGAMES = {g.split('_', 2)[2].replace('_', ' @ ') for g in sn.game_id.unique()}
COL = {'receptions': 'receptions', 'receiving yards': 'receiving_yards', 'rushing yards': 'rushing_yards', 'rush + rec yards': 'rr',
       'rush + receiving yards': 'rr', 'passing yards': 'passing_yards', 'passing touchdowns': 'passing_tds', 'rushing attempts': 'carries', 'passing attempts': 'attempts'}
RX = re.compile(r'^(?P<pl>.+?) (?:(?P<k>\d+)\+|under (?P<u>\d+)) (?P<stat>receptions|receiving yards|rushing yards|rush \+ rec(?:eiving)? yards|passing yards|passing touchdowns|rushing attempts|passing attempts)(?: \((?P<side>Yes|No)\))?')
def parse(text):
    m = RX.match(text.strip())
    if not m: return None
    return m['pl'], int(m['k'] or m['u']), COL[m['stat']], m['stat'], ('Yes' if m['k'] else 'No')
def grade(game, text, price):
    pp = parse(text)
    if not pp: return None
    pl, k, col, stat, side = pp; a, h = [fx(t) for t in game.split(' @ ')]
    rows = [r for r in P.get(nn(pl), []) if r.team in (a, h)]
    if not rows:
        if nn(pl) in PLAYED: v = 0.0
        elif game.replace('LAR', 'LA').replace('WSH', 'WAS') in SNAPGAMES or game in SNAPGAMES: return dict(player=pl, k=k, stat=stat, side=side, value=None, result='Void', pl_c=0, margin=None, snap=None)
        else: return dict(player=pl, k=k, stat=stat, side=side, value=None, result='No stat row', pl_c=None, margin=None, snap=None)
    else:
        r = rows[0]; v = float(r.rushing_yards) + float(r.receiving_yards) if col == 'rr' else float(getattr(r, col))
    hit = v >= k; won = hit if side == 'Yes' else not hit
    return dict(player=pl, k=k, stat=stat, side=side, value=v, result='Won' if won else 'Lost', pl_c=None if price is None else ((100 - price) if won else -price),
                margin=v - k if side == 'Yes' else (k - 1) - v, snap=PLAYED.get(nn(pl)))
SER = {'receptions': 'KXNFLREC', 'receiving_yards': 'KXNFLRECYDS', 'rushing_yards': 'KXNFLRSHYDS', 'rr': 'KXNFLRRYDS', 'passing_yards': 'KXNFLPASSYDS', 'passing_tds': 'KXNFLPASSTDS'}
def kx(pull):
    d = json.load(open(W + pull + '/kalshi_props_w12.json')); out = {}
    for ser, q in d['q'].items():
        for row in filter(None, q.split(';')):
            code, pk, ya, yb, na = row.split('|'); pc, k = pk.rsplit('-', 1)
            if pc in d['n']: out[(ser, nn(d['n'][pc]), int(k))] = (int(ya or 0), int(na or 0))
    ex = W + pull + '/kalshi_extra_w12.json'
    try:
        e = json.load(open(ex))
        for ser, rows in e['props'].items():
            c2 = {'KXNFLRSHATT': 'carries', 'KXNFLPASSATT': 'attempts'}[ser]
            for code, pc, k, ya, yb, na in rows:
                if pc in e['n']: out[(c2, nn(e['n'][pc]), int(k))] = (ya, na)
    except FileNotFoundError: pass
    return out
KX = {'Tue': kx('pull1124'), 'Sat': kx('pull1128'), 'Mon': kx('pull1130')}
SER.update({'carries': 'carries', 'attempts': 'attempts'})
CARD = {g: 'Tue' for g in ['GB @ LAR', 'CHI @ DET', 'PHI @ DAL', 'KC @ BUF', 'DEN @ PIT']}; CARD['CAR @ TB'] = 'Mon'
RUNG = re.compile(r'Closest rung: (?P<thr>.+?) \((?P<side>Yes|No) (?P<p>\d+)¢, needs (?P<be>\d+)%, ours (?P<lo>\d+)–(?P<hi>\d+)%\)')
out = []
D = json.load(open(W + 'bt/w12_posted/final_w12.json'))
for c in D['cards']:
    g = c['game']; src = CARD.get(g, 'Sat')
    for p in c.get('plays', []):
        r = grade(g, p['line'], p['price'])
        if r: out.append(dict(card=src, game=g, group='Final' if p['decision'] == 'Final line' else 'Lean', line=p['line'], price=p['price'], needs=p['be'], lo=p['lo'], mid=p['mid'], hi=p['hi'],
                              path=p.get('path', ''), kind='', why_pass=p.get('loses') or '', **r))
    for p in c.get('passed', []):
        name, why = p.get('name', ''), p.get('why') or ''
        m = RUNG.search(why); price = int(m['p']) if m else None; needs = int(m['be']) if m else None; lo = int(m['lo']) if m else None; hi = int(m['hi']) if m else None
        if parse(name): text = name
        elif m:
            pl = re.sub(r' (receptions|receiving yards|rushing yards|rush \+ rec(?:eiving)? yards|passing yards|passing touchdowns|rushing attempts|passing attempts)$', '', name)
            text = f"{pl} {m['thr'].replace('rush yds', 'rushing yards').replace('rec yds', 'receiving yards')} ({m['side']})"
        else: text = name
        if price is None:
            mm = re.search(r'\((?:(?:Yes|No) )?(\d+)¢, needs (\d+)%, ours (\d+)–(\d+)%\)', why)
            if mm: price, needs, lo, hi = [int(x) for x in mm.groups()]
        if price is None and parse(text):
            pl_, k_, col_, _, side_ = parse(text); q = KX[src].get((SER.get(col_), nn(pl_), k_))
            if q: price = q[0] if side_ == 'Yes' else q[1]
        r = grade(g, text, price)
        if r: out.append(dict(card=src, game=g, group='Passed', line=text, price=price, needs=needs, lo=lo, mid=None, hi=hi, path='', kind=p.get('kind', ''), why_pass=why[:300], **r))
        else: out.append(dict(card=src, game=g, group='Passed', line=name, price=price, kind=p.get('kind', ''), why_pass=why[:300], result='Unparsed'))
G = pd.DataFrame(out); G.to_csv(W + 'bt/w12_grade/graded.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 70)
print(G.groupby(['group', 'result']).size().unstack(fill_value=0)); print(G.groupby('group').pl_c.sum())
