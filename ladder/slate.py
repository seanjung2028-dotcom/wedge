"""Climb the Ladder — one slate (a pull of Kalshi ladders) end to end: point-in-time inputs (Model II's confirmed facts), the game
simulations (Model I), calibration, the two-stage screen (probability first, price second), the anchor and its ladder, the locks,
joint probabilities from the same simulated games, and 2-5 leg combinations. Used both live (ladder/run.py) and for the
selection-procedure backtest on saved pulls (ladder/select_bt.py)."""
import json, math, itertools, re, base64
import numpy as np, pandas as pd
import model as M, kalshi as K, calib as CAL
BAR, CAP = 0.70, 75          # stage 1: calibrated low end >= 70%; stage 2: ask <= 75c and calibrated chance >= the price
PRM = dict(other_floor=0.02, h_player=4, shock=0.5, alpha=80)   # locked on the 2024 development period
STATW = {'rec': 'receptions', 'recyd': 'receiving yards', 'rushyd': 'rushing yards', 'rryd': 'rush + rec yards', 'passyd': 'passing yards',
         'car': 'rushing attempts', 'passatt': 'pass attempts'}
import re as _re
NOT_PLAY = _re.compile(r"not expected to play|unlikely to play|won't play|will not play|doesn't expect to play|not expected to suit up|will miss|ruled out", _re.I)
OUT_ST = ('Out', 'Doubtful', 'Injured Reserve', 'Suspension', 'Physically Unable to Perform', 'Non Football Injury Reserve')


def game_lines(pull_dir, week, teams):
    """home margin and total implied by the Kalshi spread and total ladders (the 50% crossing of mid prices)"""
    q = json.load(open(f'{pull_dir}/kalshi_games_w{week}.json'))['q']
    kteams = sorted(set(teams) | {'WSH', 'LA', 'JAC'}, key=len, reverse=True)
    sp, tot = {}, {}
    for it in (q.get('KXNFLSPREAD') or '').split(';'):
        f = it.split('|')
        if len(f) < 7: continue
        gm = K.split_game(f[0], kteams)
        m = re.search(r'over ([\d.]+) points', f[6])
        if not gm or not m or not f[2].isdigit() or not f[4].isdigit(): continue
        a, h = gm; mid = (int(f[2]) + 100 - int(f[4])) / 200; x = float(m.group(1))
        team = f[1].rstrip('0123456789')
        sp.setdefault(f[0], []).append((x, mid) if team == h else (-x, 1 - mid))
    for it in (q.get('KXNFLTOTAL') or '').split(';'):
        f = it.split('|')
        if len(f) < 7: continue
        m = re.search(r'[Oo]ver ([\d.]+) points', f[6])
        if not m or not f[2].isdigit() or not f[4].isdigit(): continue
        tot.setdefault(f[0], []).append((float(m.group(1)), (int(f[2]) + 100 - int(f[4])) / 200))
    def cross(pts):
        pts = sorted(pts)
        xs = np.array([x for x, _ in pts]); ps = np.array([p for _, p in pts])
        o = np.argsort(ps, kind='stable')   # np.interp needs the chances increasing; P(> x) falls as x rises
        return float(np.interp(0.5, ps[o], xs[o])) if len(pts) >= 2 else None
    out = {}
    for g in set(sp) | set(tot):
        gm = K.split_game(g, kteams)
        if not gm: continue
        a, h = (K.TEAM.get(x, x) for x in gm)
        out[f'{a} @ {h}'] = {'margin': cross(sp.get(g, [])), 'total': cross(tot.get(g, []))}
    return out


def availability(S, team, cut, inj_rows, n_recent=4):
    """Model II, group 1 (confirmed facts): the active set = players who played for the team in its last games, minus anyone
    ESPN lists Out / Doubtful / on a reserve list; Questionable players stay in. Returns (active ids, out names, questionable names)."""
    names = S.PL.name.to_dict()
    RA = S.RA[(S.RA.team == team) & (S.RA.season * 100 - 202300 + S.RA.week == cut)]
    if len(RA): p = RA   # the week's active roster (nflverse weekly rosters, status ACT)
    else:
        tg = S.TG[(S.TG.posteam == team) & (S.TG.gidx < cut)].tail(n_recent)
        p = S.PG[S.PG.game_id.isin(tg.game_id) & (S.PG.posteam == team) & (S.PG.played == 1)]
    outs, qs = set(), set()
    for r in inj_rows:
        f = r.split('|')
        if len(f) < 4: continue
        if f[3] in OUT_ST or (f[3] == 'Questionable' and len(f) > 6 and NOT_PLAY.search(f[6])): outs.add(K.nn(f[1]))   # Sun Dec 13: reported unlikely to play = out
        elif f[3] == 'Questionable': qs.add(K.nn(f[1]))
    ids = [x for x in p.player_id.unique() if K.nn(names.get(x, '')) not in outs]
    return ids, sorted(outs), sorted(qs)


def starter(S, team, cut, active):
    tg = S.TG[(S.TG.posteam == team) & (S.TG.gidx < cut)].sort_values('gidx')
    for gid in reversed(tg.game_id.tolist()):
        pl = S.plays[(S.plays.game_id == gid) & (S.plays.posteam == team) & (S.plays.kind == 'pass')]
        if len(pl):
            q = pl.passer_player_id.iloc[0]
            if q in active: return q
            att = S.PG[(S.PG.posteam == team) & S.PG.player_id.isin(active) & (S.PG.pos == 'QB')].groupby('player_id').att.sum()
            return att.idxmax() if len(att) else None
    return None


def bits(x):
    return base64.b64encode(np.packbits(x.astype(np.uint8)).tobytes()).decode()


def run_game(S, game, cut, inj, lad, C, B, I, gl, seed=11, bit_n=16384, blend=None):
    a, h = game.split(' @ ')
    act, outs, qs, qb = {}, {}, {}, {}
    for t in (a, h):
        act[t], outs[t], qs[t] = availability(S, t, cut, inj.get(t, []))
        qb[t] = starter(S, t, cut, act[t])
    fh, fa = S.team_last(h, cut), S.team_last(a, cut)
    mg = gl.get('margin'); tt = gl.get('total')
    if mg is None or tt is None:
        sch = S.G  # fall back to the schedule's line when the market has none
        mg, tt = mg if mg is not None else 0.0, tt if tt is not None else 44.0
    out, meta = M.simulate_game(S, h, a, cut, act, M.Params(**PRM), B=B, I=I, f_home=fh, f_away=fa, margin=mg, total=tt, qbs=qb, seed=seed)
    N = B * I
    sub = np.random.default_rng(seed + 1).choice(N, min(bit_n, N), replace=False)
    sub.sort()
    lines = []
    L = lad[lad.game == game]
    for r in L.itertuples(index=False):
        if r.player_id is None or (r.player_id, r.stat) not in out: continue
        x = out[(r.player_id, r.stat)]
        yes = x >= r.k
        pb = yes.reshape(B, -1).mean(1)
        p_raw = float(yes.mean()); lo_raw, hi_raw = float(np.quantile(pb, 0.1)), float(np.quantile(pb, 0.9))
        pc = float(CAL.apply(C, r.stat, [p_raw])[0]); loc = float(CAL.apply(C, r.stat, [lo_raw])[0]); hic = float(CAL.apply(C, r.stat, [hi_raw])[0])
        for side, ask in (('Yes', r.yes_ask), ('No', r.no_ask)):
            if ask is None or not (3 < ask < 97): continue
            if side == 'Yes': p, lo, hi, praw, ev = pc, loc, hic, p_raw, yes[sub]
            else: p, lo, hi, praw, ev = 1 - pc, 1 - hic, 1 - loc, 1 - p_raw, ~yes[sub]
            lines.append({'game': game, 'team': r.team, 'player_id': r.player_id, 'name': r.name, 'pos': meta['pos'].get(r.player_id, 'QB'), 'stat': r.stat,
                          'k': int(r.k), 'side': side, 'ask': int(ask), 'p': p, 'lo': lo, 'hi': hi, 'p_raw': praw, 'ev': ev,
                          'mean': float(x.mean()), 'med': float(np.median(x)), 'p10': float(np.percentile(x, 10)), 'p90': float(np.percentile(x, 90))})
    # the market's own chance for each rung (mid of the Yes ask and 100 - the No ask), kept beside Model I's
    mm = {}
    for ln in lines: mm.setdefault((ln['player_id'], ln['stat'], ln['k']), {})[ln['side']] = ln['ask']
    for ln in lines:
        d = mm[(ln['player_id'], ln['stat'], ln['k'])]
        my = (d['Yes'] + 100 - d['No']) / 200 if 'Yes' in d and 'No' in d else (d['Yes'] / 100 if 'Yes' in d else 1 - d['No'] / 100)
        ln['mk'] = my if ln['side'] == 'Yes' else 1 - my
        ln['p_model'], ln['lo_model'], ln['hi_model'] = ln['p'], ln['lo'], ln['hi']
    if blend is not None: blend_lines(lines, blend)
    else: screen(lines)
    inputs = {'margin': mg, 'total': tt, 'mu': {t: [round(v, 1) for v in meta['mu'][t]] for t in meta['mu']},
              'out': outs, 'questionable': qs, 'qb': {t: S.PL.name.get(q) for t, q in qb.items()}, 'B': B, 'I': I}
    return lines, inputs


def screen(lines):
    """stage 1: the low end of the chance clears the bar; stage 2 (only then): the price, at most the cap and not above the chance"""
    for ln in lines:
        ln['stage1'] = ln['lo'] >= BAR
        ln['final'] = bool(ln['stage1'] and ln['ask'] <= CAP and ln['p'] * 100 >= ln['ask'])


def blend_lines(lines, coef):
    """the market-informed chance: logit blend of Model I's calibrated chance and the market's mid price on the Yes event
    (weights fitted on saved pre-kickoff ladders); Model I's own spread across refits carries through for the low and high ends"""
    a, b, c = coef
    f = lambda pm, mk: float(1 / (1 + np.exp(-(a + b * CAL.lg(np.array([pm])) + c * CAL.lg(np.array([mk]))))[0]))
    for l in lines:
        mky = l['mk'] if l['side'] == 'Yes' else 1 - l['mk']
        py, ly, hy = (l['p_model'], l['lo_model'], l['hi_model']) if l['side'] == 'Yes' else (1 - l['p_model'], 1 - l['hi_model'], 1 - l['lo_model'])
        q, ql, qh = f(py, mky), f(ly, mky), f(hy, mky)
        if l['side'] == 'Yes': l['p'], l['lo'], l['hi'] = q, ql, qh
        else: l['p'], l['lo'], l['hi'] = 1 - q, 1 - qh, 1 - ql
    screen(lines)


def label(ln):
    w = STATW[ln['stat']]
    if ln['side'] == 'Yes': return f"{ln['name']} {ln['k']}+ {w}"
    return f"{ln['name']} under {ln['k']} {w}"


def joint(legs):
    """calibrated joint chance: the simulated dependence (same-game legs share simulated games), applied to calibrated legs.
    Legs in different games are independent. joint_cal = lift * prod(calibrated), lift = P_sim(all) / prod P_sim(each)."""
    by = {}
    for l in legs: by.setdefault(l['game'], []).append(l)
    pc = 1.0
    for g, ls in by.items():
        m = np.ones_like(ls[0]['ev'])
        for l in ls: m &= l['ev']
        jr = m.mean(); pr = np.prod([l['ev'].mean() for l in ls])
        lift = jr / pr if pr > 0 else 1.0
        pc *= min(lift * np.prod([l['p'] for l in ls]), min(l['p'] for l in ls))
    return float(pc)


def combos(finals, max_legs=5, top=25, per_game=8, cross_k=12):
    """2-5 leg combinations of final lines (one line per player), same game and across games; ranked by joint chance first,
    then by expected value at the legs' prices bought together (cost = product of the asks)."""
    res = []
    games = {}
    for l in finals: games.setdefault(l['game'], []).append(l)
    def one_per_player(c): return len({l['player_id'] for l in c}) == len(c)
    def add(c, scope):
        if not one_per_player(c): return
        p = joint(c); cost = float(np.prod([l['ask'] / 100 for l in c]))
        res.append({'legs': [l['id'] for l in c], 'n': len(c), 'scope': scope, 'p': p, 'cost': cost, 'payout': 1 / cost, 'ev': p / cost - 1})
    for g, ls in games.items():
        ls = sorted(ls, key=lambda l: (-l['p'], l['ask']))[:per_game]
        for n in range(2, min(max_legs, len(ls)) + 1):
            for c in itertools.combinations(ls, n): add(c, 'same')
    if len(games) > 1:
        top_l = sorted(finals, key=lambda l: (-l['p'], l['ask']))[:cross_k]
        for n in range(2, min(max_legs, len(top_l)) + 1):
            for c in itertools.combinations(top_l, n):
                if len({l['game'] for l in c}) > 1: add(c, 'cross')
    out = []
    for n in range(2, max_legs + 1):
        for sc in ('same', 'cross'):
            r = sorted([x for x in res if x['n'] == n and x['scope'] == sc], key=lambda x: (-round(x['p'], 3), -x['ev']))[:top]
            out += r
    return out
