"""Round 30 (Mon Dec 7, owner's notes): Bolder Wedge, a page after The Winning Edge.
The Climb the Ladder model (ladder/) gathers each card's highest-chance lines, probability first and price second; the page lets a
member climb the anchor line's ladder (swipe, step buttons or arrow keys) while up to two lock lines hold, with the combined chance,
price, payout and value following every step, plus 2-5 leg combinations and the model's method and track record.
Data: window.WZ_LADDER (v2/out/ladder.js), served like The Winning Edge (members only; the public copy is a stub).
Round 31 (Mon Dec 7, owner: "not satisfactory"): src/bolder.js and src/bolder.css rebuilt on the home page grid (brief.css); #bw-root is
full-bleed (bx-full)."""
import re
V = '/home/claude/wedger/v2/'
BTN = '<button type="button" class="v2-sn" data-page="bolder"><i>03</i>Bolder Wedge</button>'


def page(sub):
    return f'''<div class="rs-page v2-open" id="bolder" hidden>
  <header class="wx-band"><span class="wx-label"><i class="wx-dot" aria-hidden="true"></i>NFL / Week 13</span><h2>Bolder Wedge.</h2><p class="v2-cta bw-desc">Bet on this week’s overperformers</p></header>
  {sub}
  <div class="bw-root bx-full" id="bw-root"><p class="wx-empty">Loading Bolder Wedge…</p></div>
</div>
'''


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r30 html: {a[:70]!r} found {c}'; s = s.replace(a, b)
    def jr(a, b, n=1):
        nonlocal js
        c = js.count(a); assert c == n, f'r30 js: {a[:70]!r} found {c}'; js = js.replace(a, b)
    # every NFL page strip: Bolder Wedge right after The Winning Edge, then renumber
    pat = re.compile(r'<nav class="v2-subnav" aria-label="NFL pages">.*?</nav>', re.S)
    after = '<i>02</i>The Winning Edge</button>'
    def fix(m):
        t = m.group(0); assert after in t, 'r30: strip without The Winning Edge'
        t = t.replace(after, after + BTN, 1)
        k = [0]
        def num(mm): k[0] += 1; return f'<i>{k[0]:02d}</i>'
        return re.sub(r'<i>\d\d</i>', num, t)
    n0 = len(pat.findall(s)); s = pat.sub(fix, s)
    sub = pat.search(s).group(0)
    # the NFL dropdown, where it's still in the page
    if 'role="menuitem" data-page="final">The Winning Edge</button>' in s:
        s = s.replace('role="menuitem" data-page="final">The Winning Edge</button>',
                      'role="menuitem" data-page="final">The Winning Edge</button>\n        <button type="button" class="wg-dd-item" role="menuitem" data-page="bolder">Bolder Wedge</button>')
    # the footer's Explore list
    if '<button type="button" data-go="final">The Winning Edge</button>' in s:
        s = s.replace('<button type="button" data-go="final">The Winning Edge</button>', '<button type="button" data-go="final">The Winning Edge</button><button type="button" data-go="bolder">Bolder Wedge</button>')
    # the page, after The Winning Edge's
    m = re.search(r'<div class="rs-page[^"]*" id="thesis"', s); assert m, 'r30: thesis page'
    s = s[:m.start()] + page(sub) + s[m.start():]
    k = s.rindex('</style>'); s = s[:k] + open(V + 'src/bolder.css').read() + s[k:]
    jr('  // ---------------- render ----------------', open(V + 'src/bolder.js').read() + '\n  // ---------------- render ----------------')
    m = re.search(r"const NFL_PAGES = new Set\(\[([^\]]*)\]\);", js); assert m, 'r30: NFL_PAGES'
    js = js[:m.start()] + "const NFL_PAGES = new Set([" + m.group(1) + ", 'bolder']);" + js[m.end():]
    jr("    if (id === 'shop') requestAnimationFrame(() => v2ShopOpen());",
       "    if (id === 'shop') requestAnimationFrame(() => v2ShopOpen());\n    if (id === 'bolder') requestAnimationFrame(() => v2Bolder());")
    jr("\n    final: 2, thesis: 2,", "\n    final: 2, bolder: 2, thesis: 2,")
    print('r30: strips', n0)
    return s, js
