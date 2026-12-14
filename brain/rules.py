"""Wedge pick rules v3, from Sunday of Week 12 (set by the owner Fri Nov 27, 2026), with the research method Independent Sports
Research v1 (brain/ISR_Clone_v1_2026-11-24.md, checks in brain/isr.py). v2 (below) picked Wednesday-Friday of Week 12, which stay as posted.

What v3 changes from v2:
  RESEARCH  the research checks and the hand research follow the new method (brain/isr.py); the earlier method's checks
            (brain/gates.py) and its projection inside Wedge % are retired from Sunday of Week 12.
  PATH B    the 70% bar and the 75c cap stay. A line priced 50-75c that misses the bar can still be a final line IF AND ONLY IF
            our number is statistically significantly above its break-even (price + fee): brain/sig.py, a one-sided 95% test
            that uses how much of the model's edge has held up on graded weeks, not just the model's own range.
  MARKETS   the method's full list where Kalshi lists it (brain/isr.py ELIGIBLE); markets the model doesn't price are read
            at the market's number and reach the card only on a research case.
  CARD      up to five lines a game (the method's five, or fewer when the evidence is thin), one per player.

v2, from Week 12 (set Mon Nov 23, 2026), under the master prompt of Nov 23 (brain/Master_Prompt_2026-11-23.txt):

What changed from v1 (Weeks 7-11, which stay as posted and graded):
  v1 ranked lines by edge: Final = the low end of our number beats the price after fees, Lean = the middle does.
  v2 ranks lines by the chance the exact line settles a winner; price and value are separate and secondary.

Settings the owner chose Mon Nov 23 (session settings in the prompt's terms, so they can change week to week):
  CAP     a line priced above 75c is passed on price, however likely it is.
  QB      games with a backup quarterback are no longer left off; the change is a research factor (see qb_hold).
  MIX     no under/over quota: unders and overs compete on chance alone.
Wedge's own bars (the prompt has no fixed numbers, so these are Wedge's conversions, disclosed on the site):
  BAR     70%: Final = the low end of our range is 70%+, Lean = our middle is 70%+.
  Card    one line per player, up to four per game, best chance first (unchanged from v1).
The research checks (role, game script, late work) and the hand research still veto a line, as in v1."""
import sys as _sys
_sys.path.insert(0, '/home/claude/wedger/brain'); import sig as SIG
VERSION = 'v3.2'
SINCE = 'Week 12 Sunday'
# v3.1 (Sun Dec 6, after Week 13's Sunday daytime games; the owner asked to learn from the losses): a final also needs room against the
# price. Graded finals, Weeks 12-13, with our middle under 5 points above the price: 72 lines, 66% won at an average 73.5c (-492c);
# 5+ points: 13 lines, 85% won (+166c). EDGE = 0 restores v3.
EDGE = 5          # points: our middle number minus the price (cents), for a path-A final
EDGE_SINCE = 'Week 13 Sunday night'
# v3.2 (Mon Dec 7, set by the owner): probability first, price second. Lines are screened and ranked on their chance; only then does price
# apply, and it removes a final only when the line costs more than 75c or more than our own number says it's worth (our middle under the
# price, like Josh Allen under 40 and Chase under 100 on Sunday). Price and payout break ties in the ranking. The 5-point room of v3.1 is off.
EDGE = 0
EDGE_SINCE = 'Week 13 Monday'
# v3.3 (Mon Dec 14, 12:44 AM CT, set by the owner after the Week 14 model review): Wedge % is now v7 (bt/cal_v7.json), which keeps only
# the part of the lens's move away from the market that has held up on graded lines (so far almost none: our number sits at about the
# market's). The owner chose "Likeliest at honest odds": the beat-the-price check is off (EDGE = None). A final is a line whose honest
# chance is 70%+ at the low end, priced 75c or less, passing every research check; the page says plainly that the price can sit a cent
# or two above our number. EDGE = 0 restores v3.2.
EDGE = None
EDGE_SINCE = 'Week 14 Monday'
VERSION = 'v3.3'
CAP = 75          # cents, the ask
BAR = 70          # percent chance
FLOOR = 50        # cents: the lowest price path B can use (2.0x)
PER_GAME = 5
FEE = 2           # cents a contract, used only for the value read
VETO = ('ROLE', 'SCRIPT', 'LATE')
LBL = {'ROLE': 'role check', 'SCRIPT': 'game-script check', 'LATE': 'late-work check'}


def qb_hold(stat, backup):
    """A team starting a backup: its receiving lines can be at most a lean unless the backup started 2 of the team's last 3 games,
    so the role check's last-3 window already reflects him (the prompt: don't use a previous quarterback's behavior for the starter's).
    backup = None, or {'name': ..., 'recent': starts in the last 3, 'note': ...}. Returns the condition text, or ''."""
    if not backup or stat not in ('rec', 'recyd'): return ''
    if backup.get('recent', 0) >= 2: return ''
    return f"Only a lean while {backup['name']} starts: his team's catch logs mostly come from another quarterback."


def decide(x, stat, backup=None, status=''):
    """x: one rung and side, with ask (cents), lo/mid/hi (percent chance) and chk (research checks).
    status: the player's injury designation. -> (call, note); for a lean the note is its open condition."""
    c = x['chk']
    if x['mid'] < BAR: return 'Pass', ''
    fails = [n for n in VETO if not c[n]['pass']]
    if fails: return 'Pass', f"Likely enough (ours {x['lo']:.0f}–{x['hi']:.0f}%) but fails the " + ', '.join(LBL[f] for f in fails) + '.'
    if x['ask'] > CAP: return 'Pass', f"Likely enough (ours {x['lo']:.0f}–{x['hi']:.0f}%) but priced {x['ask']}¢, above the {CAP}¢ cap."
    hold = qb_hold(stat, backup)
    if status == 'Questionable': hold = (f"Only if he plays (questionable). " + hold).strip()
    thin = EDGE is not None and x['mid'] - x['ask'] < EDGE
    if x['lo'] >= BAR and not hold and not thin: return 'Final line', ''
    if thin: hold = (hold + f" Priced above our number: our middle ({x['mid']:.0f}%) is under the {x['ask']}¢ price, so it stays a lean; a final needs {x['ask'] + EDGE}% or a lower price.").strip()
    if x['lo'] < BAR: hold = (hold + f" Our low end is {int(x['lo'])}%; a final needs {BAR}%.").strip()
    return 'Conditional lean', hold


def significant(x):
    """path B: 50-75c and our number significantly above the break-even (brain/sig.py). -> (ok, lower bound %)"""
    if x.get('mkt') is None: return False, None
    return SIG.passes(x['ask'], x['mkt'], x['mid'], x.get('lo'), x.get('hi'))


def decide3(x, stat, backup=None, status=''):
    """v3: v2's call, then path B for a line that misses the bar. A path-B line carries x['path'] = 'B' and its lower bound."""
    call, note = decide(x, stat, backup, status)
    x['path'] = 'A' if call != 'Pass' else ''
    ok, lb = significant(x); x['sig_low'] = None if lb is None else round(lb, 1)
    if call == 'Final line' or not ok: return call, note
    c = x['chk']
    if any(not c[n]['pass'] for n in VETO) or qb_hold(stat, backup) or status == 'Questionable': return call, note
    x['path'] = 'B'
    return 'Final line', (f"Under the {BAR}% bar, but our number is significantly above the price: at 95% confidence it is at least "
                          f"{lb:.0f}%, against the {x['ask'] + FEE}% the price needs.")


def cond(x, call, note):
    """the condition line on a play"""
    if call == 'Final line' and x.get('path') == 'B': return "Holds while our number stays significantly above the price's break-even and the news holds."
    if call == 'Final line': return f"Holds as a final line up to {CAP}¢ while the news holds."
    return note or f"Becomes a final line if the low end of our number reaches {BAR}%."


def vs(x, alt, thr_x, thr_alt):
    """one line against the player's strongest other rung"""
    if not alt: return ''
    if key(alt) <= key(x): d = 'this one is likelier'
    elif alt['ask'] > CAP: d = f"that one is likelier but priced above the {CAP}¢ cap"
    else: d = 'that one is likelier but fails a check'
    return f"Picked over {thr_alt} ({alt['side']} {alt['ask']}¢, ours {alt['lo']:.0f}–{alt['hi']:.0f}%): {d}."


def why_not(y, cap=CAP):
    """why a rung isn't the card line, for the alternatives table: chance first, then the checks, then the cap"""
    if y['mid'] < BAR: return f"Less likely: ours {y['lo']:.0f}–{y['hi']:.0f}%, under the {BAR}% bar."
    bad = [LBL[n] for n in VETO if not y['chk'][n]['pass']]
    if bad: return 'Likely enough but fails the ' + ', '.join(bad) + '.'
    if y['ask'] > cap: return f"Likelier (ours {y['mid']:.0f}%) but priced {y['ask']}¢, above the {cap}¢ cap."
    return f"Close: ours {y['lo']:.0f}–{y['hi']:.0f}%, a little less likely at the low end."


def passed_move(y):
    """what would put a passed player's closest rung on the card"""
    if y['ask'] > CAP: return f"Back in play if the price drops to {CAP}¢ or less."
    if y['mid'] < BAR: return f"Our number tops out at {y['mid']:.0f}% inside the {CAP}¢ cap; the card needs {BAR}%, or a number significantly above the price."
    return 'Re-check if the news changes.'


def key(x):
    """ranking key: the low end of our chance first, then the middle; the price only breaks ties (cheaper = more payout)"""
    return (x['lo'], x['mid'], -x['ask'])


def value(x):
    """the separate price read: ours (middle) against what the price needs after the fee. Never reorders the card."""
    be = x['ask'] + FEE; d = x['mid'] - be
    if d >= 0.5: return {'v': 'under', 't': f"Priced under our number: needs {be}%, ours {x['mid']:.0f}%."}
    if d > -0.5: return {'v': 'fair', 't': f"Priced at our number: needs {be}%, ours {x['mid']:.0f}%."}
    return {'v': 'over', 't': f"Priced above our number: needs {be}%, ours {x['mid']:.0f}%. Likely, but the price takes the edge."}


def closest(rows):
    """for a player with nothing on the card: his likeliest rung inside the cap that reaches the bar, else the cheapest one that
    does, else his likeliest rung inside the cap"""
    good = [y for y in rows if y['mid'] >= BAR]
    inside = [y for y in good if y['ask'] <= CAP]
    if inside: return max(inside, key=key)
    if good: return min(good, key=lambda y: y['ask'])
    return max([y for y in rows if y['ask'] <= CAP] or rows, key=key)


def alts(x, o, all_res, thr):
    """the alternatives table, by chance: nearest same-player rungs, the opposite side, his other markets and the strongest teammate
    doing the same kind of work (v1's version in finalN/brain_layer.py compared edges)"""
    out = []
    same = sorted([y for y in o['rows'] if y['side'] == x['side'] and y['k'] != x['k']], key=lambda y: abs(y['k'] - x['k']))[:2]
    opp = [y for y in o['rows'] if y['side'] != x['side'] and y['k'] == x['k']][:1]
    for y in same + opp:
        out.append({'line': f"{o['name']} {thr(y, o['stat'])} ({y['side']})", 'ask': y['ask'], 'be': y['be'], 'ours': f"{y['lo']:.0f}–{y['hi']:.0f}%", 'why': why_not(y)})
    for o2 in all_res:
        if o2 is o: continue
        if o2['name'] == o['name'] or (o2['team'] == o['team'] and ((o2['stat'] in ('rushyd', 'rryd')) == (o['stat'] in ('rushyd', 'rryd')))):
            y = closest(o2['rows'])
            w = (f"also makes the bar (ours {y['lo']:.0f}–{y['hi']:.0f}%), so it can sit on the card too." if y.get('call', 'Pass') != 'Pass' else why_not(y))
            pre = 'Same player, other market: ' if o2['name'] == o['name'] else 'Same team, same kind of work: '
            out.append({'line': f"{o2['name']} {thr(y, o2['stat'])} ({y['side']})", 'ask': y['ask'], 'be': y['be'], 'ours': f"{y['lo']:.0f}–{y['hi']:.0f}%", 'why': pre + w[0].lower() + w[1:]})
            if len(out) >= 5: break
    return out[:5]


def card(plays, keyf=lambda p: (p['lo'], p['mid'])):
    """one line per player, up to PER_GAME, finals first, best chance first. -> (keep, cut)"""
    plays = sorted(plays, key=lambda p: (p['decision'] != 'Final line', -keyf(p)[0], -keyf(p)[1]))
    seen, keep, cut = set(), [], []
    for p in plays:
        if p['player'] in seen or len(keep) >= PER_GAME: cut.append(p); continue
        seen.add(p['player']); keep.append(p)
    return keep, cut


ORDER = ('research', 'check', 'cap', 'limit', 'bar')


def reason(entry):
    """the passed-list reason group of a passed entry: its 'kind' tag, else read from its text"""
    if entry.get('kind') in ORDER: return entry['kind']
    t = (entry.get('why', '') + ' ' + entry.get('move', '')).lower()
    if 'research pass' in t: return 'research'
    if 'card limit' in t: return 'limit'
    if 'tops out' in t: return 'bar'
    if 'fails the' in t: return 'check'
    if 'cap' in t: return 'cap'
    return 'bar'


def kind(y):
    """the reason group for a passed player's closest rung"""
    if y['mid'] < BAR: return 'bar'
    if any(not y['chk'][n]['pass'] for n in VETO): return 'check'
    if y['ask'] > CAP: return 'cap'
    return 'research'


def order_passed(passed, n=8):
    """round-robin over the reason groups so the list shows each kind of pass, earliest-listed first within a group"""
    groups = {g: [x for x in passed if reason(x) == g] for g in ORDER}
    out = []
    while len(out) < n and any(groups.values()):
        for g in ORDER:
            if groups[g] and len(out) < n: out.append(groups[g].pop(0))
    return out


TEXT = {   # page copy for the method, one source for the site, the docs and the README
    'final': (f"Final line: first, on probability alone, even the low end of our range gives it a {BAR}%+ chance and it passes every research check; then, and only then, the price: it costs {CAP}¢ or less"
              + (". " if EDGE is None else " and no more than our own number says it's worth. ")
              + f"A line priced {FLOOR}–{CAP}¢ under the bar can also be one, but only when our number is significantly above what the price needs (95% confidence, judged on how much of our model's edge has held up in graded weeks)."),
    'lean': f"Lean: our middle number gives it a {BAR}%+ chance and it passes every check, but the low end dips under {BAR}% or one named condition is open.",
    'passed': f"Considered and passed: likely enough by our number but failed a check or the research, priced above {CAP}¢, or a sixth line in one game.",
    'research': "Research comes first: each game is read from the matchup out (both offense-defense pairings, each player's current role and recent form against his baseline, team analysts, coaching comments and film breakdowns), then compared with the board.",
    'markets': "Markets: rushing and receiving ladders carry our number; passing, attempts, touchdowns, spreads, team totals and team sacks are read at the market's own number and reach the card only on a research case. Individual sacks are never used.",
    'value': (f"Probability first, price second (from {EDGE_SINCE}): every line is screened and ranked on its chance before price is read. Price then removes a final only when it costs more than {CAP}¢, and price and payout break ties between lines of equal chance. "
              "Our chance is the market's, moved only as far as our model's past disagreements with the market have proved right; so far that is almost not at all, so a final's price usually sits a cent or two above our number. These are the likeliest lines, not lines the price undersells.")
             if EDGE is None else f"Probability first, price second (from {EDGE_SINCE}): every line is screened and ranked on its chance before price is read. Price then removes a final only when it costs more than {CAP}¢ or more than our own number (that line stays a lean), and price and payout break ties between lines of equal chance.",
    'qb': "Games with a backup quarterback stay on the board; his team's receiving lines stay leans until he has started two of its last three games.",
}
