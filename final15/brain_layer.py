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
