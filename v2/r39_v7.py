"""Round 39 (Mon Dec 14, after the Week 14 model review): the page's own description of Wedge % moves to v7. On every line graded since
v6 was fit (Weeks 11-14) the matchup lens's move away from the market didn't hold up, so v7 keeps only the share that has (bt/fit_v7.py,
refit weekly), which today is almost none: our number sits at about the market's. Rules v3.3 (owner: "Likeliest at honest odds") drop the
beat-the-price check; the rule text itself comes from brain/rules.py TEXT."""
V7 = ("Since Week 14 Monday (v7), Wedge % is the market midpoint, moved only as far as the matchup lens has beaten the market on graded "
      "weeks; that share is refit every week and is close to zero today. From Week 10 through Week 14 Sunday (v6), ")


def apply(s, js):
    n = 0
    for a, b in [
        ("Since Week 10 (v6), Wedge % is the market midpoint moved by the backtested matchup lens;", V7 + "it was the market midpoint moved by the backtested matchup lens;"),
        ("(v6: 50¢ moved by the matchup lens).", "(v7: 50¢, moved only by the part of the matchup lens that has held up on graded weeks)."),
        ("Wedge’s chance it settles Yes (v6): the market midpoint, moved by the matchup lens.", "Wedge’s chance it settles Yes (v7): the market midpoint, moved only by the part of the matchup lens that has held up on graded weeks."),
    ]:
        c = s.count(a) + js.count(a); assert c >= 1, f'r39: {a[:60]!r} not found'; n += c
        s = s.replace(a, b); js = js.replace(a, b)
    return s, js
