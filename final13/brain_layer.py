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
    'DET @ ATL': (True, 'Jared Goff (DET) and Michael Penix Jr. (ATL) start; neither is on the injury report (ESPN, Wed Dec 2).'),
    'JAX @ CHI': (True, 'Trevor Lawrence (JAX) starts; Caleb Williams (finger) was a full participant in Wednesday’s practice.'),
    'CIN @ CLE': (True, 'Joe Burrow (ankle) is questionable and expected to play; Shedeur Sanders takes over as Cleveland’s starter (Deshaun Watson, knee, is on injured reserve).'),
    'GB @ NO': (True, 'Jordan Love (GB) starts; Spencer Rattler is in line to start for New Orleans (Tyler Shough, shoulder, is out).'),
    'SF @ NYG': (True, 'Brock Purdy (ankle) is questionable, with Mac Jones behind him; J.J. McCarthy (NYG) starts.'),
    'LAC @ TB': (True, 'Justin Herbert is still in the concussion protocol (questionable), with DJ Uiagalelei behind him; Baker Mayfield (TB) starts.'),
    'WSH @ TEN': (True, 'Jayden Daniels (WAS) and Cam Ward (TEN) start; neither is on the injury report (ESPN, Wed Dec 2).'),
    'PHI @ ARI': (True, 'Joe Milton III starts for Philadelphia again; Carson Beck (back) is doubtful, and Arizona is preparing Kedon Slovis to start (ESPN, Wed Dec 2).'),
    'MIA @ DEN': (True, 'Kyle McCord starts for Miami again (Malik Willis, abdomen, is on injured reserve); Bo Nix (DEN) starts.'),
    'CAR @ MIN': (True, 'Bryce Young (CAR) starts; Kirk Cousins has started Minnesota’s last three games.'),
    'BUF @ NE': (True, 'Josh Allen (BUF) starts; Drake Maye (lower leg) is out, and Tommy DeVito started New England’s last two games.'),
    'HOU @ PIT': (True, 'C.J. Stroud (HOU) starts; Mason Rudolph started Pittsburgh’s last game and tops its depth chart.'),
    'DAL @ SEA': (True, 'Dak Prescott (DAL) starts; Sam Darnold started Seattle’s last game (Drew Lock, elbow, is on injured reserve).'),
}
# a team starting a backup, and how many of its last 3 games he started (nflverse, most pass attempts). His team's receiving lines
# stay leans until he has started 2 of the last 3.
BACKUP = {'PHI': {'name': 'Joe Milton III', 'recent': 3}, 'MIA': {'name': 'Kyle McCord', 'recent': 3}, 'MIN': {'name': 'Kirk Cousins', 'recent': 3},
          'NE': {'name': 'Tommy DeVito', 'recent': 2}, 'CLE': {'name': 'Shedeur Sanders', 'recent': 1}, 'NO': {'name': 'Spencer Rattler', 'recent': 0},
          'PIT': {'name': 'Mason Rudolph', 'recent': 1}}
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
ESPN = {'t': 'ESPN NFL injuries, Thu Dec 3 4:13 AM CT (Thursday’s game: final designations, posted Wed Dec 2)', 'u': INJ_URL}
NFLV = {'t': 'nflverse player stats, 2026 Weeks 1–12', 'u': 'https://github.com/nflverse/nflverse-data/releases/tag/stats_player'}
WX = {'t': 'Open-Meteo kickoff forecast, Wed Dec 2', 'u': 'https://open-meteo.com/'}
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
