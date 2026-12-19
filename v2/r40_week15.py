"""Round 40 (Tue Dec 15, the scheduled weekly review; times and status note updated Wed Dec 16 at the scheduled Wednesday refresh; Thursday graded Fri Dec 18; Sunday's research pass Sat Dec 19): the site moves to Week 15 (after every other round, so the rounds that expect Week 14
labels still find them). Week 14 is closed: every game graded from ESPN and confirmed by nflverse. Kalshi lists player ladders for Thursday's
SF @ LAC (with receptions) and Saturday's SEA @ PHI and CHI @ BUF (yards, passing, touchdowns); the Sunday and Monday games have game lines only
until theirs post (usually Wednesday morning). The card prices with Wedge % v7 under rules v3.3.
History stays as written: the record's weeks, the rules' start dates, the v6/v7 dates (KEEP)."""
import re
CHK = 'Sat Dec 19 at 7:01 AM CT'
INJ = 'Sat Dec 19 at 7:02 AM CT'
KEEP = ['Week 14 is closed', 'Since Week 14 Monday (v7)', 'through Week 14 Sunday', 'Week 14 Monday', 'Weeks 1–10, 12, 13, 14', 'Since Week 10 (v6)', 'Weeks 7–11', 'Weeks 7-11',
        'Sunday of Week 12', 'Week 12 Sunday', 'Wednesday–Friday of Week 12', 'Weeks 1–10, 12, 13', 'every 2026 game through Week 13', 'from Week 13 Monday',
        'Week 13 Monday', 'Monday of Week 13']


def apply(s, js, prev_chk):
    def jr(a, b, n=None):
        nonlocal js
        c = js.count(a); assert c >= 1 and (n is None or c == n), f'r40 js: {a[:70]!r} found {c}'; js = js.replace(a, b)
    jr("const CERT_WEEK = 'w14';", "const CERT_WEEK = 'w15';", 1)
    jr("{ week: 14, game:", "{ week: 15, game:", 2)
    i = s.index(f'Kalshi prices checked {prev_chk}.'); j = s.index('is closed: every game is graded.', i) + len('is closed: every game is graded.')   # r32's own relabel turned its 'Week 13 is closed' into 'Week 14'
    s = s[:i] + (f"Kalshi prices checked {CHK}. Week 15: Thursday’s SF @ LAC is graded (finals 3–1, nflverse); Saturday’s and Sunday’s games have their research pass on the final injury designations; "
                 "Monday’s NE @ KC is an early draft until its research pass on Saturday’s final designations. Our number is Wedge % v7, at about the market’s own odds. Week 14 is closed: every game is graded and confirmed by nflverse.") + s[j:]
    a = s.index('Injury designations: ESPN, '); b = s.index('lines for players ruled out are off the board.', a)
    s = s[:a] + f"Injury designations: ESPN, {INJ} (final designations for Saturday’s and Sunday’s games; Monday’s come Saturday afternoon); " + s[b:]
    out = []
    for v in (s, js):
        for i_, k in enumerate(KEEP): v = v.replace(k, f'@@K{i_}@@')
        v = re.sub(r'\bWeek 14\b(?! · Best cards)(?!: \d+ of \d+ final lines hit)', 'Week 15', v)   # the home page's Recent hits are last week's graded cards
        for i_, k in enumerate(KEEP): v = v.replace(f'@@K{i_}@@', k)
        out.append(v)
    return out[0], out[1]
