"""Bolder Wedge parlay record (owner, Fri Dec 11: "keep track of the parlay record, pay, and history in a separate section in the
Results tab").

What counts: every parlay on This week… (the three across-games and three same-game parlays) that was on the page when its first leg
kicked off, at the chance, price together and payout shown then. The page is rebuilt with every Kalshi pull, so each pull's parlays are
saved as a snapshot (ladder/out/parlay_snaps.json, written by ladder/run.py through snapshot()); a parlay counts from the last snapshot
taken before its earliest leg's kickoff.

Grading: each leg from the box score (nflverse player stats by player id, then ESPN's saved box scores by name; a player with offensive
snaps and no stat row is 0; a player who didn't play voids the leg, and the parlay is re-priced without it). A parlay is Lost as soon as a
leg loses, Won when every leg that counts has won, and Pending otherwise. Pay is in units, like the final-line record: one unit staked on
each parlay at its price together, so a win at 38¢ returns (100 - 38) / 38 = +1.63 units and a loss costs 1 unit, before fees.

Writes rh/parlay_record.csv (one row per leg; the Results tab's dataset). A leg whose game hasn't been graded shows only its game and
kickoff: the line stays on Bolder Wedge until it's graded.
Usage: python3 ladder/parlays.py snap <ladder json> <pull dir> <week>   (record a snapshot by hand)
       python3 ladder/parlays.py grade <week>[,<week>...] <res folder>    (grade and write the record)"""
import json, os, re, sys, glob
from datetime import datetime, timezone, timedelta
import pandas as pd
W = '/home/claude/wedger/'
SNAPS = W + 'ladder/out/parlay_snaps.json'
LEDGER = W + 'ladder/out/parlay_ledger.json'
OUT = W + 'rh/parlay_record.csv'
CT = timezone(timedelta(hours=-6))
SITE = {'LA': 'LAR', 'WAS': 'WSH'}
STAT_WORD = {'rec': 'receptions', 'recyd': 'receiving yards', 'rushyd': 'rushing yards', 'rryd': 'rush + rec yards', 'passyd': 'passing yards'}
NV_COL = {'rec': ['receptions'], 'recyd': ['receiving_yards'], 'rushyd': ['rushing_yards'], 'rryd': ['rushing_yards', 'receiving_yards'], 'passyd': ['passing_yards']}
BOX_IX = {'rec': [4], 'recyd': [5], 'rushyd': [3], 'rryd': [3, 5]}   # ESPN row: name|team|car|rush|rec|recy|tgt|att (passing yards: game['passyd'])
enm = lambda n: re.sub(r'[^a-z ]', '', re.sub(r'\b(jr|sr|ii|iii|iv|v)\.?$', '', str(n).lower().strip())).replace('  ', ' ').strip()
gkey = lambda g: ' @ '.join(SITE.get(t, t) for t in g.split(' @ '))


def load(p, d):
    return json.load(open(p)) if os.path.exists(p) else d


def snapshot(out, pull, week):
    """Save This week…'s parlays from a ladder run (out = the ladder json) under the pull's own time."""
    at = json.load(open(os.path.join(pull, f'kalshi_props_w{week}.json')))['at']
    lines = {l['id']: {**l, 'game': g['game'], 'kick': g['kick']} for g in out['games'] for l in g['lines']}
    combos = {tuple(c['legs']): c for c in out['combos']}
    pars = []
    for scope, key in (('cross', 'top_cross'), ('same', 'top_same')):
        for i, legs in enumerate(out.get(key) or []):
            c = combos.get(tuple(legs))
            if not c or any(x not in lines for x in legs): continue
            pars.append({'scope': scope, 'rank': i + 1, 'p': c['p'], 'cost': c['cost'], 'payout': c['payout'], 'ev': c['ev'],
                         'legs': [{k: lines[x][k] for k in ('id', 'name', 'pid', 'team', 'game', 'kick', 'stat', 'side', 'k', 'ask', 'p', 'label')} for x in legs]})
    S = load(SNAPS, [])
    S = [s for s in S if not (s['week'] == week and s['at'] == at)]
    S.append({'week': week, 'at': at, 'at_label': out['at'], 'pull': os.path.basename(pull.rstrip('/')), 'parlays': pars})
    S.sort(key=lambda s: (s['week'], s['at']))
    json.dump(S, open(SNAPS, 'w'), indent=0)
    return len(pars)


def kickoffs(res):
    G = pd.read_csv(W + res + '/games.csv', low_memory=False); G = G[G.season == 2026]
    k = {}
    for r in G.itertuples(index=False):
        t = datetime.strptime(f'{r.gameday} {r.gametime}', '%Y-%m-%d %H:%M').replace(tzinfo=timezone(timedelta(hours=-5)))   # ET (December: EST)
        k[(int(r.week), gkey(f'{r.away_team} @ {r.home_team}'))] = t
    finals = {(int(r.week), gkey(f'{r.away_team} @ {r.home_team}')): f'{SITE.get(r.away_team, r.away_team)} {int(r.away_score)}, {SITE.get(r.home_team, r.home_team)} {int(r.home_score)}'
              for r in G[G.home_score.notna()].itertuples(index=False)}
    return k, finals


def posted(weeks, K):
    """The parlays that count: from the last snapshot before each one's first kickoff."""
    S = [s for s in load(SNAPS, []) if s['week'] in weeks]
    out = []
    for s in S:
        t = datetime.fromisoformat(s['at'].replace('Z', '+00:00'))
        for p in s['parlays']:
            first = min(K[(s['week'], gkey(l['game']))] for l in p['legs'])
            if t >= first: continue
            if datetime.now(timezone.utc) < first: continue   # not kicked off yet: a later pull can still change the list
            later = [x for x in S if x['week'] == s['week'] and t < datetime.fromisoformat(x['at'].replace('Z', '+00:00')) < first]
            if later: continue   # a later pull before kickoff replaced this snapshot's list
            out.append({**p, 'week': s['week'], 'at': s['at'], 'at_label': s['at_label'], 'first': first.isoformat(),
                        'pid': f"W{s['week']}-{t.astimezone(CT):%a%H%M}-{'X' if p['scope'] == 'cross' else 'S'}{p['rank']}"})
    return out


def box(week):
    """ESPN's saved box scores for the week (newest file wins per game)."""
    B = {}
    for f in sorted(glob.glob(W + f'w{week}/espn_box/box_*.json')):
        for g, b in json.load(open(f))['games'].items():
            if b['status'] == 'STATUS_FINAL': B[gkey(g)] = b
    return B


def grade(weeks, res):
    K, FIN = kickoffs(res)
    NV = pd.read_csv(W + res + '/stats_player_week_2026.csv', low_memory=False)
    NV = NV[NV.week.isin(weeks) & (NV.season_type == 'REG')]
    SN = pd.read_csv(W + res + '/snap_counts_2026.csv', low_memory=False)
    SN = SN[SN.week.isin(weeks) & (SN.offense_snaps > 0)]
    played = {(int(r.week), enm(r.player)) for r in SN.itertuples(index=False)}
    snapped = {int(w) for w in SN.week.unique()}
    rows, ledger = [], []
    for P in posted(weeks, K):
        wk, BX = P['week'], box(P['week'])
        legs = []
        for l in P['legs']:
            g = gkey(l['game']); final = FIN.get((wk, g)) or (f"{g.split(' @ ')[0]} {BX[g]['away']}, {g.split(' @ ')[1]} {BX[g]['home']}" if g in BX else None)
            v, how = None, ''
            if final:
                r = NV[(NV.week == wk) & (NV.player_id == l['pid'])]
                if len(r): v, how = float(sum(float(r.iloc[0][c] or 0) for c in NV_COL[l['stat']])), 'nflverse'
                elif g in BX:
                    E = {enm(x.split('|')[0]): x.split('|') for x in BX[g]['players']}
                    if l['stat'] == 'passyd':
                        py = {enm(k): v_ for k, v_ in BX[g].get('passyd', {}).items()}
                        if enm(l['name']) in py: v, how = float(py[enm(l['name'])]), 'ESPN'
                        elif enm(l['name']) in E: v, how = 0.0, 'ESPN'
                    elif enm(l['name']) in E: v, how = float(sum(float(E[enm(l['name'])][i] or 0) for i in BOX_IX[l['stat']])), 'ESPN'
                if v is None and (wk, enm(l['name'])) in played: v, how = 0.0, 'snap counts'
            if not final: out_ = 'Pending'
            elif v is None: out_ = 'Void' if (FIN.get((wk, g)) and wk in snapped) else 'Pending'   # didn't play (once nflverse's snap counts have the game)
            else: out_ = 'Won' if ((v >= l['k']) if l['side'] == 'Yes' else (v < l['k'])) else 'Lost'
            legs.append({**l, 'outcome': out_, 'actual': None if v is None else v, 'final': final, 'how': how})
        live = [x for x in legs if x['outcome'] != 'Void']
        cost = 1.0
        for x in live: cost *= x['ask'] / 100
        if any(x['outcome'] == 'Lost' for x in legs): oc = 'Lost'
        elif not live: oc = 'Void'
        elif all(x['outcome'] == 'Won' for x in live): oc = 'Won'
        else: oc = 'Pending'
        cost = P['cost'] if len(live) == len(legs) else cost   # the posted price together unless a void re-priced it
        units = (1 - cost) / cost if oc == 'Won' else -1.0 if oc == 'Lost' else 0.0
        ledger.append({**P, 'legs': legs, 'outcome': oc, 'cost_now': cost, 'units': units})
        lab = 'Across games' if P['scope'] == 'cross' else 'Same game'
        posted_ct = datetime.fromisoformat(P['at'].replace('Z', '+00:00')).astimezone(CT)
        for i, x in enumerate(legs):
            shown = x['outcome'] != 'Pending'
            rows.append({'pid': P['pid'], 'week': wk, 'list': lab, 'rank': P['rank'], 'posted': f"{posted_ct:%a %b} {posted_ct.day}, {posted_ct:%I:%M %p}".replace(' 0', ' ') + ' CT',
                         'posted_iso': P['at'], 'legs_n': len(legs), 'p': round(P['p'], 4), 'cost_c': round(cost * 100, 1), 'pays': round(1 / cost, 3),
                         'outcome': oc, 'units': round(units, 3), 'leg_i': i + 1, 'game': x['game'], 'kick': x['kick'],
                         'team': x['team'] if shown else '', 'line': x['label'] if shown else '', 'ask': x['ask'] if shown else '',
                         'leg_p': round(x['p'], 4) if shown else '', 'leg_outcome': x['outcome'],
                         'actual': '' if x['actual'] is None else f"{x['actual']:g} {STAT_WORD[x['stat']]}", 'score': x['final'] or ''})
    cols = ['pid', 'week', 'list', 'rank', 'posted', 'posted_iso', 'legs_n', 'p', 'cost_c', 'pays', 'outcome', 'units', 'leg_i', 'game', 'kick',
            'team', 'line', 'ask', 'leg_p', 'leg_outcome', 'actual', 'score']
    pd.DataFrame(rows, columns=cols).sort_values(['posted_iso', 'list', 'rank', 'leg_i'], ascending=[False, True, True, True]).to_csv(OUT, index=False)
    json.dump(ledger, open(LEDGER, 'w'), indent=0, default=str)
    dec = [x for x in ledger if x['outcome'] in ('Won', 'Lost')]
    w = sum(x['outcome'] == 'Won' for x in dec)
    print(f"parlays {len(ledger)} posted; {w}-{len(dec) - w} decided, {sum(x['units'] for x in dec):+.2f}u; pending {sum(x['outcome'] == 'Pending' for x in ledger)}")
    for x in ledger: print('  ', x['pid'], x['outcome'], f"{x['units']:+.2f}u", ' | '.join(f"{l['label']} [{l['outcome']}{'' if l['actual'] is None else ' ' + format(l['actual'], 'g')}]" for l in x['legs']))
    return ledger


if __name__ == '__main__':
    if sys.argv[1] == 'snap':
        print('snapshot', snapshot(json.load(open(sys.argv[2])), sys.argv[3], int(sys.argv[4])), 'parlays')
    elif sys.argv[1] == 'grade':
        grade([int(x) for x in sys.argv[2].split(',')], sys.argv[3])
