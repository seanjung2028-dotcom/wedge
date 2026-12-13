"""Climb the Ladder — live run for Bolder Wedge. Prices one pull of Kalshi ladders (the games still open), with Model II's confirmed
facts (ESPN injury list at the pull, the week's active rosters, the starter), 1,000 refits x 1,000 simulated games per game, the
2025-fitted calibration, the two-stage screen, anchors, ladders, locks, bitsets for joint chances, and 2-5 leg combinations.
Writes ladder/out/ladder_w<week>.json and v2/out/ladder.js (window.WZ_LADDER; served only to members, like The Winning Edge).
Usage: python3 ladder/run.py <pull dir> <week> [B I]"""
import sys, json, time, os
from datetime import datetime, timezone, timedelta
import numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/wedger/ladder')
import model as M, kalshi as K, slate as SL
W = '/home/claude/wedger/'
NICK = {'Cardinals': 'ARI', 'Falcons': 'ATL', 'Ravens': 'BAL', 'Bills': 'BUF', 'Panthers': 'CAR', 'Bears': 'CHI', 'Bengals': 'CIN', 'Browns': 'CLE', 'Cowboys': 'DAL',
        'Broncos': 'DEN', 'Lions': 'DET', 'Packers': 'GB', 'Texans': 'HOU', 'Colts': 'IND', 'Jaguars': 'JAX', 'Chiefs': 'KC', 'Raiders': 'LV', 'Chargers': 'LAC',
        'Rams': 'LAR', 'Dolphins': 'MIA', 'Vikings': 'MIN', 'Patriots': 'NE', 'Saints': 'NO', 'Giants': 'NYG', 'Jets': 'NYJ', 'Eagles': 'PHI', 'Steelers': 'PIT',
        '49ers': 'SF', 'Seahawks': 'SEA', 'Buccaneers': 'TB', 'Titans': 'TEN', 'Commanders': 'WAS'}
site = lambda t: K.SITE.get(t, t)
sgame = lambda g: ' @ '.join(site(t) for t in g.split(' @ '))


def kick_of(S, game, week):
    g = pd.read_csv(W + 'dl18/games.csv', low_memory=False)
    a, h = game.split(' @ ')
    fx = lambda t: {'LA': 'LAR', 'WAS': 'WAS'}.get(t, t)
    r = g[(g.season == 2026) & (g.week == week) & (g.away_team.map(fx) == a) & (g.home_team.map(fx) == h)]
    if not len(r): return ''
    r = r.iloc[0]
    t = datetime.strptime(f'{r.gameday} {r.gametime}', '%Y-%m-%d %H:%M') - timedelta(hours=1)   # ET -> CT
    return t.strftime('%a ') + t.strftime('%I:%M %p').lstrip('0') + ' CT'


if __name__ == '__main__':
    pull, week = W + sys.argv[1], int(sys.argv[2])
    B = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    I = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
    S = M.Store()
    C = json.load(open(W + 'ladder/calib.json'))
    BL = json.load(open(W + 'ladder/blend.json'))   # the market-informed chance (fitted on saved pre-kickoff ladders, Weeks 10-13)
    teams = sorted(set(S.PL.team.dropna()))
    lad = K.ladders(pull, week, S.PL.reset_index(), teams)
    gls = SL.game_lines(pull, week, teams)
    ij = json.load(open(f'{pull}/espn_inj_w{week}.json'))
    inj = {}
    for r in ij['rows']:
        inj.setdefault(NICK.get(r.split('|')[0].split(' ')[-1]), []).append(r)
    cut = 300 + week
    import why as WY
    CARD = WY.card_keys(week)   # Thu Dec 10: the Lines page's finals keep their bitsets too, for Lock Shopping
    games, all_lines, nid = [], [], 0
    t0 = time.time()
    for game in sorted(lad.game.unique()):
        lines, inputs = SL.run_game(S, game, cut, inj, lad, C['families'], B, I, gls.get(game, {}), seed=week * 1000 + len(games), bit_n=8192, blend=BL['coef'])
        for ln in lines:
            ln['id'] = f'L{nid}'; nid += 1; ln['label'] = SL.label(ln); ln['game_site'] = sgame(game)
        fin = sorted([l for l in lines if l['final']], key=lambda l: (-l['p'], l['ask']))
        anchor = fin[0] if fin else None
        ladders = {}
        for f in fin:   # every final can be climbed; its ladder is every rung of the same player, stat and side
            rungs = sorted([l for l in lines if l['player_id'] == f['player_id'] and l['stat'] == f['stat'] and l['side'] == f['side']],
                           key=lambda l: l['k'] if l['side'] == 'Yes' else -l['k'])
            ladders[f['id']] = [l['id'] for l in rungs]
        locks = [l for l in fin[1:] if anchor and l['player_id'] != anchor['player_id']][:2]
        keep_ids = {i for v in ladders.values() for i in v} | {l['id'] for l in fin}
        keep_ids |= {l['id'] for l in lines if (l['name'], l['stat'], l['side'], l['k']) in CARD}
        # Sun Dec 13 (owner: "why can't I see any given player's ladder"): every player's ladder on Kalshi gets a view, not only the finals'.
        # A ladder without a final is keyed by its default rung (the hardest rung still at 50%+, else the likeliest). Its rungs carry the first
        # 1,024 simulated games as bits (the finals' ladders keep all 8,192), so tickets that mix them still move together within a game.
        grp = {}
        for l in lines: grp.setdefault((l['player_id'], l['stat'], l['side']), []).append(l)
        fin_grp = {(f['player_id'], f['stat'], f['side']) for f in fin}
        more = {}
        for key_, rs in grp.items():
            if key_ in fin_grp or len(rs) < 2: continue
            rs = sorted(rs, key=lambda l: l['k'] if l['side'] == 'Yes' else -l['k'])
            ok = [l for l in rs if l['p'] >= 0.5]
            d = ok[-1] if ok else max(rs, key=lambda l: l['p'])
            more[d['id']] = [l['id'] for l in rs]
        ladders.update(more)
        lite_ids = {i for v in more.values() for i in v} - keep_ids
        shown = [l for l in lines if l['id'] in keep_ids or l['id'] in lite_ids or l['p'] >= 0.5]
        games.append({'game': sgame(game), 'kick': kick_of(S, game, week), 'inputs': {**inputs, 'qb': inputs['qb'], 'mu': {site(t): v for t, v in inputs['mu'].items()},
                      'out': {site(t): v for t, v in inputs['out'].items()}, 'questionable': {site(t): v for t, v in inputs['questionable'].items()}},
                      'anchor': anchor['id'] if anchor else None, 'locks': [l['id'] for l in locks], 'ladders': ladders,
                      'lines': [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in l.items() if k not in ('ev', 'player_id', 'game')} | {'pid': l['player_id']}
                                for l in sorted(shown, key=lambda l: (-l['p'], l['ask']))],
                      'bits': {l['id']: SL.bits(l['ev']) if l['id'] in keep_ids else SL.bits(l['ev'][:1024]) for l in lines if l['id'] in keep_ids or l['id'] in lite_ids}})
        all_lines += lines
        print(game, 'lines', len(lines), 'finals', len(fin), 'anchor', anchor['label'] if anchor else None, f'{time.time() - t0:.0f}s', flush=True)
    finals = [l for l in all_lines if l['final']]
    combos = SL.combos(finals)
    V = json.load(open(W + 'ladder/out/validation.json'))
    SB = json.load(open(W + 'ladder/out/select_bt.json'))
    at = json.load(open(f'{pull}/kalshi_props_w{week}.json'))['at']
    at_ct = datetime.fromisoformat(at.replace('Z', '+00:00')).astimezone(timezone(timedelta(hours=-6)))
    out = {'week': week, 'season': 2026, 'at': at_ct.strftime('%a %b %-d at %-I:%M %p CT'), 'built': datetime.now(timezone(timedelta(hours=-6))).strftime('%a %b %-d, %-I:%M %p CT'),
           'injuries_at': ij.get('at', ''), 'rules': {'bar': int(SL.BAR * 100), 'cap': SL.CAP}, 'spec': SL.PRM, 'B': B, 'I': I, 'bit_n': 8192,
           'calibration': {k: C[k] for k in ('method', 'fitted_on', 'selection')}, 'blend': BL,
           'games': games, 'finals': [l['id'] for l in sorted(finals, key=lambda l: (-l['p'], l['ask']))],
           'combos': [{**c, 'p': round(c['p'], 4), 'cost': round(c['cost'], 4), 'payout': round(c['payout'], 3), 'ev': round(c['ev'], 4)} for c in combos],
           'validation': V, 'selection': {k: v for k, v in SB.items()}}
    f = SB.get('finals') or {}
    edge = f.get('hit') is not None and f['hit'] >= f['pred'] - 0.03
    # the spec's authorization status: chances are validated (calibrated on an untouched season and on saved prices); an edge over
    # the market's prices is not, unless the finals on saved prices came in at about the rate predicted
    out['status'] = ('Status: chances validated; an edge over the market’s prices is not yet shown. On saved prices, high-chance lines came in at the rate we gave them, '
                     f"but the finals that looked cheap against our number came in {round(f.get('hit', 0) * 100)}% of the time against {round(f.get('pred', 0) * 100)}% predicted. "
                     'Treat the value column as an estimate, not an edge.') if not edge else 'Status: chances validated, and the finals on saved prices came in at about the rate predicted.'
    import why as WY   # Wed Dec 9: the player view's Why? facts and the This week… parlays
    out = WY.apply(out, week)
    os.makedirs(W + 'ladder/out', exist_ok=True)
    js = json.dumps(out, ensure_ascii=False, separators=(',', ':'), default=float)
    open(W + f'ladder/out/ladder_w{week}.json', 'w').write(js)
    open(W + 'v2/out/ladder.js', 'w').write(WY.site_js(out))
    import parlays as PL   # Fri Dec 11: This week…'s parlays saved under the pull's time, for the parlay record on Results
    print('parlay snapshot', PL.snapshot(json.loads(js), pull, week))
    print('finals', len(finals), 'combos', len(combos), 'bytes', len(js), f'{time.time() - t0:.0f}s')
