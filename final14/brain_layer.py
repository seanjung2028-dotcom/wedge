"""The research method layered on the v6 card: QB eligibility, research checks per exact line, the evidence chain,
alternatives, objections and card-level interaction. Used by final14/build.py (Week 14). The checks come from Independent Sports
Research v1 (brain/isr.py) on every game through Week 14, and the hand research below follows that method's workflow, game first."""
import json, math, sys
import numpy as np, pandas as pd
W = '/home/claude/wedger/'
sys.path.insert(0, W + 'brain'); import isr as gates
INJ_URL = 'https://www.espn.com/nfl/injuries'
# ---- quarterbacks, Week 14 (nflverse starts through Week 13; ESPN injury report Tue Dec 8, 7:26 AM CT). A backup
# starter does not take a game off the board: it is a research factor (BACKUP below; brain/rules.py qb_hold).
QB = {
    'MIN @ NE': (True, 'Kirk Cousins has started Minnesota’s last four games. Drake Maye (lower leg) is out, so Tommy DeVito starts for New England for a third straight game (ESPN, Wed Dec 9).'),
    'TB @ BAL': (True, 'Baker Mayfield (TB) starts; Jacoby Brissett has started Baltimore’s last three games with Lamar Jackson (thumb) on injured reserve.'),
    'NO @ CAR': (True, 'Tyler Shough (shoulder) is out, so Spencer Rattler starts for New Orleans again; Bryce Young (CAR) starts.'),
    'KC @ CIN': (True, 'Patrick Mahomes (KC) and Joe Burrow (CIN) start; neither carries a designation (ESPN, Tue Dec 8).'),
    'ATL @ CLE': (True, 'Kevin Stefanski ruled Michael Penix Jr. (shoulder) out, so Andy Dalton starts for Atlanta; Shedeur Sanders starts for Cleveland (Deshaun Watson is on injured reserve).'),
    'TEN @ DET': (True, 'Cam Ward (TEN) and Jared Goff (DET) start; neither carries a designation (ESPN, Tue Dec 8).'),
    'CHI @ MIA': (True, 'Caleb Williams (finger) is questionable after a mallet-finger injury in Week 13; Kyle McCord starts for Miami (Malik Willis is on injured reserve, with a return window possible).'),
    'DEN @ NYJ': (True, 'Bo Nix (DEN) and Geno Smith (NYJ) start; neither carries a designation (ESPN, Tue Dec 8).'),
    'IND @ PHI': (True, 'Indiana’s starter is not settled: Anthony Richardson started its last game. Joe Milton III starts for Philadelphia (Jalen Hurts is on injured reserve).'),
    'HOU @ WSH': (True, 'C.J. Stroud (HOU) starts. Jayden Daniels (ankle) is questionable after leaving Week 13 on the first drive; Marcus Mariota finished that game.'),
    'LAC @ LV': (True, 'Justin Herbert (LAC) starts; Fernando Mendoza has started Las Vegas’ last three games.'),
    'NYG @ SEA': (True, 'J.J. McCarthy (NYG) and Sam Darnold (SEA) start; Drew Lock (elbow) is on injured reserve.'),
    'LAR @ SF': (True, 'Matthew Stafford (shoulder) is questionable; Brock Purdy (SF) starts.'),
    'BUF @ GB': (True, 'Josh Allen (BUF) and Jordan Love (GB) start; neither carries a designation (ESPN, Tue Dec 8).'),
    'PIT @ JAX': (True, 'Mason Rudolph has started Pittsburgh’s last two games; Trevor Lawrence (JAX) starts.'),
}
# a team starting a backup, and how many of its last 3 games he started (nflverse, most pass attempts). His team's receiving lines
# stay leans until he has started 2 of the last 3.
BACKUP = {'PHI': {'name': 'Joe Milton III', 'recent': 3}, 'MIA': {'name': 'Kyle McCord', 'recent': 3}, 'MIN': {'name': 'Kirk Cousins', 'recent': 3},
          'NE': {'name': 'Tommy DeVito', 'recent': 3}, 'CLE': {'name': 'Shedeur Sanders', 'recent': 1}, 'NO': {'name': 'Spencer Rattler', 'recent': 1},
          'PIT': {'name': 'Mason Rudolph', 'recent': 2}, 'ATL': {'name': 'Andy Dalton', 'recent': 1}, 'BAL': {'name': 'Jacoby Brissett', 'recent': 3},
          'SEA': {'name': 'Sam Darnold', 'recent': 2}}
OVERS_NOTE ='In testing, the model’s overs that passed these same checks broke even (36 picks, Weeks 7–9), while its unders won in each week.'
RATIO = 3   # preferred mix on the card: about one under for every three overs, for finals and for leans
CTX = None
def ctx():
    global CTX
    if CTX is None:
        st = pd.read_csv(W + 'dl19/stats_player_week_2026.csv', low_memory=False)
        pbp = pd.read_csv(W + 'dl19/play_by_play_2026.csv.gz', low_memory=False, usecols=['week', 'qtr', 'rusher_player_id', 'receiver_player_id', 'rushing_yards', 'receiving_yards'])
        games = pd.read_csv(W + 'dl19/games.csv')
        CTX = gates.Ctx(st, pbp, games, 14)   # every game before Week 14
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

# ==== Week 14 research (Independent Sports Research v1, game first) ========================================================
ESPN = {'t': 'ESPN NFL injuries, Sun Dec 13 6:56 AM CT (final designations, Saturday’s roster moves and Sunday-morning reports)', 'u': INJ_URL}
NFLV = {'t': 'nflverse player stats, 2026 Weeks 1–13', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/stats_player'}
SNAP = {'t': 'nflverse snap counts, 2026 Weeks 1–13', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/snap_counts'}
WX = {'t': 'Open-Meteo kickoff forecast, Sun Dec 13, 6:56 AM CT', 'u': 'https://open-meteo.com/'}
def _r(notes, src, decision=None, why=None):
    d = {'notes': notes, 'src': src}
    if decision: d['decision'] = decision; d['why'] = why
    return d
RESEARCH = {}          # (game, line) -> notes; a 'decision' of Pass takes the line off
RESEARCH_PLAYER = {}   # (game, player, side) -> notes for every rung of that side
RESEARCH_MARKET = {}   # lines the model doesn't price, at the market's own number, kept only on a research case
def _pp(game, player, side, why, notes, src):
    RESEARCH_PLAYER[(game, player, side)] = _r(notes, src, 'Pass', why)
# ---- Thursday, MIN @ NE (Tue Dec 8, ~7:30 AM CT; Wed Dec 9, 6:16 AM: Addison full and off the report, Douglas limited again, Van Ginkel out for the season;
# Thu Dec 10, 11:23 AM final designations: Douglas has none and plays; Minnesota's Isaiah Rodgers (CB) and Myles Price (WR) are out, Blake Cashman (LB) questionable;
# 36°F, wind 6 mph at kickoff). Kalshi has only this game's player ladders so far; the Sunday and Monday games have
# game lines only. Read: ESPN's injury report (Monday's estimated practice; final designations come Wednesday), nflverse logs and snap counts
# through Week 13, and the game's Kalshi lines (Minnesota by 5, total 39.6, 37°F and light wind at Gillette). New England is on its backup:
# Drake Maye (lower leg) is out and A.J. Brown (hamstring) is on injured reserve, so Tommy DeVito (22–25 attempts in each start) throws to
# Henry, Raridon, Hollins, Douglas and Stevenson. Minnesota: Jordan Addison (thumb) was limited and is questionable; Myles Price (groin) didn't practice.
RESEARCH.update({
    ('MIN @ NE', 'Hunter Henry 15+ receiving yards (Yes)'): _r([
        '15+ in each of his last eight games (22–71), including all three of DeVito’s starts (22, 38, 33), on 56–66% of the snaps.',
        'Against it: DeVito’s passing is thin (22–25 attempts) and Eli Raridon’s role is growing (61% of the snaps, 69 and 61 yards the last two weeks), so Henry saw only two targets last week. One catch can still clear 15.'], [ESPN, NFLV, SNAP]),
    ('MIN @ NE', 'Rhamondre Stevenson 10+ receiving yards (Yes)'): _r([
        'He is the lead back again: 74% and 84% of the snaps the last two weeks, with five targets in each (31 and 24 yards). Minnesota is a 5-point favorite, so New England may be throwing late.',
        'Against it: 10+ in 5 of his last 8; the misses (0, 8 and 1) came on light weeks, and Minnesota allows the fewest running-back catches of any defense here (3.2 a game).'], [ESPN, NFLV, SNAP]),
    ('MIN @ NE', 'DeMario Douglas 20+ receiving yards (Yes)'): _r([
        'He carries no injury designation for Thursday (ankle), so he plays.',
        'Healthy, he clears 20 in about half his games (76 last week on seven targets), but he had 4 and 18 in DeVito’s other two starts.'], [ESPN, NFLV]),
    ('MIN @ NE', 'T.J. Hockenson under 6 receptions (No)'): _r([
        'Under 6 in 9 of his 11 games, with 4–5 catches in five of his last six; Jefferson took 19 targets last week.',
        'Against it: he caught 6 in Week 11 and 13 in Week 4, and New England has allowed 10 catches to tight ends twice.'], [ESPN, NFLV]),
    ('MIN @ NE', 'Mack Hollins 15+ receiving yards (Yes)'): _r([
        '15+ in all eight of his games (18–87), and in each of DeVito’s three starts (48, 32, 42) on 69–92% of the snaps; with A.J. Brown on injured reserve he’s a starter.',
        'Against it: DeVito’s passing is thin (22–25 attempts), and Henry, Raridon, Douglas and Stevenson split what’s there.'], [ESPN, NFLV, SNAP]),
    ('MIN @ NE', 'Jordan Mason under 70 rushing yards (No)'): _r([
        'Under 70 in all eight of his games (20–68); he splits the work with Aaron Jones Sr. (14 and 11 carries last week), and his one close call was 68 on 15 carries in Week 7.',
        'Against it: Minnesota is favored by 5, so a lead could mean more late carries, and New England allows 93 running-back rushing yards a game, with 153 to Jahmyr Gibbs and 100 to Omarion Hampton.'], [ESPN, NFLV, SNAP]),
    ('MIN @ NE', 'Gavin Bartholomew under 2 receptions (No)'): _r([
        'With T.J. Hockenson active (no designation), he has one catch in each of those games (Weeks 4, 7, 11 and 13) on 12–27% of the snaps.',
        'Against it: his 5- and 3-catch games came when Hockenson was hurt early (Week 5) or out (Week 10); an early Hockenson injury flips this.'], [ESPN, NFLV, SNAP]),
    ('MIN @ NE', 'Eli Raridon under 30 receiving yards (No)'): _r([
        'Over 30 in four of his last six and in both of DeVito’s last two starts (69 and 61 on three targets each), on 61% of the snaps; his yards come on few catches, so one long one beats the under.',
        'Our Henry read already counts on Raridon’s role growing, so the card can’t also bet against it.'], [ESPN, NFLV, SNAP], 'Pass',
        'Research pass: over 30 in four of his last six, including 69 and 61 in DeVito’s last two starts on 61% of the snaps.'),
})

# ---- Saturday research pass (Sat Dec 12, ~5:30 AM CT) on the Sunday games: ESPN's final designations (Fri Dec 11), nflverse logs and snap
# counts through Week 13, the Kalshi lines (Sat Dec 12, 5:09 AM CT) and the kickoff forecast. Weather: rain likely in Seattle (80%) and
# Jacksonville (Monday), 25°F and dry in Green Bay, gusts in the mid-20s in Baltimore, Cleveland and Landover; two games are indoors.
# Backup quarterbacks start for Baltimore (Lamar Jackson, IR), New Orleans, Atlanta (Michael Penix Jr., IR), Philadelphia (Jalen Hurts, IR),
# Miami (Malik Willis, IR) and the Giants (Jaxson Dart, IR). Monday's PIT @ JAX stays an early draft until its final designations.
RESEARCH.update({
    # TB @ BAL (BAL by 2.6, total 43.4). Chris Godwin Jr. (shoulder) is questionable; Rashod Bateman (illness) is doubtful; Kenny Gainwell is on IR.
    ('TB @ BAL', 'Emeka Egbuka 25+ receiving yards (Yes)'): _r([
        '25+ in 7 of 10 games and in four of his last five (48, 38, 74, 57), on 5–9 targets; with Godwin questionable, more of the targets can come his way.',
        'Against it: 18 in Week 11, and gusts near 24 mph in Baltimore.'], [ESPN, NFLV, SNAP, WX]),
    ('TB @ BAL', 'Justice Hill under 30 receiving yards (No)'): _r([
        'Under 30 in 11 of 12 games (the one miss was 34 in Week 10), and 20–27 in each game since on 3–7 targets at 44–55% of the snaps.',
        'Against it: a backup quarterback can lean on check-downs to the back, and Bateman is doubtful.'], [ESPN, NFLV, SNAP]),
    ('TB @ BAL', 'Chris Godwin Jr. 10+ receiving yards (Yes)'): _r([
        '10+ in 11 of 12 games, 39 and 34 in his last two.',
        'Against it: he is questionable with a shoulder injury and his snaps fell to 52% last week; an early exit sinks even a 10-yard line.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: questionable with a shoulder injury after playing 52% of the snaps last week.'),
    ('TB @ BAL', 'Bucky Irving under 110 rushing yards (No)'): _r([
        'Under 110 in 9 of 12 games.',
        'Against it: 30 carries last week with Kenny Gainwell on injured reserve, and 170 and 144 in two of his last five.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 30 carries last week with Kenny Gainwell on injured reserve, and 144 and 170 in two of his last five.'),
    ('TB @ BAL', 'Derrick Henry under 80 rushing yards (No)'): _r([
        'Under 80 in 7 of 12 games.',
        'Against it: 94 and 83 in his last two games, on 13 and 20 carries, and with Lamar Jackson out Baltimore leans on the run.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 94 and 83 in his last two games, and with Lamar Jackson out Baltimore leans on the run.'),
    # NO @ CAR (CAR by 5.6, total 45.3). Spencer Rattler starts for New Orleans; Darren Waller (knee) is questionable; Xavier Legette is out.
    ('NO @ CAR', 'Jalen Coker 3+ receptions (Yes)'): _r([
        '4–7 targets a game lately at 74–95% of the snaps.',
        'Against it: 3+ in only 6 of 11 games, with 0 and 1 catches in two of his last four.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 3+ catches in only 6 of 11 games, with 0 and 1 in two of his last four.'),
    ('NO @ CAR', 'Tetairoa McMillan 4+ receptions (Yes)'): _r([
        '4+ in 10 of 12 games, and 4–6 in each of his last five on 6–10 targets at 83–88% of the snaps; Xavier Legette is out.',
        'Against it: 3 catches in Week 10, and Carolina, a 5.6-point favorite, may run late.'], [ESPN, NFLV, SNAP]),
    # TEN @ DET (indoors; DET by 10, total 53.6). Jahmyr Gibbs (ankle) is questionable; Chimere Dike is on IR.
    ('TEN @ DET', 'Tony Pollard under 90 rushing yards (No)'): _r([
        'Under 90 in 8 of 12 games, and Tennessee is a 10-point underdog.',
        'Against it: over 90 in three of his last five (117, 110, 105), with 37 carries last week.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: over 90 in three of his last five, with 37 carries last week.'),
    ('TEN @ DET', 'Daniel Bellinger under 20 receiving yards (No)'): _r([
        'Under 20 in 10 of 12 games, on 1–4 targets a game as the second tight end (42–56% of the snaps).',
        'Against it: 23 last week, and a trailing script means more throws.'], [ESPN, NFLV, SNAP]),
    ('TEN @ DET', 'Gunnar Helm under 4 receptions (No)'): _r([
        'Under 4 in 8 of 11 games, and 0–3 in each of his last three on 1–4 targets.',
        'Against it: his snaps rose to 94% last week, and as a 10-point underdog Tennessee should throw a lot.'], [ESPN, NFLV, SNAP]),
    ('TEN @ DET', 'Carnell Tate under 8 receptions (No)'): _r([
        'Under 8 in 8 of 10 games; 2, 8 and 6 in his last three.',
        'Against it: 9 targets in each of his last two, and a trailing script adds throws.'], [ESPN, NFLV, SNAP]),
    ('TEN @ DET', 'Amon-Ra St. Brown 60+ receiving yards (Yes)'): _r([
        '60+ in 9 of 12 games, and in four of his last five (86, 98, 146, 61) on 5–10 targets, indoors.',
        'Against it: 37 in Week 11, and a 10-point lead can slow Detroit’s passing late.'], [ESPN, NFLV, SNAP]),
    # CHI @ MIA (CHI by 15.5, total 40.6). Miami starts a backup with Malik Willis on IR; D'Andre Swift (knee) is questionable; Colston Loveland is out.
    ('CHI @ MIA', 'Kalif Raymond 10+ receiving yards (Yes)'): _r([
        '10+ in 8 of 12 games and in four of his last five (14, 32, 14, 20), with Colston Loveland out again.',
        'Against it: 8 last week as his snaps fell to 45%, and a big lead can mean fewer throws late.'], [ESPN, NFLV, SNAP]),
    ('CHI @ MIA', 'Rome Odunze 30+ receiving yards (Yes)'): _r([
        '30+ in all 12 games, including 87 and 129 in his last two.',
        'Against it: a 15-point favorite may run out the clock in the second half.'], [ESPN, NFLV, SNAP]),
    ('CHI @ MIA', 'D\'Andre Swift under 70 rushing yards (No)'): _r([
        'Under 70 in 9 of 12 games, and 31–69 in each of his last five on 9–13 carries at 46–49% of the snaps; he is questionable with a knee injury, which can only cut his work (the line is void if he sits).',
        'Against it: Chicago is a 15.5-point favorite and may run a lot.'], [ESPN, NFLV, SNAP]),
    ('CHI @ MIA', 'Kyle Monangai under 80 rushing yards (No)'): _r([
        'Under 80 in 5 of 7 games, and 15–55 in his last three at 36–38% of the snaps.',
        'Against it: if Swift (knee, questionable) sits, Monangai leads the backfield for a 15.5-point favorite; he had 146 on 30 carries the last time he did.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: if Swift (knee, questionable) sits, Monangai leads the backfield for a 15.5-point favorite, and he had 146 on 30 carries the last time he did.'),
    # DEN @ NYJ (DEN by 2.9, total 43.1). Omar Cooper Jr. practiced fully and has no designation.
    ('DEN @ NYJ', 'Braelon Allen under 15 receiving yards (No)'): _r([
        'Under 15 in 8 of 12 games, on 1–2 targets in each of his last four.',
        'Against it: 21 and 20 in two of his last four; one screen can beat this line.'], [ESPN, NFLV, SNAP]),
    ('DEN @ NYJ', 'Evan Engram 10+ receiving yards (Yes)'): _r([
        '74 in Week 11.',
        'Against it: 0 yards in each of his last two games on 2 and 0 targets, at 40% of the snaps last week.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 0 yards in each of his last two games, on 2 and 0 targets.'),
    ('DEN @ NYJ', 'Breece Hall under 25 receiving yards (No)'): _r([
        '0 and 14 in his last two games.',
        'Against it: under 25 in only 4 of his 7 games, with 26 and 67 in two of his last four.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 25 in only 4 of his 7 games, with 26 and 67 in two of his last four.'),
    ('DEN @ NYJ', 'Pat Bryant 20+ receiving yards (Yes)'): _r([
        '20+ in 7 of 8 games, including 115 last week on 8 targets, at 55–61% of the snaps.',
        'Against it: he is a part-time receiver, and gusts near 21 mph are forecast.'], [ESPN, NFLV, SNAP, WX]),
    # IND @ PHI (PHI by 2.8, total 42.2). Philadelphia starts a backup with Jalen Hurts on IR; Dallas Goedert (shoulder) is out; Alec Pierce is on IR.
    ('IND @ PHI', 'Makai Lemon 20+ receiving yards (Yes)'): _r([
        '20+ in 8 of 12 games, including 57, 61, 51 and 21 in four of his last five, at 83–94% of the snaps; Goedert is out.',
        'Against it: 3 in Week 11, and a backup quarterback.'], [ESPN, NFLV, SNAP]),
    ('IND @ PHI', 'Darius Cooper 15+ receiving yards (Yes)'): _r([
        '15+ in 8 of 12 games and in four of his last five (19, 25, 59, 30), with Goedert out.',
        'Against it: 14 in Week 12, and his snaps slipped to 72% last week.'], [ESPN, NFLV, SNAP]),
    ('IND @ PHI', 'DeVonta Smith 50+ receiving yards (Yes)'): _r([
        '50+ in 6 of 7 games, with 200 and 60 in his last two, on 8–14 targets.',
        'Against it: 41 in Week 11, with a backup quarterback.'], [ESPN, NFLV, SNAP]),
    ('IND @ PHI', 'Eli Stowers under 3 receptions (No)'): _r([
        'Under 3 in 2 of his 4 games at 23–35% of the snaps.',
        'Against it: Dallas Goedert is out, so Stowers moves up to the top tight end; he had 3 catches on 4 targets last week before the bigger role.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: Dallas Goedert is out, so Stowers becomes the top tight end; he had 3 catches last week in a smaller role.'),
    # HOU @ WSH (HOU by 3, total 45.3). Jayden Daniels practiced fully; Luke McCaffrey and Antonio Williams are out; Tank Dell (shoulder) is questionable.
    ('HOU @ WSH', 'Austin Ekeler under 25 rushing yards (No)'): _r([
        'His carries have fallen to 9, 7, 6 and 2 over his last four, at 31–36% of the snaps; 5 yards last week.',
        'Against it: 41 and 30 in Weeks 11 and 12, and over 25 in 5 of his 9 games.'], [ESPN, NFLV, SNAP]),
    ('HOU @ WSH', 'Woody Marks under 25 receiving yards (No)'): _r([
        'Under 25 in 8 of 11 games, and 4–15 in three of his last four on 1–7 targets.',
        'Against it: 35 in Week 12.'], [ESPN, NFLV, SNAP]),
    ('HOU @ WSH', 'Marvin Harrison Jr. under 4 receptions (No)'): _r([
        'Under 4 in 7 of 9 games.',
        'Against it: 4 catches in each of his last two on 4 and 6 targets, and Tank Dell (shoulder) is questionable.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 4 catches in each of his last two games, and Tank Dell (shoulder) is questionable.'),
    ('HOU @ WSH', 'Nico Collins 40+ receiving yards (Yes)'): _r([
        '40+ in 8 of 10 games, and 55–102 in four of his last five, at 83–91% of the snaps.',
        'Against it: 15 last week on 7 targets, and gusts near 26 mph.'], [ESPN, NFLV, SNAP, WX]),
    ('HOU @ WSH', 'Chig Okonkwo 25+ receiving yards (Yes)'): _r([
        '5–8 targets in each of his last four at 70–74% of the snaps, and Washington is without receivers Luke McCaffrey and Antonio Williams.',
        'Against it: 25+ in 6 of 10 games, with 12 last week.'], [ESPN, NFLV, SNAP]),
    # KC @ CIN (KC by 2.7, total 48.2). Tee Higgins has no designation; Tyquan Thornton and Jalen Royals are out.
    ('KC @ CIN', 'Emmett Johnson under 30 receiving yards (No)'): _r([
        'His snaps fell to 42% last week.',
        'Against it: over 30 in three of his last four (70, 38, 32).'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: over 30 receiving yards in three of his last four games.'),
    ('KC @ CIN', 'Kenneth Walker III under 30 receiving yards (No)'): _r([
        'Under 30 in 6 of 9 games.',
        'Against it: 41 and 40 in his last two games.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 41 and 40 receiving yards in his last two games.'),
    ('KC @ CIN', 'Chase Brown under 40 rushing yards (No)'): _r([
        '6, 27 and 26 in his last three on 4–12 carries, at 59–64% of the snaps.',
        'Against it: under 40 in only 6 of 12 games over the season, with 57 and 44 just before this run.'], [ESPN, NFLV, SNAP]),
    ('KC @ CIN', 'Rashee Rice 25+ receiving yards (Yes)'): _r([
        '25+ in 7 of 9 games, and 49–82 in four of his last five on 5–7 targets; Thornton and Royals are out.',
        'Against it: 19 in Week 12.'], [ESPN, NFLV, SNAP]),
    ('KC @ CIN', 'Josh Downs 30+ receiving yards (Yes)'): _r([
        '86 last week on 10 targets, and with Tyquan Thornton and Jalen Royals out his snaps (24–43%) should rise.',
        'Against it: 30+ in 8 of 13 games, with 24 and 13 in two of his last five.'], [ESPN, NFLV, SNAP]),
    # LAC @ LV (indoors; LV by 3.1, total 43.2). Kimani Vidal is out; Tre' Harris (back) didn't practice Friday; Brock Bowers (ankle) is questionable.
    ('LAC @ LV', 'Tre\' Harris 15+ receiving yards (Yes)'): _r([
        '15+ in 9 of 11 games.',
        'Against it: he didn’t practice Friday (back) and is questionable, and he had 6 and 9 in two of his last five.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: didn’t practice Friday (back) and is questionable.'),
    ('LAC @ LV', 'Omarion Hampton under 15 receiving yards (No)'): _r([
        'Under 15 in 9 of 12 games, with 0–4 in four of his last five on 0–2 targets.',
        'Against it: Kimani Vidal is out, which can give him more passing-down snaps, and he had 19 in Week 12.'], [ESPN, NFLV, SNAP]),
    ('LAC @ LV', 'Tre Tucker 2+ receptions (Yes)'): _r([
        '2+ in 9 of 12 games.',
        'Against it: 0 or 1 catch in three of his last five, even on 8–10 targets in two of those games.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 0 or 1 catch in three of his last five games.'),
    ('LAC @ LV', 'Ashton Jeanty under 60 rushing yards (No)'): _r([
        'Under 60 in 10 of 12 games, and 9–42 in four of his last five.',
        'Against it: 79 in Week 11 and 15 carries in Week 12.'], [ESPN, NFLV, SNAP]),
    ('LAC @ LV', 'Keaton Mitchell under 20 receiving yards (No)'): _r([
        'Under 20 in 9 of 11 games, and 0–6 in his last three on 1–4 targets.',
        'Against it: Kimani Vidal is out, so his snaps (39% last week) can rise, and he had 34 in Week 9.'], [ESPN, NFLV, SNAP]),
    # NYG @ SEA (SEA by 9.3, total 39.8; rain likely). The Giants start a backup with Jaxson Dart on IR; Cam Skattebo has no designation.
    ('NYG @ SEA', 'Jaxon Smith-Njigba 70+ receiving yards (Yes)'): _r([
        '70+ in 10 of 12 games, with 118, 171 and 138 in three of his last five on 8–10 targets.',
        'Against it: 32 last week on 3 targets at 62% of the snaps, rain is likely, and a 9-point lead can slow the passing late.'], [ESPN, NFLV, SNAP, WX]),
    ('NYG @ SEA', 'Cooper Kupp 10+ receiving yards (Yes)'): _r([
        '10+ in 11 of 12 games, including 12–38 in each of his last four.',
        'Against it: his snaps fell to 37% last week, on 1 target.'], [ESPN, NFLV, SNAP]),
    ('NYG @ SEA', 'Malachi Fields 15+ receiving yards (Yes)'): _r([
        '15+ in all 12 games, on 4–8 targets in each of his last four at 83–88% of the snaps.',
        'Against it: a backup quarterback, and rain in Seattle.'], [ESPN, NFLV, SNAP, WX]),
    # LAR @ SF (SF by 5.8, total 46.3). Matthew Stafford and Kyren Williams have no designation; Davante Adams is on IR; Deebo Samuel Sr. and Mike Evans are questionable.
    ('LAR @ SF', 'Christian McCaffrey under 70 rushing yards (No)'): _r([
        'Under 70 in 10 of 12 games, and 49–68 in four of his last five on 12–13 carries.',
        'Against it: 95 last week on 15 carries, and San Francisco is a 5.8-point favorite.'], [ESPN, NFLV, SNAP]),
    ('LAR @ SF', 'Brock Purdy under 25 rushing yards (No)'): _r([
        '0–21 in his last three games.',
        'Against it: under 25 in only 5 of his 11 games, with 40 in Week 9.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 25 rushing yards in only 5 of his 11 games.'),
    ('LAR @ SF', 'Max Klare under 20 receiving yards (No)'): _r([
        '16 on 2 targets in his first full game (Week 13, 55% of the snaps).',
        'Against it: one game of data, and with Davante Adams out more targets can reach the tight ends.'], [ESPN, NFLV, SNAP]),
    # BUF @ GB (Sunday night; BUF by 2.7, total 50.9; 25°F and dry). Josh Jacobs (finger/ankle) is questionable; Joshua Palmer is on IR.
    ('BUF @ GB', 'Tucker Kraft under 5 receptions (No)'): _r([
        'Under 5 in 8 of 12 games, and 1–3 in each of his last four on 2–5 targets.',
        'Against it: 6 in Week 8, and he plays 95%+ of the snaps.'], [ESPN, NFLV, SNAP]),
    ('BUF @ GB', 'Jordan Love under 10 rushing yards (No)'): _r([
        'Under 10 in 10 of 12 games, with one carry or none in each of his last four.',
        'Against it: 13 in Week 9; one scramble can do it.'], [ESPN, NFLV]),
    ('BUF @ GB', 'Matthew Golden under 7 receptions (No)'): _r([
        'Under 7 in 10 of 12 games, and 1–6 in his last three.',
        'Against it: 9–10 targets in three of his last four, and 7 and 10 catches in Weeks 8 and 9.'], [ESPN, NFLV, SNAP]),
    ('BUF @ GB', 'James Cook III under 15 receiving yards (No)'): _r([
        'Under 15 in 10 of 12 games, with 0–10 in each of his last five on 1–2 targets.',
        'Against it: one screen can beat this line.'], [ESPN, NFLV, SNAP]),
    ('BUF @ GB', 'Ty Johnson under 25 receiving yards (No)'): _r([
        '11 and 12 in his last two games at 28% of the snaps.',
        'Against it: under 25 in only 6 of 10 games, with 36 and 55 in two of his last five.'], [ESPN, NFLV, SNAP]),
    # second look after the passes above moved new lines onto the card
    ('TB @ BAL', 'Cade Otton 15+ receiving yards (Yes)'): _r([
        '15+ in 8 of 11 games, with 60 and 58 in his last two, at 83–97% of the snaps; with Godwin questionable, more of the targets can come to him.',
        'Against it: 8 in Week 11 and 0 in Week 7.'], [ESPN, NFLV, SNAP]),
    ('TEN @ DET', 'Tony Pollard under 5 receptions (No)'): _r([
        'Under 5 in 10 of 12 games, and 1 catch last week on 2 targets.',
        'Against it: 8 and 5 in two of his last four, and a 10-point underdog throws more.'], [ESPN, NFLV, SNAP]),
    ('HOU @ WSH', 'Jacory Croskey-Merritt under 60 rushing yards (No)'): _r([
        'Under 60 in 6 of 8 games, and 14–54 in his last three on 12–14 carries.',
        'Against it: his snaps rose to 56% last week while Austin Ekeler’s carries fell, and he had 82 in Week 5.'], [ESPN, NFLV, SNAP]),
    ('KC @ CIN', 'Travis Kelce 30+ receiving yards (Yes)'): _r([
        '30+ in 10 of 12 games, and 30–74 in four of his last five on 7 targets each, at 79–91% of the snaps.',
        'Against it: 14 last week.'], [ESPN, NFLV, SNAP]),
    ('KC @ CIN', 'Ja\'Marr Chase 60+ receiving yards (Yes)'): _r([
        '60+ in 8 of 12 games, including 155, 231 and 172 in three of his last five; 23 targets last week, and Tee Higgins is cleared to play.',
        'Against it: 31 and 15 in Weeks 11 and 12.'], [ESPN, NFLV, SNAP]),
})

# ---- Sunday 12:03 AM CT re-check (scheduled refresh): Kalshi at 12:02 AM CT moved a new set of lines onto the card; Saturday's roster
# moves (Isiah Pacheco, Tyrone Tracy Jr. and Tank Bigsby activated from IR, all questionable; Seth McGowan out) change no Sunday note.
# Monday's PIT @ JAX gets its pass on Saturday's final designations: Parker Washington is out, Jakobi Meyers has no designation, Rico Dowdle
# (concussion/illness) and Bhayshul Tuten (ankle) are questionable; rain is likely in Jacksonville (97%).
RESEARCH.update({
    ('TB @ BAL', 'Sean Tucker under 15 rushing yards (No)'): _r([
        'No carries in his last four games, at 0–11% of the snaps behind Bucky Irving.',
        'Against it: 52 in Week 7, and an injury to Irving changes his role (the line is void if he is inactive).'], [ESPN, NFLV, SNAP]),
    ('TEN @ DET', 'Tony Pollard under 30 receiving yards (No)'): _r([
        'Under 30 in 11 of 12 games, and 0–20 in four of his last five on 1–9 targets.',
        'Against it: 66 in Week 10, and a 10-point underdog throws more.'], [ESPN, NFLV, SNAP]),
    ('TEN @ DET', 'Carnell Tate under 110 receiving yards (No)'): _r([
        'Under 110 in 7 of 10 games.',
        'Against it: 141 and 187 in his last two, on 9 targets each.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 141 and 187 receiving yards in his last two games.'),
    ('TEN @ DET', 'Nicholas Singleton under 10 rushing yards (No)'): _r([
        'One carry in each of his last two games, at 4–6% of the snaps behind Tony Pollard.',
        'Against it: 10 in Week 2; one run can do it.'], [ESPN, NFLV, SNAP]),
    ('CHI @ MIA', 'Kyle Monangai under 90 rushing yards (No)'): _r([
        'Under 90 in 5 of 7 games, and 15–55 in his last three.',
        'Against it: if Swift (knee, questionable) sits, Monangai leads the backfield for a 15.5-point favorite; he had 146 on 30 carries the last time he did.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: if Swift (knee, questionable) sits, Monangai leads the backfield for a 15.5-point favorite.'),
    ('CHI @ MIA', 'Caleb Douglas 3+ receptions (Yes)'): _r([
        '3+ in four of his last five (6, 3, 3, 4) on 6–10 targets at 70–86% of the snaps.',
        'Against it: 3+ in 6 of 9 games, 2 in Week 11, and a backup quarterback.'], [ESPN, NFLV, SNAP]),
    ('DEN @ NYJ', 'Adonai Mitchell under 4 receptions (No)'): _r([
        'Under 4 in 6 of 8 games, and 0–3 in his last four.',
        'Against it: 7 in Week 8, and 7–8 targets in two of his last four.'], [ESPN, NFLV, SNAP]),
    ('DEN @ NYJ', 'Jaylen Waddle 20+ receiving yards (Yes)'): _r([
        '20+ in 9 of 12 games, and 22–61 in each of his last five.',
        'Against it: his snaps dropped to 43% last week.'], [ESPN, NFLV, SNAP]),
    ('IND @ PHI', 'Eli Stowers under 30 receiving yards (No)'): _r([
        '0–17 in three of his four games.',
        'Against it: Dallas Goedert is out, so Stowers becomes the top tight end, and he had 53 in Week 8.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: Dallas Goedert is out, so Stowers becomes the top tight end.'),
    ('IND @ PHI', 'Tyler Warren 25+ receiving yards (Yes)'): _r([
        '63 in Week 12 on 9 targets.',
        'Against it: 25+ in only 5 of 10 games, with 1 and 22 in two of his last four.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 25+ receiving yards in only 5 of 10 games.'),
    ('HOU @ WSH', 'Chig Okonkwo under 6 receptions (No)'): _r([
        'Under 6 in 8 of 10 games, and 2–4 in each of his last four.',
        'Against it: 6 in Week 9, and Washington is without receivers Luke McCaffrey (now on IR) and Antonio Williams.'], [ESPN, NFLV, SNAP]),
    ('HOU @ WSH', 'Nico Collins 4+ receptions (Yes)'): _r([
        '9 and 6 in two of his last four.',
        'Against it: 4+ in only 6 of 10 games, with 3 in two of his last three.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 4+ catches in only 6 of 10 games, with 3 in two of his last three.'),
    ('LAC @ LV', 'Omarion Hampton 50+ rushing yards (Yes)'): _r([
        '60–105 in four of his last five on 14–22 carries, and Kimani Vidal is out.',
        'Against it: 50+ in 6 of 12 games over the season, and 49 last week.'], [ESPN, NFLV, SNAP]),
    ('LAC @ LV', 'Michael Mayer 2+ receptions (Yes)'): _r([
        '2+ in 10 of 12 games on 3–5 targets at 67–83% of the snaps; Brock Bowers (ankle) is questionable, which would add targets.',
        'Against it: 1 catch in Week 11.'], [ESPN, NFLV, SNAP]),
    ('LAR @ SF', 'Kaelon Black under 30 rushing yards (No)'): _r([
        '8, 6 and 25 in his last three on 3–6 carries, at 16–30% of the snaps behind Christian McCaffrey.',
        'Against it: under 30 in 7 of 12 games over the season, with 70 and 53 in Weeks 9 and 10.'], [ESPN, NFLV, SNAP]),
    ('BUF @ GB', 'Khalil Shakir 3+ receptions (Yes)'): _r([
        '3+ in 10 of 12 games and in four of his last five, on 6–9 targets.',
        'Against it: 2 in Week 10.'], [ESPN, NFLV, SNAP]),
    ('BUF @ GB', 'DJ Moore 30+ receiving yards (Yes)'): _r([
        '90 and 91 in Weeks 10 and 11.',
        'Against it: 30+ in only 6 of 10 games, with 25 and 15 in two of his last five.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 30+ receiving yards in only 6 of 10 games.'),
    # PIT @ JAX (Monday)
    ('PIT @ JAX', 'Jaylen Warren under 70 rushing yards (No)'): _r([
        'Under 70 in 7 of 12 games, and 15–63 in his last four.',
        'Against it: if Rico Dowdle (concussion/illness, questionable) sits, Warren carries the load in the rain; 20 and 18 carries in his last two.'],
        [ESPN, NFLV, SNAP, WX], 'Pass', 'Research pass: if Rico Dowdle (concussion/illness, questionable) sits, Warren carries the load in the rain.'),
    ('PIT @ JAX', 'Mason Rudolph under 10 rushing yards (No)'): _r([
        'Under 10 in all 5 of his games, with 0–5 carries a game.',
        'Against it: one scramble can do it.'], [ESPN, NFLV]),
    ('PIT @ JAX', 'Michael Pittman Jr. under 25 receiving yards (No)'): _r([
        'His snaps have fallen from 72% to 38% to 26% over his last three, on 2 targets in each of his last two.',
        'Against it: 29 last week and 58 in Week 1.'], [ESPN, NFLV, SNAP]),
    ('PIT @ JAX', 'Germie Bernard 10+ receiving yards (Yes)'): _r([
        '10+ in 9 of 11 games, including 30, 40 and 58 in three of his last five, at 72–94% of the snaps.',
        'Against it: 0 in Week 10 and 7 last week, and rain is likely.'], [ESPN, NFLV, SNAP, WX]),
    ('HOU @ WSH', 'Tank Dell under 50 receiving yards (No)'): _r([
        'He is questionable with a shoulder injury, which can only trim his role (the line is void if he sits); 21–27 in three of his last four at 38–47% of the snaps.',
        'Against it: 105 in Week 9 and 64 in Week 12.'], [ESPN, NFLV, SNAP]),
    ('BUF @ GB', 'Savion Williams under 10 rushing yards (No)'): _r([
        '0 and 2 in two of his last three.',
        'Against it: under 10 in only 4 of his 7 games, with 18, 13 and 18 in three of his last five.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 10 rushing yards in only 4 of 7 games, with 18, 13 and 18 in three of his last five.'),
})


# ---- Sunday-morning reports (Sun Dec 13, 6:56 AM CT): D'Andre Swift (knee) is not expected to play and Jahmyr Gibbs (ankle) is unlikely to
# play (both still listed questionable; the injury table now counts them as doubtful); Brock Bowers, Josh Jacobs, Kyle Pitts Sr., Deebo Samuel Sr.
# and Mike Evans are expected to play. These entries replace the earlier ones for the same lines.
RESEARCH.update({
    ('CHI @ MIA', 'D\'Andre Swift under 70 rushing yards (No)'): _r([
        'Under 70 in 9 of 12 games.',
        'He is not expected to play (knee), per Sunday-morning reports; the line would be void, so it comes off the card.'],
        [ESPN, NFLV], 'Pass', 'Research pass: not expected to play (knee), per Sunday-morning reports.'),
    ('CHI @ MIA', 'Kyle Monangai under 80 rushing yards (No)'): _r([
        'Under 80 in 5 of 7 games.',
        'Against it: Swift is not expected to play, so Monangai leads the backfield for a 15.5-point favorite; he had 146 on 30 carries the last time he did.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: with Swift not expected to play, Monangai leads the backfield for a 15.5-point favorite.'),
    ('CHI @ MIA', 'Kyle Monangai under 90 rushing yards (No)'): _r([
        'Under 90 in 5 of 7 games.',
        'Against it: Swift is not expected to play, so Monangai leads the backfield for a 15.5-point favorite; he had 146 on 30 carries the last time he did.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: with Swift not expected to play, Monangai leads the backfield for a 15.5-point favorite.'),
    ('LAC @ LV', 'Michael Mayer 2+ receptions (Yes)'): _r([
        '2+ in 10 of 12 games.',
        'Against it: Brock Bowers (ankle) is expected to return today, which takes targets from the second tight end.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: Brock Bowers is expected to return, which takes targets from Mayer.'),
    ('TEN @ DET', 'Amon-Ra St. Brown 60+ receiving yards (Yes)'): _r([
        '60+ in 9 of 12 games, and in four of his last five (86, 98, 146, 61) on 5–10 targets, indoors; with Jahmyr Gibbs unlikely to play, more of Detroit’s offense runs through him.',
        'Against it: 37 in Week 11, and a 10-point lead can slow Detroit’s passing late.'], [ESPN, NFLV, SNAP]),
    ('CHI @ MIA', 'Kyle Monangai under 100 rushing yards (No)'): _r([
        'Under 100 in 6 of 7 games.',
        'Against it: Swift is not expected to play, so Monangai leads the backfield for a 15.5-point favorite; he had 146 on 30 carries the last time he did.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: with Swift not expected to play, Monangai leads the backfield for a 15.5-point favorite.'),
    ('CHI @ MIA', 'Salvon Ahmed under 40 rushing yards (No)'): _r([
        '25 and 33 in two of his three games, at 12–16% of the snaps.',
        'Against it: with Swift not expected to play he moves up to the second back for a 15.5-point favorite, and he had 50 in Week 12 on 3 carries.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: with Swift not expected to play, Ahmed moves up to the second back for a 15.5-point favorite.'),
    ('LAC @ LV', 'Michael Mayer 15+ receiving yards (Yes)'): _r([
        '3–5 targets a game while Brock Bowers was out.',
        'Against it: Bowers (ankle) is expected to return today, which takes targets from the second tight end.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: Brock Bowers is expected to return, which takes targets from Mayer.'),
    ('HOU @ WSH', 'Jayden Daniels under 40 rushing yards (No)'): _r([
        'Under 40 in 7 of 10 games, and 4–28 in three of his last four; he practiced fully this week and has no designation.',
        'Against it: 55 in Week 11, and he left last week’s game early (17% of the snaps), so his recent numbers are short ones.'], [ESPN, NFLV, SNAP]),
    ('LAR @ SF', 'Kyren Williams under 30 receiving yards (No)'): _r([
        'Under 30 in 10 of 12 games, and 1–19 in each of his last five on 2–5 targets.',
        'Against it: with Davante Adams out, the Rams have fewer receivers to throw to.'], [ESPN, NFLV, SNAP]),
})

# ---- Monday 12:15 AM CT (Mon Dec 14, after the Week 14 model review; Wedge % v7 and rules v3.3): Kalshi re-pulled at 12:09 AM CT
# (pull1214, PIT @ JAX only), ESPN injuries at 12:15 AM CT (Parker Washington out for a third game; Rico Dowdle and Bhayshul Tuten
# questionable, Tuten likely to play), Open-Meteo at kickoff: 67°F, drizzle, 86% chance of rain, light wind. With our number at about the
# market's, the card's five are the likeliest lines priced 75¢ or less; each was read again.
ESPN_M = {'t': 'ESPN NFL injuries, Mon Dec 14 12:15 AM CT', 'u': INJ_URL}
WX_M = {'t': 'Open-Meteo kickoff forecast, Mon Dec 14, 12:15 AM CT', 'u': 'https://open-meteo.com/'}
RESEARCH.update({
    ('PIT @ JAX', 'Germie Bernard under 4 receptions (No)'): _r([
        '1 catch on 2 targets in each of his last two, with his snaps down from 94% to 77% and 72%; under 4 in 6 of 11 games, and rain is likely.',
        'Against it: 6 catches on 10 targets in Week 11 and 11 in Week 6, and a 6-point underdog throws more.'], [ESPN_M, NFLV, SNAP, WX_M]),
    ('PIT @ JAX', 'Brenton Strange under 50 receiving yards (No)'): _r([
        'Under 50 in 7 of 11 games, and 9–22 in three of his last four; back from a concussion (full practice Thursday, no designation).',
        'Against it: 58 in Week 12, and Parker Washington is out again, which leaves more targets.'], [ESPN_M, NFLV, SNAP]),
    ('PIT @ JAX', 'Josh Cameron 20+ receiving yards (Yes)'): _r([
        'With Parker Washington out his snaps rose to 68% and 94% in the last two; 20+ in three of his last four (67, 44, 58).',
        'Against it: 15 on 6 targets last week, 20+ in only 6 of 12 over the season, and rain is likely.'], [ESPN_M, NFLV, SNAP, WX_M]),
    ('PIT @ JAX', 'DK Metcalf under 5 receptions (No)'): _r([
        'Under 5 in 10 of 12 games, and 1–4 in each of his last five.',
        'Against it: 11 catches in Week 6 and 7 targets last week, and Pittsburgh is a 6-point underdog.'], [ESPN_M, NFLV, WX_M]),
})
