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
ESPN = {'t': 'ESPN NFL injuries, Fri Dec 11 6:39 AM CT (Thursday’s practice reports; final designations for Sunday come Friday afternoon)', 'u': INJ_URL}
NFLV = {'t': 'nflverse player stats, 2026 Weeks 1–13', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/stats_player'}
SNAP = {'t': 'nflverse snap counts, 2026 Weeks 1–13', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/snap_counts'}
WX = {'t': 'Open-Meteo kickoff forecast, Fri Dec 11, 6:39 AM CT', 'u': 'https://open-meteo.com/'}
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
