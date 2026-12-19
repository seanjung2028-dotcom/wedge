"""The research method layered on the v6 card: QB eligibility, research checks per exact line, the evidence chain,
alternatives, objections and card-level interaction. Used by final15/build.py (Week 15). The checks come from Independent Sports
Research v1 (brain/isr.py) on every game through Week 15, and the hand research below follows that method's workflow, game first."""
import json, math, sys
import numpy as np, pandas as pd
W = '/home/claude/wedger/'
sys.path.insert(0, W + 'brain'); import isr as gates
INJ_URL = 'https://www.espn.com/nfl/injuries'
# ---- quarterbacks, Week 15 (nflverse starts through Week 14; ESPN injury report Tue Dec 15, 7:56 AM CT). A backup
# starter does not take a game off the board: it is a research factor (BACKUP below; brain/rules.py qb_hold).
QB = {
    'SF @ LAC': (True, 'Brock Purdy has started San Francisco’s last two games; Mac Jones (ankle) is questionable. Justin Herbert has started the Chargers’ last two (ESPN, Tue Dec 15).'),
    'SEA @ PHI': (True, 'Sam Darnold starts for Seattle; Joe Milton III makes a fourth straight start for Philadelphia (Jalen Hurts is on injured reserve).'),
    'CHI @ BUF': (True, 'Caleb Williams (CHI) and Josh Allen (BUF) start; neither carries a designation (ESPN, Tue Dec 15).'),
    'CIN @ CAR': (True, 'Joe Burrow (CIN) and Bryce Young (CAR) start; neither carries a designation (ESPN, Tue Dec 15).'),
    'MIA @ GB': (True, 'Kyle McCord starts for Miami again (Malik Willis is on injured reserve); Jordan Love (GB) starts.'),
    'JAX @ HOU': (True, 'Trevor Lawrence entered the concussion protocol after Monday’s win and is questionable; C.J. Stroud (HOU) starts.'),
    'CLE @ NYG': (True, 'Shedeur Sanders makes a third straight start for Cleveland; J.J. McCarthy starts for New York (Jaxson Dart is out).'),
    'BAL @ PIT': (True, 'Jacoby Brissett starts for Baltimore with Lamar Jackson (thumb) on injured reserve; Mason Rudolph makes a fourth straight start for Pittsburgh.'),
    'NO @ TB': (True, 'Tyler Shough (shoulder) is out again, so Spencer Rattler starts for New Orleans; Baker Mayfield (TB) starts.'),
    'IND @ TEN': (True, 'Anthony Richardson started Indianapolis’ last game; Cam Ward (TEN) starts.'),
    'ATL @ WSH': (True, 'Andy Dalton starts for Atlanta with Michael Penix Jr. (shoulder) out; Jayden Daniels started Washington’s last game.'),
    'NYJ @ ARI': (True, 'Geno Smith (NYJ) starts; Kedon Slovis started Arizona’s last game, and Carson Beck (back) is questionable.'),
    'DAL @ LAR': (True, 'Dak Prescott (DAL) and Matthew Stafford (LAR) start; neither carries a designation (ESPN, Tue Dec 15).'),
    'DEN @ LV': (True, 'Bo Nix (DEN) starts; Fernando Mendoza has started Las Vegas’ last two games.'),
    'DET @ MIN': (True, 'Jared Goff (DET) starts; Kirk Cousins has started Minnesota’s last three games.'),
    'NE @ KC': (True, 'Tommy DeVito (ribs) is questionable but expected to start again for New England (Drake Maye is out); Patrick Mahomes (hamstring) is questionable.'),
}
# a team starting a backup, and how many of its last 3 games he started (nflverse, most pass attempts). His team's receiving lines
# stay leans until he has started 2 of the last 3.
BACKUP = {'PHI': {'name': 'Joe Milton III', 'recent': 3}, 'MIA': {'name': 'Kyle McCord', 'recent': 3}, 'MIN': {'name': 'Kirk Cousins', 'recent': 3},
          'NE': {'name': 'Tommy DeVito', 'recent': 3}, 'CLE': {'name': 'Shedeur Sanders', 'recent': 2}, 'NO': {'name': 'Spencer Rattler', 'recent': 2},
          'PIT': {'name': 'Mason Rudolph', 'recent': 3}, 'ATL': {'name': 'Andy Dalton', 'recent': 2}, 'BAL': {'name': 'Jacoby Brissett', 'recent': 3},
          'SEA': {'name': 'Sam Darnold', 'recent': 3}, 'NYG': {'name': 'J.J. McCarthy', 'recent': 3}, 'ARI': {'name': 'Kedon Slovis', 'recent': 1}}
OVERS_NOTE ='In testing, the model’s overs that passed these same checks broke even (36 picks, Weeks 7–9), while its unders won in each week.'
RATIO = 3   # preferred mix on the card: about one under for every three overs, for finals and for leans
CTX = None
def ctx():
    global CTX
    if CTX is None:
        st = pd.read_csv(W + 'dl19/stats_player_week_2026.csv', low_memory=False)
        pbp = pd.read_csv(W + 'dl19/play_by_play_2026.csv.gz', low_memory=False, usecols=['week', 'qtr', 'rusher_player_id', 'receiver_player_id', 'rushing_yards', 'receiving_yards'])
        games = pd.read_csv(W + 'dl19/games.csv')
        CTX = gates.Ctx(st, pbp, games, 15)   # every game before Week 15
    return CTX
UN = {'LAR': 'LA', 'WSH': 'WAS'}
def un(t): return UN.get(t, t)
def run_checks(game, pid, team, stat, k, side, exp_margin):
    ok, note = QB.get(game, (True, ''))
    return gates.check(ctx(), pid, un(team), stat, k, side, exp_margin, ok, note)
def decide(x):
    """value + checks -> call and the reason a line stops short."""
    c = x['chk']; vf = x['edge_lo'] >= 0.5; vl = x['edge_mid'] >= 0.5
    fails = [n for n in ('ROLE', 'SCRIPT', 'LATE') if not c[n]['pass']]
    if not c['QB']['pass']: return 'Pass', 'Game left off: a backup quarterback starts.'
    if fails and vl: return 'Pass', 'Clears on price but fails ' + ', '.join(LBL[f].lower() for f in fails) + '.'
    if vf: return 'Final line', ''
    if vl: return 'Conditional lean', ''
    return 'Pass', ''
LBL = {'QB': 'Quarterbacks', 'ROLE': 'Role check', 'SCRIPT': 'Game-script check', 'LOG': 'Full game log', 'LATE': 'Late-work check', 'MOMENTUM': 'Form against his baseline'}
ordn = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
def tier(mid):
    return 'High' if mid >= 65 else ('Solid' if mid >= 57 else ('Lean' if mid >= 50 else 'Long shot'))
SCR = {'control': 'his team won by 8+', 'close': 'one-score games', 'trail': 'his team lost by 8+'}
def check_rows(x, o, word):
    c = x['chk']; out = []
    out.append({'k': LBL['QB'], 'ok': c['QB']['pass'], 't': c['QB']['note']})
    r = c['ROLE'].get('data')
    if r:
        unit = 'carries' if r['col'] == 'carries' else 'targets'
        t = (f"{100 * r['last3_share']:.0f}% of {o['team']}’s {unit} over the last 3 games ({100 * r['season_share']:.0f}% on the season), "
             f"{r['last3_median']:g} a game; played {r['played_last3']} of the last 3.")
        t += (' The role is holding.' if c['ROLE']['pass'] else ' The role is shrinking or he missed time.') if x['side'] == 'Yes' else \
             (' The role is not growing.' if c['ROLE']['pass'] else ' His role is growing, which works against an under.')
    else: t = 'No 2026 role with this team to measure.'
    out.append({'k': LBL['ROLE'], 'ok': c['ROLE']['pass'], 't': t})
    s = c['SCRIPT']; bk = s['buckets']
    parts = [f"{SCR[b]}: {bk[b][0]}/{bk[b][1]}" for b in ('control', 'close', 'trail') if b in bk]
    t = f"The spread points to {('a game ' + o['team'] + ' controls') if s['likely'] == 'control' else ('a game ' + o['team'] + ' chases' if s['likely'] == 'trail' else 'a one-score game')}. " + \
        (f"Cleared by game result: {'; '.join(parts)}." if parts else 'No games to split.') + (f" Thin sample in {', '.join(SCR[b] for b in s['thin'])}." if s['thin'] else '')
    out.append({'k': LBL['SCRIPT'], 'ok': s['pass'], 't': t})
    L = c['LOG']; out.append({'k': LBL['LOG'], 'ok': L['pass'], 't': f"Cleared in {L['hits']} of {L['n']} games with {o['team']} at this exact number (misses included).", 'info': True})
    q = c['LATE']['q4_share']
    out.append({'k': LBL['LATE'], 'ok': c['LATE']['pass'], 't': ('Not a factor for an under.' if x['side'] == 'No' else
               (f"{100 * q:.0f}% of his {word} came in fourth quarters." if q is not None else 'No fourth-quarter split available.'))})
    m = c.get('MOMENTUM')
    if m and m.get('state') in ('hot', 'cold', 'steady'):
        t = {'hot': f"Running hot: {m['last3']:g} over his last 3 against a {m['season']:g} season median. The research checks whether it holds and whether the defense will key on him.",
             'cold': f"Running cold: {m['last3']:g} over his last 3 against a {m['season']:g} season median. The research looks for the cause before assuming a bounce-back.",
             'steady': f"In line with his baseline: {m['last3']:g} over his last 3, {m['season']:g} season median."}[m['state']]
        out.append({'k': LBL['MOMENTUM'], 'ok': True, 't': t, 'info': True})
    return out
def chain(x, o, T, rank):
    """defense concession -> offense ability -> deployment -> what the exact number needs"""
    D = T.D.loc[o['opp']]; r = x['chk']['ROLE'].get('data') or {}; st = o['stat']; k = x['k']; under = x['side'] == 'No'
    logs = [v for _, v, *_ in ctx().logs(o['pid'], un(o['team']), st) if True]
    S = ctx().s; me = S[(S.player_id == o['pid']) & (S.team == un(o['team']))]
    if st in ('rushyd', 'rryd'):
        inn = float(T.O.in_share.get(o['team'], 0.6)) if hasattr(T.O, 'in_share') else 0.6
        con = f"{o['opp']} allows {D.ypc:.2f} yards a carry ({rank('ypc', o['opp'])}) and {D.rush_yds:.0f} rushing yards a game: {D.ypc_in:.2f} inside, {D.ypc_out:.2f} outside."
        ex = f"{o['team']} runs inside {100 * inn:.0f}% of the time and has run {r.get('team_last3_per_game', 0):g} times a game over its last 3."
        car = r.get('last3_median', 0) or 0
        ypc = float(me.rushing_yards.sum() / me.carries.sum()) if me.carries.sum() else 0
        dep = f"{o['name']} takes {100 * r.get('last3_share', 0):.0f}% of those carries lately ({car:g} a game)."
        need = (f"{k} yards on {car:g} carries needs {k / car:.1f} a carry; he averages {ypc:.1f} this season." if car else f"He has no recent carries to project {k} yards from.")
        if under: need = f"Staying under {k} means {k - 1} or fewer: at {ypc:.1f} a carry that is about {max(0, (k - 1) / ypc if ypc else 0):.0f} carries or fewer; he has had {car:g} a game lately."
    else:
        pos = T.pos.get(o['pid'], ''); b = 'TE' if pos == 'TE' else ('RB' if pos in ('RB', 'FB') else 'WR')
        con = f"{o['opp']} allows {D[b + '_rec']:.1f} catches and {D[b + '_yds']:.0f} yards a game to {b}s ({rank(b + '_yds', o['opp'])}), and faces {D.pass_att:.0f} passes a game."
        ex = f"{o['team']} has thrown {r.get('team_last3_per_game', 0):g} targets a game over its last 3; {o['opp']} sends {100 * D['sh_' + ('WRm' if b == 'WR' else b)]:.0f}% of the targets it allows to {'middle WRs' if b == 'WR' else b + 's'}."
        tg = r.get('last3_median', 0) or 0
        dep = f"{o['name']} draws {100 * r.get('last3_share', 0):.0f}% of the targets lately ({tg:g} a game)."
        cr = float(me.receptions.sum() / me.targets.sum()) if me.targets.sum() else 0; ypt = float(me.receiving_yards.sum() / me.targets.sum()) if me.targets.sum() else 0
        if st == 'rec': need = (f"{k} catches on {tg:g} targets needs a {100 * k / tg:.0f}% catch rate; he catches {100 * cr:.0f}%." if tg else 'No recent targets to project from.')
        else: need = (f"{k} yards on {tg:g} targets needs {k / tg:.1f} a target; he averages {ypt:.1f}." if tg else 'No recent targets to project from.')
        if under: need = 'For the under: ' + need[0].lower() + need[1:]
    return [{'k': 'What the defense allows', 't': con}, {'k': 'Can this offense get there', 't': ex}, {'k': 'Is he the one who gets it', 't': dep}, {'k': 'What the exact number needs', 't': need}]
def committee(o):
    """the teammate taking the most of the same work (carries or targets), last 3 games"""
    S = ctx().s; col = 'carries' if o['stat'] in ('rushyd', 'rryd') else 'targets'; t = un(o['team'])
    wks = sorted(S[S.team == t].week.unique())[-3:]
    d = S[(S.team == t) & S.week.isin(wks)].groupby(['player_id', 'player_display_name'])[col].sum().sort_values(ascending=False)
    tot = d.sum() or 1
    for (pid, nm), v in d.items():
        if pid != o['pid'] and (col == 'targets' or True): return nm, v / tot
    return None, 0
def objection(x, o, word):
    c = x['chk']; nm, sh = committee(o)
    if o['status'] == 'Questionable': return f"{o['name']} is questionable; if he is limited, the work goes elsewhere."
    bk = c['SCRIPT']['buckets']; worst = sorted([(v[0] / v[1], b) for b, v in bk.items() if v[1] >= 2])
    if x['side'] == 'Yes' and nm and sh >= 0.25: return f"{nm} takes {100 * sh:.0f}% of the same work; a hot hand there caps his share."
    if worst and worst[0][0] < 0.5: return f"In games where {SCR[worst[0][1]]}, this side cleared only {bk[worst[0][1]][0]} of {bk[worst[0][1]][1]}."
    neg = [l for l in x.get('_lens', []) if l['pts'] < 0]
    if neg: return neg[0]['text']
    if x['side'] == 'Yes': return OVERS_NOTE
    return 'No single factor stands out against it; the risk is ordinary game-to-game spread.'
def miss_path(x, o):
    nm, sh = committee(o); k = x['k']
    if o['stat'] in ('rushyd', 'rryd'):
        if x['side'] == 'Yes': return f"{o['team']} runs well, but the carries split{(' with ' + nm) if nm else ''} or an early lead hands the fourth quarter to the backups."
        if (ctx().role(o['pid'], un(o['team']), o['stat']) or {}).get('season_share', 0) < 0.2: return f"Pressure flushes him and the scrambles add up to {k}+ even if designed runs stay quiet."
        return f"{o['team']} gets ahead and leans on him to close it out; clock-killing carries push him to {k}+."
    if x['side'] == 'Yes': return f"The matchup opens, but the targets go to {nm or 'a teammate'}{(' (' + str(round(100 * sh)) + '% share lately)') if nm else ''}."
    return f"The defense takes away the deep ball and he piles up short catches past {k}."
def change(x, o, cond):
    out = [cond]
    nm, sh = committee(o)
    qb = (ctx().role(o['pid'], un(o['team']), o['stat']) or {}).get('season_share', 1) < 0.2 and o['stat'] in ('rushyd', 'rryd')
    if nm and sh >= 0.2 and not qb: out.append(f"If {nm} is ruled out, his share grows: re-check {'the under' if x['side'] == 'No' else 'the price'}.")
    out.append('A change at quarterback or a late scratch at his position voids the read.')
    return ' '.join(s for s in out if s)
def alts(x, o, all_res, thr, word):
    """nearest same-player rungs, opposite side, other markets for him, and the strongest teammate in the same family"""
    out = []
    same = sorted([y for y in o['rows'] if y['side'] == x['side'] and y['k'] != x['k']], key=lambda y: abs(y['k'] - x['k']))[:2]
    opp = [y for y in o['rows'] if y['side'] != x['side'] and y['k'] == x['k']][:1]
    for y in same + opp:
        why = (f"Fails {', '.join(LBL[n].lower() for n in ('ROLE', 'SCRIPT', 'LATE') if not y['chk'][n]['pass'])}." if not all(y['chk'][n]['pass'] for n in ('ROLE', 'SCRIPT', 'LATE')) else
               ('Ours sits below the price there.' if y['edge_mid'] < 0.5 else ('Clears by less at the low end.' if y['edge_lo'] < x['edge_lo'] else 'Likelier to hit but clears by less after price.')))
        out.append({'line': f"{o['name']} {thr(y, o['stat'])} ({y['side']})", 'ask': y['ask'], 'be': y['be'], 'ours': f"{y['lo']:.0f}–{y['hi']:.0f}%", 'why': why})
    for o2 in all_res:
        if o2 is o: continue
        if o2['name'] == o['name'] or (o2['team'] == o['team'] and ((o2['stat'] in ('rushyd', 'rryd')) == (o['stat'] in ('rushyd', 'rryd')))):
            y = sorted(o2['rows'], key=lambda y: -y['edge_mid'])[0]
            why = ('Same player, other market: ' if o2['name'] == o['name'] else 'Same team, same kind of work: ') + \
                  ('ours sits below the price.' if y['edge_mid'] < 0.5 else (f"fails {', '.join(LBL[n].lower() for n in ('ROLE', 'SCRIPT', 'LATE') if not y['chk'][n]['pass'])}." if not all(y['chk'][n]['pass'] for n in ('ROLE', 'SCRIPT', 'LATE')) else 'clears, but by less.'))
            out.append({'line': f"{o2['name']} {thr(y, o2['stat'])} ({y['side']})", 'ask': y['ask'], 'be': y['be'], 'ours': f"{y['lo']:.0f}–{y['hi']:.0f}%", 'why': why})
            if len(out) >= 5: break
    return out[:5]
def need_state(p):
    """the game state a play needs, and the one that sinks it"""
    rush = p['_stat'] in ('rushyd', 'rryd'); qb = p.get('_qb')
    if rush and not qb: return ('ahead', 'behind') if p['side'] == 'Yes' else ('behind', 'ahead')
    if qb: return ('any', 'pressure')
    return ('behind', 'ahead') if p['side'] == 'Yes' else ('ahead', 'behind')
def interaction(plays):
    out = []
    by = {}
    for p in plays:
        good, bad = need_state(p)
        if bad in ('ahead', 'behind'): by.setdefault((p['_team'], bad), []).append(p['line'])
    for (team, bad), ls in by.items():
        if len(ls) >= 2: out.append(f"{' and '.join(ls)} {'both' if len(ls) == 2 else 'all'} lose if {team} is {'ahead' if bad == 'ahead' else 'behind'} early: treat them as one position, not {len(ls)}.")
    rush_unders = [p['line'] for p in plays if p['_stat'] in ('rushyd', 'rryd') and p['side'] == 'No']
    if len(rush_unders) >= 3: out.append(f"{len(rush_unders)} rushing unders here share one risk: a run-heavy game.")
    return out or ['The lines here don’t share a single failure path.']

# ==== Week 15 research (Independent Sports Research v1, game first) ========================================================
ESPN = {'t': 'ESPN NFL injuries, Tue Dec 15 7:56 AM CT', 'u': INJ_URL}
NFLV = {'t': 'nflverse player stats, 2026 Weeks 1–14', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/stats_player'}
SNAP = {'t': 'nflverse snap counts, 2026 Weeks 1–14', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/snap_counts'}
WX = {'t': 'Open-Meteo kickoff forecast, Tue Dec 15, 7:55 AM CT', 'u': 'https://open-meteo.com/'}
def _r(notes, src, decision=None, why=None):
    d = {'notes': notes, 'src': src}
    if decision: d['decision'] = decision; d['why'] = why
    return d
RESEARCH = {}          # (game, line) -> notes; a 'decision' of Pass takes the line off
RESEARCH_PLAYER = {}   # (game, player, side) -> notes for every rung of that side
RESEARCH_MARKET = {}   # lines the model doesn't price, at the market's own number, kept only on a research case
def _pp(game, player, side, why, notes, src):
    RESEARCH_PLAYER[(game, player, side)] = _r(notes, src, 'Pass', why)

# ---- Week 15 research passes go below, one block per pass.

# ---- Thursday, SF @ LAC (Tue Dec 15, ~8:15 AM CT, at the scheduled weekly review; Wedge % v7 and rules v3.3): Kalshi at 7:42 AM CT,
# ESPN injuries at 7:56 AM CT (Monday's estimated practice reports: Mike Evans did not practice, Deebo Samuel Sr. and Mac Jones were limited;
# Kimani Vidal is doubtful), indoors at SoFi Stadium. Our number is about the market's; each final was read for a reason to pass.
RESEARCH.update({
    ('SF @ LAC', 'Keenan Allen 15+ receiving yards (Yes)'): _r([
        '15+ in 11 of 13 games; with Mike Evans (Achilles, no practice Monday) and Deebo Samuel Sr. (shoulder, limited) questionable, more of the targets can come his way.',
        'Against it: 3 targets and 29 yards last week, 13 in Week 12, and he plays about half the snaps.'], [ESPN, NFLV, SNAP]),
    ('SF @ LAC', 'Christian McCaffrey 50+ rushing yards (Yes)'): _r([
        '50+ in 10 of 13 games, and 55, 95 and 69 in the last three on 13–16 carries; San Francisco is an 11.6-point favorite, and a lead keeps him running.',
        'Against it: 49 in Week 11 and 39 in Week 7 (7 carries); a blowout can rest him late.'], [ESPN, NFLV, SNAP]),
    ('SF @ LAC', 'Omarion Hampton under 15 receiving yards (No)'): _r([
        'Under 15 in 10 of 13 games, and 0 and 7 in the two games Kimani Vidal has already missed, at 54% and 74% of the snaps; Vidal is doubtful again.',
        'Against it: Los Angeles is an 11.6-point underdog, and a team that trails throws to its back more; 19–21 in three games this season.'], [ESPN, NFLV, SNAP]),
})

# ---- Thursday, SF @ LAC (Wed Dec 16, ~7:20 AM CT, the scheduled Wednesday refresh): Kalshi at 7:01 AM CT, ESPN injuries at 7:05 AM CT
# (Tuesday's practice reports: Evans and Samuel limited per Shanahan, Mac Jones limited, Vidal did not practice and stays doubtful).
# Overnight prices moved Tuesday's three finals off the card (Allen 15+ to 76¢, above the cap; McCaffrey 50+ rushing and Hampton under 15
# receiving to about 69%, under the bar), and receptions ladders put new lines on it. Each new line was read for a reason to pass.
ESPN_W = {'t': 'ESPN NFL injuries, Wed Dec 16 7:05 AM CT', 'u': INJ_URL}
RESEARCH.update({
    ('SF @ LAC', 'Christian McCaffrey 3+ receptions (Yes)'): _r([
        '3+ in 11 of 13 games on 3–10 targets, and 5, 5 and 3 in the last three; with Mike Evans (Achilles) and Deebo Samuel Sr. (shoulder) both limited and questionable, the short throws stay with him and George Kittle.',
        'Against it: 2 catches in Weeks 9 and 11, and exactly 3 in three more; a big lead can shorten his day.'], [ESPN_W, NFLV, SNAP]),
    ('SF @ LAC', 'Omarion Hampton 40+ rushing yards (Yes)'): _r([
        '40+ in 10 of 13 games and in each of the last six; with Kimani Vidal out the last two weeks he carried 16 times both games (49 and 52 yards), and Vidal is doubtful again.',
        'Against it: San Francisco allows 3.7 yards a carry (8th fewest), and Los Angeles is an 11.4-point underdog, so a deficit can cut his carries; 49 and 52 left little room.'], [ESPN_W, NFLV, SNAP]),
    ('SF @ LAC', 'Ladd McConkey 4+ receptions (Yes)'): _r([
        '4+ in 6 of the 8 games he played most of the snaps, and 6 catches on 9 and 7 targets in the last two; trailing as an 11.4-point underdog keeps Justin Herbert throwing, and San Francisco faces 35.8 passes a game (4th most).',
        'Against it: 2 catches on 6 targets in Week 12 and 3 in Week 2; Quentin Johnston (136 yards last week) and Tre’ Harris share the looks.'], [ESPN_W, NFLV, SNAP]),
    ('SF @ LAC', 'Brock Purdy under 30 rushing yards (No)'): _r([
        'Under 30 in 9 of 12 starts, with 0, 10 and 28 in his last three; as an 11.4-point favorite San Francisco has less need for him to scramble.',
        'Against it: 30, 34 and 40 in three starts, and 28–29 in four more; 8 carries last week.'], [ESPN_W, NFLV]),
    ('SF @ LAC', 'Deebo Samuel Sr. under 15 rushing yards (No)'): _r([
        'Under 15 in 5 of his 9 games, and 2 on one carry last week; he is limited with a shoulder injury and questionable.',
        'Against it: 15+ in four games (44, 78, 27 and 22) on two to five designed carries; one jet sweep decides it, and a 5-of-9 record is well under the 73¢ price.'],
        [ESPN_W, NFLV, SNAP], 'Pass', 'Under 15 in only 5 of 9 games; one designed carry can clear it, and his role with the shoulder injury is unclear.'),
})

# ---- Saturday, SEA @ PHI and CHI @ BUF (Fri Dec 18, ~12:30 PM CT, the Friday refresh run by hand): Kalshi at 12:14 PM CT, ESPN injuries at
# 12:15 PM CT (Thursday's final designations for Saturday: PHI Dallas Goedert and Darius Cooper out; SEA Zach Charbonnet questionable;
# BUF Keleki Latu out; CHI Colston Loveland out, Cole Kmet on IR), forecast at 12:15 PM CT (Buffalo 29°F, gusts to 29 mph). Logs through Week 14.
ESPN_F = {'t': 'ESPN NFL injuries, Fri Dec 18 12:15 PM CT', 'u': INJ_URL}
NFLV15 = {'t': 'nflverse player stats, 2026 Weeks 1–15', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/stats_player'}
SNAP15 = {'t': 'nflverse snap counts, 2026 Weeks 1–15', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/snap_counts'}
WX_F = {'t': 'Open-Meteo kickoff forecast, Fri Dec 18, 12:15 PM CT', 'u': 'https://open-meteo.com/'}
RESEARCH.update({
    ('SEA @ PHI', 'Jaxon Smith-Njigba under 9 receptions (No)'): _r([
        'Under 9 in 9 of 13 games and in each of the last six (6, 7, 8, 7, 2, 7).',
        'Against it: 9+ four times (9, 10, 12, 9), and 11+ targets in six games; Philadelphia is down two receivers, so Seattle may not need to pass much.'], [ESPN_F, NFLV15]),
    ('SEA @ PHI', 'AJ Barner under 4 receptions (No)'): _r([
        'Under 4 in 10 of 13 games, and one catch in each of the last two; he has 6+ targets only twice.',
        'Against it: 5, 4 and 4 catches in Weeks 3, 7 and 12.'], [ESPN_F, NFLV15]),
    ('SEA @ PHI', 'Zach Ertz under 20 receiving yards (No)'): _r([
        'Under 20 in 4 of his 5 games with a catch, on 11–48% of the snaps.',
        'Against it: Dallas Goedert (shoulder) is out again; in the two games he missed, Ertz had 0 and then 5 catches for 30 on 6 targets, the team high.'],
        [ESPN_F, NFLV15, SNAP15], 'Pass', 'With Goedert out, Ertz led the team in targets last week (6 for 30 yards); his role is bigger than his season log.'),
    ('SEA @ PHI', 'DeVonta Smith under 7 receptions (No)'): _r([
        'Under 7 in 5 of 8 games, with 0 on 4 targets last week.',
        'Against it: 7+ three times, including 11 for 200 in Week 12; Darius Cooper and Dallas Goedert are both out, which leaves more targets for him.'],
        [ESPN_F, NFLV15], 'Pass', 'Under 7 in only 5 of 8 games, and two other pass catchers are out.'),
    ('SEA @ PHI', 'Saquon Barkley 30+ rushing yards (Yes)'): _r([
        '30+ in 7 of 11 games, with 100 and 43 in the last two.',
        'Against it: under 10 in four games on 2–5 carries, and he splits the work with Will Shipley (10 carries to Barkley’s 5 in Week 12).'],
        [ESPN_F, NFLV15, SNAP15], 'Pass', '30+ in only 7 of 11 games; his carries swing with Shipley’s.'),
    ('CHI @ BUF', 'Kalif Raymond under 5 receptions (No)'): _r([
        'Under 5 in 10 of 13 games and in each of the last ten (4 or fewer); Buffalo forecast 29°F with gusts to 29 mph.',
        'Against it: 8, 5 and 6 catches in Weeks 1–3; 7 targets in two of the last six; Colston Loveland is out and Cole Kmet is on IR.'], [ESPN_F, NFLV15, WX_F]),
    ('CHI @ BUF', "D'Andre Swift under 30 receiving yards (No)"): _r([
        'Under 30 in 9 of 12 games, and 0 in his last game (Week 13); he missed Week 14 and is not on this week’s report.',
        'Against it: 54, 30 and 97 yards in three games, the 97 on 7 catches in Week 12.'], [ESPN_F, NFLV15, SNAP15]),
    ('CHI @ BUF', 'Dalton Kincaid under 60 receiving yards (No)'): _r([
        'Under 60 in 9 of 12 games and in each of the last six (38, 28, 58, 13, 41, 38); wind gusts near 29 mph in Buffalo.',
        'Against it: 130, 95 and 86 in three games; backup tight end Keleki Latu is out, which may add snaps.'], [ESPN_F, NFLV15, WX_F]),
    ('CHI @ BUF', 'Rome Odunze under 90 receiving yards (No)'): _r([
        'Under 90 in 11 of 13 games, including 63 last week; cold and wind in Buffalo.',
        'Against it: 94 and 129 (two weeks ago); with Loveland out he could see more targets.'], [ESPN_F, NFLV15, WX_F]),
    ('CHI @ BUF', 'Zavion Thomas under 20 receiving yards (No)'): _r([
        'Under 20 in 9 of the 12 games he played, including no catch on 28% of the snaps last week.',
        'Against it: 56 and 39 in two of his last four games; with Loveland out, Chicago may use more three-receiver sets.'], [ESPN_F, NFLV15, SNAP15]),
})
RESEARCH.update({
    ('SEA @ PHI', 'Joe Milton III under 30 rushing yards (No)'): _r([
        'Under 30 in 4 of his 5 starts (7, 15, −4, 12 in the last four), on 2–5 carries.',
        'Against it: 64 on 9 carries in his first start (Week 9); he is a mobile quarterback and Philadelphia is without two pass catchers.'], [ESPN_F, NFLV15, SNAP15]),
    ('SEA @ PHI', 'Cooper Kupp under 3 receptions (No)'): _r([
        'Under 3 in 9 of 13 games, and one catch in each of the last two on 37–47% of the snaps.',
        'Against it: 4, 5, 3 and 4 catches in four games, the last in Week 12.'], [ESPN_F, NFLV15, SNAP15]),
    ('SEA @ PHI', 'Rashid Shaheed under 3 receptions (No)'): _r([
        'Under 3 in 9 of 11 games, with 2 or fewer in each of the last five.',
        'Against it: 3 and 5 catches in Weeks 2 and 6.'], [ESPN_F, NFLV15]),
})

# ---- Saturday game day for SEA @ PHI and CHI @ BUF, and the Sunday games on Friday's final designations (Sat Dec 19, ~7:30 AM CT, the
# scheduled Saturday refresh): Kalshi at 7:01 AM CT, ESPN injuries at 7:02 AM CT (Friday's final designations for Sunday: JAX Trevor
# Lawrence out; DET Sione Vaki and Isiah Pacheco out, Jahmyr Gibbs cleared; TB Bucky Irving out; NYG Darnell Mooney out; CLE Quinshon
# Judkins out, Denzel Boston questionable; IND Drew Ogletree and Will Mallory out; WSH Dyami Brown out; CAR Feleipe Franks out, Darren
# Waller doubtful; GB Tucker Kraft out; MIN T.J. Hockenson questionable), forecast at 7:03 AM CT (Green Bay 36°F, 43% chance of snow,
# gusts to 31 mph). Logs through Week 14. Monday's NE @ KC waits for Saturday's final designations.
ESPN_S = {'t': 'ESPN NFL injuries, Sat Dec 19 7:02 AM CT', 'u': INJ_URL}
WX_S = {'t': 'Open-Meteo kickoff forecast, Sat Dec 19, 7:03 AM CT', 'u': 'https://open-meteo.com/'}
S_ = [ESPN_S, NFLV15, SNAP15]
def _k(game, line, f, a, src=None): RESEARCH[(game, line)] = _r([f, 'Against it: ' + a], src or S_)
def _x(game, line, f, a, why, src=None): RESEARCH[(game, line)] = _r([f, 'Against it: ' + a], src or S_, 'Pass', why)
# Saturday, game day
_k('SEA @ PHI', 'Eli Stowers under 25 receiving yards (No)', 'Under 25 in 4 of his 5 games with a catch, and 17 and 0 in Weeks 13–14 with Dallas Goedert out, on 23% and 37% of the snaps.',
   '53 yards in Week 8; Goedert is out again, so he and Zach Ertz share the tight end snaps.')
_k('SEA @ PHI', 'Elijah Moore under 25 receiving yards (No)', 'Under 25 in 4 of his 5 games with a catch, on 11–39% of the snaps.',
   '57 in Week 12; with Darius Cooper (knee) out, he may play more snaps than usual.')
_k('SEA @ PHI', 'Jaxon Smith-Njigba under 9 receptions (No)', 'Under 9 in 9 of 13 games and in each of the last six (6, 7, 8, 7, 2, 7); Seattle is an 11.6-point favorite, which can keep the ball on the ground late.',
   '9+ four times (9, 10, 12, 9), all before Week 8.')
_x('SEA @ PHI', 'Makai Lemon under 5 receptions (No)', 'Under 5 in 8 of 13 games, on 83–94% of the snaps.',
   '5+ in five games, four of them in the last eight (7, 6, 6, 5); Darius Cooper and Dallas Goedert are both out.', 'Under 5 in only 8 of 13 games, and two of Philadelphia’s pass catchers are out.')
_x('SEA @ PHI', 'Emanuel Wilson under 10 receiving yards (No)', 'Under 10 in 5 of 9 games, with 0 last week.',
   '39, 11 and 15 in Weeks 4, 5 and 7, when Zach Charbonnet was not playing; Charbonnet is questionable.', 'Under 10 in only 5 of 9 games, and his role grows if Charbonnet sits.')
_k('CHI @ BUF', 'Tyrell Shavers under 20 receiving yards (No)', 'Under 20 in all four of his games (0, 0, 10, 10), on 28–62% of the snaps; Buffalo forecast 31°F with gusts to 25 mph.',
   'a small sample; Joshua Palmer is on IR and Keleki Latu is out, so his snaps can rise.', [ESPN_S, NFLV15, SNAP15, WX_S])
_x('CHI @ BUF', 'Kalif Raymond 15+ receiving yards (Yes)', '15+ in 7 of 13 games, with 55 last week.',
   'under 15 in six games, three of them in the last six (14, 14, 8); cold and gusty in Buffalo.', '15+ in only 7 of 13 games.', [ESPN_S, NFLV15, WX_S])
# Sunday, on Friday's final designations
_k('CIN @ CAR', 'Tommy Tremble 3+ receptions (Yes)', 'Feleipe Franks is out and Darren Waller doubtful; with Waller out in Week 14, Tremble caught 5 on 91% of the snaps, and he has 4 or 5 in four of the last six.',
   'one catch in five games, all with Waller playing; 3+ in only 8 of 13 overall.')
_x('CIN @ CAR', "Ja'Marr Chase 6+ receptions (Yes)", '6+ in 8 of 13 games, with 10, 11, 12 and 7 in four of the last six; the 56.1 total is the week’s highest.',
   '1 catch in Week 12, and 2–5 in four other games.', '6+ in only 8 of 13 games, well under the 74¢ price.')
_k('CIN @ CAR', 'Tetairoa McMillan under 90 receiving yards (No)', 'Under 90 in 10 of 13 games, and in five of the last six (56, 35, 71, 77, 71).',
   '101, 192 and 94 in three games; Xavier Legette is on IR, and the 56.1 total is the week’s highest.')
_k('CIN @ CAR', 'Chuba Hubbard 60+ rushing yards (Yes)', '60+ in 9 of 13 games and in five of the last six (79, 92, 120, 198, 174), on 76–90% of the snaps.',
   '33, 49, 51 and 53 in four games; Carolina is a 3.2-point underdog.')
_x('CIN @ CAR', 'Jonathon Brooks under 15 receiving yards (No)', 'Under 15 in 2 of his 4 games (−5 and 4).',
   '48 and 34 in the other two, including last week.', 'Under 15 in only 2 of 4 games, and 34 last week.')
_x('MIA @ GB', 'Caleb Douglas under 70 receiving yards (No)', 'Under 70 in 5 of 10 games; Green Bay forecast 36°F with a 43% chance of snow and gusts to 31 mph.',
   '70 or more in five games (94, 70, 70, 71, 70); Miami is a 13.8-point underdog and will be throwing.', 'Under 70 in only 5 of 10 games, four of the misses at 70–71.', [ESPN_S, NFLV15, WX_S])
_k('MIA @ GB', 'Greg Dulcich 2+ receptions (Yes)', '2+ in 11 of 12 games, on 56–68% of the snaps; as a 13.8-point underdog Miami will be throwing.',
   '0 in Week 10, and exactly 2 in three of the last six; snow and gusts to 31 mph in Green Bay.', [ESPN_S, NFLV15, SNAP15, WX_S])
_x('MIA @ GB', 'Jonnu Smith under 3 receptions (No)', 'Under 3 in all five games with a catch, and 0 on 59% of the snaps last week.',
   'Tucker Kraft (knee) is out, which makes him the lead tight end; he played 12–36% of the snaps before last week.', 'With Kraft out his role changes, and his log comes from a much smaller one.')
_k('MIA @ GB', 'Josh Jacobs under 30 receiving yards (No)', 'Under 30 in 4 of his 5 games (13, 0, 8, 15); Green Bay is a 13.8-point favorite in snow and wind, which favors handoffs over throws to him.',
   '55 in Week 7.', [ESPN_S, NFLV15, WX_S])
_k('MIA @ GB', 'Christian Watson 4+ receptions (Yes)', '4+ in 10 of 13 games and in five of the last six (8, 7, 4, 4, 6), on 57–87% of the snaps.',
   'snow and gusts to 31 mph, and as a 13.8-point favorite Green Bay may run late; 3 catches in three games.', [ESPN_S, NFLV15, SNAP15, WX_S])
_x('JAX @ HOU', 'Marvin Harrison Jr. 2+ receptions (Yes)', '2+ in 6 of 10 games, with 4, 4 and 5 in the last three.',
   '1 or 0 in four games, on 46–77% of the snaps.', '2+ in only 6 of 10 games.')
_x('JAX @ HOU', 'Nico Collins 4+ receptions (Yes)', '4+ in 7 of 11 games.',
   '3 catches in two of the last six, and 2 in Week 7.', '4+ in only 7 of 11 games.')
_k('JAX @ HOU', 'Tank Dell under 50 receiving yards (No)', 'Under 50 in 5 of 7 games, on 34–47% of the snaps; Jacksonville is without Trevor Lawrence (concussion), so Houston can lean on the run.',
   '105 and 64 in Weeks 9 and 12.')
_x('JAX @ HOU', 'Kayshon Boutte under 25 receiving yards (No)', 'Under 25 in 4 of 10 games.',
   '25+ in six games, and he has not played since Week 11.', 'Under 25 in only 4 of 10 games; his role on his return is unclear.')
_x('JAX @ HOU', 'C.J. Stroud under 20 rushing yards (No)', 'Under 20 in 8 of 13 games, with 3 and 11 in the last two.',
   '20 or more in five games, four in a row in Weeks 9–12 (20, 20, 27, 27).', 'Under 20 in only 8 of 13 games.')
_k('CLE @ NYG', 'Malik Nabers 40+ receiving yards (Yes)', '40+ in 10 of 13 games and in five of the last six (43, 44, 55, 77, 66); Darnell Mooney (knee) is out.',
   '1, 26 and 27 in three games; Jaxson Dart is on IR, so a backup is throwing.')
_k('CLE @ NYG', 'Dylan Sampson 15+ receiving yards (Yes)', '15+ in 6 of 8 games, with 56 last week; Quinshon Judkins (concussion) is out, which leaves more of the backfield to him.',
   '6 in Week 13 and 0 in Week 1, on 32–58% of the snaps.')
_x('CLE @ NYG', 'Xavier Gipson under 15 receiving yards (No)', 'Under 15 in 3 of his 4 games with a catch.',
   '20 yards on 20% of the snaps last week, and Darnell Mooney (knee) is out, which should give him more snaps.', 'His role grows with Mooney out, and his log comes from 1–20% of the snaps.')
_k('CLE @ NYG', 'Cam Skattebo under 15 receiving yards (No)', 'Under 15 in 7 of 10 games and in five of the last six (12, −3, 14, 10, 7).',
   '19, 40 and 44 in three games.')
_k('CLE @ NYG', 'KC Concepcion Jr. under 6 receptions (No)', 'Under 6 in 10 of 13 games, and in five of the last six (3, 4, 3, 5, 3).',
   '9 catches last week and 8 in Week 7; Denzel Boston (concussion/quadriceps) is questionable, and his absence would send more targets his way.')
_k('BAL @ PIT', 'Jaylen Warren 40+ rushing yards (Yes)', '40+ in 11 of 13 games, and in each of the last three (46, 63, 42); Travis Homer is on IR.',
   '15 and 28 in Weeks 10–11; Baltimore allows 3.57 yards a carry (5th fewest).')
_k('BAL @ PIT', 'Mark Andrews under 30 receiving yards (No)', 'Under 30 in 10 of 13 games and in five of the last six (14, 19, 14, 20, 19).',
   '82 in Week 10 and 49 in each of Weeks 1–2; Devontez Walker (knee) is out.')
_k('BAL @ PIT', 'Rashod Bateman under 3 receptions (No)', 'Under 3 in 9 of 12 games and in five of his last six; he returns after missing Weeks 13–14.',
   '7 and 5 catches in Weeks 2 and 5; Devontez Walker (knee) is out.')
_k('BAL @ PIT', 'Rico Dowdle under 60 rush + rec yards (No)', 'Under 60 in 8 of 10 games, on 11–46% of the snaps; Baltimore allows 3.57 yards a carry (5th fewest).',
   '86 and 74 in Weeks 7 and 12; Travis Homer is on IR, which can add touches.')
_k('BAL @ PIT', 'Pat Freiermuth under 40 receiving yards (No)', 'Under 40 in 10 of 13 games.',
   '52 last week on 79% of the snaps, and 44 and 46 in two others.')
_k('NO @ TB', 'Jordyn Tyson under 50 receiving yards (No)', 'Under 50 in 5 of 6 games (30, 6, 38, 38, 26), with Spencer Rattler starting for the injured Tyler Shough.',
   '80 in Week 10; Barion Brown (knee) is out.')
_k('NO @ TB', 'Baker Mayfield under 25 rushing yards (No)', 'Under 25 in 7 of 10 games, with 20, 20 and 0 in the last three.',
   '36, 30 and 29 in three games; Bucky Irving (ankle) is out.')
_k('NO @ TB', 'Devaughn Vele 15+ receiving yards (Yes)', '15+ in 12 of 13 games, on 86–93% of the snaps; Barion Brown (knee) is out.',
   '14 in Week 10 and 17 in Week 9; Spencer Rattler is starting.')
_k('NO @ TB', 'Spencer Rattler 10+ rushing yards (Yes)', '25 and 18 in his two starts (Weeks 13–14), with Tyler Shough (shoulder) still out.',
   'only two starts, and 0 in Week 12 on 10% of the snaps.')
_k('NO @ TB', 'Cade Otton under 5 receptions (No)', 'Under 5 in 9 of 12 games, on 83–97% of the snaps.',
   '9 catches last week and 5 in two others; with Bucky Irving out, more short throws can go to him.')
_k('IND @ TEN', 'Daniel Bellinger under 20 receiving yards (No)', 'Under 20 in 11 of 13 games and in four of the last five (6, 5, −1, 3).',
   '36 and 23 in Weeks 8 and 13.')
_x('IND @ TEN', 'Jonathan Taylor under 130 rush + rec yards (No)', 'Under 130 in 9 of 13 games.',
   '179 and 135 in two of his last three, and 132 and 151 earlier.', 'Under 130 in only 9 of 13 games, and over it in two of the last three.')
_x('IND @ TEN', 'Laquon Treadwell 15+ receiving yards (Yes)', '15+ in 9 of 13 games, with 56 last week.',
   '0 in three games, two of them in the last six, and 12 in Week 12.', '15+ in 9 of 13, and missed three of the last six.')
_k('IND @ TEN', 'Tony Pollard under 30 receiving yards (No)', 'Under 30 in 12 of 13 games, on 80–96% of the snaps.',
   '66 in Week 10; the game is about even, with a 48.1 total.')
_x('IND @ TEN', 'Tyler Warren 25+ receiving yards (Yes)', '25+ in 6 of 11 games; Drew Ogletree and Will Mallory are both out, which leaves more of the tight end work to him.',
   'under 25 in five games, including 1 and 22 in Weeks 10–11.', '25+ in only 6 of 11 games.')
_k('ATL @ WSH', 'Bijan Robinson 60+ rushing yards (Yes)', '60+ in 11 of 13 games, on 71–86% of the snaps.',
   '18 and 31 in the last two weeks; Washington is a 5.6-point favorite, and a deficit can cut his carries.')
_k('ATL @ WSH', 'Austin Ekeler under 30 rushing yards (No)', 'Under 30 in 7 of 10 games, on 26–36% of the snaps.',
   '36, 41 and 30 in three games; Washington is a 5.6-point favorite, and a lead adds late carries.')
_x('ATL @ WSH', 'Jayden Daniels under 40 rushing yards (No)', 'Under 40 in 7 of 11 games.',
   '75 last week, and 55, 69 and 103 in three others.', 'Under 40 in only 7 of 11 games, and 75 last week.')
_x('ATL @ WSH', 'Chig Okonkwo 25+ receiving yards (Yes)', '25+ in 6 of 11 games; Dyami Brown (knee) is out and Antonio Williams questionable.',
   '12 in each of the last two weeks.', '25+ in only 6 of 11 games, and 12 in each of the last two.')
_k('ATL @ WSH', 'Kyle Pitts Sr. under 50 receiving yards (No)', 'Under 50 in 11 of 13 games and in five of the last six.',
   '60 and 50 in Weeks 6 and 10.')
_k('NYJ @ ARI', 'Breece Hall 10+ receiving yards (Yes)', '10+ in 7 of 8 games.',
   '0 in Week 12 on 35% of the snaps; he shares the backfield with Braelon Allen.')
_k('NYJ @ ARI', 'Mason Taylor 2+ receptions (Yes)', '2+ in 9 of 10 games, on 65–83% of the snaps.',
   '1 catch in Week 9.')
_k('NYJ @ ARI', 'Braelon Allen 40+ rushing yards (Yes)', '40+ in 10 of 13 games and in five of the last six (147, 40, 75, 54, 62); the Jets are 5.1-point favorites.',
   '33 in Week 9, and 7 and 14 early in the season.')
_x('NYJ @ ARI', 'Kenyon Sadiq under 3 receptions (No)', 'Under 3 in 9 of 13 games.',
   '3+ in four games, two of them in the last six (4 and 3), on 41–58% of the snaps.', 'Under 3 in only 9 of 13 games.')
_x('NYJ @ ARI', 'Adonai Mitchell under 60 receiving yards (No)', 'Under 60 in 5 of 9 games.',
   '142, 65, 63 and 60 in four games.', 'Under 60 in only 5 of 9 games.')
_k('DAL @ LAR', 'Kyren Williams under 4 receptions (No)', 'Under 4 in 9 of 13 games and in five of the last six (1, 3, 2, 1, 0).',
   '6, 10 and 6 in Weeks 3–5 and 4 in Week 12; Davante Adams (hamstring) and Puka Nacua (IR) are out.')
_k('DAL @ LAR', 'Max Klare under 2 receptions (No)', 'One catch in Weeks 13 and 14 and none in Weeks 10 and 12, on 5–55% of the snaps.',
   'a small sample, and the Rams are short of receivers.')
_k('DAL @ LAR', 'George Pickens under 90 receiving yards (No)', 'Under 90 in 9 of 12 games.',
   '130, 145 and 102 in three games; the 51.7 total is the week’s third highest, and Jake Ferguson is questionable.')
_x('DAL @ LAR', 'Javonte Williams under 20 receiving yards (No)', 'Under 20 in 7 of 13 games.',
   '20–24 in three of his last six.', 'Under 20 in only 7 of 13 games, and 20+ in three of the last six.')
_k('DAL @ LAR', 'CJ Daniels under 25 receiving yards (No)', 'Under 25 in all three games with a catch (22, 0, 20), on 19–61% of the snaps.',
   'with Davante Adams and Puka Nacua out he may run more routes, and 22 and 20 left little room.')
_k('DEN @ LV', 'Mike Washington Jr. 15+ rushing yards (Yes)', '15+ in 10 of 13 games and in five of the last six (83, 23, 42, 19, 58).',
   '−3 in Week 9, on 21–33% of the snaps; Denver averages 6.70 defenders in the box on runs (9th most).')
_k('DEN @ LV', 'Fernando Mendoza under 30 rushing yards (No)', 'Under 30 in all five of his games (3, 22, 22, 10, 19).',
   'Las Vegas is a 6.8-point underdog, and a quarterback under pressure can scramble more.')
_k('DEN @ LV', 'Jaylen Waddle 3+ receptions (Yes)', '3+ in 9 of 13 games and in five of the last six (3, 3, 5, 5, 4).',
   '1 catch in Week 9 and 1–2 in three early games, on 43–68% of the snaps.')
_x('DEN @ LV', 'Ashton Jeanty under 100 rush + rec yards (No)', 'Under 100 in 9 of 13 games.',
   '169 and 108 in Weeks 11–12, and 147 and 126 earlier.', 'Under 100 in only 9 of 13 games.')
_k('DEN @ LV', 'Pat Bryant 3+ receptions (Yes)', '3+ in 7 of 9 games and in each of the last six (3, 4, 3, 4, 8, 4), on 55–78% of the snaps.',
   '0 and 2 in Weeks 2–3.')
_k('DET @ MIN', 'Aaron Jones Sr. under 50 rushing yards (No)', 'Under 50 in five of the last six (16, 47, 30, 40, 34), on 39–51% of the snaps.',
   '58–113 in four games early in the season, when he was the lead back, and 56 in Week 13; under 50 in only 8 of 13 overall.')
_x('DET @ MIN', 'Jahmyr Gibbs under 40 receiving yards (No)', 'Under 40 in 6 of 12 games.',
   '99, 47 and 91 in three of the last four, and Sione Vaki and Isiah Pacheco are out.', 'Under 40 in only 6 of 12 games, and his load grows with two backs out.')
_x('DET @ MIN', 'Cody White under 15 receiving yards (No)', 'Under 15 in 7 of 11 games, and 0 in each of the last three.',
   '22–44 in four games; T.J. Hockenson is questionable and two other tight ends are on IR, which can mean more three-receiver sets.', 'Under 15 in only 7 of 11 games, and his snaps can grow.')
_k('DET @ MIN', 'Amon-Ra St. Brown under 100 receiving yards (No)', 'Under 100 in 10 of 13 games, on 79–86% of the snaps.',
   '142, 153 and 146 in three games, and 98 and 92 in two of the last six.')
_x('DET @ MIN', 'Jameson Williams 3+ receptions (Yes)', '3+ in 9 of 13 games.',
   '1 catch in two of the last six.', '3+ in only 9 of 13, and one catch twice in the last six.')
# Saturday Dec 19, second round: the lines that moved up once the passes above came off
_k('SEA @ PHI', 'Makai Lemon 15+ receiving yards (Yes)', '15+ in 10 of 13 games and in five of the last six (57, 61, 51, 21, 47), on 83–94% of the snaps; Darius Cooper and Dallas Goedert are out.',
   'Seattle allows the fewest receiver yards in the league (101.2 a game), and he had 3 in Week 11.')
_k('CHI @ BUF', 'Kyle Monangai under 15 receiving yards (No)', 'Under 15 in 7 of 8 games, including 10 on 82% of the snaps in Week 14 with D’Andre Swift out; Swift is back.',
   '24 in Week 1, and 13 and 14 in two of the last three.')
_x('CIN @ CAR', "Ja'Marr Chase 70+ receiving yards (Yes)", '70+ in 8 of 13 games, with 155, 231, 172 and 80 in four of the last six; the 56.1 total is the week’s highest.',
   'under 70 in five games, including 31 and 15 in Weeks 11–12.', '70+ in only 8 of 13 games.')
_k('CIN @ CAR', 'Jack Endries under 20 receiving yards (No)', 'Under 20 in 5 of 7 games, with 4 and 14 in the last two, on 26–41% of the snaps.',
   '33 and 45 in Weeks 11–12; Carolina allows 52.8 tight end yards a game (15th most), and the total is 56.1.')
_k('JAX @ HOU', 'Nico Collins under 90 receiving yards (No)', 'Under 90 in 8 of 11 games; Jacksonville is without Trevor Lawrence (concussion), so Houston may not need to throw much.',
   '118, 94 and 102 in three games, two of them in the last six.')
_k('JAX @ HOU', 'Marvin Harrison Jr. 15+ receiving yards (Yes)', '15+ in 7 of 10 games and in each of the last four (20, 63, 48, 38); Jacksonville allows 168.4 receiver yards a game (4th most).',
   '0, 12 and 6 in three games, on 46–77% of the snaps.')
_k('JAX @ HOU', 'Woody Marks 25+ rushing yards (Yes)', '25+ in five of the last six (66, 70, 50, 45, 40), on 44–53% of the snaps; Houston is a 3.7-point favorite against a team without its starting quarterback.',
   '13 in Week 12, and 8, 15 and 22 early in the season; 25+ in 8 of 12 overall.')
_k('JAX @ HOU', 'Bhayshul Tuten under 3 receptions (No)', 'Under 3 in 8 of 11 games, with 0 last week.',
   '3 or 4 catches in three games, two of them in Weeks 10–11; a backup quarterback can lean on short throws to the backs.')
_k('CLE @ NYG', 'Harold Fannin Jr. under 70 receiving yards (No)', 'Under 70 in 10 of 13 games and in each of the last four (52, 61, 45 and 42).',
   '154 and 91 twice in Weeks 7–10, on 82–87% of the snaps; Denzel Boston is questionable.')
_x('IND @ TEN', 'Laquon Treadwell 2+ receptions (Yes)', '2+ in 7 of 13 games, with 5 last week.',
   '0 or 1 catch in six games, five of them in the last seven.', '2+ in only 7 of 13 games.')
_k('IND @ TEN', 'Elic Ayomanor under 4 receptions (No)', 'Under 4 in 11 of 13 games.',
   '5 in Week 10 and 4 last week, on 79% of the snaps.')
_k('ATL @ WSH', 'Jacory Croskey-Merritt under 80 rushing yards (No)', 'Under 80 in 7 of 9 games, on 41–57% of the snaps; Austin Ekeler shares the carries.',
   '130 last week and 82 in Week 5; Washington is a 5.6-point favorite.')
_k('ATL @ WSH', 'Jahan Dotson under 3 receptions (No)', 'Under 3 in 9 of 11 games and in four of the last six (1, 2, 2, 1).',
   '3 catches in Weeks 6 and 10, on 72–93% of the snaps.')
_x('NYJ @ ARI', 'Garrett Wilson under 80 receiving yards (No)', 'Under 80 in 7 of 12 games.',
   '83–107 in five games, three of them in the last six.', 'Under 80 in only 7 of 12 games.')
_k('NYJ @ ARI', 'Harrison Wallace III 25+ receiving yards (Yes)', '25+ in 3 of his 4 games (57, 29, 114), on 33–73% of the snaps.',
   'a small sample; 9 in Week 10 on 14% of the snaps; the Jets allow 120.1 receiver yards a game (3rd fewest), and Carson Beck (back) is questionable.')
_x('DAL @ LAR', 'Javonte Williams under 100 rush + rec yards (No)', 'Under 100 in 9 of 13 games.',
   '124 and 123 in two of the last six, and 103 and 155 earlier.', 'Under 100 in only 9 of 13 games, and over it twice in the last six.')
_k('DEN @ LV', 'Ashton Jeanty under 60 rushing yards (No)', 'Under 60 in 11 of 13 games and in five of the last six (9, 25, 18, 42, 54).',
   '102 in Week 1 and 79 in Week 11; Denver allows 4.27 yards a carry (12th most).')
_k('DET @ MIN', 'Jameson Williams 30+ receiving yards (Yes)', '30+ in 12 of 13 games, with 132 last week, on 72–93% of the snaps.',
   '28 in Week 13 and 31 in Week 9, close calls.')
_k('DET @ MIN', 'Jordan Addison under 5 receptions (No)', 'Under 5 in 8 of 9 games and in each of the last six (4, 2, 3, 2, 4, 4).',
   '5 in Week 3; T.J. Hockenson is questionable and two tight ends are on IR, which can send more throws to the receivers.')
_k('DET @ MIN', 'Sam LaPorta 3+ receptions (Yes)', '3+ in 11 of 13 games, on 82–94% of the snaps.',
   '1 catch in Weeks 7 and 10, and exactly 3 in three of the last six.')
# Saturday Dec 19, third round
_x('CIN @ CAR', 'Andrei Iosivas under 20 receiving yards (No)', 'Under 20 in 2 of his 4 games with a catch (12 and 7).',
   '51 and 45 in Weeks 12–13, on 61–88% of the snaps.', 'Under 20 in only 2 of 4 games, and 45+ in two of the last three.')
_x('NYJ @ ARI', 'Trey McBride under 9 receptions (No)', 'Under 9 in 8 of 13 games, with 6 and 3 in his last two.',
   '9 or 10 catches in five games, on 80–94% of the snaps.', 'Under 9 in only 8 of 13 games.')
_k('DAL @ LAR', 'CeeDee Lamb 6+ receptions (Yes)', '6+ in 9 of 13 games and in five of the last six (7, 10, 7, 11, 7); Jake Ferguson is questionable.',
   'the Rams allow 9.5 receiver catches a game (3rd fewest); 5 in Week 13, and 2 and 5 in two others.')
