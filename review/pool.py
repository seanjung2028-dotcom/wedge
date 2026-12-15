"""Graded pool for the weekly model review (Sun Dec 13, owner: "Make this a week-to-week habit").

Every line on the board posted last before each game's kickoff (one row per player and market: his pick or closest rung, with the
market's mid and Wedge %), graded from nflverse (or ESPN's box score until nflverse has the game). A player who didn't play is left out.
Weeks 12-14 so far; add each week's boards to BOARDS once it is graded.

Writes review/pool.csv: week, game, player, pos, stat, k, side, decision, price, mkt, lo, mid, hi, pts, shift, actual, y."""
import json, os, re, sys
import numpy as np, pandas as pd
W = '/home/claude/wedger/'
sys.path.insert(0, W + 'lens'); import core

# (week, board csv, games) - the board saved last before those games kicked off; None = every game still ungraded on that board
BOARDS = [
    (12, 'bt/w12_tue_board/final_w12.csv', None), (12, 'bt/w12_sat_board/final_w12.csv', None), (12, 'bt/w12_mon_board/final_w12.csv', None),
    (13, 'bt/w13_thu_board/final_w13.csv', {'KC @ LAR'}), (13, 'bt/w13_sun_board/final_w13.csv', None),
    (13, 'bt/w13_sun_night_board/final_w13.csv', {'HOU @ PIT'}), (13, 'bt/w13_mon_board/final_w13.csv', {'DAL @ SEA'}),
    (14, 'bt/w14_thu_board/final_w14.csv', {'MIN @ NE'}), (14, 'bt/w14_sun_board/final_w14.csv', {'TB @ BAL', 'NO @ CAR', 'KC @ CIN', 'ATL @ CLE', 'TEN @ DET', 'CHI @ MIA', 'DEN @ NYJ', 'IND @ PHI', 'HOU @ WSH', 'LAC @ LV', 'NYG @ SEA', 'LAR @ SF', 'BUF @ GB'}),
    (14, 'bt/w14_mon_board/final_w14.csv', {'PIT @ JAX'}),   # Monday's card was rebuilt on v7 before kickoff (Mon Dec 14)
]
ESPN_BOX = {14: ['w14/espn_box/box_1213.json', 'w14/espn_box/box_1211.json']}
RES = os.environ.get('REVIEW_RES', 'res1211')
STAT = {'receptions': 'rec', 'receiving yards': 'recyd', 'rushing yards': 'rushyd', 'rush + rec yards': 'rryd', 'rushing attempts': 'rushatt'}
RX = re.compile(r'^(.*?) (under )?(\d+)\+? (rush \+ rec yards|rushing attempts|rushing yards|receiving yards|receptions) \((Yes|No)\)$')


def enm(n): return "" if not isinstance(n, str) else re.sub(r'[^a-z ]', '', re.sub(r'\b(jr|sr|ii|iii|iv|v)\.?$', '', n.lower().strip())).replace('  ', ' ').strip()


def load():
    st = pd.read_csv(W + RES + '/stats_player_week_2026.csv', low_memory=False); st = st[st.season_type == 'REG']
    sn = pd.read_csv(W + RES + '/snap_counts_2026.csv')
    played = {(int(w), enm(p)) for w, p, o in zip(sn.week, sn.player, sn.offense_snaps) if (o or 0) > 0}
    val = {}
    for r in st.itertuples(index=False):
        k = (int(r.week), enm(r.player_display_name))
        nz = lambda x: 0.0 if pd.isna(x) else float(x); rush, recy = nz(r.rushing_yards), nz(r.receiving_yards)
        val[k] = {'rec': nz(r.receptions), 'recyd': recy, 'rushyd': rush, 'rryd': rush + recy, 'rushatt': nz(r.carries), 'pos': r.position}
    nfl_weeks = {int(w) for w in st.week.unique()}
    box = {}
    for wk, fs in ESPN_BOX.items():
        for f in fs:
            if not os.path.exists(W + f): continue
            for g, b in json.load(open(W + f))['games'].items():
                if b['status'] != 'STATUS_FINAL': continue
                for ln in b['players']:
                    n, t, car, rush, rec, recy, tgt, att = ln.split('|')
                    f_ = lambda x: float(x or 0)
                    box[(wk, g, enm(n))] = {'rec': f_(rec), 'recyd': f_(recy), 'rushyd': f_(rush), 'rryd': f_(rush) + f_(recy), 'rushatt': f_(car)}
    return val, played, box, st


def build():
    val, played, box, st = load()
    gdone = {}   # games nflverse has
    for r in st.itertuples(index=False): gdone.setdefault(int(r.week), set()).add(r.team)
    rows = []
    seen = set()
    for wk, f, games in BOARDS:
        if not os.path.exists(W + f): continue
        d = pd.read_csv(W + f)
        ung = d.groupby('game').result.apply(lambda s: s.isna().all())
        keep = set(ung[ung].index) if games is None else set(games)
        for r in d[d.game.isin(keep)].itertuples(index=False):
            if (wk, r.game, r.line) in seen: continue
            m = RX.match(r.line)
            if not m: continue
            name, und, k, sw, side = m.groups(); stat = STAT[sw]; k = int(k)
            key = (wk, enm(name))
            if key in val and key in played: v = val[key][stat]; src = 'nflverse'
            elif key in played: v = 0.0; src = 'nflverse (no stat row)'
            elif (wk, r.game, enm(name)) in box: v = box[(wk, r.game, enm(name))][stat]; src = 'ESPN'
            else: continue   # didn't play, or not graded yet
            seen.add((wk, r.game, r.line))
            hit = v >= k if side == 'Yes' else v < k
            rows.append({'week': wk, 'game': r.game, 'player': name, 'pos': (val.get(key) or {}).get('pos', ''), 'stat': stat, 'k': k, 'side': side,
                         'decision': r.decision, 'price': r.price, 'mkt': r.market_mid, 'lo': r.our_lo, 'mid': r.our_mid, 'hi': r.our_hi,
                         'pts': getattr(r, 'evidence_pts', np.nan), 'shift': getattr(r, 'shift', np.nan), 'actual': v, 'y': int(hit), 'src': src, 'board': f})
    P = pd.DataFrame(rows)
    # positions for ESPN-only rows: from the season's stats
    pos = st.drop_duplicates('player_display_name', keep='last').assign(e=lambda x: x.player_display_name.map(enm)).set_index('e').position.to_dict()
    P['pos'] = [p or pos.get(enm(n), '') for p, n in zip(P.pos, P.player)]
    P.to_csv(W + 'review/pool.csv', index=False)
    return P


if __name__ == '__main__':
    P = build()
    print(len(P), P.groupby('week').size().to_dict(), P.src.value_counts().to_dict())
