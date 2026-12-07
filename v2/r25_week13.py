"""Round 25 (Wed Dec 2): the site moves to Week 13. Labels, the cert week and the price-check notes move on by one.
Kalshi lists player ladders for Thursday's KC @ LAR and the 12 Sunday games; Monday's DAL @ SEA had game lines only until Thursday's re-check (Thu Dec 3, 4:10 AM CT).
Thursday's game has its research pass; Sunday's games are an early draft until theirs (each says so on its card).
Sat Dec 5: Sunday's games have their research pass; Monday's DAL @ SEA stays an early draft.
Sun Dec 6: Sunday re-check on Sunday's prices, injuries and kickoff forecast; Monday's DAL @ SEA researched.
Sun Dec 6, 8:25 AM: re-pull of prices, injuries (game-day reports), forecast and spreads; the folder's Injury Report now reads this week's ESPN list and official practice reports.
Sun Dec 6, 3:00 PM: re-priced Sunday night's HOU @ PIT and Monday's DAL @ SEA; the games that had kicked off keep the 8:25 AM card; Sunday's finished games graded from ESPN's final box scores.
Sun Dec 6, 6:40 PM: graded the 3:05 and 3:25 PM games (MIA @ DEN, PHI @ ARI, CAR @ MIN, BUF @ NE) from ESPN's final box scores; every Sunday daytime game is graded.
Sun Dec 6, 6:50 PM: after the daytime losses, rules v3.1 (a final needs our number 5+ points above the price) and a calibration of our number by line type; HOU @ PIT and DAL @ SEA re-priced with inactives.
Mon Dec 7, 8:05 AM: rules v3.2 set by the owner: probability first, price second (a final drops only over 75¢ or when priced above our own number); HOU @ PIT graded from ESPN's box score; DAL @ SEA re-priced.
Mon Dec 7, 10:15 AM: Bolder Wedge redesigned on the home page grid (round 31); the index now catches stale copies of wg.css and wg.js.
Mon Dec 7, 9:30 AM: seven Week 13 lines dropped for injury reasons (void, not counted): Chase, Gibbs, Jonah Coleman, Daniels, Croskey-Merritt and the leans on Ekeler and Fannin.
History stays as written: 'Since Week 10 (v6)', 'Weeks 7–11', and the rules copy that says the current rules began on Sunday of Week 12."""
import re
CHK = 'Mon Dec 7 at 8:02 AM CT'
INJ = 'Mon Dec 7 at 8:02 AM CT'
KEEP = ['Since Week 10 (v6)', 'Weeks 7–11', 'Weeks 7-11', 'Sunday of Week 12', 'Week 12 Sunday', 'Wednesday–Friday of Week 12', 'Weeks 1–10, 12']


def apply(s, js):
    def jr(a, b, n=None):
        nonlocal js
        c = js.count(a); assert c >= 1 and (n is None or c == n), f'r25 js: {a[:70]!r} found {c}'; js = js.replace(a, b)

    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r25 html: {a[:70]!r} found {c}'; s = s.replace(a, b)
    jr("const CERT_WEEK = 'w12';", "const CERT_WEEK = 'w13';", 1)
    jr("{ week: 12, game:", "{ week: 13, game:", 2)
    sr("Kalshi prices checked Mon Nov 30 at 6:49 PM CT for Monday’s game and Sat Nov 28 at 6:41 PM CT for Sunday’s; Wednesday’s through Friday’s five games keep Tuesday’s card (prices checked Tue Nov 24 at 2:39 PM CT).",
       f"Kalshi prices checked {CHK} for Monday’s DAL @ SEA; Sunday’s noon and afternoon games keep the card as posted before kickoff (prices checked Sun Dec 6 at 8:25 AM CT) and Sunday night’s HOU @ PIT keeps its 6:47 PM CT card; every Sunday game is graded. "
       "Thursday’s KC @ LAR is final (KC 17, LAR 10), and Sunday’s finished games are graded from ESPN’s final box scores until nflverse posts its stats. Every game has its research pass: Sunday’s on Friday’s final designations and game-day reports, Monday’s on Saturday’s.")
    sr("Injury designations: ESPN, Sat Nov 28 at 6:42 PM CT (Friday’s final designations and Saturday’s moves), and Mon Nov 30 at 6:55 PM CT for Monday’s inactives; lines for players ruled out are off the board.",
       f"Injury designations: ESPN, {INJ} (final designations: Friday for Sunday’s games, Saturday for Monday’s; game-day reports and Sunday night's inactives); lines for players ruled out are off the board.")
    out = []
    for v in (s, js):
        for i, k in enumerate(KEEP): v = v.replace(k, f'@@K{i}@@')
        v = re.sub(r'\bWeek 12\b', 'Week 13', v)
        for i, k in enumerate(KEEP): v = v.replace(f'@@K{i}@@', k)
        out.append(v)
    return out[0], out[1]
