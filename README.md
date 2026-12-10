# Wedge

Wedge screens NFL player-prop and game lines on Kalshi and Robinhood, prices them with its own model, and publishes a weekly card of final lines and conditional leans. The card, the board, projections and a graded record all live on a hosted dashboard page. This repo is the code behind that page and the weekly pipeline that feeds it.

This is a working snapshot from Week 10 of the 2026 season, exported from the session workspace. Raw downloads and generated datasets are left out; see **Not in this repo** below.

## How a week runs

1. **Pull inputs.**
   - nflverse player stats, play-by-play, snap counts and schedules come from GitHub releases into `dlNN/` (not committed).
   - Kalshi ladders (props, spreads, totals, winners) and ESPN injury reports come in through a browser pull and are saved as JSON in `pullMMDD/`.
   - Kickoff-hour weather comes from open-meteo.
2. **Build inputs.** `w10/build_inj.py` and `w10/build_inputs.py` turn the pulls into the files the chain reads.
3. **Run the chain.**
   - Features and adjustments run first: `mom/pg_next_w10.py`, `arch/build_feat_w10.py` and `bt/rff_w10.py`.
   - Then the board chain in `rh/w10_*.py` runs in this order: `events, analyze, build_inband, categorize, atd, keep_certs, totals, splits, matchup, reads_cand, model, proj_exp, build_all, injflags, game_reads`.
   - Last, `v2/data_v2_w10.py` builds the site's data files.
4. **Build the card.** `final10/build.py` builds each game's card (final lines, conditional leans and passes), then `final10/make_final_js.py` writes `final.js` and `brain.js`.
5. **Build the site.**
   - Build with `v2/build_v2.py`, then `v2/split_v2.py`, then `v2/hbuild.py`. The last one writes a local harness page you can test.
   - Run the checks: `node v2/t16.js <harness.html>` covers every page, and `node v2/t17.js <harness.html> <shots dir>` saves screenshots.
6. **Publish.**
   - The page is a dashboard artifact. Each dataset is a CSV uploaded as an asset and pointed to by a `datasets/<id>` document.
   - The page itself is the `files/` documents: `index.html`, `wg.js`, `wg.css`, `final.js` and `brain.js`.
   - `v2/blobmap.json` maps local asset ids to the live ones.
   - The standalone website is `site/`, built by `v2/build_site.py` (see **Standalone website** below).
7. **Settle.**
   - `bt/settle_w10.py` (Thursday) and `bt/settle_w10s.py` (Sunday) grade every posted line from the box scores.
   - `bt/results_w10.py` writes the record file, `rh/results_w6_w10.csv`.
   - Certified picks are the `wedger/certs` document; `rh/certs_seed.json` is the local copy.
   - `python3 bt/card_bt/summary.py` refreshes the card records on Results (backtest vs. live card) from every graded `finalNN/final_wNN.json`.
8. **Card backtest, Weeks 1–9** (`bt/card_bt/`, shown on Results):
   - `pool_real.py`: Weeks 7–9 real Robinhood main lines from the record, with point-in-time lens features.
   - `pool_rebuilt.py`: Weeks 2–6 lines rebuilt from box scores the way the books set them (fit and checked on the real Week 7–9 lines; `rebuild_check.json`). Robinhood kept no prop prices before Week 7.
   - `card_bt.py`: the Week 11 card rules (v6 range, the checks, one line per player, four per game, the card mix), with v6 refit without the week for Weeks 7–9. Writes `rh/card_bt.csv` and `rh/card_bt_sum.csv` through `summary.py`. Results shows the final-line record (Weeks 1–9) at the top; `EXCLUDE` in `summary.py` lists the four lines the owner left out (noted on the page). `ADDED` lists Wedge picks the owner added to it by hand, and the Week 10 card's certified finals follow; together they are `rh/final_record.csv`.
9. **Model tests, Nov 17** (`bt/next_steps/`, all on the 1,314 settled Weeks 7–10 main lines at real prices, each week scored by a model that never saw it; `common.py` is the shared harness):
   - `calib.py` (confidence): held out, final lines already win about as often as they say (62% stated, 63–68% won). No correction is applied.
   - `terms.py` (football terms, one at a time): only receiving blitz split × pass attempts faced beat both the market and the formula. `adopt.py` fits it on top of the live weights (held fixed) and writes `bt/cal_v6_terms.json`, which `lens/v6.py` reads. The product is held to ±1.5.
   - `sim.py` (game simulation: carries × yards per carry, targets × catch rate × yards per catch, settings from 2025): loses to the market on its own and adds nothing to it. Not used.
   - `brain_terms.py` (Nov 21, the research checks as numbers: role trend, script, close games, recent form, late work): none beat the formula in both held-out tests, so they stay pass/fail checks.
   - `brain_blend.py` (Nov 21, the owner's spec: two projections joined nonlinearly, 1,000 fits averaged): projection 1 is v6 (itself held out by week), projection 2 is the research method's number for the exact line (his hit rate at the threshold over all 2026 games, expected-script games, one-score games and his last 3, shrunk to the mid with 6 games). Forms tried: `cos²θ·p1 + sin²θ·p2`, `logit p1 + a·sin(logit p2 − logit p1)` and a scaled sine. Each fit was repeated on 1,000 game-bootstrap resamples and the parameters averaged. The trig blend did best: θ = 0.224, so p2 carries 5%. Held out it is a near-wash: log loss −0.00036 vs v6 leaving a week out (90% interval −0.0015 to +0.0007), +0.0007 forward, and the held-out card was 14–8 on finals vs 13–6 for v6. Adopted at the owner's direction on Nov 21: `bt/brain_blend.json` is read by `lens/v6.py`, which applies it to p, lo and hi; delete that file to go back to v6 alone. Report: `bt/next_steps/brain_blend_report.json`.

## Website and memberships (live at https://wedgepicks.com)

`site/` is the public website: the same pages as the dashboard artifact, served by Cloudflare Pages with a small server in `functions/` for sign-in and paid access.

- **Who sees what** (one membership since Dec 2):
  - Everyone: Home (with two free final lines and recent hits), Results (every final line we post, wins and losses), Line Shopping prices, About, How to read Wedge, Membership and Sign in.
  - Members (level 2): everything else: Lines, The Winning Edge, Research, Charts & Trends, Analysts, Wedge's number in Line Shopping, NFL and NBA. Weekly, monthly, annual and lifetime billing all give the same access.
  - Analysts (level 3): everything, plus the email-list export.
  - Anyone who bought the old Research subscription or Inner Circle pass counts as a member.
  - Locked pages show a blurred picture of the page (`site/assets/locked/`) with a way to join or sign in. The paid data itself never reaches a visitor without access.
- **Files:**
  - `site/index.html`, `wg.js`, `wg.css`: the page. `runtime.js` asks `/api/me` who is signed in, then loads what that visitor may see.
  - `site/data/public.json`, `final-public.js`, `brain-public.js`: what everyone gets (the settled certified record; this week's games and scores, no picks).
  - `lib/protected/`: the paid files (all datasets, the full card), gzipped. They are bundled into the `/p/` function, not served as static files.
  - `functions/api/`: `me`, `login` (emails a 6-digit code), `verify`, `logout`, `stripe` (webhook), `checkout` (`?plan=weekly|monthly|annual|lifetime`: a Stripe Checkout page with the member's email filled in, or the plan's link), `portal` (Stripe's billing portal for the signed-in member: card, invoices, cancel), `health` (yes/no for each setting below, no values), `creators` (the creator-code commission statement for signed-in analysts: by code and month, or `?format=csv` for every credited payment), `signup` (the free-picks email list: POST adds an address to KV `sub:<email>` with where on the site it came from and when; GET returns the list as CSV to signed-in analysts). `functions/p/[[path]].js` checks the visitor's level before serving a paid file. Shared code: `lib/wedge.js`.
  - Versioned `?v=<hash>` URLs let browsers cache everything; a new build shows up on the next visit.
- **Settings** (Cloudflare: Workers & Pages > wedgepicks > Settings): `WEDGE_GATING` (`on` locks paid pages; anything else keeps the site open), `SESSION_SECRET` (optional since Dec 5: without it a random one is made once and kept in KV), `RESEND_API_KEY`, `MAIL_FROM`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_SECRET_KEY` with `STRIPE_PRICE_WEEKLY`, `_MONTHLY`, `_ANNUAL`, `_LIFETIME` (or, instead, Payment Links in `CHECKOUT_WEEKLY`, `CHECKOUT_MONTHLY`, `CHECKOUT_ANNUAL`, `CHECKOUT_LIFETIME`), `STRIPE_TIERS`, `PRICE_WEEKLY`, `PRICE_MONTHLY`, `PRICE_ANNUAL`, `PRICE_LIFETIME`, `BILLING_PORTAL`, `ANALYST_EMAILS`, `MEMBER_EMAILS`, and the KV binding `WEDGE`. Each is described at the top of `lib/wedge.js`. The old `CHECKOUT_RESEARCH`, `CHECKOUT_INNER`, `INNER_EMAILS` and `RESEARCH_EMAILS` still work (as the monthly checkout and as member comps). `https://wedgepicks.com/api/health` shows which are set.
  - **Going live, in order** (status Sun Dec 6: steps 1–4 and 6 done and live — KV, Resend (wedgepicks.com verified), Stripe live mode with the product, four prices, customer portal and an 8-event webhook; tested end to end in the sandbox (sign-in, checkout, renewal, cancel); live checkout pages checked for all four plans. Left: creator codes, and `WEDGE_GATING=on` when the owner decides to lock the paid pages):
    1. KV: Workers & Pages > KV > create a namespace (e.g. `wedge`), then wedgepicks > Settings > Bindings > add KV namespace, variable name `WEDGE`.
    2. Email: a resend.com account; add the domain `wedgepicks.com` there and put its DNS records (SPF, DKIM) in Cloudflare DNS; create an API key and save it as the secret `RESEND_API_KEY`; set `MAIL_FROM` to `Wedge <login@wedgepicks.com>`.
    3. Stripe: one product "Wedge membership" with four prices (weekly, monthly, annual recurring; lifetime one-time). Save the secret key as `STRIPE_SECRET_KEY` and the four price ids as `STRIPE_PRICE_*`. Add a webhook endpoint `https://wedgepicks.com/api/stripe` with the events `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `charge.refunded`, `charge.dispute.created`, and save its signing secret as `STRIPE_WEBHOOK_SECRET`. Turn on the customer portal (Settings > Billing > Customer portal) so members can cancel.
    4. Prices shown on the site: `PRICE_WEEKLY` etc., e.g. `$9.99`.
    5. Creator codes (optional, any time): for each creator, a coupon (the discount) and a promotion code with the creator's code as its text (e.g. `JASON`). Their link is `https://wedgepicks.com/?code=JASON`: the site remembers it for 30 days and checkout applies it. `CREATOR_RATE` sets the commission (default `0.5`).
    6. Redeploy (any push, or Deployments > Retry) so the new settings apply, check `/api/health`, buy each plan once in Stripe's test mode, then set `WEDGE_GATING` to `on`.
  - Prices: until `PRICE_*` are set, each plan shows "Price soon". Until a `CHECKOUT_*` link is set, its button opens a "Notify me" form that adds the email to the list, tagged with the plan.
  - Stripe: weekly, monthly and annual are subscriptions, lifetime a one-time payment. Put `plan` = `weekly`/`monthly`/`annual`/`lifetime` in each Payment Link's metadata (or map link ids in `STRIPE_TIERS`) so member records say which billing they chose.
- **Rebuild:** `python3 v2/build_v2.py && python3 v2/split_v2.py && python3 v2/build_site.py`, then sync. `--fast` skips re-rendering the blurred previews.
- **Test locally:** `npm i wrangler@4` in a scratch folder, then from the repo root run `wrangler pages dev site --kv WEDGE --binding WEDGE_GATING=on --binding SESSION_SECRET=test --binding ANALYST_EMAILS=you@example.com`. Without an email key, sign-in shows the code on the page (local only).
- **Host:** Cloudflare Pages project `wedgepicks`, branch `main`, no build command, output directory `site`. Pages builds `functions/` automatically. Each push to `main` redeploys.

## Design (round 26, Wed Dec 2)

The site follows the design brief ("Beyond the game.") and Jason's notes. The source is `v2/r26_brief.py` (page markup, the home page, About, How to read Wedge, the membership grid), `v2/src/brief.css` (the design system) and `v2/src/brief.js` (header, menu, sign-ups, plans, Winning Edge and Research layouts, Results by week, the Analyst button). Round 26 runs last in `build_v2.py`.

- **Look:** white below the hero, black type and 1px black rules, Helvetica Neue with IBM Plex Mono for labels (`brand/fonts/`), square corners, no shadows, gradients, grain, glass or cursor spotlight. Green (#009A44) only on checkout and the most important buttons. The hero is the one dark moment.
- **Header:** fixed; transparent with white type over the home hero, white with black type once you scroll and on every other page. Menu: Lines (the old Research page), Research (the old Thesis), Results, About, Log in and a green Membership button. Phones get a menu button.
- **Home:** hero, recent hits (the latest week's games where every final line won, 3 or more lines), two free final lines (this week's top two, games with a research pass first), the email sign-up, Why Wedge, our approach, a sample research file (Jadarian Price under 40, Week 12) and the membership grid.
- **Hero photo:** a placeholder dark field for now. Put the photo at `brand/hero.jpg` and rebuild; `build_site.py` publishes it as `assets/img/hero.jpg`.
- **The Winning Edge:** small boxes grouped by game in kickoff order; games share rows. Games without their research pass carry an "Early draft" tag.
- **Research:** the game's lines side by side, each with a "Dive deeper" button into its file, then each category (the game, the matchup lens, players) as a dropdown.
- **Results:** open to everyone; the record sits on the right, the newest week on top and each week is a dropdown.
- **Rankings:** only the number turns green, for ranks 1–5 and 27–32 (`BX_RANK_TOP`, `BX_RANK_BOTTOM` in `brief.js`).
- **Line Shopping and Research:** arrow buttons at both ends of the game strip.
- **Helmets:** one per team in its own shell and facemask colors (`helm/recolor.py` → `helm/out/`).
- **Analyst:** a button at the bottom right of every page with help for that page and a box that asks the Analyst.
- **How to read Wedge** (`#guide`): reading a line, final lines and leans, researching a game, the Lines page, Charts & Trends, what Line Shopping is for, Results and the Analyst. Every page strip links to it.
- **Email list:** the home form and the plan "Notify me" forms post to `/api/signup`. Nothing is emailed yet; the copy promises free picks by email, not a daily schedule.
- **About** (`#about`): what Wedge is, how it works, the philosophy, responsible play, plain-language Terms and Privacy drafts (for the owner to review) and contact.

## Live tools: Line Shopping and Analyst (Nov 17)

Two pages under NFL > Live. Both are open to every visitor; the server decides what each plan sees.

- **Line Shopping** (`#shop`):
  - Every open Kalshi receptions, receiving-yards, rushing-yards and rush + rec yards line in a game, both sides, read live from Kalshi's public API (Cloudflare caches prices for 10 seconds and price history for 2 minutes).
  - Each line shows what one contract costs after fees on Kalshi (taker fee, rounded up on the order) and on Robinhood (which trades NFL props on Kalshi's book: commission up to 1¢ plus up to 1¢ exchange fee), the depth at the ask and the average fill for the chosen number of contracts, the ladder of thresholds, 72 hours of Kalshi prices and Kalshi's settlement rules.
  - DraftKings, FanDuel, BetMGM, Fanatics and Caesars are listed as "No feed". Their prices need a licensed odds feed; none is connected.
  - Members (or everyone while `WEDGE_GATING` is off) also get Wedge's number on the live price: the card build's lens moves applied to the live Kalshi middle, with the 10th–90th percentile range, the gap to the best price, the estimated value per contract and the card's call. Others see prices only.
  - Watched lines are kept in the visitor's browser only.
- **Analyst** (`#ask`):
  - Questions go to `/api/v1/ask`, which runs Claude (`claude-sonnet-5-5` by default) with seven tools: `find_lines`, `get_line`, `get_player_games`, `get_card`, `get_record`, `explain_method` and `answer`.
  - Every number in an answer must appear in a tool result or the visitor's question. If one doesn't, the model gets one retry; after that the answer is replaced with a "couldn't verify" message.
  - It won't price in-game situations or two outcomes together, never quotes sportsbooks, and treats tool text as data. Wedge's numbers and the card need a membership.
  - The conversation lives in the visitor's tab (sessionStorage). Nothing is stored on the server except the daily rate-limit counters in KV.
- **Files:**
  - `v2/src/shop.js`, `v2/src/ask.js`, `v2/src/tools.css`, added to the page by `v2/r16_tools.py`.
  - `functions/api/v1/shop/{games,board,market}.js`, `functions/api/v1/ask.js`.
  - `lib/live.js` (Kalshi reads, fees, Wedge on the live price), `lib/analyst.js` (prompt, tools, number check), `lib/gate.js` (plan level).
  - `lib/gen/live.js` and `lib/gen/logs.js`: the server's copy of this week's lens moves, card and game logs, written by `v2/build_live.py` (run by `build_site.py`). They are bundled into the functions, never served from `site/`.
- **Settings** (same place as above):
  - `ANTHROPIC_API_KEY` (secret, required; without it the Analyst page says it isn't switched on yet).
  - `WEDGE_ANALYST` (`off` turns the Analyst off without removing the key).
  - `ANALYST_MODEL` (default `claude-sonnet-5-5`), `ANTHROPIC_VERSION` (default `2023-06-01`).
  - `ANALYST_PER_IP_DAY` (default 25 questions per visitor per day) and `ANALYST_TOTAL_DAY` (default 400 a day for the whole site). Both need the `WEDGE` KV binding; without it there is no limit.


## Bolder Wedge: the Climb the Ladder model (Mon Dec 7)

The owner asked for a second model that gathers each card's highest-chance lines and finds value and leverage in combinations of them. It follows the "Climb the Ladder" spec (four PDFs: general, Model I quantitative, Model II qualitative, and the dual-model orchestration), and its page, **Bolder Wedge**, sits after The Winning Edge. Members only, like The Winning Edge.

**Code** (`ladder/`):
- `prep.py`: nflverse play-by-play 2023–26, weekly stats, snap counts, weekly rosters and the id crosswalk are downloaded to `ladder/raw/` (not synced) and turned into compact tables in `ladder/data/` (not synced). These are plays, games, team-games, player-games, and active-roster games: every week a skill player was on his team's active roster, whether or not he touched the ball.
- `model.py` (Model I): a generative game simulation.
  - Each offense's pass attempts and rushes come from an OLS on point-in-time tendencies (its own recent volume, what the opponent allows, margin, total), plus a residual drawn jointly from one real game.
  - Targets and carries go out by Dirichlet-multinomial on each player's share over his active-roster games. Known outs' shares go to the active players in proportion to their own shares. A participation shock covers early exits.
  - Catches come at a shrunk catch rate. Yards per catch and per carry come from the player's own plays, mixed with his position's league pool (n/(n+m)) and scaled by the opponent's yards allowed^β.
  - Passing yards are the team's simulated receiving yards.
  - Each outer refit re-estimates everything on a Bayesian game-cluster bootstrap. Live runs use 1,000 refits × 1,000 games per game (1,000,000 simulated games). Backtests used 30 × 300 per game, a reduced count disclosed on the page.
- Model II: confirmed facts only. These are the week's active roster (nflverse weekly rosters, status ACT), ESPN's injury list at the price check (out, doubtful and reserve lists come off; questionable players stay), the starter from the last game, and the Kalshi-implied margin and total (`slate.game_lines`).
- `backtest.py` / `evaluate.py` / `compare.py` / `calib.py` / `report.py`: walk-forward backtests and their scoring.
  - Hyperparameters were chosen on 2024 Weeks 6–17 only: h_player 4, alpha 80, shock 0.5, other_floor 0.02.
  - Calibration (Platt by stat family) was chosen and fitted on 2025, then locked.
  - The untouched test is 2026 Weeks 1–13: 192 games, 91,410 rungs. Brier was 0.1340 against 0.1486 for each player's last-8-game rate, a skill of +9.8% (95% CI 8.6 to 10.8). Calibration slope 0.978, intercept 0.05.
  - Rungs with a low end at 70%+ came in 87.5% of the time against 86.8% predicted.
  - Caveat: the grid backtest takes each game's active roster from nflverse's weekly roster file, which records game-day status.
- `kalshi.py` / `slate.py` / `select_bt.py`: the selection procedure on the Kalshi ladders saved before kickoff in Weeks 10–13 (`pull1114`, `pull1121`, `pull1128`, `pull1206b`), with what was known at each pull.
  - **Findings:**
    - On every listed rung, the market's own price beat Model I (Brier 0.1599 vs 0.1685).
    - A logit blend of the two, fitted leave-one-week-out, put almost all the weight on the market. The weights fitted on all four weeks, in `ladder/blend.json`, are a=0.060, b(model)=0.084, c(market)=0.900.
    - The page's chance is that market-informed blend.
    - Stage-1 lines (low end ≥ 70%, any price) came in 82.5% against 83.6% predicted (6,289 rungs, average 86¢).
    - Finals (≤ 75¢ and not above our number) came in **64% against 75% predicted** (188, -19.6 units). Anchors went 70% (predicted 76%, n=44), and anchor + two locks 39% (predicted 44%, n=23).
    - The simulated same-game dependence did no better than independence (pairs: Brier 0.1086 vs 0.1086).
  - **Status shown on the page:** chances are validated; an edge over market prices is not.
- `run.py`: the live run. `python3 ladder/run.py <pull dir> <week> [B I]` writes `ladder/out/ladder_w<week>.json` and `v2/out/ladder.js` (`window.WZ_LADDER`).

**Page** (`v2/r30_bolder.py`, `v2/src/bolder.js`, `v2/src/bolder.css`; `v2/build_site.py` serves `ladder.js` at T2 beside `final.js`, with a locked stub in `data/ladder-public.js`):
- (Round 30 layout, replaced by round 31 above.) **01 Climb the ladder:** a game tab, a "Climb" select (any final; the anchor is the top final), and a rung track (swipe, ‹ › buttons, arrow keys). It shows the rung's chance, range, price, payout and projection, two lock selects (any final from any game, or none), and the combination's chance, price together, payout and value. Same-game joint chances come from 8,192-simulation bitsets: lift times the calibrated legs, capped at the smallest leg. Cross-game legs multiply.
- **02 The highest-chance lines:** stage 1 ranked by chance, with stage 2 shown beside each line. "Top of each ladder" (the hardest rung still at 70%+) or every rung.
- **03 Combinations:** 2–5 legs, same game or across games, one line per player. Ranked by chance, then value; sortable by value or payout.
- **04 The model:** both models, the 2026 test with its reliability table, and the rules on real prices with the status line.
- **Layout (round 33, Wed Dec 9, from the owner's design notes):** this replaces round 31's climber with the index column.
  - Header: "Bolder Wedge." with "Bet on this week’s overperformers". The price-check line is gone.
  - **This week…** shows the three highest-chance parlays of an anchor and two locks (3 final lines, one per player, same rules), ranked only by the chance all legs come in (`L.top`, from `ladder/why.py`). Each shows its legs, the chance all legs come in, price together, pays and value, plus **Learn more**. When fewer than three exist, the last slot says more post as Sunday's ladders list. On Wed Dec 9 only MIN @ NE had finals, so there were two.
  - **Learn more** opens the player view:
    - The player's name, big.
    - **Why?** (a third of the width): three dropdowns (Historical performance, This week’s matchup, Game script). They're written in the page from `L.why`, the numbers `ladder/why.py` adds, and the counts follow the selected rung.
    - The ladder (two thirds), with our projection in Wedge green: bear, base and bull (10th, 50th and 90th percentile) placed along the rungs by value, plus a band between bear and bull.
    - Below: the ticket (chance all legs come in, price together, pays, value, and "Back to the model’s rungs" once climbed) beside the locks. Clicking a lock puts its ladder in the view, and every leg keeps its own rung.
  - Then every combination (Learn more on each), every line at 70%+ (Learn more on rungs of a final's ladder), the model section (tightened), the four numbers moved to the very bottom, and the fine print. The index column ("Game", "Line to climb") and the stage's status sentence are gone.
  - Round 33b (Wed Dec 9, 1:40 PM, owner):
    - Parlay No. 1's player view is open when the page loads.
    - The Combinations and Every line heads are compact, with the title right beside its label.
    - The player view puts the ladder on the left with the ticket beside it, so every step shows in the ticket's numbers. The locks sit below the ladder, with Why? beside them.
    - Lock rows are compact: the name in bold and the line on one line, the chance and price small below.
    - Empty parlay slots say "N/A".
  - **Owner's rule (Wed Dec 9):** the parlays are always the week's highest-probability ones across every NFL game and player with ladders at the latest pull, not one game. `why.top3` ranks every 3-leg combination, same game and across games. If no parlay qualifies, the slots say N/A.
  - **Round 34 (Thu Dec 10, owner):**
    - **This week…** is two lists: **Across games** (legs from more than one game), then **Same game** (every leg from one game), each the three highest-chance 3-leg parlays of its kind (`L.top_cross`, `L.top_same` from `why.top3_by`; the page falls back to ranking `L.combos`). Empty slots say N/A. Cards in the across list show how many games they span. The page opens on whichever list's No. 1 has the higher chance, and the player view's tag says which list it came from.
    - **Lock Shopping** replaces Locks: every final line of the week (`L.finals`) except the ladder in view, ranked by chance, with Add and Remove and no limit. A Games filter (All games, or the game in view) appears when finals span more than one game; eight rows show, then Show more. The row you used stays under the pointer.
    - Round 34b (Thu Dec 10, 12:25 PM, owner asked why the Lines page's finals weren't there): Lock Shopping now offers both lists of finals. The Lines page's (the card's `Final line` plays, Sunday's early drafts included) come in as `L.card` from `why.card_map`, each matched to its Bolder rung by player, stat, side and threshold, at the card's own number and price; `run.py` keeps the simulation bitsets for those rungs (`why.card_keys`) so same-game legs still move together. Bolder Wedge's own finals keep the simulation's number and their ladders. A Finals filter (All, Lines page, Bolder Wedge) sits beside the Games filter, and each row says which list it's from. Lines-page legs have no ladder in the player view (their number is the card's, not the ladder's), so they aren't clickable in Your Ticket. Why they weren't there before: Bolder's simulation prices the card's MIN @ NE finals at 67–73%, so each costs more than its number (Henry is under the 70% bar), and none cleared its second stage.
    - **Your Ticket** replaces Ticket: it lists every leg (the ladder in view, then each lock with × to remove; clicking a lock shows its ladder), then the chance all legs come in, price together, pays and value. "Back to the model’s ticket" restores the parlay's original legs and rungs. Joint chances use the same simulation bitsets (same game) and multiply across games, so any number of locks works.
  - `ladder/why.py` runs at the end of `ladder/run.py`; standalone: `python3 ladder/why.py <week>`. It adds `why` (per player and stat: 2026 log, season and last-four averages, volume, share of team volume over the last four, efficiency, the opponent's allowance to his position with rank, last four and per volume, the game's Kalshi margin, total and implied points, the simulation's expected passes and runs, and the projection) and `top`.
- **Layout (round 31, Mon Dec 7, owner: "not satisfactory"):** rebuilt on the home page's grid (`brief.css`): full-bleed black rules, a narrow index column and three equal columns, section heads in the home page's two-column form. From the top:
  - four numbers on how far to trust the page;
  - **Climb the ladder** in three columns: the game and the final lines as a list (no dropdown); the ladder, a bar per rung showing its chance, with the 70% bar as a dashed rule across them (black bars clear it, grey bars don't, the rung you're on is inverted), then the rung's chance, price, payout and range; and the ticket, with the rung, two lock rows (each opens a native picker) and the combined chance, price, payout and value;
  - the highest-chance lines as a framed table with a chance bar, where every rung on a final's ladder has a "Climb" link that opens it in the climber;
  - combinations as receipts on the grid, where two- and three-leg ones have "Open in the climber";
  - the model as an editorial index, with the status line beside it and a reliability chart.
  - Phones: the lists scroll sideways, the ladder runs edge to edge, and the table turns into a list. Only the section that changed is redrawn, and the ladder keeps its scroll position and glides to the new rung.
- **Stale-copy check (round 31):** the 9:31 AM screenshot was unstyled because an edge served the previous deploy's `wg.css` under the new `?v=` URL, and browsers kept it for 4 hours. `build_site.py` now stamps a build id (`BID`, a hash of `wg.js`, `wg.css` and the runtime): `wg.css` ends with `:root{--wg-build:"<BID>"}` and `wg.js` with `window.WG_BUILD = "<BID>"`. The index, which is never cached, checks both. A wrong stylesheet gets a fresh copy (`&r=<BID>`) at once. A wrong script reloads the page once with a fresh `wg.js` (a `sessionStorage` flag stops it from looping).
- Loading: the page fetches `ladder.js` itself when the boot didn't bring it (`window.WEDGE_LAD` in the index carries both URLs). Mon 9:17 AM a Cloudflare edge had cached the previous deploy's `runtime.js` under the new `?v=` URL (it raced the deploy), so the boot never loaded the ladder and members saw "Bolder Wedge failed to load". `runtime.js` now carries a build stamp, so its URL changes every build. Note: the zone's browser cache TTL (4 hours, seen as `max-age=14400`) overrides `_headers`' 10 minutes for `.js` files; lowering it to "Respect existing headers" in Cloudflare's Caching settings would shorten any future stale copy.
- Week 13 live run: `pull1207a` (Mon 8:01 AM CT), DAL @ SEA. Anchor: Emanuel Wilson 10+ rushing yards (73¢, 76%). Locks: Pickens 4+ catches, Javonte Williams 40+ rushing yards.

## The model

- **Wedge % (v6):** see `lens/v6.py` and `lens/core.py`.
  - It starts from the market midpoint, then moves receiving and rushing lines by backtested matchup features: what the defense allows, where the targets go, the blitz split, run direction, box count, volume, comparable defenses and consistency at the number.
  - Passing, TD and interception lines stay at the market.
  - Nov 21 – Nov 26, receiving and rushing lines were then joined with the research projection for the exact line (`research_p` in `lens/v6.py`; weight from `bt/brain_blend.json`, about 5%). Retired Fri Nov 27 with the earlier research method (`BLEND = None`): from Sunday of Week 12, Wedge % is the lens alone.
  - `v6.WEEK` is the week being priced (tables use every game before it). It must move each week: Tuesday's Week 12 build still had 11, which left Week 11 out of that card's numbers and checks (fixed Fri Nov 27; most posted numbers moved under a point).
  - Weights live in `bt/cal_v6.json` and the out-of-sample report in `bt/rep_v6.json`, both fit with `bt/fit_v6.py`.
- **Week 13 lines dropped for injury reasons (Mon Dec 7, owner):** `bt/w13_record/voids_w13.json` lists them with the reason. `final13/build.py` shows each as Void on its card, and `bt/w13_record/add_w13.py` leaves them out of the record, win or lose. The rule has three parts: the line's own player left injured; a same-unit teammate's status resolved after our last update against what the research assumed; or the team's starting QB left injured on the first drive.
  - The owner's four: Chase under 100 (Higgins ruled out after the 8:25 AM update; the research expected him to play), Gibbs 80+ rushing (ankle, didn't return), Jonah Coleman 2+ catches (RJ Harvey active), Daniels 20+ rushing (hurt on the first drive).
  - Added under the same rule: Croskey-Merritt under 15 receiving (a win) and the Ekeler 15+ rushing lean (Daniels' exit), and the Fannin under 60 lean (Denzel Boston played; the research expected him to sit).
  - Checked and kept: Addison, Doubs, Jalen McMillan, Josh Jacobs and Zachariah Branch all played as the research allowed. Myles Price was scratched late but had a 16–22% snap role. LaPorta and Jameson Williams stay (Gibbs is a back, and the passing game didn't change hands).
  - Week 13 finals are now 23–11 (−170¢), leans 11–3. Record: 84–28 (75.0%), +836¢, ROI 11.1%. Kalshi settled every one of these lines on the stats, so the record no longer matches a holder's settlement on those seven.
- **Rules v3.2 (Mon Dec 7, set by the owner): probability first, price second.** Every line is screened and ranked on its chance before price is read: the low end of our (calibrated) range must reach 70% and the research checks must pass. Only then does price apply, and it removes a final only when the line costs over 75¢ or more than our own number says it's worth (our middle under the ask; `brain/rules.py` `EDGE = 0`). That line stays a lean. Price and payout only break ties: the card's sort is tier, then the low end, then the middle, then the cheaper price (`final13/build.py`, `RV.key`). v3.1's 5-point room is off. Under v3.1, Sunday night's HOU @ PIT had three leans priced about right, and all three won (Warren 24, Schultz 5, Hutchinson 83 receiving), so v3.1 left three winners off the finals. The line-type calibration (`bt/cal_cat.json`) stays. Mon 8:02 AM CT board: `bt/w13_mon_board/` (DAL @ SEA finals: Javonte Williams under 80 rushing, Charbonnet under 25 receiving, Pickens 4+ catches, Kupp 2+ catches, Barner 15+ receiving).
- **Rules v3.1 and line-type calibration (Sun Dec 6, 6:50 PM CT, from HOU @ PIT on; the owner asked to learn from Week 13's Sunday daytime losses):**
  - Post-mortem: the graded finals from Weeks 12–13 whose middle number was under 5 points above the price went 66% at an average 73.5¢ (72 lines, −492¢). Finals with 5+ points of room went 85% (13 lines, +166¢). Josh Allen under 40 and Ja'Marr Chase under 100 were finals with our number *below* the price, because v3 path A checked only the 70% bar. Many losses missed by one or two units (Shipley 31/30, DeVito 31/30, Bell 33/30, Fannin 61/60, Mooney 3/3, D. Douglas 5/4): the ranges were too tight around thresholds.
  - Rule (`brain/rules.py`, `EDGE = 5`): a path-A final also needs our middle number at least 5 points above the price. A likely line that's priced about right becomes a lean. Path B (50–75¢, significance test) is unchanged. `EDGE = 0` restores v3. The site's method text (`TEXT['final']`, `TEXT['value']`) says so.
  - Wedge % calibration (`bt/fit_cat_cal.py` → `bt/cal_cat.json`): an offset by position × market × side, the hit rate minus our average number from the graded record, shrunk by n/(n+20). Misses are capped at −5 points and credit at +2. The biggest moves are WR receiving-yard unders −4.7 (17 lines, 65% against our 75%), RB rushing overs −3.6 and QB rushing unders −1.4. RB rushing unders, WR receiving overs and RB receiving unders get +2. `final13/build.py` adds it to the low, middle and high before the rules; `W13_CALCAT=0` turns it off. Refit it each week after grading.
  - Research lessons (ISR, applied by hand from this card on): a Yes line on a part-time player (Helm 2+, Jonah Coleman 2+, Ekeler 15+) needs a steady snap share, not just the role check. Unders on a team's top receiver and on a running quarterback carry boom risk the log under-counts (Chase 172, McMillan 94, Jefferson 13 catches, Allen 70, Mahomes 26). Treat a questionable or banged-up starter's Yes line as injury-exposed (Daniels left after one carry).
  - Effect at 6:47 PM CT: HOU @ PIT has no final (three leans priced about right). DAL @ SEA keeps one final (Javonte Williams under 80 rushing at 75¢, ours 81%); Pickens, Kupp, Barner and Charbonnet drop to leans. Board saved in `bt/w13_sun_night_board/`.
- **Research method from Sunday of Week 12: Independent Sports Research v1** (`brain/ISR_Clone_v1_2026-11-24.md`, the owner's spec, read-only; keep private).
  - Game first: environment and stakes, both offense-defense pairings, each player's fundamentals (current role over stale averages), momentum against his own baseline, team analysts and coaching quotes, film breakdowns (labeled when only a description was read), human context as a secondary hypothesis, then the board. Never claim film that wasn't watched; never fabricate numbers.
  - Computable checks: `brain/isr.py` (role, game script, late work as vetoes; form against baseline and the full log as evidence). The hand research is in the week's `brain_layer.py` (`RESEARCH`, `RESEARCH_PLAYER`, and `RESEARCH_MARKET` for markets the model doesn't price).
  - Markets: rushing attempts and yards, receptions, receiving yards, rush + rec yards, passing attempts, yards and TDs, player TDs, spreads, team totals, team sacks. Never individual sacks.
  - The spec's 51/60 ledger is user-reported and not blind: never show it on the site or describe it as a hit rate.
- **Research checks through Friday of Week 12 (the earlier method):** see `brain/gates.py` and `final10/brain_layer.py`.
  - A line must clear on price and pass several checks before it can be a final:
    - no backup quarterback in the game
    - a steady role
    - the side clearing in the likely game script and in close games
    - for overs, not leaning on fourth-quarter work
  - `bt/brain_bt.py` backtests the checks on Weeks 7–9.
  - The method itself is `brain/Master_Prompt_2026-11-23.txt` (from Week 12). The Nov 13 version, `brain/OG_Brain_Master_Prompt_Pre_YouTube_2026-11-13.md`, stays untouched as the restore baseline. Keep both private.
- **Pick rules, Weeks 7–11 (v1):** a final line's low end beats the price after fees; a lean's middle does. Games with a backup quarterback were left off. Card mix: about one under for every three overs (`RATIO` in `final10/brain_layer.py`).
- **Pick rules from Week 12 (v2, `brain/rules.py`), set by the owner Mon Nov 23 under the revised master prompt:**
  - Lines are ranked by the chance the exact line hits. Price and value come second: each line shows what the price needs against our number, but that never moves it.
  - Final line: the low end of our range is 70%+, it passes the role, game-script and late-work checks and the hand research, and it costs 75¢ or less.
  - Lean: our middle is 70%+ but the low end is under 70%, or one named condition is open (a questionable tag, or a backup quarterback's receiving lines until he has started 2 of his team's last 3 games).
  - Backup-quarterback games are no longer left off. There is no under/over mix. One line per player and four per game, as before.
  - The 75¢ cap is the owner's setting. The 70% bar is Wedge's own conversion, since the master prompt has no fixed numbers.
  - `finalN/build.py` runs v2 when `WEDGE_RULES=v2`. `final11` defaults to v1 so Week 11 stays as posted. When `final12/` is copied from `final11/`, make v2 its default and give its `brain_layer.py` a `BACKUP` table (team → starter and his starts in the last 3).
  - Page copy for v2 is `v2/r21_rules.py`. It shows only when the card's data carries `rules: 'v2'`.
  - `bt/w11_likely/` holds the Week 11 test: the chance-first backtest, the v2 shadow card (`build/`) and its grading.
- **Pick rules v3, from Sunday of Week 12 (`brain/rules.py`, set by the owner Fri Nov 27):**
  - The 70% bar and the 75¢ cap stay (path A, as in v2).
  - Path B: a line priced 50–75¢ that misses the bar is a final line only if our number is statistically significantly above its break-even (price + 2¢). `brain/sig.py` fits how much of the lens's move over the market has held up on graded held-out rungs (logit offset model, standard errors clustered by player and game) and takes the one-sided 95% lower bound. On Week 11 alone (5,563 rungs) beta = 0.48 ± 0.68 (one-sided p = 0.24), so the bound sits below the market and no line qualifies yet. Add each graded week to `SOURCES` and re-run `python3 brain/sig.py`.
  - Up to five lines a game (the method's five, or fewer), one per player. Research picks in unpriced markets show the market's number, labeled as the market's (`market_only`).
  - Page copy: `v2/r23_research.py` (v2 copy shows for v3 too; `v3Rules()` adds the research and markets rows).
- **Which number to rank by (Tue Nov 24, `bt/w12_model/`):** every Kalshi rung on Week 11's final-draft board (5,563 graded, Monday night included) was scored for five numbers: Kalshi's mid, Wedge % as used (v6 + the 5% research projection), the sportsbooks' fitted consensus, books moved by the lens, and a books/Wedge average. Wedge % matched Kalshi's log loss (0.4855) and its v2 card did best (39–7, +505¢; Kalshi's mid 39–9, +328¢). The books' curve was worse than Kalshi's own price (log loss +0.034, 90% interval +0.013 to +0.060; overconfident above 90%), so it is used only to price rungs Kalshi hasn't listed. Wedge % stays the number.
- **Week 12 pipeline (Tue Nov 24):** nflverse through Week 11 is in `nfl12/` (`dl18` and `dl19` now point there; `nfl/` keeps the Week 11 inputs). `w12/mkw12.py` generated the Week 12 scripts from Week 11's. Kalshi was pulled in the browser from the public market list into `pull1124/raw/` (one call per series) and converted with `pull1124/convert.py`; ESPN injuries and the Open-Meteo kickoff forecast came the same way. `final12/build.py` runs v2 by default. No sportsbook pull yet, so there are no early (book-priced) lines and the page hides that block.
- **Week 12 Saturday update (Sat Nov 28 evening):** fresh Kalshi pull (`pull1128/`, merged with `pull1128/merge_raw.py`), ESPN injuries with Friday's final designations, a new kickoff forecast, and the research pass redone in `final12/brain_layer.py` (the Saturday block). Run with `W12_PULL=pull1128 W12_INJ=pull1128 W12_RES=res1128` plus the Friday flags; `W12_RES` points the build at fresh nflverse scores and stats so the Wednesday–Friday games show as final and graded from Tuesday's card. Mims under 20 was graded from nflverse (0 catches), so Week 12's Wednesday–Friday finals went 13–1.
- **Week 14 Thursday update (Thu Dec 10, 11:21 AM CT, game day for MIN @ NE):**
  - Kalshi re-pulled into `pull1210/`, same series and method as Wednesday. Receptions and most attempt ladders are still only listed for Thursday.
  - ESPN injuries (11:23 AM, Thursday's final designations) and the forecast (36°F, wind 6 mph at Gillette) refreshed. Chain: `W14_PULL=pull1210 W14_INJ=pull1210 bash w14/run_chain.sh`. Card: `final14/build.py` with `W14_INJ_AT='Thu Dec 10, 11:23 AM CT'` and the same 14 draft games. The board is in `bt/w14_thu_board/`.
  - MIN @ NE final designations: Douglas has none and plays; Minnesota's Isaiah Rodgers and Myles Price are out, Blake Cashman questionable; Maye is out. Research added for Jordan Mason under 70 rushing yards and Gavin Bartholomew under 2 receptions (kept), and Eli Raridon under 30 receiving yards (research pass: over 30 in four of his last six, and the Henry read counts on his role growing). Finals: Stevenson 10+ receiving, Mason under 70 rushing, Bartholomew under 2 receptions, Henry 15+ receiving (now 67¢), Hockenson under 6 receptions.
  - Bolder Wedge: `ladder/run.py pull1210 14`, 15 games, 9 ladder finals across six games. This week…'s three parlays are now all across games (43%, 43%, 42%): Rattler under 30 rushing, DeVito under 30 rushing and Richardson under 60 rushing; Rattler, DeVito and Kiner 10+ rushing; Rattler, Richardson and Kiner.
  - Page notes: `v2/r32_week14.py` (CHK/INJ, the price-check and injury sentences).
- **Week 14 Wednesday update (Wed Dec 9, 6:15 AM CT):**
  - Kalshi re-pulled into `pull1209/`. The Kalshi API page now blocks `eval` (CSP `default-src 'none'`), so the per-series transform is pasted into each browser call instead of read from `wz_fn14`; the output format is unchanged.
  - Sunday and Monday now have receiving-yards, rushing-yards, passing-yards, passing-TD and anytime-TD ladders. Receptions, attempts and rush + rec yards are still only listed for Thursday.
  - ESPN injuries (6:16 AM, Tuesday's practice reports) and the forecast were refreshed. Chain: `W14_PULL=pull1209 W14_INJ=pull1209 bash w14/run_chain.sh`. Card: `final14/build.py` with `W14_INJ_AT='Wed Dec 9, 6:16 AM CT'` and `W14_DRAFT_GAMES` set to the 14 Sunday and Monday games (early drafts until their research pass). The board is in `bt/w14_wed_board/`.
  - MIN @ NE research updated: Addison was full and is off the report, Douglas was limited again, and Van Ginkel is out for the season. Finals: Henry 15+, Stevenson 10+. Leans: Douglas 20+ (if he plays), Hockenson under 6 receptions, Hollins 15+ receiving yards.
  - Bolder Wedge: `ladder/run.py pull1209 14`, 15 games. Only MIN @ NE has ladder finals; its anchor is now Aaron Jones Sr. 20+ rushing yards.
  - Page notes: `v2/r32_week14.py` (CHK/INJ and the price-check sentence).
- **Week 13 closed, Week 14 opened (Tue Dec 8, ~7:30 AM CT):**
  - Grading: Monday night's DAL @ SEA went 3–2 on finals (Pickens 3 catches and Kupp 1 lost). nflverse posted all of Week 13 (`res1208/`, with `games.csv` from the `schedules` release), and ESPN's box scores agree (`w13/espn_box/box_1208.json`). `w13/tue.sh` runs the record, analyst picks and card. `bt/w13_record/add_w13.py` adds the Monday board (`bt/w13_mon_board`). `final13/build.py` now matches nflverse names without suffixes ('Kyle Pitts Sr.' is 'Kyle Pitts'), which had voided a winning line.
  - Week 13 finals went 26–13 (−238¢), leans 11–3 (+69¢), with seven injury voids not counted. Record: 87–30 (74.4%), +768¢, ROI 9.7%. Analyst picks: 7–10.
  - Bolder Wedge: `ladder/raw` refreshed (2026 files through Monday night), `prep.py` rerun, and `select_bt.py` refit on graded Weeks 10–13. Blend: a=0.043, b=0.081, c=0.897. Finals on saved prices: 65% hit against 75% predicted (145). Anchors: 74% against 76%.
  - Week 14 setup:
    - `nfl14/` holds nflverse through Week 13, and `dl18` and `dl19` point there. `w14/mkw14.py` generated the Week 14 scripts from Week 13's.
    - Hand fixes: `rh/w14_analyze.py` matches `dec-1[0-4]` slugs; `w14/build_inputs.py` defaults to DEC13; `lens/v6.py` WEEK = 14; `final14/brain_layer.py` has the Week 14 QB table, BACKUP and `gates.Ctx(..., 14)`, with Week 13's research removed.
    - Kalshi was pulled in the browser at 7:25 AM CT into `pull1208/`, all 14 series, saved through a padded tool output (`merge_raw.py`, `convert.py`). Player ladders are listed only for Thursday's MIN @ NE so far; every game has its game lines. ESPN injuries (7:26 AM) and the Open-Meteo kickoff forecast are saved alongside.
    - Run: `W14_PULL=pull1208 W14_INJ=pull1208 bash w14/run_chain.sh`, then `final14/build.py` with `W14_INJ_AT='Tue Dec 8, 7:26 AM CT'`. The posted board is in `bt/w14_tue_board/`.
    - MIN @ NE has its research pass: Drake Maye is out, so Tommy DeVito makes a third start; A.J. Brown is on IR; Douglas and Addison are questionable. Finals: Henry 15+ receiving yards, Stevenson 10+ receiving yards. Leans: Douglas 15+ (if he plays), Aaron Jones under 3 catches, Jefferson under 110.
    - Bolder Wedge, Week 14: `ladder/run.py pull1208 14`. The anchor is Corey Kiner 10+ rushing yards (74¢, 75%).
    - `v2/r32_week14.py` (the last round) moves the page to Week 14, and `build_site.py` reads the `_w14` datasets.
- **Week 13 pipeline (Wed Dec 2):** nflverse through Week 12 is in `nfl13/` (`dl18` and `dl19` now point there). `w13/mkw13.py` generated the Week 13 scripts from Week 12's; the card builder (`final13/build.py`) and the research layer (`final13/brain_layer.py`) were then cleaned of Week 12's locks and research by hand, and `rh/w13_analyze.py` matches December game slugs. Kalshi was pulled in the browser at 7:28 AM CT into `pull1202/` (all 14 series, one page each; `merge_raw.py`, `convert.py`), with ESPN injuries and the Open-Meteo kickoff forecast (`espn_inj_w13.json`, `weather_w13.json`, copied to `rh/weather_w13.json` with WSH keys). Run: `W13_PULL=pull1202 W13_INJ=pull1202 bash w13/run_chain.sh`, then the card with `W13_DRAFT_GAMES=<the Sunday and Monday games>` so those cards say they are an early draft (`draft_note`). Thursday's KC @ LAR has its research pass (no AP preview yet: ESPN injuries, depth charts, logs and snap counts); Blake Corum under 90 rushing is a research pass. The posted board is saved in `bt/w13_wed_board/`. `lens/v6.py` WEEK = 13; `v2/r25_week13.py` moves the page to Week 13.
- **Week 13 Sunday afternoon (Sun Dec 6, 3 PM CT):** Kalshi re-pulled at 3:00 PM CT (`pull1206c/`, all 14 series; RECYDS needs a second page), ESPN injuries at 3:01 PM CT and the kickoff forecast for HOU @ PIT and DAL @ SEA. Games that had kicked off (and the 3:25 PM games, `W13_LOCK`) keep the 8:25 AM card (`W13_PREV=bt/w13_sun_board`); the re-priced board is saved in `bt/w13_sun_pm_board/` (HOU @ PIT: Hutchinson under 40 receiving went over the 75¢ cap and Hutchinson under 4 receptions took its place). `rh/w13_categorize.py` skips games whose moneyline has closed (final). The noon games were graded from ESPN's final box scores: `w13/espn_box/box_1206.json` (saved from ESPN's summary endpoint in the browser pane with `w13/espn_box/save_box.py`) feeds `W13_ESPN_BOX`, which the card build (`final13/build.py`: a game there counts as played and its lines grade from the box; a player not in the box stays open), `bt/w13_record/add_w13.py` (Sunday's 8:25 AM board joins `CARDS`; `MANUAL` is filled from the box) and `bt/w13_record/add_w13_picks.py` (analyst picks) all read. `w13/sun_pm.sh` runs the three. Sunday noon finals went 14–5 (Chase 172 receiving, Mooney 3 catches, Gibbs 34 rushing, Daniels 4 rushing on one carry — Marcus Mariota threw 24 of Washington’s 28 passes — and Helm 0 catches lost); Week 13 finals 17–6 (+32¢), leans 6–4 (−128¢); record 78–23 (77.2%), +1,038¢, ROI 15.4%, Weeks 1–10, 12, 13. When nflverse posts Sunday, re-run with the new folder: the scripts assert ESPN and nflverse agree. **Sunday late games (6:40 PM CT):** the box json was re-saved with all 11 daytime games and every player in any box-score category (a listed player played; a blank stat is 0), which graded Ray Davis (kick returns, no carries); the noon games' offensive rows were unchanged. The 3:05/3:25 PM finals went 7–9 (Allen 70 rushing, Jefferson 13 catches, McMillan 94 receiving), so Sunday daytime finals are 21–14; Week 13 finals 24–15 (−438¢), leans 8–5 (−150¢); record 85–32 (72.6%), +568¢, ROI 7.2%. `final13/build.py` now allows a played game with an ungraded line.
- **Week 12 settled (Tue Dec 1):** nflverse posted Monday's CAR @ TB (CAR 38–20; `res1201b/`), and ESPN's box score matched every graded line. The re-priced card went 3–2 (−72¢): Irving 144 rushing, Etienne −3 rushing, Godwin 39 receiving (under 40 by one yard) won; Egbuka 74 and Coker 162 receiving lost. Week 12 finals 35–11 (+112¢), leans 9–6 with one void (−176¢). Record 61–17 (78.2%), +1,006¢, ROI 19.7%, Weeks 1–10 and 12. Build with `W12_RES=res1201b` and CAR @ TB out of `W12_LOCK`/`W12_MONLOCK`; every Week 12 game now shows graded.
- **Week 12 Monday evening (Mon Nov 30):** CAR @ TB was re-priced before its 7:15 PM CT kickoff: Kalshi re-pulled for that game only at 6:49 PM CT (`pull1130/`, Saturday's pull with the CAR @ TB groups replaced by `pull1130/merge_mon.py`; pulled one event at a time with `?event_ticker=<SER>-26NOV30CARTB`) and ESPN's inactives read at 6:55 PM CT. The rebuilt card (rules v3) went live at 7:08 PM CT with five finals: Irving 60+ rushing (75¢), Etienne under 15 rushing (73¢), Godwin under 40 receiving (75¢), Egbuka under 60 receiving (75¢), Coker under 70 receiving (74¢); Saturday's Otton under 40 and the three leans dropped off. It is saved as posted in `bt/w12_mon_board/` and merged into `bt/w12_posted/`; `add_w12.py` takes CAR @ TB from it, and the build locks it with `W12_MONLOCK="CAR @ TB"`. Snap counts (`res1201/`) showed Jalen Nailor played 39 snaps with no catch, so his under 30 won: the build and `add_w12.py` now grade a player who took offensive snaps but has no stat row as 0, and void only a player with no snaps. Week 12 finals 32–9 (+184¢) with CAR @ TB to grade; record 58–15 (79.5%), +1,078¢.
- **Week 12 Monday morning (Mon Nov 30):** nflverse posted Sunday's games (`res1130/`): all 24 ESPN-graded entries matched it, and Sunday night's LV @ CLE went 3–1 on finals (Washington Jr. 19 against 20+), with Nailor under 30 open: no stat row and no snap counts yet, so it isn't counted until it's known whether he played. Week 12 finals 31–9 (+158¢); record 57–15 (79.2%), +1,052¢. `bt/w12_posted/` merges the cards as posted before kickoff (Tuesday's for Wed–Fri, Saturday's for Sun–Mon); build with `W12_PREV=bt/w12_posted W12_RES=res1130 W12_LOCK="…,CAR @ TB" W12_SATLOCK="CAR @ TB"` so the page shows every played game graded (the build now grades rushing attempts and treats missing stats as zero) and keeps each graded line's research.
- **Final-line record, Week 12 Sunday (Sun Nov 29 evening):** `add_w12.py` now also reads Saturday's posted Sunday/Monday card (`bt/w12_sat_board/`) and grades its finished games from ESPN's final box scores (the `MANUAL` entries) until nflverse posts them: Sunday's finals went 15–7, so Week 12 stands 28–8 (+150¢) with LV @ CLE and CAR @ TB still to grade. Re-run with fresh nflverse stats to check the entries and add the last two games.
- **Final-line record, Week 12 (Fri Nov 27 evening):** `bt/w12_record/add_w12.py` appends the Week 12 card's graded finals to `rh/final_record.csv` and rewrites the `final_record` row of `rh/card_bt_sum.csv` and `rh/frec.csv` (new columns `weeks`, `skip`, `note`; the page reads its labels from them, `v2/r24_record.py`). The owner counts Week 12 but not Week 11 (its card finals went 0–4, −202¢); the page labels the record "Weeks 1–10, 12" and shows Week 11 as not counted. DEN @ PIT was graded from news box scores before nflverse posted it (Nix 7 rushing, Bernard 1 for 58); Mims under 20 stays pending until his line is found. Re-run the script with fresh nflverse stats to add Mims and check the box-score entries; add Sunday and Monday's finals the same way once graded. Before-copies of the three files are in `bt/w12_record/`.
- **Week 12 Sunday and Monday (Fri Nov 27):** Kalshi pulled in the browser into `pull1127/raw/` (all eligible series, two pages for receiving yards) and converted with `pull1127/convert.py` (`kalshi_extra_w12.json` holds the new markets). Run with `W12_PULL=pull1127 W12_INJ=pull1127 W12_PREV=bt/w12_tue_board W12_LOCK="GB @ LAR,CHI @ DET,PHI @ DAL,KC @ BUF,DEN @ PIT" bash w12/run_chain.sh`. `bt/w12_tue_board/` is Tuesday's posted card; locked games keep it. `final12/build.py` now defaults to v3.

## Layout

| Folder | What it holds |
|---|---|
| `lens/` | Matchup tables, features and the v6 probability |
| `bt/` | Backtests, model fits, settlement and record building |
| `brain/` | Research checks and the saved method baseline |
| `final10/`, `final9*/` | Card builders for Weeks 10 and 9 |
| `rh/` | Weekly board chain, plus the base page (`index_full.html`, `wg.js`, `wg.css`) |
| `v2/` | Site version 2: source in `v2/src`, patches (`r8_week.py`, `r9_week10.py`), build, harness and tests. `v2/out` is the last built site. |
| `arch/`, `mom/` | Play-level features, defensive adjustments and momentum inputs |
| `w8/`, `w9/`, `w10/` | Per-week input builders and small input files |
| `pullMMDD/` | Raw Kalshi and ESPN pulls by date (inputs that can't be fetched again later) |
| `picklog/`, `certs10/` | Pick log rows and Week 10 certified final rows added to the record |
| `nba/`, `helm/`, `photos/`, `harness/` | NBA work, helmet art build, player photo tooling, older test harness |

## Running it elsewhere

- **Paths:** the scripts use an absolute base path, `W = '/home/claude/wedger/'`. Point that at your clone, or replace it with an environment variable, before running.
- **Python packages:** pandas, numpy, scikit-learn and requests.
- **Node:** Playwright, for the page tests.

## Not in this repo

- nflverse downloads (`dl*/`, `nflverse_dl*/`). They come back with the same release URLs.
- Generated weekly datasets (board, projections, outlooks, splits) and harness pages. Rerun the pipeline to rebuild them.
- Live-site store snapshots, brand studies and image assets.
- The raw Nov 8–12 pick log. Its verified rows are in `picklog/rows_nov8_12.csv`.

`rh/check.js`, `v2/v1_js.js`, `rh/wg.js`, `v2/out/wg.js` and `site/wg.js` contain the site owner's contact email (it's on the published page). Keep the repo private or remove it before sharing.

## Units and creator codes (Sat Dec 5)

- **Units:** every net on the site is in units, at one unit staked on each line: a win at p¢ returns (100 − p) / p units (a 70¢ win is +0.43u), a loss costs 1 unit, before fees. The home record, Recent hits (ranked by hit rate, then net units), Results (each line, each game's card, each week and the total) and graded research files use it (`v2/r26_brief.py` `units()`, `v2/src/bt.js`, `v2/src/v2.js` `v2Units`).
- **Creator codes:** About has the program (`v2/r29_units_creators.py`): a discount for members who join with a creator's code, and 50% of every payment those members make for the creator (`CREATOR_RATE`), net of refunds and chargebacks, paid monthly once payments are 30 days old, FTC disclosure and 21+ rules, contractor and tax terms (W-9 / 1099-NEC at the IRS threshold, $2,000 for 2026; W-8BEN outside the US). The program terms are a plain-language draft for the owner and a lawyer to review. Links `?code=NAME` are kept 30 days in the browser and carried into checkout (`/api/checkout?code=`, or `prefilled_promo_code` on a Payment Link); the webhook credits each payment to the code in KV (`cx:<CODE>:<payment id>`), and `/api/creators` reports commission by code and month.
- **Folder (Sat Dec 5, afternoon):** a classic file folder in brushed silver: `brand/folder/brushed.webp`, an original render in the style of the owner's reference (`v2/brushed_gen.py`). The back panel stands a strip taller than the front; the closed tabs rise from it and the open tab from the front, all to one height, with S-curved shoulders and softly rounded tops (third-cut tabs, like a manila folder); no outlines anywhere (`v2/r27_folder.py`). Tabs: Overview, Injury Report, Data. All type in the file is the site's (Helvetica Neue, IBM Plex Mono for small labels); the file shows no prices; the sheet's scroll bar is white. Overview draws the bear, base and bull as points on a bell curve centred on the base case, as wide as the player's game-to-game spread this season (never narrower than the bear-to-bull gap), with the line marked and the over side shaded (`v2Bell` in `v2/src/v2.js`).

## Analyst picks (Sun Dec 6)

- The Analysts page reads `rh/analysts_seed.json` (copy of the live `wedger/analysts` doc in the Wedger artifact; the Wedge artifact keeps the same copy). A pick is a key `w<week>|<game>|<market>|<contract>`, one contract at its listed price.
- Each pick's price comes from the `pick_prices` dataset (`rh/pick_prices.csv`: key, week, game, market, contract, price, priced_at), so a pick shows even when its line is outside the Lines page's price band.
- Under picks are stored as their own contract, `Player: Under X.5 …`, priced at the No ask (Kalshi markets are listed as Over contracts only).
- Week 13 (Sun Dec 6, priced ~9:36 AM CT): Sean, Chris and Jason each have the same 17 picks (DET @ ATL, SF @ NYG, LAC @ TB, WSH @ TEN as Wedge's three finals, PHI @ ARI, MIA @ DEN, CAR @ MIN, BUF @ NE). They show as pending until results rows for them (`results` dataset: week, game, market, contract, outcome, profit_c) are added when the week is graded; an Under wins when the stat lands under the line, and profit is 100 − price on a win, −price on a loss.
- Week 13 graded (Sun Dec 6, 3:23 PM CT): `bt/w13_record/add_w13_picks.py` adds the finished games' picks to `rh/results_w6_w11.csv` as week 13, group `Week 13 settled (pick)` (like Week 7's picks), from ESPN's box scores. The eight noon picks went 4–4 (−161¢): LaPorta, Singletary, Otton and Croskey-Merritt won; Gibbs, Likely (7 catches against under 6.5), Helm and Daniels lost, so the WSH @ TEN parlay lost. The nine late picks (PHI @ ARI, MIA @ DEN, CAR @ MIN, BUF @ NE) were graded at 6:40 PM CT: 3–6, so all 17 went 7–10 (−385¢).
