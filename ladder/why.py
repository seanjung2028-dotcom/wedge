"""Bolder Wedge's "Why?" facts and "This week…" parlays (Wed Dec 9, owner's design notes).

For every final line's player and stat, the facts behind the three dropdowns on the player view:
  - history: his 2026 games at this stat (value, volume, opponent), season and last-four averages;
  - matchup: what this week's opponent allows to his position at this stat (per game, rank of 32, last four, per carry/target);
  - script: the game's Kalshi margin and total (implied points), the model's expected team passes and runs (inputs.mu, the same volume the
    simulation is centered on), his share of that volume over his last four games and what it comes to, and his efficiency.
The page writes the sentences (and the counts at whichever rung is selected) from these numbers.
"This week…": the three highest-chance parlays of one anchor and two locks (3 final lines, one per player, same rules as every combination),
ranked only by the chance all legs come in. If fewer than three exist, the page shows what there is.
Run after ladder/run.py (run.py calls it); standalone: python3 ladder/why.py <week>  (rewrites ladder/out/ladder_w<week>.json and v2/out/ladder.js)."""
import sys, json, re
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
sys.path.insert(0, '/home/claude/wedger/ladder')
import kalshi as K
W = '/home/claude/wedger/'
COL = {'rec': ('rec', 'targets'), 'recyd': ('ryd', 'targets'), 'rushyd': ('rush_yd', 'carries'), 'rryd': ('rry', 'touches'), 'passyd': ('pyd', 'att')}
NFLV = {v: k for k, v in K.SITE.items()}          # site code -> nflverse code (LAR -> LA, WSH -> WAS)
nv = lambda t: NFLV.get(t, t)
r1 = lambda x: None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 1)


def tables():
    pg = pd.read_parquet(W + 'ladder/data/player_games.parquet')
    tg = pd.read_parquet(W + 'ladder/data/team_games.parquet')
    gm = pd.read_parquet(W + 'ladder/data/games.parquet')[['game_id', 'season', 'week']]
    pg = pg.merge(tg[['game_id', 'posteam', 'defteam']], on=['game_id', 'posteam'], how='left')
    pg['rry'] = pg.ryd + pg.rush_yd
    pg['touches'] = pg.carries + pg.targets
    tg = tg.merge(gm, on='game_id')
    return pg, tg


def allowed(pg, season, pos, col):
    """Per defense, season to date: what it allowed per game to this position at this stat (and per volume)."""
    vol = {'ryd': 'targets', 'rec': 'targets', 'rush_yd': 'carries', 'rry': 'touches', 'pyd': 'att'}[col]
    x = pg[(pg.season == season) & (pg.pos == pos)].groupby(['game_id', 'defteam', 'week'])[[col, vol]].sum().reset_index()
    per = x.groupby('defteam').agg(g=(col, 'size'), avg=(col, 'mean'), v=(vol, 'sum'), s=(col, 'sum'))
    per['per_vol'] = per.s / per.v.replace(0, np.nan)
    per['rank'] = per.avg.rank(ascending=False, method='min').astype(int)   # 1 = allows the most
    l4 = x.sort_values('week').groupby('defteam').tail(4).groupby('defteam')[col].mean()
    return per, l4, float(x[col].mean())


def facts(out, week):
    pg, tg = tables()
    season = 2026
    want = {}
    for g in out['games']:
        fin = set(g['ladders'].keys())   # every ladder's key rung (since Sun Dec 13, every player's ladder), finals first
        finals = {l['id'] for l in g['lines'] if l.get('final')}
        for l in sorted(g['lines'], key=lambda l: l['id'] not in finals):
            if l['id'] in fin and (l['pid'], l['stat']) not in want: want[(l['pid'], l['stat'])] = (g, l)
    why, cache = {}, {}
    for (pid, stat), (g, l) in want.items():
        col, vol = COL[stat]
        team = nv(l['team']); a, h = g['game'].split(' @ '); opp_site = h if l['team'] == a else a; opp = nv(opp_site)
        me = pg[(pg.player_id == pid) & (pg.season == season) & (pg.played == 1)].sort_values('week')
        if not len(me): continue
        pos = l.get('pos') or me.pos.iloc[-1]
        log = [[int(r.week), r.defteam if isinstance(r.defteam, str) else '', r1(getattr(r, col)), r1(getattr(r, vol))] for r in me.itertuples()]
        last4 = me.tail(4)
        team_l4 = tg[(tg.posteam == team) & (tg.season == season) & (tg.game_id.isin(last4.game_id))]
        tvol = {'targets': team_l4.n_tgt.sum(), 'carries': team_l4.n_rush.sum(), 'att': team_l4.n_pass.sum(), 'touches': team_l4.n_rush.sum() + team_l4.n_tgt.sum()}[vol]
        share = float(last4[vol].sum() / tvol) if tvol else None
        eff_base = me.tail(8)
        eff = float(eff_base[col].sum() / eff_base[vol].sum()) if eff_base[vol].sum() else None
        key = (pos, col)
        if key not in cache: cache[key] = allowed(pg, season, pos, col)
        per, l4a, lg = cache[key]
        oa = per.loc[opp] if opp in per.index else None
        # game: Kalshi margin (home minus away) and total -> implied points; the model's expected passes and runs for each side
        inp = g['inputs']; margin_home, total = inp.get('margin'), inp.get('total')
        m_team = None if margin_home is None else (margin_home if l['team'] == h else -margin_home)
        mu = inp.get('mu', {}); mt, mo = mu.get(l['team']), mu.get(opp_site)
        ts = tg[(tg.posteam == team) & (tg.season == season)]
        tgt_rate = float(ts.n_tgt.sum() / ts.n_pass.sum()) if ts.n_pass.sum() else 0.9
        team_vol = None
        if mt: team_vol = {'targets': mt[0] * tgt_rate, 'carries': mt[1], 'att': mt[0], 'touches': mt[1] + mt[0] * tgt_rate}[vol]
        why[f'{pid}|{stat}'] = {
            'name': l['name'], 'team': l['team'], 'opp': opp_site, 'pos': pos, 'stat': stat, 'vol': vol,
            'log': log, 'avg': r1(me[col].mean()), 'avg4': r1(last4[col].mean()), 'vol4': r1(last4[vol].mean()),
            'share': None if share is None else round(share, 3), 'eff': None if eff is None else round(eff, 3),
            'opp_allow': None if oa is None else {'avg': r1(oa.avg), 'rank': int(oa['rank']), 'n': int(len(per)), 'lg': r1(lg), 'l4': r1(l4a.get(opp)),
                                                  'per_vol': None if pd.isna(oa.per_vol) else round(float(oa.per_vol), 3), 'g': int(oa.g)},
            'game': {'margin': m_team, 'total': total, 'pts': None if m_team is None else r1((total + m_team) / 2), 'opp_pts': None if m_team is None else r1((total - m_team) / 2),
                     'mu': mt, 'mu_season': [r1(ts.n_pass.mean()), r1(ts.n_rush.mean())], 'team_vol': r1(team_vol),
                     'exp_vol': None if team_vol is None or share is None else r1(team_vol * share)},
            'proj': {'p10': r1(l['p10']), 'med': r1(l['med']), 'p90': r1(l['p90'])}}
    return why


def top3(out):
    """The three highest-chance parlays of one anchor and two locks: 3 final lines, one per player, ranked only by the chance all come in."""
    c3 = sorted([c for c in out['combos'] if c['n'] == 3], key=lambda c: -c['p'])
    return [c['legs'] for c in c3[:3]]


def top3_by(out, scope):
    """Owner, Thu Dec 10: This week… lists across-games and same-game parlays separately, the three highest-chance 3-leg ones of each."""
    c3 = sorted([c for c in out['combos'] if c['n'] == 3 and c['scope'] == scope], key=lambda c: -c['p'])
    return [c['legs'] for c in c3[:3]]


ST_WORD = {'receiving yards': 'recyd', 'rushing yards': 'rushyd', 'receptions': 'rec', 'passing yards': 'passyd', 'rush + rec yards': 'rryd', 'rushing + receiving yards': 'rryd'}


def card_finals(week):
    """Owner, Thu Dec 10: Lock Shopping also offers the Lines page's final lines (the card's, Sunday's early drafts included), at the card's
    own number and price. Each is matched to its rung of the Bolder ladders (player, stat, side and threshold) for the simulation's bitsets."""
    try: N = json.load(open(W + f'final{week}/final_w{week}.json'))
    except FileNotFoundError: return []
    out = []
    for c in N.get('cards', []):
        for p in c['plays']:
            if p['decision'] != 'Final line': continue
            m = re.match(r"(.+?) (under )?(\d+)\+? (.+?) \((Yes|No)\)$", p['line'])
            if not m or m.group(4) not in ST_WORD: continue
            out.append({'game': c['game'], 'line': p['line'], 'player': p['player'], 'stat': ST_WORD[m.group(4)], 'side': p['side'], 'k': int(m.group(3)),
                        'p': round(p['mid'] / 100, 4), 'lo': round(p['lo'] / 100, 4), 'hi': round(p['hi'] / 100, 4), 'ask': p['price'], 'be': p['be'],
                        'draft': bool(c.get('draft_note'))})
    return out


def card_keys(week):
    return {(c['player'], c['stat'], c['side'], c['k']) for c in card_finals(week)}


def card_map(out, week):
    """The card's finals with the ladder line each one matches (None when Kalshi's ladder for it isn't in the run)."""
    ix = {(l['name'], l['stat'], l['side'], l['k']): l['id'] for g in out['games'] for l in g['lines']}
    return [{**c, 'id': ix.get((c['player'], c['stat'], c['side'], c['k']))} for c in card_finals(week)]


def stars(out, n=5, floor=0.10):
    """Owner, Sat Dec 12: a star next to the players the model expects to beat their projection by the most this week, to tell Bolder
    Wedge's picks from the Lines page's finals. "Their projection" is Kalshi's line, the market's median (where the Yes price on the
    player's ladder crosses 50¢); ours is the base of our bear/base/bull projection. Only Bolder Wedge's own over-side finals count; the
    star goes to the top five whose base projection is at least 10% above the market's, and to none when no one clears that."""
    lad = {}
    for g in out['games']:
        for l in g['lines']:
            if l['side'] == 'Yes': lad.setdefault(l['pid'] + '|' + l['stat'], []).append((l['k'], l['ask']))
    def mkt(rs):
        rs = sorted(rs)
        for (k1, a1), (k2, a2) in zip(rs, rs[1:]):
            if a1 >= 50 >= a2: return k1 + (k2 - k1) * (a1 - 50) / max(a1 - a2, 1e-9)
        return None
    fin = {}
    for g in out['games']:
        for l in g['lines']:
            if l.get('final') and l['side'] == 'Yes': fin[l['pid'] + '|' + l['stat']] = (l, g['game'])
    rows = []
    for key, (l, game) in fin.items():
        w = out.get('why', {}).get(key, {}); ours = (w.get('proj') or {}).get('med'); m = mkt(lad.get(key, []))
        if ours is None or not m: continue
        rows.append({'key': key, 'pid': l['pid'], 'stat': l['stat'], 'name': l['name'], 'game': game, 'mkt': round(m, 1), 'ours': ours, 'margin': round((ours - m) / m, 4)})
    rows.sort(key=lambda r: -r['margin'])
    return [r for r in rows if r['margin'] >= floor][:n]


def apply(out, week):
    out['why'] = facts(out, week)
    out['top'] = top3(out)
    out['top_cross'], out['top_same'] = top3_by(out, 'cross'), top3_by(out, 'same')
    out['card'] = card_map(out, week)
    out['stars'] = stars(out)
    return out


SITE_DROP = ('p_raw', 'mean', 'med', 'p10', 'p90', 'mk', 'p_model', 'lo_model', 'hi_model', 'game_site', 'pos')


def site_js(out):
    """The page's copy (v2/out/ladder.js): the same data without the line fields the page never reads (Sun Dec 13, when every player's
    ladder made the file 4.6 MB); ladder/out/ladder_w<week>.json keeps everything."""
    o = dict(out)
    o['games'] = [{**g, 'lines': [{k: v for k, v in l.items() if k not in SITE_DROP} for l in g['lines']]} for g in out['games']]
    return 'window.WZ_LADDER=' + json.dumps(o, ensure_ascii=False, separators=(',', ':'), default=float) + ';\n'


if __name__ == '__main__':
    week = int(sys.argv[1])
    out = json.load(open(W + f'ladder/out/ladder_w{week}.json'))
    out = apply(out, week)
    js = json.dumps(out, ensure_ascii=False, separators=(',', ':'), default=float)
    open(W + f'ladder/out/ladder_w{week}.json', 'w').write(js)
    open(W + 'v2/out/ladder.js', 'w').write(site_js(out))
    print('why', len(out['why']), 'top', out['top'], 'cross', out['top_cross'], 'same', out['top_same'], 'card', len(out['card']), sum(1 for c in out['card'] if c['id']), 'bytes', len(js))
    for k, v in list(out['why'].items())[:2]: print(k, json.dumps(v)[:900])
