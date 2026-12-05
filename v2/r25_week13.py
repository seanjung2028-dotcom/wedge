"""Round 25 (Wed Dec 2): the site moves to Week 13. Labels, the cert week and the price-check notes move on by one.
Kalshi lists player ladders for Thursday's KC @ LAR and the 12 Sunday games; Monday's DAL @ SEA had game lines only until Thursday's re-check (Thu Dec 3, 4:10 AM CT).
Thursday's game has its research pass; Sunday's games are an early draft until theirs (each says so on its card).
Sat Dec 5: Sunday's games have their research pass; Monday's DAL @ SEA stays an early draft.
History stays as written: 'Since Week 10 (v6)', 'Weeks 7–11', and the rules copy that says the current rules began on Sunday of Week 12."""
import re
CHK = 'Sat Dec 5 at 6:46 AM CT'
INJ = 'Sat Dec 5 at 6:48 AM CT'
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
       f"Kalshi prices checked {CHK}: player ladders are open for all 14 games. "
       "Thursday’s KC @ LAR is final (KC 17, LAR 10). Sunday’s 12 games have their research pass on Friday’s final designations and Saturday’s forecast; Monday’s DAL @ SEA is an early draft until its own, after Saturday’s designations.")
    sr("Injury designations: ESPN, Sat Nov 28 at 6:42 PM CT (Friday’s final designations and Saturday’s moves), and Mon Nov 30 at 6:55 PM CT for Monday’s inactives; lines for players ruled out are off the board.",
       f"Injury designations: ESPN, {INJ} (final designations for Sunday’s games, posted Friday; Monday’s post Saturday); lines for players ruled out are off the board.")
    out = []
    for v in (s, js):
        for i, k in enumerate(KEEP): v = v.replace(k, f'@@K{i}@@')
        v = re.sub(r'\bWeek 12\b', 'Week 13', v)
        for i, k in enumerate(KEEP): v = v.replace(f'@@K{i}@@', k)
        out.append(v)
    return out[0], out[1]
