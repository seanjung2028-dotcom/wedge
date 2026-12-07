"""The research method layered on the v6 card: QB eligibility, research checks per exact line, the evidence chain,
alternatives, objections and card-level interaction. Used by final13/build.py (Week 13). The checks come from Independent Sports
Research v1 (brain/isr.py) on every game through Week 12, and the hand research below follows that method's workflow, game first."""
import json, math, sys
import numpy as np, pandas as pd
W = '/home/claude/wedger/'
sys.path.insert(0, W + 'brain'); import isr as gates
INJ_URL = 'https://www.espn.com/nfl/injuries'
# ---- quarterbacks, Week 13 (nflverse starts through Week 12; ESPN injury report and depth charts Wed Dec 2, 7:29 AM CT). A backup
# starter does not take a game off the board: it is a research factor (BACKUP below; brain/rules.py qb_hold).
QB = {
    'KC @ LAR': (True, 'Patrick Mahomes (KC) and Matthew Stafford (LAR) start; both are on the final injury report without a game designation (Wed Dec 2).'),
    'DET @ ATL': (True, 'Jared Goff (DET) starts. Michael Penix Jr. (back) is questionable after missing Friday’s practice; he is expected to play, barring a surprise, and Andy Dalton starts if he can’t (ESPN, Sun Dec 6 morning).'),
    'JAX @ CHI': (True, 'Trevor Lawrence (JAX) starts; Caleb Williams (finger) was a full participant in Wednesday’s practice.'),
    'CIN @ CLE': (True, 'Joe Burrow (ankle) is questionable after a full practice Thursday, and he is in line to start (ESPN, Sun Dec 6 morning); Shedeur Sanders starts for Cleveland (Deshaun Watson, knee, is on injured reserve).'),
    'GB @ NO': (True, 'Jordan Love (GB) starts; Spencer Rattler is in line to start for New Orleans (Tyler Shough, shoulder, is out).'),
    'SF @ NYG': (True, 'Brock Purdy starts: he missed Friday for a personal matter, rejoined the team Saturday and carries no designation (ESPN, Sat Dec 5). J.J. McCarthy (NYG) starts.'),
    'LAC @ TB': (True, 'Justin Herbert (concussion) practiced fully Thursday and Friday and is on track to start, per Saturday’s reports; DJ Uiagalelei if he isn’t cleared. Baker Mayfield (TB) starts.'),
    'WSH @ TEN': (True, 'Jayden Daniels (WAS) and Cam Ward (TEN) start; neither is on the injury report (ESPN, Wed Dec 2).'),
    'PHI @ ARI': (True, 'Joe Milton III starts for Philadelphia again; Carson Beck (back) is out, and Kedon Slovis starts for Arizona (ESPN, Fri Dec 4).'),
    'MIA @ DEN': (True, 'Kyle McCord starts for Miami again (Malik Willis, abdomen, is on injured reserve); Bo Nix (DEN) starts.'),
    'CAR @ MIN': (True, 'Bryce Young (CAR) starts; Kirk Cousins has started Minnesota’s last three games.'),
    'BUF @ NE': (True, 'Josh Allen (BUF) starts; Drake Maye (lower leg) is out, and Tommy DeVito started New England’s last two games.'),
    'HOU @ PIT': (True, 'C.J. Stroud (HOU) starts; Mason Rudolph started Pittsburgh’s last game and tops its depth chart.'),
    'DAL @ SEA': (True, 'Dak Prescott (DAL) starts; Mike Macdonald confirmed Sam Darnold starts for Seattle (Drew Lock, elbow, is on injured reserve).'),
}
# a team starting a backup, and how many of its last 3 games he started (nflverse, most pass attempts). His team's receiving lines
# stay leans until he has started 2 of the last 3.
BACKUP = {'PHI': {'name': 'Joe Milton III', 'recent': 3}, 'MIA': {'name': 'Kyle McCord', 'recent': 3}, 'MIN': {'name': 'Kirk Cousins', 'recent': 3},
          'NE': {'name': 'Tommy DeVito', 'recent': 2}, 'CLE': {'name': 'Shedeur Sanders', 'recent': 1}, 'NO': {'name': 'Spencer Rattler', 'recent': 0},
          'PIT': {'name': 'Mason Rudolph', 'recent': 1}, 'ARI': {'name': 'Kedon Slovis', 'recent': 0}}
OVERS_NOTE ='In testing, the model’s overs that passed these same checks broke even (36 picks, Weeks 7–9), while its unders won in each week.'
RATIO = 3   # preferred mix on the card: about one under for every three overs, for finals and for leans
CTX = None
def ctx():
    global CTX
    if CTX is None:
        st = pd.read_csv(W + 'dl19/stats_player_week_2026.csv', low_memory=False)
        pbp = pd.read_csv(W + 'dl19/play_by_play_2026.csv.gz', low_memory=False, usecols=['week', 'qtr', 'rusher_player_id', 'receiver_player_id', 'rushing_yards', 'receiving_yards'])
        games = pd.read_csv(W + 'dl19/games.csv')
        CTX = gates.Ctx(st, pbp, games, 13)   # every game before Week 13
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

# ==== Week 13 research (Independent Sports Research v1, game first) ========================================================
ESPN = {'t': 'ESPN NFL injuries, Sun Dec 6 3:01 PM CT (final designations: Fri Dec 4 for Sunday’s games, Sat Dec 5 for Monday’s; game-day reports through Sunday morning)', 'u': INJ_URL}
NFLV = {'t': 'nflverse player stats, 2026 Weeks 1–12', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/stats_player'}
WX = {'t': 'Open-Meteo kickoff forecast, Sun Dec 6, 3:03 PM CT', 'u': 'https://open-meteo.com/'}
# Thu Dec 3, ~4:15 AM CT: re-read before Thursday’s game. Final designations (Wed Dec 2): Kansas City rules out Jaylon Moore, Trey Smith and
# Omarr Norman-Lott and put Jalen Royals (ankle) on injured reserve; Kenneth Walker returns. Los Angeles rules out Coleman Shelton (C);
# Kyren Williams, Tyler Higbee and Myles Garrett carry no designation. Nobody on this game's card is affected.
def _r(notes, src, decision=None, why=None):
    d = {'notes': notes, 'src': src}
    if decision: d['decision'] = decision; d['why'] = why
    return d
RESEARCH = {}          # (game, line) -> notes; a 'decision' of Pass takes the line off
RESEARCH_PLAYER = {}   # (game, player, side) -> notes for every rung of that side
RESEARCH_MARKET = {}   # lines the model doesn't price, at the market's own number, kept only on a research case
# ---- Thursday, KC @ LAR (Wed Dec 2, ~8 AM CT). No AP preview has posted yet; read: ESPN's injury report (Monday's and Tuesday's
# practice notes), the depth charts, nflverse logs and snap counts through Week 12, and the game's Kalshi lines (KC by 2.5, total 42.5,
# indoors at SoFi). Los Angeles is without Puka Nacua (season) and Davante Adams (injured reserve); Kyren Williams (toe), Tyler Higbee
# (chest) and Myles Garrett (knee) are questionable. Josh Downs joined Kansas City before Week 10.
SNAP = {'t': 'nflverse snap counts, 2026 Weeks 1–12', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/snap_counts'}
RESEARCH.update({
    ('KC @ LAR', 'Patrick Mahomes under 20 rushing yards (No)'): _r([
        'Under 20 in 10 of 11 games, and 0–15 in his last five on 0–3 carries. Kansas City is a 2.5-point favorite indoors, so the script doesn’t call for designed runs.',
        'Against it: one or two scrambles beat it. He reached 23 in Week 1, and the Rams’ pass rush can force him out of the pocket: Myles Garrett (knee) carries no designation, and Kansas City is without two starting linemen (Jaylon Moore, Trey Smith).'], [ESPN, NFLV]),
    ('KC @ LAR', 'CJ Daniels under 25 receiving yards (No)'): _r([
        'Under 25 in both games he has played (22 and 0). Last week his snaps fell from 61% to 22% as Konata Mumpfield (90%) and rookie tight end Max Klare (55%) took on more.',
        'Against it: a two-game sample, in a receiver room thinned by Puka Nacua’s season-ending surgery and Davante Adams’ injured-reserve stint.'], [ESPN, NFLV, SNAP]),
    ('KC @ LAR', 'Tutu Atwell under 2 receptions (No)'): _r([
        'Under 2 in 4 of 6, and his role is shrinking: 47%, 21% and then 8% of the snaps over his last three games, with no target last week.',
        'Against it: Nacua and Adams are out, so a single target can come his way, and two catches beat it.'], [ESPN, NFLV, SNAP]),
    ('KC @ LAR', 'Blake Corum under 90 rushing yards (No)'): _r([
        'He ran for 100 and 184 in his last two games as his snaps rose to 51% and then 74%. Kyren Williams (toe) carries no designation, so how they split the work is unclear.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: his role has grown past his season log (100 and 184 in his last two), and with Kyren Williams back the split is unclear.'),
    ('KC @ LAR', 'Josh Downs 20+ receiving yards (Yes)'): _r([
        '20+ in 9 of 12, and in two of his three games since joining Kansas City (53, 59, 13), on 4–5 targets each. His snaps have risen each week there (17%, 24%, 30%), and Jalen Royals (ankle) went on injured reserve Wednesday, which leaves more of the slot to him.',
        'Against it: a part-time role (30% of the snaps last week), and 13 yards last week.'], [ESPN, NFLV, SNAP]),
})
# ---- Thursday, KC @ LAR, re-check (Thu Dec 3, ~4:30 AM CT) on Thursday morning's Kalshi prices and the final injury report. The prices moved
# Kelce's best line to under 70, put Kyren Williams under 80 rush + rec yards on the card, and moved CJ Daniels to under 20 (under 25 is now above
# the 75¢ cap). Read: nflverse logs and snap counts through Week 12, ESPN's injury notes.
RESEARCH.update({
    ('KC @ LAR', 'Travis Kelce under 70 receiving yards (No)'): _r([
        'Under 70 in 6 of 11 games (59, 15, 53, 44, 67, 30), and LAR allows 45 tight-end receiving yards a game (9th fewest).',
        'Against it: he has topped 70 in three of his last four (72, 30, 74, 71) on 6–7 targets, he is back on the field for 72–79% of the snaps, and Jalen Royals’ injury leaves more short targets in Kansas City’s offense.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: he has topped 70 in three of his last four games (72, 74, 71), and Jalen Royals’ injury leaves more targets for him.'),
    ('KC @ LAR', 'Kyren Williams under 80 rush + rec yards (No)'): _r([
        'Under 80 in 7 of 11 games, and in each of his last three (61, 32, 65). His snaps have fallen from 64% to 51% and then 49% as Blake Corum took the early downs (100 and 184 rushing yards in his last two), and he has played through turf toe for a month (limited in practice all week; no game designation).',
        'Against it: he reached 97–158 in four games when the backfield was his, and with Puka Nacua and Davante Adams out, more short passes can go to the backs (5 targets in each of his last two).'], [ESPN, NFLV, SNAP]),
    ('KC @ LAR', 'CJ Daniels under 20 receiving yards (No)'): _r([
        'His snaps fell from 61% to 22% last week as Konata Mumpfield (90%) and Max Klare (55%) took on more.',
        'Against it: he has played two games and cleared 20 in one of them (22), with the Rams short of receivers.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: two games played, and he cleared 20 in one of them (22).'),
})
RESEARCH_PLAYER.update({
    ('KC @ LAR', 'Blake Corum', 'No'): _r([
        'His role has grown past his season log: 119 and 205 rush + rec yards in his last two games, on 51% and then 74% of the snaps.',
        'Kyren Williams (toe) carries no designation, so how they split the work is unclear.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 119 and 205 rush + rec yards in his last two games, and with Kyren Williams back the split is unclear.'),
})
RESEARCH.update({
    ('KC @ LAR', 'Travis Kelce 30+ receiving yards (Yes)'): _r([
        '30+ in 10 of 11 games (the miss was 15 in Week 4), and 71–74 in two of his last three on 7 targets each. He is on the field for 72–79% of the snaps again.',
        'Against it: two catches can still fall short, as in Week 10 (30 on 2 targets), and Rashee Rice and Emmett Johnson share the short targets.'], [ESPN, NFLV, SNAP]),
})
# ---- Saturday research pass (Sat Dec 5, ~7 AM CT) on the Sunday games, game first: ESPN's final designations and practice notes (Fri Dec 4),
# nflverse logs and snap counts through Week 12, the Kalshi lines (Sat Dec 5, 6:46 AM CT) and the kickoff forecast. Weather: steady rain and
# gusts over 30 mph in Nashville (WSH @ TEN), rain in Chicago, Cleveland and Pittsburgh, snow near 29°F in Denver; four games are indoors.
# Sunday re-check (Sun Dec 6, ~5:20 AM CT): Sunday's forecast has heavier rain in Chicago (0.3 in), gusts near 35 mph in Cleveland and near 50 mph
# in Pittsburgh, gusts of 33 in Nashville, and a dry 34°F in Denver; Brock Purdy rejoined the 49ers Saturday and carries no designation.
RESEARCH.update({
    # DET @ ATL (indoors; DET by 6.8, total 53.4). Michael Penix Jr. (back) missed Friday's practice; Andy Dalton starts if he can't.
    ('DET @ ATL', 'Jahmyr Gibbs 80+ rushing yards (Yes)'): _r([
        '80+ in 8 of 11 games, and in each of his last three (153, 98, 205) on 21–23 carries, with his snaps up to 74–75%. Isiah Pacheco is on injured reserve, so the early downs are his too, and Atlanta allows 4.63 yards a carry (6th most).',
        'Against it: three games of 46–74, and Detroit can lean on the pass in a game with a 53-point total.'], [ESPN, NFLV, SNAP]),
    ('DET @ ATL', 'Jameson Williams under 80 receiving yards (No)'): _r([
        'Under 80 in 8 of 11 games; the three over were 91–102. Amon-Ra St. Brown and Sam LaPorta take the short targets.',
        'Against it: 93 two games ago and 9 targets last week on 93% of the snaps, in an indoor game with the week’s highest total.'], [ESPN, NFLV, SNAP]),
    ('DET @ ATL', 'Sam LaPorta under 60 receiving yards (No)'): _r([
        'Under 60 in 8 of 11 games, and on 4–6 targets in each of his last four (16, 62, 44 in the last three).',
        'Against it: 84 and 88 in back-to-back games earlier, and he plays 90%+ of the snaps.'], [ESPN, NFLV, SNAP]),
    ('DET @ ATL', 'Kyle Pitts Sr. under 50 receiving yards (No)'): _r([
        'Under 50 in 9 of 11 games, on exactly 5 targets in each of his last four (23, 50, 19 in the last three). Penix (back) is expected to play, barring a surprise (ESPN, Sunday morning).',
        'Against it: Jahan Dotson is out and Zachariah Branch is questionable, so more of the targets can come to him; he reached 50 two games ago and 60 once before.'], [ESPN, NFLV, SNAP]),
    ('DET @ ATL', 'Drake London under 100 receiving yards (No)'): _r([
        'Under 100 in 7 of 11 games; Penix (back) is questionable but expected to play.',
        'Against it: 109 and 108 in his last two games on 12 and 10 targets, and with Jahan Dotson out and Zachariah Branch questionable he is close to Atlanta’s only receiver.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 109 and 108 in his last two games, and Atlanta’s receiver room is down to him with Jahan Dotson out.'),
    # JAX @ CHI (rain likely; CHI by 3.1, total 43.6). Chicago is without Colston Loveland again; Jacksonville is without Parker Washington and Brenton Strange.
    ('JAX @ CHI', 'Caleb Williams under 30 rushing yards (No)'): _r([
        'Under 30 in 6 of 8 games, and 11–16 in each of his last five on 2–5 carries. Jacksonville puts the most defenders in the box on runs (6.89), and Ben Johnson says his finger hasn’t been an issue.',
        'Against it: 65 and 42 in his first two games, and rain and pressure can turn a few dropbacks into scrambles.'], [ESPN, NFLV, WX]),
    ('JAX @ CHI', 'D\'Andre Swift under 30 receiving yards (No)'): _r([
        'Under 30 in 8 of 11 games, and his snaps have fallen to 46–49%.',
        'Against it: 97 last week on 8 targets after Colston Loveland left early, and Loveland is out again, so those short targets are still there.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 97 receiving yards last week once Colston Loveland left, and Loveland is out again.'),
    ('JAX @ CHI', 'Kalif Raymond under 40 receiving yards (No)'): _r([
        'Under 40 in 8 of 11 games, and 14–32 in each of his last five. Last week, with Loveland gone early, he had 20 on 5 targets and his snaps fell to 56%.',
        'Against it: 84 and 90 earlier in the season, and Loveland’s absence leaves more targets for the receivers.'], [ESPN, NFLV, SNAP, WX]),
    ('JAX @ CHI', 'Travis Hunter under 30 receiving yards (No)'): _r([
        'Under 30 in 10 of 11 games; he plays mostly cornerback.',
        'Against it: in the one game without Parker Washington (last week) his offensive snaps rose to 19% and he had 29, one yard short of losing, and Brenton Strange is now out as well.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 29 yards last week as his offensive role grew without Parker Washington, and Brenton Strange is now out too.'),
    ('JAX @ CHI', 'Luther Burden III 40+ receiving yards (Yes)'): _r([
        '40+ in 9 of 11 games, and his snaps jumped to 80% last week once Loveland left (44 on 7 targets). Jacksonville allows 167 receiving yards a game to wide receivers (7th most).',
        'Against it: 10 yards two games ago on 3 targets, and steady rain can slow the passing game.'], [ESPN, NFLV, SNAP, WX]),
    # CIN @ CLE (rain likely; CIN by 7.3, total 40.5). Zac Taylor expects Joe Burrow and Tee Higgins to play.
    ('CIN @ CLE', 'Quinshon Judkins 30+ rushing yards (Yes)'): _r([
        '30+ in 8 of 10 games, and 38–43 in each of his last three on 10–15 carries. Cincinnati puts the fifth-fewest defenders in the box on runs, and rain favors the run.',
        'Against it: he shares the backfield (34–47% of the snaps), and as a 7-point underdog Cleveland may have to throw.'], [ESPN, NFLV, SNAP, WX]),
    ('CIN @ CLE', 'Ja\'Marr Chase 50+ receiving yards (Yes)'): _r([
        '50+ in 7 of 11 games, including 141, 155 and 231 in a three-game run.',
        'Against it: 31 and 15 in his last two (1 catch on 5 targets last week), steady rain is expected, and Tee Higgins’ return splits the targets again.'],
        [ESPN, NFLV, WX], 'Pass', 'Research pass: 31 and 15 in his last two games, with steady rain in the forecast.'),
    ('CIN @ CLE', 'Chase Brown under 30 receiving yards (No)'): _r([
        'Under 30 in 7 of 11 games.',
        'Against it: 39 and 30 in two of his last three, both losers for this line, on up to 9 targets a game.'],
        [ESPN, NFLV], 'Pass', 'Research pass: 39 and 30 in two of his last three games, both over this line.'),
    ('CIN @ CLE', 'Andrei Iosivas under 25 receiving yards (No)'): _r([
        'Under 25 in 2 of the 3 games he has played.',
        'Against it: three games is too few to price, and he had 51 last week.'],
        [ESPN, NFLV], 'Pass', 'Research pass: three games played, and 51 yards last week.'),
    # GB @ NO (indoors; GB by 6, total 43.9). Green Bay lists ten players questionable, including Christian Watson, Matthew Golden and Josh Jacobs.
    ('GB @ NO', 'Tucker Kraft 20+ receiving yards (Yes)'): _r([
        '20+ in 8 of 11 games, on 95–98% of the snaps lately, and Christian Watson (concussion) and Matthew Golden (ankle) are both questionable.',
        'Against it: 9 and 19 in two of his last three, on 3–5 targets.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 9 and 19 in two of his last three games, both short of 20.'),
    # SF @ NYG (clear, 45°F; SF by 6.7, total 46.2). San Francisco's quarterback is undecided; Deebo Samuel is out and Mike Evans questionable.
    # New York is without Cam Skattebo, and Malik Nabers (heel) didn't practice until Friday.
    ('SF @ NYG', 'Malachi Fields under 70 receiving yards (No)'): _r([
        'Under 70 in 9 of 11 games.',
        'Against it: 140 last week on 8 targets, and Malik Nabers (heel) is questionable, though likely to play.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 140 yards last week on 8 targets, and Malik Nabers is still questionable.'),
    ('SF @ NYG', 'Isaiah Likely under 7 receptions (No)'): _r([
        'Under 7 in 7 of 11 games, and one catch in each of his last two (on 3 and 2 targets).',
        'Against it: four games of 7–11 catches on 10–13 targets, and a short-handed receiver room if Nabers (likely to play) sits.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Devin Singletary under 25 receiving yards (No)'): _r([
        'Under 25 in all 8 games he has played. With Cam Skattebo out he takes the lead role, and in his one game as the lead back (Week 9, 93% of the snaps, 21 carries) he had 22 receiving yards on 3 targets.',
        'Against it: the lead role brings more targets than he has had all season, and 22 was close.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'George Kittle under 70 receiving yards (No)'): _r([
        'Under 70 in 6 of 11 games, though Brock Purdy rejoined the team Saturday and starts.',
        'Against it: with Deebo Samuel out more targets come his way (Mike Evans will play), and he has reached 70 in five games.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 70 in only 6 of 11 games, and Deebo Samuel’s absence leaves him more targets.'),
    ('SF @ NYG', 'Darnell Mooney under 3 receptions (No)'): _r([
        'Under 3 in 10 of 11 games, and 0–2 in each of his last three; his snaps fell to 50% last week.',
        'Against it: Malik Nabers (heel) is questionable, though likely to play; if he sits, more targets go to the other receivers.'], [ESPN, NFLV, SNAP]),
    # LAC @ TB (clear, 80°F; TB by 6.2, total 41.2). Los Angeles rules out Kimani Vidal, Brenen Thompson and Derius Davis; David Njoku is questionable.
    ('LAC @ TB', 'Keaton Mitchell under 25 rushing yards (No)'): _r([
        'Under 25 in 7 of 10 games, and 0–4 in his last two.',
        'Against it: Kimani Vidal (5–8 carries a game) is out, which makes him the No. 2 back behind Omarion Hampton.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: with Kimani Vidal out, he moves up to the No. 2 back.'),
    ('LAC @ TB', 'Omarion Hampton under 100 rush + rec yards (No)'): _r([
        'Under 100 in 8 of 11 games, and Tampa Bay puts the third-most defenders in the box on runs.',
        'Against it: 105, 93 and 119 in his last three on 14–22 carries, and Kimani Vidal is out.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: over 100 in two of his last three games, and Kimani Vidal is out.'),
    ('LAC @ TB', 'Cade Otton 15+ receiving yards (Yes)'): _r([
        '15+ in 7 of 10 games, on 83–100% of the snaps, and 60 last week on 8 targets.',
        'Against it: three games of 0–8, and Los Angeles faces the sixth-fewest pass attempts a game.'], [ESPN, NFLV, SNAP]),
    ('LAC @ TB', 'Charlie Kolar under 3 receptions (No)'): _r([
        'Under 3 in each of his last three (2, 1, 0).',
        'Against it: under 3 in only 5 of 9 games, and David Njoku (shoulder) is questionable, which would give him the lead tight-end role.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 3 in only 5 of 9 games, and David Njoku’s status could give him the lead role.'),
    # WSH @ TEN (steady rain, gusts over 30 mph; WSH by 3.4, total 42.9). Chimere Dike will miss the rest of the season; Carnell Tate practiced fully Friday.
    ('WSH @ TEN', 'Jayden Daniels 20+ rushing yards (Yes)'): _r([
        '20+ in 7 of 9 games, and 27–55 in each of his last three. Rain and gusts over 30 mph favor the run, and Tennessee puts the ninth-fewest defenders in the box.',
        'Against it: 10 and 16 in two games, and he had only 5 carries last week.'], [ESPN, NFLV, WX]),
    ('WSH @ TEN', 'Calvin Ridley under 30 receiving yards (No)'): _r([
        'Under 30 in 5 of 8 games, and the weather is against passing.',
        'Against it: Chimere Dike (94% of the snaps last week) is out for the season, so Ridley’s 33% share should grow, and he had 68 two games ago.'],
        [ESPN, NFLV, SNAP, WX], 'Pass', 'Research pass: Chimere Dike’s season-ending injury opens more snaps for him.'),
    ('WSH @ TEN', 'Chig Okonkwo 3+ receptions (Yes)'): _r([
        '4 catches in each of his last four, on 5–8 targets, and Washington is without Luke McCaffrey and Antonio Williams.',
        '3+ in only 6 of 9 games, and steady rain with gusts over 30 mph is expected to cut the passing.'],
        [ESPN, NFLV, SNAP, WX], 'Pass', 'Research pass: 3+ in only 6 of 9 games, with steady rain and gusts over 30 mph expected.'),
    ('WSH @ TEN', 'Jacory Croskey-Merritt under 15 receiving yards (No)'): _r([
        'Under 15 in 5 of 7 games, and the weather favors his carries over targets.',
        'Against it: 3–4 targets in each of his last three, wind pushes short checkdowns to the backs, and he had 23 two games ago.'], [ESPN, NFLV, WX]),
    ('WSH @ TEN', 'Gunnar Helm 2+ receptions (Yes)'): _r([
        '2+ in 8 of 10 games and in each of his last five, on 71–86% of the snaps. Dike’s absence leaves more short targets, the kind a windy game keeps.',
        'Against it: the weather is expected to cut Tennessee’s passing, and he has games of 0 and 1.'], [ESPN, NFLV, SNAP, WX]),
    # PHI @ ARI (indoors; PHI by 3.9, total 38.1). Joe Milton III starts again for Philadelphia; Kedon Slovis starts for Arizona. Dallas Goedert is out;
    # Saquon Barkley carries no designation.
    ('PHI @ ARI', 'Joe Milton III under 40 rushing yards (No)'): _r([
        '7 and 15 in his last two starts.',
        'Against it: three starts in all, and he ran for 64 in the first.'],
        [ESPN, NFLV], 'Pass', 'Research pass: three starts, one of them 64 rushing yards.'),
    ('PHI @ ARI', 'Makai Lemon 3+ receptions (Yes)'): _r([
        '3+ in 9 of 11 games on 83–94% of the snaps, and with Dallas Goedert out more targets come to him (DeVonta Smith, questionable, is likely to play).',
        'Against it: Milton’s offense throws little (a 38-point total), and he had one catch two games ago.'], [ESPN, NFLV, SNAP]),
    ('PHI @ ARI', 'Harrison Wallace III under 40 receiving yards (No)'): _r([
        'Under 40 in 2 of his 3 games.',
        'Against it: three games is too few, he had 57 two games ago, and a new quarterback (Kedon Slovis) starts.'],
        [ESPN, NFLV], 'Pass', 'Research pass: three games played, and Kedon Slovis makes his first start.'),
    ('PHI @ ARI', 'Will Shipley under 30 rushing yards (No)'): _r([
        'Under 30 in 6 of 7 games. His 46 last week came after Saquon Barkley left early with a stinger (17% of the snaps), and Barkley carries no designation this week.',
        'Against it: Barkley was limited all week, so the split could tilt toward Shipley again.'], [ESPN, NFLV, SNAP]),
    # MIA @ DEN (dry and cold, 34°F at kickoff on Sunday's forecast; DEN by 16.9, total 36.4).
    ('MIA @ DEN', 'Pat Bryant 15+ receiving yards (Yes)'): _r([
        '15+ in 6 of 7 games, and 32–56 in each of his last four on 4–7 targets.',
        'Against it: a cold day (34°F), and a big lead can turn Denver to the run.'], [ESPN, NFLV, SNAP, WX]),
    ('MIA @ DEN', 'Chris Bell under 30 receiving yards (No)'): _r([
        'Under 30 in 8 of 10 games, and 0–24 in his last three.',
        'Against it: as a 17-point underdog Miami may throw late, and he saw 5 targets last week.'], [ESPN, NFLV, SNAP, WX]),
    ('MIA @ DEN', 'Courtland Sutton 2+ receptions (Yes)'): _r([
        '2+ in 8 of 11 games.',
        'Against it: 0 and 1 catch in his last two (1 on 8 targets last week).'],
        [ESPN, NFLV, WX], 'Pass', 'Research pass: 0 and 1 catch in his last two games.'),
    ('MIA @ DEN', 'Kevin Coleman Jr. under 20 receiving yards (No)'): _r([
        'Under 20 in 8 of 10 games, and 0–6 in his last three.',
        'Against it: his snaps rose to 64% last week, and Miami may throw late from behind.'], [ESPN, NFLV, SNAP, WX]),
    ('MIA @ DEN', 'Jonah Coleman 2+ receptions (Yes)'): _r([
        '2+ in 6 of 7 games, and 4–8 catches in each of his last four on 4–10 targets.',
        'Against it: RJ Harvey (questionable) may be back from injured reserve, and a big lead means more handoffs than passes.'], [ESPN, NFLV, SNAP, WX]),
    # CAR @ MIN (indoors; MIN by 6.9, total 44.7). Jordan Addison (thumb) is questionable and hasn't played since Week 9.
    ('CAR @ MIN', 'Darren Waller 10+ receiving yards (Yes)'): _r([
        '10+ in 10 of 11 games.',
        'Against it: about half the snaps, 3 targets in each of his last two, and 11 and 14 were close calls.'], [ESPN, NFLV, SNAP]),
    ('CAR @ MIN', 'Tommy Tremble under 30 receiving yards (No)'): _r([
        'Under 30 in 8 of 11 games, and 1–2 targets in each of his last two (18, 5).',
        'Against it: 48 three games ago, and he plays 80% of the snaps.'], [ESPN, NFLV, SNAP]),
    ('CAR @ MIN', 'Justin Jefferson under 110 receiving yards (No)'): _r([
        'Under 110 in all 10 of his games (32–92), with Kirk Cousins starting.',
        'Against it: 9–13 targets in each of his last four, and Jordan Addison (thumb) is only a maybe to return.'], [ESPN, NFLV, SNAP]),
    ('CAR @ MIN', 'Tetairoa McMillan under 80 receiving yards (No)'): _r([
        'Under 80 in 8 of 11 games, and in each of his last five.',
        'Against it: 71 and 77 in his last two, and Minnesota blitzes the most of any defense, which has lifted his targets.'], [ESPN, NFLV, SNAP]),
    ('CAR @ MIN', 'Jordan Mason under 10 receiving yards (No)'): _r([
        'Under 10 in all 7 games, on 1 target in each of his last three.',
        'Against it: one long catch beats it.'], [ESPN, NFLV, SNAP]),
    # BUF @ NE (clear, 39°F; BUF by 8.9, total 44.1). Tommy DeVito starts again for New England.
    ('BUF @ NE', 'DeMario Douglas under 4 receptions (No)'): _r([
        'Under 4 in 7 of 11 games, and on 3 targets in three of his last four.',
        'Against it: 4+ in four games, and as a 9-point underdog New England may throw more.'], [ESPN, NFLV, SNAP]),
    ('BUF @ NE', 'Rhamondre Stevenson under 5 receptions (No)'): _r([
        'Under 5 in 9 of 11 games.',
        'Against it: trailing teams throw to the backs, and he had 4 last week.'], [ESPN, NFLV, SNAP]),
    ('BUF @ NE', 'Tommy DeVito under 30 rushing yards (No)'): _r([
        'Under 30 in all four games he has played, and 19 and 12 in his two starts.',
        'Against it: two starts, and a scramble or two can beat it.'], [ESPN, NFLV, SNAP]),
    ('BUF @ NE', 'Keon Coleman under 3 receptions (No)'): _r([
        'Under 3 in 7 of 11 games, and 0–2 in each of his last three; one target last week on 49% of the snaps.',
        'Against it: 4–6 catches in three games.'], [ESPN, NFLV, SNAP]),
    ('BUF @ NE', 'Ray Davis under 15 rushing yards (No)'): _r([
        'Under 15 in 9 of 10 games, on 1–4 carries and 10–21% of the snaps.',
        'Against it: as a 9-point favorite Buffalo can hand him late carries.'], [ESPN, NFLV, SNAP]),
    # HOU @ PIT (rain likely, gusts near 40 mph; HOU by 2, total 37). Houston rules out Kayshon Boutte and Nikko Remigio; Tank Dell and Marvin Harrison Jr.
    # are questionable but expected to play (NFL Network, Sunday morning), as are Pittsburgh's Michael Pittman Jr. and Pat Freiermuth. Jaylen Warren (personal) was back at practice Friday.
    ('HOU @ PIT', 'Rico Dowdle under 70 rush + rec yards (No)'): _r([
        'Under 70 in 6 of 8 games, and 34 in two of his last three, with Jaylen Warren back at practice.',
        'Against it: 74 last week on 11 carries, and rain favors the run.'], [ESPN, NFLV, SNAP, WX]),
    ('HOU @ PIT', 'Xavier Hutchinson under 4 receptions (No)'): _r([
        'Under 4 in 9 of 11 games while playing about 80% of the snaps; Tank Dell and Marvin Harrison Jr. are expected to play (NFL Network, Sunday morning), and rain with gusts near 40 mph is expected.',
        'Against it: Kayshon Boutte is out, so more targets can come his way.'], [ESPN, NFLV, SNAP, WX]),
    ('HOU @ PIT', 'Jaylen Warren under 80 rushing yards (No)'): _r([
        '15, 28 and 46 in his last three as Rico Dowdle took a share, and Houston puts the fourth-most defenders in the box.',
        'Against it: under 80 in only 6 of 11 games (five of 93–143), and rain favors the run.'], [ESPN, NFLV, SNAP, WX]),
    ('HOU @ PIT', 'Nico Collins under 80 receiving yards (No)'): _r([
        'Under 80 in 6 of 9 games.',
        'Against it: 94 and 102 in two of his last three, and with Kayshon Boutte out he draws even more of the targets.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 94 and 102 in two of his last three games, with Houston’s receivers thinned.'),
    ('HOU @ PIT', 'Dalton Schultz under 4 receptions (No)'): _r([
        'Under 4 in 7 of 11 games, and 1, 1 and 3 in his last three.',
        'Against it: Houston’s receiver injuries can push targets to the tight end.'], [ESPN, NFLV, SNAP, WX]),
})
# Saturday pass, second round: the lines that moved up once the passes above came off, and the leans shown with them. A role-based pass
# covers every rung on that side of the player (RESEARCH_PLAYER), so the next rung of the same read doesn't take its place.
def _pp(game, player, side, why, notes, src):
    RESEARCH_PLAYER[(game, player, side)] = _r(notes, src, 'Pass', why)
for g, pl, sd, k in [('DET @ ATL', 'Drake London', 'No', ('DET @ ATL', 'Drake London under 100 receiving yards (No)')),
                     ('JAX @ CHI', 'Travis Hunter', 'No', ('JAX @ CHI', 'Travis Hunter under 30 receiving yards (No)')),
                     ('CIN @ CLE', 'Ja\'Marr Chase', 'Yes', ('CIN @ CLE', 'Ja\'Marr Chase 50+ receiving yards (Yes)')),
                     ('CIN @ CLE', 'Andrei Iosivas', 'No', ('CIN @ CLE', 'Andrei Iosivas under 25 receiving yards (No)')),
                     ('GB @ NO', 'Tucker Kraft', 'Yes', ('GB @ NO', 'Tucker Kraft 20+ receiving yards (Yes)')),
                     ('SF @ NYG', 'George Kittle', 'No', ('SF @ NYG', 'George Kittle under 70 receiving yards (No)')),
                     ('LAC @ TB', 'Keaton Mitchell', 'No', ('LAC @ TB', 'Keaton Mitchell under 25 rushing yards (No)')),
                     ('LAC @ TB', 'Charlie Kolar', 'No', ('LAC @ TB', 'Charlie Kolar under 3 receptions (No)')),
                     ('WSH @ TEN', 'Calvin Ridley', 'No', ('WSH @ TEN', 'Calvin Ridley under 30 receiving yards (No)')),
                     ('WSH @ TEN', 'Chig Okonkwo', 'Yes', ('WSH @ TEN', 'Chig Okonkwo 3+ receptions (Yes)')),
                     ('PHI @ ARI', 'Joe Milton III', 'No', ('PHI @ ARI', 'Joe Milton III under 40 rushing yards (No)')),
                     ('PHI @ ARI', 'Harrison Wallace III', 'No', ('PHI @ ARI', 'Harrison Wallace III under 40 receiving yards (No)')),
                     ('MIA @ DEN', 'Courtland Sutton', 'Yes', ('MIA @ DEN', 'Courtland Sutton 2+ receptions (Yes)')),
                     ('HOU @ PIT', 'Nico Collins', 'No', ('HOU @ PIT', 'Nico Collins under 80 receiving yards (No)'))]:
    RESEARCH_PLAYER[(g, pl, sd)] = RESEARCH[k]
RESEARCH_PLAYER[('GB @ NO', 'Tucker Kraft', 'Yes')] = _r([
    '3+ catches in 8 of 11 games, on 95–98% of the snaps.',
    'Against it: 1, 1 and 3 catches in his last three (9, 19 and 24 yards).'], [ESPN, NFLV, SNAP], 'Pass', 'Research pass: one catch in two of his last three games.')
RESEARCH_PLAYER[('WSH @ TEN', 'Calvin Ridley', 'No')] = _r([
    'Under 30 yards in 5 of 8 games and under 3 catches in 7 of 8, and the weather is against passing.',
    'Against it: Chimere Dike (94% of the snaps last week) is out for the season, so Ridley’s 33% share should grow.'],
    [ESPN, NFLV, SNAP, WX], 'Pass', 'Research pass: Chimere Dike’s season-ending injury opens more snaps for him.')
_pp('JAX @ CHI', 'Rome Odunze', 'No', 'Research pass: 6 catches on 9 targets last week once Colston Loveland left, and Loveland is out again.', [
    'Under 5 catches in 9 of 11 games.',
    'Against it: 6 catches on 9 targets last week, on 99% of the snaps, after Colston Loveland left early, and Loveland is out again.'], [ESPN, NFLV, SNAP])
_pp('GB @ NO', 'Jordyn Tyson', 'Yes', 'Research pass: four games played.', [
    '3+ catches in 3 of the 4 games he has played, on 7–13 targets in two of them.',
    'Against it: four games is too few, and his snaps have swung from 24% to 82%.'], [ESPN, NFLV, SNAP])
_pp('LAC @ TB', 'Oronde Gadsden', 'No', 'Research pass: David Njoku’s status could hand him the lead tight-end role.', [
    'Under 20 in 7 of 10 games, and 0–17 in his last three.',
    'Against it: David Njoku (shoulder) is questionable, and ESPN expects Gadsden and Charlie Kolar to take on more if Njoku sits.'], [ESPN, NFLV, SNAP])
_pp('PHI @ ARI', 'Harrison Wallace III', 'Yes', 'Research pass: three games played, and Kedon Slovis makes his first start.', [
    '2+ catches in 2 of his 3 games.',
    'Against it: three games is too few, and a new quarterback (Kedon Slovis) starts.'], [ESPN, NFLV, SNAP])
_pp('HOU @ PIT', 'David Montgomery', 'No', 'Research pass: under 3 catches in only 5 of 7 games, and Houston’s receivers are thinned.', [
    'Under 3 catches in 5 of 7 games.',
    'Against it: 3 catches on 4 targets in his first game back, and with Kayshon Boutte and Nikko Remigio out more short passes can go to the backs.'], [ESPN, NFLV, SNAP])
RESEARCH.update({
    ('DET @ ATL', 'Bijan Robinson under 110 rushing yards (No)'): _r([
        'Under 110 in 8 of 11 games, and Detroit puts the second-most defenders in the box on runs. As a 7-point underdog Atlanta may have to throw.',
        'Against it: 151 last week on 27 carries, and if Andy Dalton starts Atlanta may lean on the run.'], [ESPN, NFLV, SNAP]),
    ('JAX @ CHI', 'D\'Andre Swift under 60 rushing yards (No)'): _r([
        'His carries have fallen to 9–13 a game over his last three (31, 51, 65) on 46–49% of the snaps, and Jacksonville allows 3.60 yards a carry (7th fewest) with the most defenders in the box.',
        'Against it: under 60 in only 6 of 11 games, and rain favors the run.'], [ESPN, NFLV, SNAP, WX]),
    ('CIN @ CLE', 'Ja\'Marr Chase under 9 receptions (No)'): _r([
        'Under 9 catches in 7 of 11 games, and 5 and 1 in his last two. Steady rain is expected, and as a 7-point favorite Cincinnati can lean on the run.',
        'Against it: 10–11 catches in three straight games before that, and Joe Burrow’s ankle (19 attempts last week) is the only thing keeping the volume down.'], [ESPN, NFLV, WX]),
    ('CIN @ CLE', 'KC Concepcion Jr. 3+ receptions (Yes)'): _r([
        '3+ catches in 9 of 11 games, on 8 targets in each of his last two. Malachi Corley is out and Denzel Boston (quadriceps) didn’t practice Friday.',
        'Against it: steady rain, and Shedeur Sanders’ passing volume is new.'], [ESPN, NFLV, SNAP, WX]),
    ('CIN @ CLE', 'Jerry Jeudy 10+ receiving yards (Yes)'): _r([
        '10+ in 8 of 10 games, and 37–74 in his last three on 4–8 targets.',
        'Against it: two games of 0, and steady rain.'], [ESPN, NFLV, SNAP, WX]),
    ('GB @ NO', 'Noah Fant under 15 receiving yards (No)'): _r([
        'Under 15 in 7 of 10 games, and 0–19 in his last three. Juwan Johnson was cleared to play too.',
        'Against it: his snaps have risen to 83%, and he reached 33 twice.'], [ESPN, NFLV, SNAP]),
    ('GB @ NO', 'Savion Williams 10+ receiving yards (Yes)'): _r([
        '10+ in 4 of 6 games, and Christian Watson is questionable, though Matthew Golden is good to go, which can cut into his 76% share from last week.',
        'Against it: 3 and 5 in two games, and six games is a small sample.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Malachi Fields under 5 receptions (No)'): _r([
        'Under 5 catches in all 11 games (4 at most); even his 140 last week came on 4 catches.',
        'Against it: Malik Nabers is likely to play, but if he sits Fields becomes the top receiver.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Malik Nabers under 90 receiving yards (No)'): _r([
        'Under 90 in each of his last five (43–77) as his heel has limited him, and he didn’t practice until Friday.',
        'Against it: 111–165 in four straight games earlier, and he is likely to play (questionable, heel).'], [ESPN, NFLV, SNAP]),
    ('LAC @ TB', 'Omarion Hampton under 20 receiving yards (No)'): _r([
        'Under 20 in 9 of 11 games, on 0–2 targets a game.',
        'Against it: Kimani Vidal (2–4 targets a game) is out, and he had 19 last week.'], [ESPN, NFLV, SNAP]),
    ('LAC @ TB', 'Bucky Irving under 30 receiving yards (No)'): _r([
        'Under 30 in 9 of 11 games, on 2–5 targets a game.',
        'Against it: 28 and 32 in two of his last three.'], [ESPN, NFLV, SNAP]),
    ('WSH @ TEN', 'Stefon Diggs under 70 receiving yards (No)'): _r([
        'Under 70 in 9 of 10 games, and steady rain with gusts over 30 mph is expected to cut the passing.',
        'Against it: Luke McCaffrey and Antonio Williams are out, so more targets come to him (7 last week), and he had 83 three games ago.'], [ESPN, NFLV, SNAP, WX]),
    ('PHI @ ARI', 'Trey McBride 5+ receptions (Yes)'): _r([
        '5+ catches in all 12 games, on 5–14 targets.',
        'Against it: Kedon Slovis makes his first start.'], [ESPN, NFLV, SNAP]),
    ('PHI @ ARI', 'Tyler Allgeier under 100 rush + rec yards (No)'): _r([
        'Under 100 in 11 of 12 games, and Philadelphia allows 3.05 yards a carry inside (4th fewest).',
        'Against it: 96 last week on 21 carries with Bam Knight out again, and his coach says he’ll carry the load.'], [ESPN, NFLV, SNAP]),
    ('MIA @ DEN', 'Caleb Douglas 20+ receiving yards (Yes)'): _r([
        '20+ in 7 of 8 games, on 8–10 targets in each of his last four, and as a 17-point underdog Miami will throw.',
        'Against it: the cold (34°F), and Denver’s pass defense.'], [ESPN, NFLV, SNAP, WX]),
})
_pp('JAX @ CHI', 'Sam Roush', 'Yes', 'Research pass: one game as the lead tight end, and 2+ catches in only 2 of 8 games.', [
    'He takes over as Chicago’s top tight end with Colston Loveland out: 5 catches on 5 targets and 91% of the snaps last week.',
    'Against it: one game in that role, and 2+ catches in only 2 of 8 games.'], [ESPN, NFLV, SNAP])
_pp('WSH @ TEN', 'Cam Ward', 'No', 'Research pass: 39 and 43 rushing yards in two of his last three games, with rain and wind favoring the run.', [
    'Under 25 in 7 of 11 games, and Washington allows 3.70 yards a carry (8th fewest).',
    'Against it: 39 and 43 in two of his last three, and steady rain with gusts over 30 mph can turn dropbacks into scrambles.'], [ESPN, NFLV, WX])
_pp('PHI @ ARI', 'Evan Hull', 'No', 'Research pass: two games played, and Bam Knight’s absence lifts his role.', [
    '0 and 3 rushing yards in his two games.',
    'Against it: two games is too few, and with Bam Knight out he and Jerome Ford get elevated roles behind Tyler Allgeier.'], [ESPN, NFLV, SNAP])
_pp('HOU @ PIT', 'Darnell Washington', 'No', 'Research pass: under 25 in only 6 of 10 games, and his snaps rose to 77% last week.', [
    'Under 25 in 6 of 10 games, and 5 and 22 in two of his last three.',
    'Against it: 94 three games ago, his snaps rose to 77% last week, and Pat Freiermuth (questionable) is expected to play.'], [ESPN, NFLV, SNAP])
_pp('JAX @ CHI', 'Jakobi Meyers', 'No', 'Research pass: 6 catches last week without Parker Washington, and Brenton Strange is out too.', [
    'Under 6 catches in 9 of 11 games.',
    'Against it: 6 on 8 targets last week with Parker Washington out, and now Brenton Strange is out as well, which leaves him more of the targets.'], [ESPN, NFLV, SNAP])
_pp('WSH @ TEN', 'Tony Pollard', 'No', 'Research pass: steady rain and wind favor the run, and he plays 96% of the snaps.', [
    'Under 100 in 8 of 11 games, and Washington allows 3.70 yards a carry (8th fewest).',
    'Against it: 110 two games ago, 96% of the snaps last week, and steady rain with gusts over 30 mph pushes both teams toward the run.'], [ESPN, NFLV, SNAP, WX])
_pp('HOU @ PIT', 'Michael Pittman Jr.', 'No', 'Research pass: four games played, and he is questionable (expected to play).', [
    'Under 30 in 3 of his 4 games.',
    'Against it: four games is too few, and he is questionable (foot) after a full practice Friday.'], [ESPN, NFLV, SNAP])
RESEARCH.update({
    ('JAX @ CHI', 'Rome Odunze 30+ receiving yards (Yes)'): _r([
        '30+ in all 11 games (39–94), on 99% of the snaps last week, and with Colston Loveland out more of the targets stay with the receivers. Jacksonville allows 167 receiving yards a game to wide receivers (7th most).',
        'Against it: steady rain, and Jacksonville’s top corners.'], [ESPN, NFLV, SNAP, WX]),
    ('WSH @ TEN', 'Treylon Burks under 40 receiving yards (No)'): _r([
        'Under 40 in 6 of 9 games, and 18–30 in his last three on 2–3 targets. Steady rain with gusts over 30 mph is expected to cut the passing.',
        'Against it: Luke McCaffrey and Antonio Williams are out, so more targets can come his way, and he had 66 and 81 earlier.'], [ESPN, NFLV, SNAP, WX]),
})
_pp('HOU @ PIT', 'Marvin Harrison Jr.', 'No', 'Research pass: his snaps rose to 68% last game (63 yards), and Kayshon Boutte is out.', [
    'Under 40 in 6 of 8 games.',
    'Against it: 63 on 4 targets last game as his snaps rose to 68%, and with Kayshon Boutte out his role grows further; he is questionable (hamstring) after a full practice Friday.'], [ESPN, NFLV, SNAP])
_pp('HOU @ PIT', 'Germie Bernard', 'No', 'Research pass: 40 and 58 in his last two games, and under 40 in only 6 of 10.', [
    'Under 40 in 6 of 10 games, and rain with gusts near 40 mph is expected.',
    'Against it: 40 and 58 in his last two (both losers for this line), and he plays 77–95% of the snaps.'], [ESPN, NFLV, SNAP, WX])
RESEARCH[('HOU @ PIT', 'DK Metcalf under 4 receptions (No)')] = _r([
    'Under 4 catches in 7 of 11 games, and 1–3 in each of his last four on 4–6 targets. Rain with gusts near 40 mph is expected.',
    'Against it: 4+ in four games (11 once), and Pittsburgh’s receiver room is thin, though Michael Pittman Jr. (questionable) is expected to play.'], [ESPN, NFLV, SNAP, WX])
# ---- Sunday re-check (Sun Dec 6, ~5:20 AM CT): prices, the last injury news and the kickoff forecast again ----
RESEARCH.update({
    ('HOU @ PIT', 'Rico Dowdle under 70 rush + rec yards (No)'): _r([
        'Under 70 in 6 of 8 games, and 34 in two of his last three, with Jaylen Warren back.',
        'Against it: 74 last week on 11 carries, and Sunday’s forecast has rain with gusts near 40 mph in Pittsburgh, which pushes both teams toward the run.'],
        [ESPN, NFLV, SNAP, WX], 'Pass', 'Research pass: gusts near 40 mph and rain in Pittsburgh push the game toward the run.'),
    ('HOU @ PIT', 'Jaylen Warren under 80 rushing yards (No)'): _r([
        '15, 28 and 46 in his last three as Rico Dowdle took a share.',
        'Against it: under 80 in only 6 of 11 games (five of 93–143), and gusts near 40 mph with rain push the game toward the run.'],
        [ESPN, NFLV, SNAP, WX], 'Pass', 'Research pass: under 80 in only 6 of 11 games, and the wind and rain in Pittsburgh favor the run.'),
    ('CIN @ CLE', 'Quinshon Judkins 30+ rushing yards (Yes)'): _r([
        '30+ in 8 of 10 games, and 38–43 in each of his last three on 10–15 carries. Cincinnati puts the fifth-fewest defenders in the box on runs, and rain with gusts near 35 mph favors the run.',
        'Against it: he shares the backfield (34–47% of the snaps), and as a 7-point underdog Cleveland may have to throw.'], [ESPN, NFLV, SNAP, WX]),
    ('CIN @ CLE', 'Ja\'Marr Chase under 9 receptions (No)'): _r([
        'Under 9 catches in 7 of 11 games, and 5 and 1 in his last two. Rain with gusts near 35 mph is expected, and as a 7-point favorite Cincinnati can lean on the run.',
        'Against it: 10–11 catches in three straight games before that.'], [ESPN, NFLV, WX]),
    ('CIN @ CLE', 'KC Concepcion Jr. 3+ receptions (Yes)'): _r([
        '3+ catches in 9 of 11 games, on 8 targets in each of his last two. Malachi Corley is out and Denzel Boston (quadriceps) is trending toward inactive.',
        'Against it: rain with gusts near 35 mph is expected to cut the passing.'], [ESPN, NFLV, SNAP, WX]),
    ('CIN @ CLE', 'Jerry Jeudy 10+ receiving yards (Yes)'): _r([
        '10+ in 8 of 10 games, and 37–74 in his last three on 4–8 targets.',
        'Against it: two games of 0, and rain with gusts near 35 mph.'], [ESPN, NFLV, SNAP, WX]),
    ('JAX @ CHI', 'Luther Burden III 40+ receiving yards (Yes)'): _r([
        '40+ in 9 of 11 games, and his snaps jumped to 80% last week once Colston Loveland left (44 on 7 targets). Jacksonville allows 167 receiving yards a game to wide receivers (7th most).',
        'Against it: Sunday’s forecast has steady rain in Chicago (about 0.15 inches over the game), and he had 10 two games ago.'], [ESPN, NFLV, SNAP, WX]),
    ('JAX @ CHI', 'Rome Odunze 30+ receiving yards (Yes)'): _r([
        '30+ in all 11 games (39–94), on 99% of the snaps last week, and with Colston Loveland out more of the targets stay with the receivers.',
        'Against it: steady rain in Chicago (about 0.15 inches over the game), and Jacksonville’s top corners.'], [ESPN, NFLV, SNAP, WX]),
    ('BUF @ NE', 'DeMario Douglas under 4 receptions (No)'): _r([
        'Under 4 in 7 of 11 games, and on 3 targets in three of his last four. Romeo Doubs was activated from injured reserve Saturday, which adds a receiver.',
        'Against it: 4+ in four games, and as a 9-point underdog New England may throw more.'], [ESPN, NFLV, SNAP]),
})
# lines that moved onto the card with Sunday's prices, and Monday's game (DAL @ SEA) on Saturday's final designations
for g, pl, sd, why, notes, src in [
    ('HOU @ PIT', 'Rico Dowdle', 'No', 'Research pass: gusts near 40 mph and rain in Pittsburgh push the game toward the run.',
     ['Under 50 rushing yards in 6 of 8 games.', 'Against it: 71 last week, and Sunday’s forecast in Pittsburgh (rain, gusts near 40 mph) pushes both teams toward the run.'], [ESPN, NFLV, SNAP, WX]),
    ('JAX @ CHI', 'Stephen Carlson', 'No', 'Research pass: two games of receiving this season.',
     ['0 and 30 in his two games with a target.', 'Against it: two games is too few, and his snaps rose to 47% last week.'], [ESPN, NFLV, SNAP]),
    ('CIN @ CLE', 'Jerry Jeudy', 'No', 'Research pass: 74 and 70 in two of his last three games.',
     ['Under 40 in 7 of 10 games, and the wind and rain in Cleveland cut the passing.', 'Against it: 74 and 70 in two of his last three, on 4–8 targets.'], [ESPN, NFLV, SNAP, WX]),
    ('GB @ NO', 'Audric Estime', 'No', 'Research pass: four games played.',
     ['Under 30 in 3 of his 4 games.', 'Against it: four games is too few, and he had 72 three games ago.'], [ESPN, NFLV, SNAP]),
    ('GB @ NO', 'Juwan Johnson', 'No', 'Research pass: under 30 in only 5 of 10 games.',
     ['34, 28 and 0 in his last three.', 'Against it: under 30 in only 5 of 10 games, with four games of 53–66.'], [ESPN, NFLV, SNAP]),
    ('LAC @ TB', 'Ted Hurst III', 'No', 'Research pass: 56 and 46 in his last two games.',
     ['Under 40 in 6 of 10 games, and Jalen McMillan may return from injured reserve.', 'Against it: 56 and 46 in his last two on 6–7 targets, at 64–66% of the snaps.'], [ESPN, NFLV, SNAP]),
    ('LAC @ TB', 'Bucky Irving', 'Yes', 'Research pass: 10+ receiving yards in only 6 of 11 games.',
     ['28, 32 and 13 in his last three.', 'Against it: 10+ in only 6 of 11 games, and Los Angeles faces the sixth-fewest pass attempts.'], [ESPN, NFLV, SNAP]),
    ('WSH @ TEN', 'Jayden Daniels', 'No', 'Research pass: the rain and wind in Nashville favor his running.',
     ['Under 50 in 6 of 9 games.', 'Against it: 55, 69 and 103 in three games, and rain with gusts over 30 mph favors runs and scrambles.'], [ESPN, NFLV, WX]),
    ('PHI @ ARI', 'Elijah Moore', 'No', 'Research pass: four games played.',
     ['Under 20 in 3 of his 4 games.', 'Against it: four games is too few, he had 57 last game, and Dallas Goedert is out.'], [ESPN, NFLV, SNAP]),
    ('MIA @ DEN', 'Evan Engram', 'Yes', 'Research pass: 10+ in only 6 of 11 games, and 0 last week.',
     ['33 and 74 in two of his last three.', 'Against it: 10+ in only 6 of 11 games, 0 on 2 targets last week, and Miami faces the second-fewest pass attempts.'], [ESPN, NFLV, SNAP]),
    ('CAR @ MIN', 'Jalen Coker', 'No', 'Research pass: 162 yards last week.',
     ['Under 70 in 7 of 10 games.', 'Against it: 162 last week, and 138 and 97 earlier, on 4–7 targets; Minnesota blitzes the most of any defense.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Keenan Allen', 'No', 'Research pass: Deebo Samuel’s absence leaves him more targets, and he was under 50 in only 7 of 11.',
     ['13 and 38 in his last two.', 'Against it: under 50 in only 7 of 11 games, 61 three games ago, and with Deebo Samuel out more targets come his way.'], [ESPN, NFLV, SNAP]),
    ('HOU @ PIT', 'Tank Dell', 'No', 'Research pass: five games played, and he is questionable (expected to play).',
     ['Under 50 in 3 of 5 games.', 'Against it: five games is too few, he had 64 last game, and he is questionable.'], [ESPN, NFLV, SNAP]),
]:
    _pp(g, pl, sd, why, notes, src)
RESEARCH.update({
    ('SF @ NYG', 'Devin Singletary under 60 rushing yards (No)'): _r([
        'Under 60 in all 8 games (41 at most), and San Francisco allows 3.49 yards a carry (5th fewest). In his one game as the lead back (Week 9, 21 carries) he had 41.',
        'Against it: with Cam Skattebo out he takes the lead role again, and 20 carries at his best rate would reach 60.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Christian McCaffrey under 6 receptions (No)'): _r([
        'Under 6 catches in 9 of 11 games, and 2–5 in his last three; New York allows 3.5 catches a game to running backs (5th fewest).',
        'Against it: Deebo Samuel is out, which leaves more short targets, and he had 6 and 9 in two games.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Kaelon Black under 50 rushing yards (No)'): _r([
        'Under 50 in 7 of 11 games, and his role has shrunk: 16% of the snaps and 3 carries last week, 8 and 6 yards in his last two.',
        'Against it: 53–70 in three games when he had 11+ carries.'], [ESPN, NFLV, SNAP]),
    ('WSH @ TEN', 'Dyami Brown under 25 receiving yards (No)'): _r([
        'Under 25 in 6 of 7 games, and he returns from injured reserve into rain with gusts over 30 mph.',
        'Against it: Luke McCaffrey is out, and his role on return is unknown.'], [ESPN, NFLV, SNAP, WX]),
    ('PHI @ ARI', 'Tyler Allgeier under 20 receiving yards (No)'): _r([
        'Under 20 in 10 of 12 games, and Philadelphia allows the fewest receiving yards to running backs (18.4 a game).',
        'Against it: with Bam Knight and Jeremiyah Love out he is close to the only back, and Kedon Slovis may check down more.'], [ESPN, NFLV, SNAP]),
    ('MIA @ DEN', 'Pat Bryant 2+ receptions (Yes)'): _r([
        '2+ catches in 6 of 7 games, and 3–4 in each of his last four on 4–7 targets.',
        'Against it: Miami faces the second-fewest pass attempts, and a big Denver lead means more handoffs.'], [ESPN, NFLV, SNAP]),
    ('CIN @ CLE', 'Harold Fannin Jr. under 60 receiving yards (No)'): _r([
        'Under 60 in 8 of 11 games, he was cleared from the concussion protocol, and rain with gusts near 35 mph is expected.',
        'Against it: 91 two games ago and 154 before that, on 7–12 targets in his big games.'], [ESPN, NFLV, SNAP, WX]),
    ('BUF @ NE', 'Josh Allen under 40 rushing yards (No)'): _r([
        'Under 40 in 8 of 11 games, and 5 and 0 two games ago and three games ago.',
        'Against it: 43 last week and 121 once, and New England allows 4.66 yards a carry outside (15th most).'], [ESPN, NFLV, SNAP]),
    ('HOU @ PIT', 'Xavier Hutchinson under 40 receiving yards (No)'): _r([
        'Under 40 in 7 of 11 games, 13 and 11 in his last two, and Sunday’s forecast has gusts near 40 mph in Pittsburgh.',
        'Against it: Kayshon Boutte and Nikko Remigio are out, so more targets can come his way (Tank Dell, questionable, is expected to play); 58 three games ago.'], [ESPN, NFLV, SNAP, WX]),
    ('HOU @ PIT', 'DK Metcalf under 50 receiving yards (No)'): _r([
        'Under 50 in 7 of 11 games, and gusts near 40 mph are expected to cut the passing.',
        'Against it: 54 three games ago; Michael Pittman Jr. (questionable) is expected to play.'], [ESPN, NFLV, SNAP, WX]),
    # DAL @ SEA (Monday; Seattle, 49°F, dry, wind 14 mph with gusts near 35). Saturday: Jadarian Price (torn ACL) is out for the season, so Zach Charbonnet is Seattle's lead back;
    # Dallas is without Jake Ferguson, Jonathan Mingo and KaVontae Turpin; Cooper Kupp was cleared. Dak Prescott and Sam Darnold start.
    ('DAL @ SEA', 'Zach Charbonnet 60+ rushing yards (Yes)'): _r([
        'With Jadarian Price out for the season he is Seattle’s lead back, and Dallas allows the most yards a carry in the league (5.10) and 145 rushing yards a game. 77, 94 and 58 in his last three on 15–20 carries.',
        'Against it: 58 last game, one short, and only four games of logs at this role.'], [ESPN, NFLV, SNAP]),
    ('DAL @ SEA', 'Javonte Williams under 80 rushing yards (No)'): _r([
        'Under 80 in 8 of 12 games, and Seattle allows the fewest yards a carry in the league (3.31) and 2.84 inside (2nd fewest).',
        'Against it: 101 on 29 carries last game, and three games of 98–155.'], [ESPN, NFLV, SNAP]),
    ('DAL @ SEA', 'George Pickens 4+ receptions (Yes)'): _r([
        '4+ catches in 8 of 11 games, and 5–11 in each of his last three on 9–18 targets. Jake Ferguson, Jonathan Mingo and KaVontae Turpin are all out, which leaves the targets to him and CeeDee Lamb.',
        'Against it: Seattle faces the 11th-fewest pass attempts, and he had 2 catches in two games.'], [ESPN, NFLV, SNAP]),
    ('DAL @ SEA', 'AJ Barner 15+ receiving yards (Yes)'): _r([
        '15+ in 7 of 11 games, 19 and 16 in his last two, on 100% of the snaps last game; his target share runs higher against the blitz.',
        'Against it: 7 three games ago, and four games of 8–13.'], [ESPN, NFLV, SNAP]),
    ('DAL @ SEA', 'Cooper Kupp 2+ receptions (Yes)'): _r([
        '2+ catches in 8 of 11 games, and he was cleared Saturday after a limited week (hip).',
        'Against it: 1 catch in three games, including two games ago, and the hip limited him in practice.'], [ESPN, NFLV, SNAP]),
})
_pp('JAX @ CHI', 'Kyle Monangai', 'No', 'Research pass: six games, two of them 100+.',
    ['Under 40 in 3 of his 6 games, and 18 and 15 in his last two behind D\'Andre Swift.', 'Against it: 146 and 100 in two games, and steady rain favors the run.'], [ESPN, NFLV, SNAP, WX])
_pp('HOU @ PIT', 'Pat Freiermuth', 'No', 'Research pass: under 25 in only 4 of 11 games.',
    ['1 yard last week.', 'Against it: under 25 in only 4 of 11 games (30–46 in six), and he is expected to play through an illness (questionable).'], [ESPN, NFLV, SNAP])
RESEARCH.update({
    ('LAC @ TB', 'Bucky Irving under 120 rushing yards (No)'): _r([
        'Under 120 in 8 of 11 games, and Los Angeles allows 3.9 yards a carry.',
        'Against it: 144 last week, and 165 and 170 earlier, on 15–27 carries.'], [ESPN, NFLV, SNAP]),
    ('WSH @ TEN', 'Daniel Bellinger under 15 receiving yards (No)'): _r([
        'Under 15 in 9 of 11 games, 6, 5 and −1 in his last three, and rain with gusts over 30 mph is expected.',
        'Against it: 16 and 36 in two games, and Chimere Dike’s absence frees some targets.'], [ESPN, NFLV, SNAP, WX]),
    ('CAR @ MIN', 'Justin Jefferson under 9 receptions (No)'): _r([
        'Under 9 catches in 9 of his 10 games.',
        'Against it: 9, 7 and 8 in his last three on 9–13 targets, and if Jordan Addison (thumb, a realistic chance to play) sits again more of them come to him.'], [ESPN, NFLV, SNAP]),
    ('HOU @ PIT', 'Jaylen Warren under 4 receptions (No)'): _r([
        'Under 4 catches in 8 of 11 games, and gusts near 40 mph are expected to cut the passing.',
        'Against it: 5 catches in three games, and backs catch more short passes when the wind keeps the ball near the line.'], [ESPN, NFLV, SNAP, WX]),
})
_pp('HOU @ PIT', 'Mason Rudolph', 'No', 'Research pass: one start this season.',
    ['Under 10 rushing yards in all four games he has played.', 'Against it: one start among them, and the wind in Pittsburgh can turn dropbacks into scrambles.'], [ESPN, NFLV, SNAP, WX])
RESEARCH[('JAX @ CHI', 'Chris Rodriguez Jr. under 70 rushing yards (No)')] = _r([
    'Under 70 in all 11 games (55 at most), and Chicago puts the fifth-most defenders in the box on runs.',
    'Against it: Bhayshul Tuten is out again, so he leads the backfield (12 carries last week), and steady rain favors the run.'], [ESPN, NFLV, SNAP, WX])
_pp('HOU @ PIT', 'Woody Marks', 'No', 'Research pass: under 20 in only 6 of 10 games, and 35 on 7 targets last game.',
    ['4 and 15 in two of his last three.', 'Against it: under 20 in only 6 of 10 games, 35 on 7 targets last game, and with Nikko Remigio and Kayshon Boutte out more short targets can come his way.'], [ESPN, NFLV, SNAP])
# Sun Dec 6, 8:25 AM CT re-pull: lines that moved onto the card with the morning prices
for g, pl, sd, why, notes, src in [
    ('GB @ NO', 'Jordyn Tyson', 'No', 'Research pass: four games played.',
     ['Under 60 in 3 of his 4 games.', 'Against it: four games is too few, and he had 80 on 13 targets in one of them.'], [ESPN, NFLV, SNAP]),
    ('HOU @ PIT', 'Tank Dell', 'Yes', 'Research pass: five games played, and he is questionable (expected to play).',
     ['2+ catches in 4 of 5 games, and 3–4 in each of his last three.', 'Against it: five games is too few, his snaps sit near 47%, and he carries a shoulder injury into the game.'], [ESPN, NFLV, SNAP]),
]:
    _pp(g, pl, sd, why, notes, src)
RESEARCH.update({
    ('JAX @ CHI', 'Luther Burden III under 80 receiving yards (No)'): _r([
        'Under 80 in 8 of 11 games, 10 and 44 in his last two, and steady rain is expected in Chicago.',
        'Against it: 97 three games ago and 130 before that, and his snaps rose to 80% last week.'], [ESPN, NFLV, SNAP, WX]),
    ('JAX @ CHI', 'Chris Rodriguez Jr. under 2 receptions (No)'): _r([
        'Under 2 catches in 10 of 11 games, on 0–2 targets a game.',
        'Against it: with Bhayshul Tuten out he leads the backfield, and Brenton Strange and Parker Washington are out too, which leaves more short targets.'], [ESPN, NFLV, SNAP]),
    ('CIN @ CLE', "Ja'Marr Chase under 100 receiving yards (No)"): _r([
        'Under 100 in 8 of 11 games, 31 and 15 in his last two, and rain with gusts near 35 mph is expected; Tee Higgins is expected to play.',
        'Against it: 141, 155 and 231 in three straight games before that, and Joe Burrow is in line to start.'], [ESPN, NFLV, SNAP, WX]),
    ('GB @ NO', 'Jordan Love under 10 rushing yards (No)'): _r([
        'Under 10 in 9 of 11 games, and Josh Jacobs is slated to return, which keeps the runs with the backs.',
        'Against it: 12 and 13 in two games, one of them three games ago.'], [ESPN, NFLV, SNAP]),
    ('SF @ NYG', 'Isaiah Likely under 70 receiving yards (No)'): _r([
        'Under 70 in 7 of 11 games, 35 and 30 in his last two on 2–3 targets, and Malik Nabers is likely to play.',
        'Against it: under 70 in only 7 of 11 games (78–127 in four), and 127 three games ago.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 70 in only 7 of 11 games, and 127 three games ago.'),
    ('SF @ NYG', 'Christian McCaffrey under 50 receiving yards (No)'): _r([
        'Under 50 in 8 of 11 games, 13 and 26 in his last two, and New York allows 25.5 receiving yards a game to running backs (6th fewest).',
        'Against it: 161 three games ago, and Deebo Samuel’s absence leaves more short targets.'], [ESPN, NFLV, SNAP]),
    ('LAC @ TB', 'Omarion Hampton under 90 rushing yards (No)'): _r([
        'Under 90 in 8 of 11 games, and Tampa Bay puts the third-most defenders in the box on runs.',
        'Against it: 105, 89 and 100 in his last three, on 14–22 carries, with Kimani Vidal out.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: 105 and 100 in two of his last three games, with Kimani Vidal out.'),
    ('LAC @ TB', 'Quentin Johnston under 40 receiving yards (No)'): _r([
        '6, 9 and 22 in his last three on 1–3 targets.',
        'Against it: under 40 in only 6 of 10 games, and 57 and 58 earlier.'],
        [ESPN, NFLV, SNAP], 'Pass', 'Research pass: under 40 in only 6 of 10 games.'),
    ('WSH @ TEN', 'Austin Ekeler 15+ rushing yards (Yes)'): _r([
        '15+ in 6 of 8 games and 26–41 in each of his last three, and steady rain with gusts over 30 mph favors the run. He has no designation.',
        'Against it: 6–9 carries a game and his snaps fell to 31% last week; −1 and 3 in two games.'], [ESPN, NFLV, SNAP, WX]),
    ('MIA @ DEN', 'Caleb Douglas under 5 receptions (No)'): _r([
        'Under 5 catches in 6 of 8 games, 2–3 in each of his last three, and Denver allows few completions to receivers.',
        'Against it: 8–10 targets a game, and Jared Wayne is out, which leaves him even more of them.'], [ESPN, NFLV, SNAP]),
    ('CAR @ MIN', 'Jordan Mason under 2 receptions (No)'): _r([
        'Under 2 catches in 6 of 7 games, on one target in each of his last four.',
        'Against it: 2 catches once, and Jordan Addison may sit again.'], [ESPN, NFLV, SNAP]),
})
_pp('SF @ NYG', 'Gregory Desrosiers', 'No', 'Research pass: three games and almost no snaps.',
    ['Under 15 in 2 of his 3 games.', 'Against it: three games is too few, and with Cam Skattebo out his role behind Devin Singletary is new.'], [ESPN, NFLV, SNAP])
_pp('HOU @ PIT', 'Germie Bernard', 'Yes', 'Research pass: 0 and 1 catch in two of his last three games, with gusts near 40 mph expected.',
    ['2+ catches in 7 of 10 games, on 77–95% of the snaps.', 'Against it: 0 and 1 in two of his last three, and wind with rain is expected to cut the passing.'], [ESPN, NFLV, SNAP, WX])
RESEARCH[('SF @ NYG', 'Malik Nabers under 80 receiving yards (No)')] = _r([
    'Under 80 in each of his last five (43–77) while the heel has limited him; he is questionable but likely to play.',
    'Against it: under 80 in only 7 of 11 games, with 111–165 in four straight games earlier.'], [ESPN, NFLV, SNAP])
# Sun Dec 6, 6:47 PM CT re-price (rules v3.1: a final needs our middle 5+ points above the price). New HOU @ PIT leans; all receivers active.
RESEARCH[('HOU @ PIT', 'Jaylen Warren under 30 receiving yards (No)')] = _r([
    'Under 30 in each of his last three games (26, 1, 0) as his snaps settled near two-thirds, and with Mason Rudolph starting and gusts near 40 mph the plan leans on short runs.',
    'Against it: 33 to 49 in four games and 87 once, and wet games push quick throws to the backs.'], [ESPN, NFLV, SNAP, WX])
RESEARCH[('HOU @ PIT', 'Dalton Schultz under 40 receiving yards (No)')] = _r([
    'Under 40 in 8 of 11 games and 11, 11 and 26 in his last three; Tank Dell and Marvin Harrison Jr. are active, so the targets spread out, and rain with gusts near 40 mph is expected.',
    'Against it: Kayshon Boutte and Nikko Remigio are out, 42 and 45 in two of his last five, and 140 once.'], [ESPN, NFLV, SNAP, WX])
RESEARCH[('HOU @ PIT', 'Xavier Hutchinson 10+ receiving yards (Yes)')] = _r([
    '10+ in all 11 games while playing about 80% of the snaps.',
    'Against it: 11 and 13 in two of his last three on three targets each, Dell and Harrison are back, and rain with gusts near 40 mph is expected.'], [ESPN, NFLV, SNAP, WX])
# Mon Dec 7, 8:02 AM CT re-price (rules v3.2: probability first; price drops a final only over 75c or above our own number).
RESEARCH[('DAL @ SEA', 'Zach Charbonnet under 25 receiving yards (No)')] = _r([
    'Under 25 in all four games he has played (12 at most), on three or fewer catches each time; Seattle throws to its backs less than most teams.',
    'Against it: only four games of evidence, and with Jadarian Price out for the season he is the lead back, which can add passing-down snaps.'], [ESPN, NFLV, SNAP, WX])
