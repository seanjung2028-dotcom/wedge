"""Round 26 (Wed Dec 2): the Wedge design brief ("Beyond the game.") and Jason's notes.
- Design system (src/brief.css): white below the hero, black type and 1px rules, Helvetica Neue with IBM Plex Mono for metadata,
  square corners, no shadows, glass, grain or cursor spotlight; green only on membership, checkout and the main call to action.
- Header: wordmark, Lines (was Research), Research (was Thesis), Results, About, Log in and a green Membership button. Transparent
  over the hero, a white bar with a black rule once the page scrolls; it never leaves the screen.
- Home, in the brief's order: the hero (the approved photo drops in at brand/hero.jpg; a dark frame until then), Recent Hits (three
  receipts from last week's settled finals, every line in each game a hit, with a link to the full record), two free final lines from
  this week's card and the email list, Why Wedge, Our Approach & Perspective, Research (one real graded line, opened up), Membership
  (one membership: weekly, monthly, annual or lifetime) and the footer with responsible-gambling information.
- New pages: About (philosophy, approach, privacy and terms in plain words) and How to read Wedge (the tutorial Jason asked for).
- Jason's page notes live in src/brief.js: Research (thesis) lines side by side with a button into the research file and each
  category in a dropdown; The Winning Edge in smaller boxes, game by game; Results newest week first, each week folding; arrows on the
  Line Shopping and Research game strips; ranking numbers 1-5 and 27-32 in green; the Analyst as a help button at the bottom right.
The free lines and the receipts are public on purpose (they are the free part of the site); everything else keeps its gating."""
import csv, html, json, re
import pandas as pd
W = '/home/claude/wedger/'
E = html.escape
HERO_BLOB = 'b7e1c0a4d5f611ee9a3c0242ac120010'   # brand/hero.jpg -> assets/img/hero.jpg (build_site), when the photo is supplied
LOGO_L, LOGO_I = 'ee61fb3a382bb851df8754438f5fc0d6', '574a1535b4f45851e0d51298efe3d357'   # wordmark: light (on dark), ink (on white)
INK = {'ARI': '#97233F', 'ATL': '#A71930', 'BAL': '#241773', 'BUF': '#00338D', 'CAR': '#0085CA', 'CHI': '#0B162A', 'CIN': '#FB4F14', 'CLE': '#311D00',
       'DAL': '#003594', 'DEN': '#FB4F14', 'DET': '#0076B6', 'GB': '#203731', 'HOU': '#03202F', 'IND': '#002C5F', 'JAX': '#006778', 'KC': '#E31837',
       'LV': '#000000', 'LAC': '#0080C6', 'LAR': '#003594', 'MIA': '#008E97', 'MIN': '#4F2683', 'NE': '#002244', 'NO': '#101820', 'NYG': '#0B2265',
       'NYJ': '#125740', 'PHI': '#004C54', 'PIT': '#101820', 'SF': '#AA0000', 'SEA': '#002244', 'TB': '#D50A0A', 'TEN': '#4B92DB', 'WSH': '#5A1414'}
CHECK = '<svg class="bx-ck" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 9.5l4 4L15 4.5" fill="none" stroke="#000" stroke-width="2" stroke-linecap="square"/></svg>'
MISS = '<svg class="bx-ck" viewBox="0 0 18 18" aria-hidden="true"><path d="M4.5 4.5l9 9M13.5 4.5l-9 9" fill="none" stroke="#B3261E" stroke-width="2" stroke-linecap="square"/></svg>'
FX = {'LA': 'LAR', 'WAS': 'WSH', 'JAC': 'JAX'}
fx = lambda t: FX.get(t, t)


def team_html(t):
    return f'<b style="color:{INK.get(t, "#000")}">{E(t)}</b>'


def units(price, outcome):
    """Net units on one line at one unit staked (owner, Sat Dec 5): a win at p cents returns (100 - p) / p units, a loss costs 1."""
    try: p = float(price)
    except (TypeError, ValueError): return 0.0
    return (100 - p) / p if outcome == 'Won' and p > 0 else -1.0 if outcome == 'Lost' else 0.0


def fmt_u(u, dp=2):
    return f'{"+" if u >= 0 else "−"}{abs(u):.{dp}f}u'


def split_line(line):
    """'Kalif Raymond under 40 receiving yards (No)' -> ('Kalif Raymond', 'Under 40 receiving yards')"""
    l = re.sub(r' \((Yes|No)\)$', '', line)
    m = re.match(r'^(.+?) ((?:under \d+|\d+\+) .+)$', l)
    if not m: return l, ''
    prop = m.group(2); return m.group(1), prop[0].upper() + prop[1:]


def games_dates():
    g = pd.read_csv(W + 'dl18/games.csv'); g = g[(g.season == 2026) & (g.game_type == 'REG')]
    out = {}
    for r in g.itertuples(index=False):
        out[(int(r.week), f'{fx(r.away_team)} @ {fx(r.home_team)}')] = (r.gameday, r.away_score, r.home_score)
    return out


# ---------------- Recent Hits: three receipts from the latest settled week, games where every final hit ----------------
def receipts(n=3):
    """Recent hits (owner, Sat Dec 5): the game cards with the highest hit rate, then the most net units, from the latest week
    with at least n settled cards that won money. Each card needs 2+ settled final lines and a positive net; a week that has only
    begun (Thursday alone) falls back to the week before, and the next week takes over once n of its games qualify."""
    R = pd.read_csv(W + 'rh/final_record.csv'); R = R[R.source.astype(str).str.contains('card', case=False) & R.outcome.isin(['Won', 'Lost'])]
    R['u'] = [units(p, o) for p, o in zip(R.price, R.outcome)]
    D = games_dates()
    best = None
    for wk in sorted(R.week.dropna().astype(int).unique(), reverse=True):
        w = R[R.week == wk]
        g = w.groupby('game').agg(n=('line', 'size'), won=('outcome', lambda x: int((x == 'Won').sum())), net=('u', 'sum')).reset_index()
        g['hit'] = g.won / g.n
        g = g[(g.n >= 2) & (g.net > 0)].sort_values(['hit', 'net', 'n', 'game'], ascending=[False, False, False, True])
        if best is None or len(g) > len(best[1]): best = (wk, g)
        if len(g) >= n: best = (wk, g); break
    if best is None: return []
    wk, g = best; w = R[R.week == wk]
    out = []
    for game in g.game.tolist()[:n]:
        rows = w[w.game == game]
        day, sa, sh = D.get((wk, game), ('', None, None))
        a, h = game.split(' @ ')
        lines = []
        for r in rows.sort_values('outcome', ascending=False).itertuples(index=False):   # wins first
            pl, prop = split_line(r.line)
            val = re.sub(r'^W\d+: ', '', str(r.result))
            lines.append((pl, prop, val, r.outcome == 'Won'))
        out.append({'game': game, 'a': a, 'h': h, 'day': day, 'score': f'{a} {int(sa)}, {h} {int(sh)}' if sa == sa and sa is not None else '', 'lines': lines, 'week': wk,
                    'won': int((rows.outcome == 'Won').sum()), 'net': float(rows.u.sum())})
    return out


def receipt_html(r):
    d = pd.Timestamp(r['day']); date = d.strftime('%a · %b %-d, %Y').upper() if r['day'] else ''
    lis = ''.join(f'<li{"" if ok else " class=bx-rc-miss"}>{CHECK if ok else MISS}<div><b>{E(pl)}</b><span>{E(prop)}</span></div><em>{E(v)}</em></li>' for pl, prop, v, ok in r['lines'])
    k, won, net = len(r['lines']), r['won'], r['net']
    return (f'<article class="bx-col bx-rc" aria-label="{E(r["game"])}, Week {r["week"]}: {won} of {k} final lines hit, {fmt_u(net)} net at one unit a line">'
            f'<header class="bx-rc-h"><img src="/_blob/{LOGO_I}" alt="Wedge" width="70" height="25"><span>{E(date)}</span></header>'
            f'<div class="bx-rc-game">{team_html(r["a"])}<i>@</i>{team_html(r["h"])}</div>'
            f'<div class="bx-rc-sub">Final · {E(r["score"])}</div>'
            f'<ol>{lis}</ol><footer class="bx-rc-sum"><b>{won} / {k}</b><span>Hit · <i class="bx-u">{fmt_u(net)}</i> net</span></footer></article>')


# ---------------- two free final lines from this week's card (researched games first, upcoming first) ----------------
def free_picks():
    s = open(W + 'rh/final.js').read(); F = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))
    cand = []
    for i, c in enumerate(F['cards']):
        for p in c.get('plays', []):
            if p.get('decision') != 'Final line': continue
            cand.append((bool(c.get('draft_note')), c.get('status') == 'Final', -float(p.get('lo') or 0), i, c, p))
    cand.sort(key=lambda x: x[:4])
    try:
        bs = open(W + 'rh/brain.js').read(); BP = json.loads(bs[bs.index('=') + 1:].rstrip().rstrip(';')).get('plays', {})
    except Exception: BP = {}
    def why(c, p):
        n = ((BP.get(f"{c['game']}|{p['line']}") or {}).get('research') or {}).get('notes') or []
        return n[0] if n else (p.get('why') or '').split('. ')[0].rstrip('.') + '.'
    return [{'game': c['game'], 'kick': c.get('kick', ''), 'line': p['line'], 'side': p['side'], 'price': p['price'], 'be': p['be'], 'est': p['est'],
             'why': why(c, p), 'result': p.get('result')} for *_, c, p in cand[:2]], F.get('week')


def pick_html(p, n):
    a, h = p['game'].split(' @ ')
    title = re.sub(r' \((Yes|No)\)$', '', p['line'])
    res = ''
    if p.get('result'):
        r = p['result']; res = f'<span class="bx-res">{E(r["outcome"])} · {E(r.get("text") or "")}</span>'
    return (f'<article class="bx-pick" aria-labelledby="bx-pick-{n}"><p class="bx-pick-g"><span>Free line {n:02d}</span><span>·</span>{team_html(a)}<span>@</span>{team_html(h)}<span>·</span><span>{E(p["kick"])}</span></p>'
            f'<h3 id="bx-pick-{n}">{E(title)}</h3>'
            f'<dl><div><dt>Price</dt><dd>{p["price"]}¢</dd></div><div><dt>Needs</dt><dd>{p["be"]}%</dd></div><div><dt>Our number</dt><dd>{p["est"][0]}–{p["est"][1]}%</dd></div></dl>'
            f'<p>{E(p["why"])}</p>{res}</article>')


# ---------------- Research: one real graded line from last week, opened up ----------------
def sample():
    P = json.load(open(W + 'bt/w12_posted/final_w12.json'))
    B = {}
    for f in ('bt/w12_tue_board/brain_w12.json', 'bt/w12_sat_board/brain_w12.json', 'bt/w12_mon_board/brain_w12.json'):
        try: B.update(json.load(open(W + f))['plays'])
        except FileNotFoundError: pass
    c = next(c for c in P['cards'] if c['game'] == 'SEA @ SF'); p = next(p for p in c['plays'] if p['player'] == 'Jadarian Price')
    b = B.get(f"{c['game']}|{p['line']}", {})
    D = games_dates(); _, sa, sh = D.get((12, c['game']), ('', 17, 20))
    if not p.get('result'):
        R = pd.read_csv(W + 'rh/final_record.csv'); x = R[(R.week == 12) & (R.line == p['line'])]
        if len(x): x = x.iloc[0]; p['result'] = {'outcome': x.outcome, 'text': re.sub(r'^W\d+: ', '', str(x.result)).replace('rush yds', 'rushing yards'), 'profit_c': int(x.profit_c), 'units': units(x.price, x.outcome)}
    if p.get('result') and 'units' not in p['result']: p['result']['units'] = units(p.get('price'), p['result'].get('outcome'))
    return c, p, b, f'SEA {int(sa)}, SF {int(sh)}'


def research_html():
    c, p, b, score = sample()
    title = re.sub(r' \((Yes|No)\)$', '', p['line'])
    chain = ''.join(f'<p><b>{E(x["k"])}.</b> {E(x["t"])}</p>' for x in b.get('chain', []))
    checks = ''.join(f'<p><b>{E(x["k"])}.</b> {E(x["t"])}</p>' for x in b.get('checks', []) if x['k'] != 'Quarterbacks')
    notes = ''.join(f'<p>{E(t)}</p>' for t in (b.get('research') or {}).get('notes', []))
    src = ' · '.join(f'<a href="{E(s["u"])}" rel="noopener" target="_blank">{E(s["t"])}</a>' for s in (b.get('research') or {}).get('src', []))
    lad = ''.join(f'<tr class="{"is-pick" if x.get("tag") == "card" else ""}"><td>{E(x["t"])}</td><td>{x["ask"]}¢</td><td>{x["be"]}%</td><td>{round(x["lo"])}–{round(x["hi"])}%</td><td>{E(x["hits"])}</td><td>{"On the card" if x.get("tag") == "card" else E(x["call"])}</td></tr>' for x in p.get('ladder', []))
    r = p.get('result') or {}
    secs = [
        ('01', 'Matchup breakdown', f'<p><b>{E(c["game"])}</b> · {E(c["kick"])} · {E(c["venue"])}. {E(c["market"].split(" Ladders")[0])}</p>' + checks),
        ('02', 'Tactical analysis', chain),
        ('03', 'Player prop research', f'<p>{E(title)} at {p["price"]}¢: the price needs {p["be"]}%, and our number is {p["est"][0]}–{p["est"][1]}%. {E(p.get("sample") or "")}</p><p>{E(p.get("support") or "")}</p>'),
        ('04', 'Evidence', notes + (f'<p class="bx-rs-src">Sources: {src}</p>' if src else '')),
        ('05', 'Confidence and limitations', f'<p>{E((p.get("tier") or "").capitalize())} likelihood. Where it loses: {E(p.get("loses") or "")}</p><p>The strongest objection: {E(b.get("objection") or p.get("counter") or "")}</p>'),
        ('06', 'Alternative outcomes', f'<p>Every rung of his rushing ladder, and why only one made the card:</p><table><thead><tr><th>Line</th><th>Price</th><th>Needs</th><th>Ours</th><th>His log</th><th>Call</th></tr></thead><tbody>{lad}</tbody></table>'),
        ('07', 'Postgame review', f'<p>Final: {E(score)}. He ran for {E(r.get("text") or "")}: {E((r.get("outcome") or "").lower())}, {fmt_u(r.get("units") or 0)} at one unit. Seattle’s lead never reached the clock-killing script the note named as the way it loses.</p>'),
    ]
    det = ''.join(f'<details><summary><span>{n}</span><b>{t}</b><i aria-hidden="true"></i></summary><div class="bx-rs-body">{body}</div></details>' for i, (n, t, body) in enumerate(secs))
    k = (f'<div class="bx-rs-k"><div><small>Price</small><b>{p["price"]}¢</b></div><div><small>Needs</small><b>{p["be"]}%</b></div>'
         f'<div><small>Our number</small><b>{p["est"][0]}–{p["est"][1]}%</b></div><div><small>Result</small><b>{E(r.get("outcome") or "")}</b></div></div>')
    return (f'<section class="bx-research" id="bx-research" aria-labelledby="bx-rs-h">'
            f'<div class="bx-sec-h"><div><p class="bx-meta">Research</p></div><div><h2 class="bx-h2" id="bx-rs-h">Intelligence in practice<span class="bx-sq" aria-hidden="true"></span></h2>'
            f'<p class="bx-p">One real line from last week’s card, the way members see it: the matchup, the evidence, the limits, the alternatives and the review after the game.</p></div></div>'
            f'<div class="bx-rs-grid"><div><p class="bx-meta">Week 12 · {E(c["game"])}</p><h3 class="bx-rs-line">{E(title)}</h3>{k}</div><div class="bx-rs-x">{det}</div></div>'
            f'<button type="button" class="bx-btn bx-btn-g bx-btn-block" data-go="thesis">Explore sample research <span class="bx-arr">↗</span></button></section>')


PLANS = [('weekly', 'Weekly', 'a week', 'Renews every week until you cancel.'), ('monthly', 'Monthly', 'a month', 'Renews every month until you cancel.'),
         ('annual', 'Annual', 'a year', 'Renews every year until you cancel.'), ('lifetime', 'Lifetime', 'once', 'One payment. Never renews.')]
BENEFITS = ['Original research on every game on the card', 'Researched selections, each with its reasoning', 'Matchup breakdowns', 'Every line at every price, with our number beside it',
            'Recorded results, wins and losses', 'The archive of past cards and research', 'Charts & Trends, Line Shopping and the Analyst', 'Every sport we publish a card for']


def plans_html(pre):
    cols = ''.join(f'<article class="bx-plan" data-bx-plan="{k}" aria-labelledby="{pre}-{k}"><h3 id="{pre}-{k}">{n}</h3><p class="bx-plan-p" data-bx-price="{k}" data-bx-per="{per}"></p>'
                   f'<p>{E(sub)}</p><button type="button" class="bx-btn bx-btn-g" data-bx-buy="{k}">Choose {n.lower()} <span class="bx-arr">↗</span></button></article>' for k, n, per, sub in PLANS)
    ben = ''.join(f'<li>{CHECK}<span>{E(b)}</span></li>' for b in BENEFITS)
    return (f'<div class="bx-plans" role="group" aria-label="Billing options">{cols}</div>'
            f'<div class="bx-benefits"><div><p class="bx-meta">Every option, the same access</p><ul>{ben}</ul></div>'
            f'<div><p class="bx-meta">Renewal and cancellation</p><p class="bx-terms">Weekly, monthly and annual memberships renew automatically at the end of each period until you cancel. Cancel any time from your account: you keep access through the end of the period you paid for, and nothing is charged after that.</p>'
            f'<p class="bx-terms">Lifetime is a single payment with no renewal. Prices are shown before checkout. Wedge publishes research, not financial or betting advice, and past results don’t guarantee future ones.</p>'
            f'<p class="bx-terms">Already a member? <button type="button" class="bx-link" data-go="signin">Sign in with your email</button></p></div></div>')


def home_html():
    rc = receipts(); fp, wk = free_picks()
    hits = ''.join(receipt_html(r) for r in rc)
    rwk = rc[0]['week'] if rc else ''
    FR = pd.read_csv(W + 'rh/final_record.csv'); FR = FR[FR.outcome.isin(['Won', 'Lost'])]
    fw, fl = int((FR.outcome == 'Won').sum()), int((FR.outcome == 'Lost').sum()); fnet = sum(units(p, o) for p, o in zip(FR.price, FR.outcome))
    rec = (f'<dl class="bx-hits-rec"><div><dt>All final lines</dt><dd>{fw}–{fl}</dd></div><div><dt>Won</dt><dd>{100 * fw / max(1, fw + fl):.1f}%</dd></div>'
           f'<div><dt>Net units, 1 unit a line</dt><dd>{fmt_u(fnet)}</dd></div></dl>')
    picks = ''.join(pick_html(p, i + 1) for i, p in enumerate(fp))
    return f'''
    <section class="bx-hero" aria-labelledby="bx-hero-h">
      <div class="bx-hero-media" aria-hidden="true"><img class="bx-hero-img" src="/_blob/{HERO_BLOB}" alt="" onerror="this.remove()"></div>
      <div class="bx-hero-copy">
        <p class="bx-kicker">Independent sports intelligence</p>
        <h2 class="bx-display" id="bx-hero-h">Beyond<br>the game<span class="bx-sq" aria-hidden="true"></span><span class="wg-visually-hidden">.</span></h2>
        <p class="bx-hero-sub">A deeper perspective on the sport you thought you knew.</p>
        <div class="bx-hero-cta"><button type="button" class="bx-btn bx-btn-g" data-bx-jump="bx-hits">Discover Wedge <span class="bx-arr">↗</span></button><button type="button" class="bx-link" data-bx-jump="bx-approach">Our philosophy</button></div>
      </div>
      <div class="bx-strip"><span>Wedge Research Division</span><span>Est. 2026</span><span>Vol. 001</span><span></span></div>
    </section>
    <section class="bx-hits bx-g4" id="bx-hits" aria-labelledby="bx-hits-h">
      <div class="bx-col bx-intro">
        <p class="bx-meta">Week {rwk} · Best cards by hit rate, then net</p>
        <h2 class="bx-h2" id="bx-hits-h">Recent<br>hits<span class="bx-sq" aria-hidden="true"></span></h2>
        <p class="bx-p">A look at a few of our winning selections.</p>
        <p class="bx-fine">Selected games, not the complete record. Every final line we post, wins and losses, is on Results.</p>
        {rec}
        <button type="button" class="bx-btn bx-btn-g bx-btn-block" data-go="results">View full results <span class="bx-arr">↗</span></button>
      </div>
      {hits}
    </section>
    <section class="bx-free" id="bx-free" aria-labelledby="bx-free-h">
      <div class="bx-col">
        <p class="bx-meta">Free · Week {wk}</p>
        <h2 class="bx-h2" id="bx-free-h">Two final<br>lines, free<span class="bx-sq" aria-hidden="true"></span></h2>
        <p class="bx-p">Two of this week’s final lines, with the price, what it needs and our number. The rest of the card is for members.</p>
        <button type="button" class="bx-link" data-go="guide">How to read a line</button>
      </div>
      {picks}
      <div class="bx-mail">
        <p class="bx-meta">Free picks by email</p>
        <h3 class="bx-h3">Get free picks in your inbox.</h3>
        <p class="bx-p">Sign up and we’ll email you free final lines from our card. No spam; unsubscribe from any email.</p>
        <form id="bx-mail" novalidate><label class="wg-visually-hidden" for="bx-mail-e">Email</label><input type="email" id="bx-mail-e" name="email" placeholder="you@example.com" autocomplete="email" maxlength="120" required><button type="submit" class="bx-btn bx-btn-k">Sign up <span class="bx-arr">↗</span></button></form>
        <p class="bx-mail-msg" id="bx-mail-msg" role="status" aria-live="polite"></p>
      </div>
    </section>
    <section class="bx-why bx-g4" aria-labelledby="bx-why-h">
      <div class="bx-col"><p class="bx-meta">Why Wedge</p><h2 class="bx-h2" id="bx-why-h">More than a pick<span class="bx-sq" aria-hidden="true"></span></h2></div>
      <div class="bx-col"><span class="bx-n">01</span><h3>Deeper Research.</h3><p>Matchups, usage, schemes and situational context in one place.</p></div>
      <div class="bx-col"><span class="bx-n">02</span><h3>Clearer Picks.</h3><p>Selections supported by comprehensive research, with clear reasoning and context.</p></div>
      <div class="bx-col"><span class="bx-n">03</span><h3>Less Work.</h3><p>Spend less time sorting through information and more time understanding what matters.</p></div>
    </section>
    <section class="bx-approach" id="bx-approach" aria-labelledby="bx-ap-h">
      <div><p class="bx-meta">Our approach &amp; perspective</p><h2 class="bx-h2" id="bx-ap-h">The game is never as simple as it seems<span class="bx-sq" aria-hidden="true"></span></h2>
        <p class="bx-p">Every line starts with the game, not the price. We read it four ways, and we publish the case against our own call next to the case for it.</p>
        <button type="button" class="bx-link" data-go="about">Read our philosophy</button></div>
      <ol>
        <li><span>01</span><div><h3>Tactical intelligence.</h3><p>Schemes, matchups and coaching: how each side wants to win, and what the defense takes away.</p></div></li>
        <li><span>02</span><div><h3>Statistical intelligence.</h3><p>Performance, usage and historical context: the role a player actually has, and how often the exact number has come true.</p></div></li>
        <li><span>03</span><div><h3>Human intelligence.</h3><p>Motivation, personnel and circumstances: injuries, quarterback changes, the weather, a short week.</p></div></li>
        <li><span>04</span><div><h3>Critical evaluation.</h3><p>Counterarguments, uncertainty and the limits of the evidence. Every line names the way it loses.</p></div></li>
      </ol>
    </section>
    {research_html()}
    <section class="bx-member" id="bx-member" aria-labelledby="bx-mem-h">
      <div class="bx-sec-h"><div><p class="bx-meta">Membership</p></div><div><h2 class="bx-h2" id="bx-mem-h">One membership<span class="bx-sq" aria-hidden="true"></span></h2><p class="bx-p">The same access on every plan. Choose how you’d like to be billed.</p></div></div>
      {plans_html("bx-hp")}
    </section>'''


FOOT = f'''
  <footer class="bx-foot bx-full" aria-label="Wedge">
    <div class="bx-foot-cols">
      <div><h4>Wedge</h4><p class="bx-fine" style="margin:0">Independent sports research. Beyond the game.</p></div>
      <div><h4>Explore</h4><button type="button" data-go="thesis">Research</button><button type="button" data-go="research">Lines</button><button type="button" data-go="final">The Winning Edge</button><button type="button" data-go="results">Results</button></div>
      <div><h4>Wedge</h4><button type="button" data-go="subscribe">Membership</button><button type="button" data-go="about">About</button><button type="button" data-go="guide">How to read Wedge</button><a href="#" data-bx-contact>Contact</a></div>
      <div><h4>Legal</h4><button type="button" data-bx-about="terms">Terms</button><button type="button" data-bx-about="privacy">Privacy</button><button type="button" data-bx-about="play">Responsible play</button></div>
    </div>
    <p class="bx-foot-rg">21+ only. Prediction markets and sports wagering are not available in every state. Wedge publishes research, not financial or betting advice, and no result is guaranteed. If you or someone you know has a gambling problem, call or text 1-800-GAMBLER.</p>
    <div class="bx-foot-mark"><img src="/_blob/{LOGO_I}" alt="Wedge" width="1400" height="500"></div>
    <div class="bx-foot-base"><span>© 2026 Wedge</span><span>Wedge Research Division · Vol. 001</span></div>
  </footer>'''

ABOUT = '''
  <div class="rs-page v2-open" id="about" hidden>
    <header class="wx-band"><span class="wx-label">Wedge / About</span><h2>About Wedge.</h2><p class="v2-cta">A brand that happens to offer sports research.</p></header>
    <div class="bx-doc bx-full">
      <aside aria-label="On this page"><p class="bx-meta">On this page</p><button type="button" data-bx-to="ab-phil">Philosophy</button><button type="button" data-bx-to="ab-app">Approach</button><button type="button" data-bx-to="ab-how">How a line is made</button><button type="button" data-bx-to="ab-play">Responsible play</button><button type="button" data-bx-to="ab-privacy">Privacy</button><button type="button" data-bx-to="ab-terms">Terms</button><button type="button" data-bx-to="ab-contact">Contact</button></aside>
      <div>
        <section id="ab-phil"><h3>Our philosophy.</h3><p>Wedge is an independent sports research institution. We publish what we think about a game and why, and we keep every result, wins and losses, on the record.</p><p>We are not a sportsbook, and we don’t sell certainty. The aim is clarity: a deeper read of the game so you can make your own decisions with more understanding and less noise.</p></section>
        <section id="ab-app"><h3>Our approach.</h3><dl><dt>Tactical</dt><dd>Schemes, matchups and coaching: how each side wants to win and what the defense takes away.</dd><dt>Statistical</dt><dd>Performance, usage and historical context, at the exact number on the line.</dd><dt>Human</dt><dd>Motivation, personnel and circumstances: injuries, quarterback changes, the weather, a short week.</dd><dt>Critical</dt><dd>Counterarguments, uncertainty and the limits of the evidence. Every line names the way it loses.</dd></dl></section>
        <section id="ab-how"><h3>How a line is made.</h3><ol><li>We read the game first: the preview, the injury report, the forecast and each team’s plan.</li><li>We price every rung of every player’s ladder and set our number beside the market’s.</li><li>A line has to pass the research checks: the player’s role, the expected game script and when his production comes.</li><li>Only then does price come in. A final line has a 70% or better chance even at the low end of our number and costs 75¢ or less.</li><li>After the game, every line is graded from the box score and kept on Results.</li></ol></section>
        <section id="ab-play"><h3>Responsible play.</h3><p>21+ only. Prediction markets and sports wagering are not available in every state. Never stake money you can’t afford to lose, set limits before you start, and take breaks. If you or someone you know has a gambling problem, call or text 1-800-GAMBLER.</p></section>
        <section id="ab-privacy"><h3>Privacy, in plain words.</h3><p>We keep the email address you give us to sign you in and, if you join the list, to send you free picks. Payments are handled by our payment processor; we never see your card number. Questions you ask the Analyst stay in your browser tab and aren’t stored with your name. We don’t sell your information. To be removed, use the unsubscribe link in any email or contact us.</p></section>
        <section id="ab-terms"><h3>Terms, in plain words.</h3><p>Wedge publishes research and opinions on sports and prediction-market prices for information and entertainment. It isn’t financial, investment or betting advice, and past results don’t guarantee future ones. Figures are shown before fees unless they say otherwise. Membership renews as described at checkout until you cancel; lifetime is a single payment.</p></section>
        <section id="ab-contact"><h3>Contact.</h3><p><a href="#" data-bx-contact>Email Wedge</a></p></section>
      </div>
    </div>
  </div>'''

GUIDE = '''
  <div class="rs-page v2-open" id="guide" hidden>
    <header class="wx-band"><span class="wx-label">Wedge / Guide</span><h2>How to read Wedge.</h2><p class="v2-cta">What every number means, how to read the charts and trends, and how to research a game on Wedge.</p></header>
    <div class="bx-doc bx-full">
      <aside aria-label="On this page"><p class="bx-meta">On this page</p><button type="button" data-bx-to="gd-line">Reading a line</button><button type="button" data-bx-to="gd-calls">Final lines and leans</button><button type="button" data-bx-to="gd-steps">Researching a game</button><button type="button" data-bx-to="gd-lines">The Lines page</button><button type="button" data-bx-to="gd-charts">Charts &amp; Trends</button><button type="button" data-bx-to="gd-shop">Line Shopping</button><button type="button" data-bx-to="gd-results">Results</button><button type="button" data-bx-to="gd-ask">The Analyst</button></aside>
      <div>
        <section id="gd-line"><h3>Reading a line.</h3><p>Every line on Wedge is a yes-or-no contract, such as “Patrick Mahomes under 20 rushing yards.” Four numbers sit beside it:</p>
          <dl><dt>Price</dt><dd>What one contract costs on Kalshi, which Robinhood also trades. It pays $1 if the line comes true, so 74¢ wins 26¢.</dd>
          <dt>Needs</dt><dd>The chance the line has to have to break even at that price after fees. A 74¢ line needs about 76%.</dd>
          <dt>Our number</dt><dd>Wedge’s chance that the line comes true, shown as a range (low to high). The middle is our best estimate; the low end is the cautious one.</dd>
          <dt>Hit rate</dt><dd>How often the exact line came true in the player’s 2026 games, misses included.</dd></dl>
          <p>When our number is above what the price needs, the price is in your favor. When it’s below, it isn’t.</p></section>
        <section id="gd-calls"><h3>Final lines and leans.</h3><dl><dt>Final line</dt><dd>A 70% or better chance even at the low end of our number, passes every research check, and costs 75¢ or less.</dd><dt>Conditional lean</dt><dd>Reaches 70% at our middle, or has one named condition still open (shown on the card). It becomes a final line if the condition clears.</dd><dt>Passed</dt><dd>Everything else, with the reason: below the bar, over the price cap, failed a research check, or left off by the card limit.</dd><dt>Early draft</dt><dd>A game picked on our model and the automatic checks before its research pass. Its lines can change before kickoff.</dd></dl></section>
        <section id="gd-steps"><h3>Researching a game on Wedge.</h3><ol><li>Open <b>Research</b> and pick the game. The lines on our card sit side by side at the top; each one has a button into its research file.</li><li>Open each category below them: <b>The game</b> (what each team has to do to win, the likely scripts), <b>The matchup lens</b> (where the matchup moves the number) and <b>Players</b> (the full case for each line, with the case against).</li><li>Check the price in <b>Line Shopping</b> before you act: prices move, and the cost after fees differs by platform.</li><li>After the game, the result is on <b>Results</b>, win or loss.</li></ol></section>
        <section id="gd-lines"><h3>The Lines page.</h3><p>Every line we priced this week, at any price. Filter by game, price or player, and sort any column.</p><dl><dt>Price</dt><dd>The current ask for the side shown.</dd><dt>Hit rate</dt><dd>The player’s 2026 games at this exact line, with a bar that fills to the rate.</dd><dt>Wedge %</dt><dd>Our number for the line. Green means it’s above what the price needs.</dd><dt>Bear · Base · Bull</dt><dd>Our low, middle and high projection for the stat.</dd></dl><p>Click any row to open the player’s research file: his game log, role, matchup and the injury report.</p></section>
        <section id="gd-charts"><h3>Reading Charts &amp; Trends.</h3><h4>Which spots clear the line</h4><p>Each row is a situation (a role, a script and a scheme), with how often lines in that spot came true this season and in past seasons. “Held” means the pattern also held in 2023–25. Look for spots well above 50% that also held.</p><h4>What other prop models weigh</h4><p>The left chart shows which window of recent games best predicts the next one: lower lines are better. Volume (targets, carries) is best read from the last four games; efficiency needs a longer window. The right chart ranks what carries over from one game against a defense to the next.</p><h4>Every 45–55¢ line by week</h4><p>Each line is a strategy (every Yes, every No, Wedge’s picks); the points are its win rate by week, with 50% marked. Hover a point for the record and return. A line that stays above 50% week after week is a strategy that holds up.</p><h4>Rankings</h4><p>Defensive and offensive ranks run 1st to 32nd. The top five and the bottom six are in green, because those are the matchups that move a number the most.</p></section>
        <section id="gd-shop"><h3>Line Shopping: what it’s for.</h3><p>The same contract can cost different amounts on different platforms once fees are counted. Line Shopping shows every open receiving and rushing line with what one contract really costs on Kalshi and on Robinhood after fees, how much is available at that price, and the average fill for the number of contracts you choose.</p><ol><li>Pick a game (use the arrows to scroll through them).</li><li>Search a player or choose a stat and a side.</li><li>Open a line to see every rung of the ladder, 72 hours of prices and the settlement rules. Members also see Wedge’s number on the live price.</li></ol></section>
        <section id="gd-results"><h3>Results.</h3><p>Every final line we post is graded from the box score, win or loss, at the price we posted it. The newest week is at the top; open any week to see each line. The hit rate counts every graded line; the net is in units: one unit staked on each line, so a win at 70¢ returns +0.43 units and a loss costs 1 unit, before fees.</p></section>
        <section id="gd-ask"><h3>The Analyst.</h3><p>The button at the bottom right of every page answers questions about the page you’re on: what a stat means, where something is, or how a line was made. Ask it anything about this week’s lines and it answers from Wedge’s own data, and says so when it can’t verify a number.</p></section>
      </div>
    </div>
  </div>'''

HEAD_BAR = f'''
    <div class="bx-bar">
      <button type="button" class="bx-mark" data-go="lobby" aria-label="Wedge home"><img class="v2-logo-l" src="/_blob/{LOGO_L}" alt="Wedge" width="112" height="40"><img class="v2-logo-i" src="/_blob/{LOGO_I}" alt="" width="112" height="40" aria-hidden="true"></button>
      <nav class="wg-nav bx-nav" id="bx-nav" aria-label="Main">
        <button type="button" class="rs-tab" data-page="research">Lines</button>
        <button type="button" class="rs-tab" data-page="thesis">Research</button>
        <button type="button" class="rs-tab" data-page="results">Results</button>
        <button type="button" class="rs-tab" data-page="about">About</button>
        <button type="button" class="bx-acct" id="bx-acct">Log in</button>
        <button type="button" class="bx-btn bx-btn-g bx-join" data-go="subscribe">Membership</button>
      </nav>
      <button type="button" class="bx-btn bx-btn-g bx-join bx-join-top" data-go="subscribe">Membership</button>
      <button type="button" class="bx-burger" id="bx-burger" aria-expanded="false" aria-controls="bx-nav" aria-label="Menu"><i></i><i></i><i></i></button>
    </div>'''


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r26 html: {a[:80]!r} found {c}'; s = s.replace(a, b)

    def jr(a, b, n=1):
        nonlocal js
        c = js.count(a); assert c == n, f'r26 js: {a[:80]!r} found {c}'; js = js.replace(a, b)
    V = W + 'v2/'
    # the old dark theme's hard-coded light text colors, turned dark for a white page (text colors only; backgrounds keep theirs)
    DARKEN = {'#F6F7F8': '#000', '#f6f7f8': '#000', '#F3F4F6': '#000', '#F5F6F7': '#000', '#E6E8EB': '#1A1A1A', '#E3E6E9': '#1A1A1A', 'rgba(246, 247, 248, .78)': '#1A1A1A',
              '#C9CED4': '#4A4A4A', '#D9DCE0': '#4A4A4A', '#D6D9DD': '#4A4A4A', '#D3D7DB': '#4A4A4A', '#D3D7DC': '#4A4A4A', '#A3A9B0': '#4A4A4A', '#B9BEC4': '#4A4A4A',
              '#9BE07A': '#007F38', '#3fd17f': '#007F38', '#F08A76': '#B3261E', '#F09A86': '#B3261E', '#e8a317': '#7A5C12'}
    def _dark(m):
        css = m.group(1)
        css = re.sub(r'(?<![-\w])(color\s*:\s*)(#[0-9a-fA-F]{3,8}|rgba\([^)]*\))', lambda x: x.group(1) + DARKEN.get(x.group(2), x.group(2)), css)
        return '<style>' + css + '</style>'
    s = re.sub(r'<style>(.*?)</style>', _dark, s, flags=re.S)
    # the design system, last so it wins
    i = s.rfind('</style>'); s = s[:i] + open(V + 'src/brief.css').read() + s[i:]
    sr('<div class="wg-paper">', '<div class="wg-paper bx bx-onhero">')
    sr('<h1 class="wg-visually-hidden">Wedge · Football, understood.</h1>', '<h1 class="wg-visually-hidden">Wedge · Beyond the game.</h1>' + HEAD_BAR)
    # Home: the brief's sections; the old Home stays in the page, hidden, so the scripts that fill it keep working
    a = s.index('<section class="pf-hero" aria-labelledby="hero-title">'); b = s.index('<dialog class="wz-dlg" id="wz-dlg"')
    s = s[:a] + home_html() + '\n    <div class="bx-legacy" hidden>' + s[a:b] + '</div>\n    ' + s[b:]
    sr('<div class="rs-page wg-lobby wg-play" id="lobby">', '<div class="rs-page wg-lobby wg-play bx-home" id="lobby">')
    # About and the guide
    sr('<div class="rs-page v2-research v2-open" id="research" hidden>', ABOUT + GUIDE + '\n  <div class="rs-page v2-research v2-open" id="research" hidden>')
    # Membership: one membership, four ways to pay
    sr('<header class="wx-band"><span class="wx-label"><i class="wx-dot" aria-hidden="true"></i>Wedge / Membership</span><h2>Pick your edge.</h2></header>',
       '<header class="wx-band"><span class="wx-label">Wedge / Membership</span><h2>Membership.</h2><p class="v2-cta">One membership with everything Wedge publishes. Choose how you’d like to be billed.</p></header>'
       '<div class="bx-full">' + plans_html('bx-mp') + '</div>')
    # renames: Research -> Lines (strictly the lines), Thesis -> Research (the thesis stays as it was)
    s = s.replace('<i>01</i>Research</button>', '<i>01</i>Lines</button>').replace('<i>03</i>Thesis</button>', '<i>03</i>Research</button>')
    sr('<span class="v2-sn-g">Week 13</span>', '<span class="v2-sn-g">NFL · Week 13</span>', s.count('<span class="v2-sn-g">Week 13</span>'))
    sr('<h2>Thesis.</h2>', '<h2>Research.</h2>', 2)
    sr('NFL / Week 13 · The Winning Edge</span><h2>Research.</h2>', 'NFL / Week 13</span><h2>Research.</h2>')
    sr('NBA / Thesis</span>', 'NBA / Research</span>')
    sr('<div id="v2-th-root"><p class="wx-empty">Loading the thesis…</p></div>', '<div id="v2-th-root"><p class="wx-empty">Loading the research…</p></div>')
    # the Research (lines) page title
    m = re.search(r'(<div class="rs-page v2-research v2-open" id="research" hidden>\s*<header class="wx-band">.*?)<h2>Research\.</h2>', s, re.S)
    assert m, 'r26: research title'; s = s[:m.end() - len('<h2>Research.</h2>')] + '<h2>Lines.</h2>' + s[m.end():]
    m = re.search(r'(<div class="rs-page v2-open" id="nba" hidden>\s*<header class="wx-band">.*?)<h2>Research\.</h2>', s, re.S)
    if m: s = s[:m.end() - len('<h2>Research.</h2>')] + '<h2>Lines.</h2>' + s[m.end():]
    # the footer, after the last page
    s = s.replace('<dialog class="wg-sitdlg v2-folder" id="sit-dlg"', FOOT + '\n  <dialog class="wg-sitdlg v2-folder" id="sit-dlg"', 1)
    # script: copy in the renamed links and the brief's behavior
    jr("'Read the thesis ↗'", "'Open the research ↗'")
    jr("`The full thesis for ${c.game}.`", "`The research behind ${c.game}.`")
    # membership: one plan (level 2 opens everything); Results is public
    jr("const V2_TIER = { research: 1, charts: 1, analysts: 1, results: 1, nba: 1, 'nba-charts': 1, 'nba-analysts': 1, 'nba-results': 1,\n    final: 2, thesis: 2, 'nba-edge': 2, 'nba-thesis': 2 };",
       "const V2_TIER = { research: 2, charts: 2, analysts: 2, nba: 2, 'nba-charts': 2, 'nba-analysts': 2, shop: 0,\n    final: 2, thesis: 2, 'nba-edge': 2, 'nba-thesis': 2 };   // round 26: one membership; Results is public")
    jr("1: { k: 'Research', h: 'Members only.', p: 'Every line at every price with our projection and the research file behind it, plus Charts & Trends, the analysts and the full record.' },\n    2: { k: 'Inner Circle', h: 'Inner Circle only.',",
       "1: { k: 'Membership', h: 'Members only.', p: 'Lines, Research, The Winning Edge, Charts & Trends and the Analyst: everything Wedge publishes, on one membership.' },\n    2: { k: 'Membership', h: 'Members only.',")
    jr("go.textContent = A.signedIn && lv >= 1 ? 'Upgrade to Inner Circle ↗' : 'See plans ↗';", "go.textContent = 'See membership ↗';")
    jr("(need === 1 ? 'Research is $19.99 a month. Inner Circle includes it.' : 'Inner Circle is $119.99 for the season and includes Research.'));",
       "'One membership, billed weekly, monthly, annually or once for life.');")
    # the brief's replacements for three drawing functions (the originals stay, renamed, and are called from the new ones)
    jr('function v2EdgeLayout(all, top, games) {', 'function v2EdgeLayoutOld(all, top, games) {')
    jr('function v2ThesisGame(c) {', 'function v2ThesisGameOld(c) {')
    jr('function v2DrawFrec() {', 'function v2DrawFrecOld() {')
    jr("    if (id === 'lobby') { const l = $('#lobby'); l.classList.remove('wg-play'); void l.offsetWidth; l.classList.add('wg-play'); }\n    v2InkSoon();\n  };",
       "    if (id === 'lobby') { const l = $('#lobby'); l.classList.remove('wg-play'); void l.offsetWidth; l.classList.add('wg-play'); }\n    v2InkSoon();\n    if (typeof bxOnPage === 'function') bxOnPage(id);\n  };")
    # the brief's behavior, inside the page script
    jr('  // ---------------- render ----------------', open(V + 'src/brief.js').read() + '\n  // ---------------- render ----------------')
    # one membership: the old tier names leave every label, lock and button the visitor can see
    MEMBER = [('Upgrade to Inner Circle ↗', 'See membership ↗'), ('Join the Inner Circle ↗', 'See membership ↗'), ('Start Research ↗', 'See membership ↗'),
              ('See Inner Circle ↗', 'See membership ↗'), ('for Inner Circle members', 'for members'), ('are part of Inner Circle', 'are for members'),
              ('part of Inner Circle', 'for members'), ("'Inner Circle'", "'Members'"), ('"Inner Circle"', '"Members"'), ('Inner Circle members', 'members'),
              ('an Inner Circle', 'a'), ('the Inner Circle', 'membership'), ('Inner Circle', 'membership')]
    for a, b in MEMBER: js = js.replace(a, b)
    for a, b in MEMBER[:6] + [('Research $19.99 a month · Inner Circle $119.99 for the season', 'One membership: weekly, monthly, annual or lifetime')]: s = s.replace(a, b)
    return s, js
