"""Round 32 (Tue Dec 8): the site moves to Week 14. Labels, the cert week and the price-check notes move on by one (after every other round,
so the rounds that expect Week 13 labels still find them). Week 13 is closed: every game graded (DAL @ SEA from nflverse, Tue Dec 8).
Kalshi lists player ladders for Thursday's MIN @ NE only so far; the Sunday and Monday games have game lines only until theirs post.
Wed Dec 9, 6:15 AM: re-pull; the Sunday and Monday games now have yards, passing and touchdown ladders (early drafts until their research pass).
Thursday's game has its research pass on Monday's estimated practice reports; final designations come Wednesday.
History stays as written: the record's weeks, the rules' start dates and the Bolder Wedge test window (KEEP)."""
import re
CHK = 'Mon Dec 14 at 12:09 AM CT'
INJ = 'Mon Dec 14 at 12:15 AM CT'
KEEP = ['Since Week 10 (v6)', 'Weeks 7–11', 'Weeks 7-11', 'Sunday of Week 12', 'Week 12 Sunday', 'Wednesday–Friday of Week 12', 'Weeks 1–10, 12, 13',
        'every 2026 game through Week 13', 'from Week 13 Monday', 'Week 13 Monday', 'Monday of Week 13']


def apply(s, js):
    def jr(a, b, n=None):
        nonlocal js
        c = js.count(a); assert c >= 1 and (n is None or c == n), f'r32 js: {a[:70]!r} found {c}'; js = js.replace(a, b)

    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r32 html: {a[:70]!r} found {c}'; s = s.replace(a, b)
    jr("const CERT_WEEK = 'w13';", "const CERT_WEEK = 'w14';", 1)
    jr("{ week: 13, game:", "{ week: 14, game:", 2)
    i = s.index('Kalshi prices checked Mon Dec 7 at 8:02 AM CT for Monday’s DAL @ SEA;'); j = s.index('Monday’s on Saturday’s.', i) + len('Monday’s on Saturday’s.')
    s = s[:i] + (f"Kalshi prices checked {CHK}. Week 14 is complete: every game is final and graded from ESPN box scores (Monday’s PIT @ JAX at 10:10 PM CT, JAX 27, PIT 9), and nflverse confirms them when it posts. Monday’s card, rebuilt after the Week 14 model review on Wedge % v7 at about the market’s own odds, went 5–0. "
                 "Sunday’s and Monday’s cards had their research pass on the final injury designations, re-checked Sunday morning: D’Andre Swift was not expected to play and Jahmyr Gibbs was unlikely to (neither played); Brock Bowers, Josh Jacobs, Kyle Pitts Sr., Deebo Samuel Sr. and Mike Evans were expected to play; Parker Washington is out Monday. Week 13 is closed: every game is graded.") + s[j:]
    sr("Injury designations: ESPN, Mon Dec 7 at 8:02 AM CT (final designations: Friday for Sunday’s games, Saturday for Monday’s; game-day reports and Sunday night's inactives); lines for players ruled out are off the board.",
       f"Injury designations: ESPN, {INJ} (final designations, Saturday’s roster moves, Sunday-morning reports and Monday's update for PIT @ JAX); lines for players ruled out are off the board.")
    out = []
    for v in (s, js):
        for i_, k in enumerate(KEEP): v = v.replace(k, f'@@K{i_}@@')
        v = re.sub(r'\bWeek 13\b(?! · Best cards)(?!: \d+ of \d+ final lines hit)', 'Week 14', v)   # the home page's Recent hits are last week's graded cards
        for i_, k in enumerate(KEEP): v = v.replace(f'@@K{i_}@@', k)
        out.append(v)
    return out[0], out[1]
