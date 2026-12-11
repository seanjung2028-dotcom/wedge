"""Round 35 (Fri Dec 11, owner: "keep track of the parlay record, pay, and history in a separate section in the Results tab"):
Results gets a second record under the final-line record: Bolder Wedge's parlays (ladder/parlays.py -> rh/parlay_record.csv, dataset
parlay_record). Same form as the final-line record: every parlay week by week on the left (newest week open), the hit rate, record and
net units on the right, with the across-games and same-game splits."""
V = '/home/claude/wedger/v2/'
HEAD = '''
    <header class="v2-parl-head" id="results-parl-head">
      <span class="pf-label">Bolder Wedge</span>
      <h2>Parlay record.</h2>
      <p>Every parlay on This week… when its first game kicked off, graded leg by leg from the box score.</p>
    </header>
    <section class="v2-frec v2-parl" id="results-parlays" aria-label="Bolder Wedge parlay record">
      <div class="v2-frec-list" id="parl-list" aria-label="Every parlay, week by week"></div>
      <div class="pf-proof v2-frec-proof">
        <div class="pf-blob" aria-hidden="true"></div>
        <span class="pf-label">Bolder Wedge parlays</span>
        <div class="pf-big dash-skeleton" id="parl-pct">—</div>
        <div class="v2-frec-stats">
          <span class="v2-ps v2-frec-wl"><b id="parl-wl">—</b>record</span>
          <span class="v2-ps v2-ps-net v2-frec-net"><b id="parl-net">—</b>net units</span>
        </div>
        <p class="v2-parl-split" id="parl-split"></p>
        <p class="v2-frec-note">Pay is in units: one unit on each parlay at the price together shown when it was posted, so a win at 40¢ returns +1.50 units and a loss costs 1 unit, before fees. A leg whose player doesn’t play is dropped and the parlay is re-priced without it.</p>
      </div>
    </section>'''
CSS = '''
/* round 35: the Bolder Wedge parlay record on Results */
.bx .v2-parl-head { margin: clamp(48px, 7vw, 96px) 0 clamp(18px, 2.4vw, 28px); padding-top: 22px; border-top: 1px solid #000; display: grid; grid-template-columns: auto minmax(0, 1fr); column-gap: clamp(20px, 3vw, 44px); row-gap: 6px; align-items: baseline; }
.bx .v2-parl-head .pf-label { grid-column: 1 / -1; }
.bx .v2-parl-head h2 { margin: 0; font: 700 clamp(30px, 3.4vw, 48px)/1 var(--bx-sans, inherit); letter-spacing: -.035em; }
.bx .v2-parl-head p { margin: 0; max-width: 52ch; font-size: 15px; line-height: 1.45; color: var(--pf-muted, #555); }
.bx .v2-parl-split { display: flex; flex-direction: column; gap: 6px; margin: 4px 0 0; font: 500 12.5px/1.3 var(--bx-mono, monospace); letter-spacing: .02em; }
.bx .v2-parl-split b { font-weight: 700; margin-right: 4px; }
.bx .v2-parl-h { margin-top: 10px; }
.bx .v2-parl-h b { font-size: 16px; }
.bx .v2-parl-st { font: 600 12px/1 var(--bx-mono, monospace); letter-spacing: .04em; }
.bx .v2-parl-st.is-won { color: var(--wg-green, #1a7f37); }
.bx .v2-parl-st.is-lost { color: #b42318; }
.bx .v2-parl-meta { margin: 2px 0 8px; padding: 0 6px; font: 400 11.5px/1.45 var(--bx-mono, monospace); color: var(--pf-muted, #555); }
.bx .v2-parl-leg.is-hidden b { font-weight: 500; color: var(--pf-muted, #555); }
.bx .v2-parl-leg .wz-chip:not(.pos):not(.neg) { opacity: .7; }
@media (max-width: 700px) { .bx .v2-parl-head { grid-template-columns: 1fr; } }
'''


def apply(s, js):
    def sr(a, b, n=1):
        nonlocal s
        c = s.count(a); assert c == n, f'r35 html: {a[:70]!r} found {c}'; s = s.replace(a, b)
    def jr(a, b, n=1):
        nonlocal js
        c = js.count(a); assert c == n, f'r35 js: {a[:70]!r} found {c}'; js = js.replace(a, b)
    i = s.index('<section class="v2-frec" id="results-frec"'); j = s.index('</section>', i) + len('</section>')
    s = s[:j] + HEAD + s[j:]
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    jr('  // ---------------- render ----------------', open(V + 'src/parlays.js').read() + '\n  // ---------------- render ----------------')
    jr("results: () => { v2DrawFrec(); drawResultsSummary(); drawResults(); }", "results: () => { v2DrawFrec(); v2DrawParlays(); drawResultsSummary(); drawResults(); }")
    jr("    results: [['How is the record counted?', 'Every final line we post, graded from the box score at the posted price: one contract per line, before fees. The newest week is on top; open a week to see each line.']],",
       "    results: [['How is the record counted?', 'Every final line we post, graded from the box score at the posted price: one contract per line, before fees. The newest week is on top; open a week to see each line.'],\n"
       "              ['How is the parlay record counted?', 'Every parlay on Bolder Wedge’s This week… when its first game kicked off, at the chance and price together shown then. It loses when any leg loses and wins when every leg wins. One unit a parlay, before fees.']],")
    return s, js
