"""Weekly model review (owner, Sun Dec 13: "Analyze and investigate the losses (Final lines) from this week ... determine if they are due
to the model's lack of foresight, unforeseen happenstance, or otherwise ... correct any corrections there needs to be. Make this a
week-to-week habit; as we intake more and more data, the model's accuracy is to be improved week-by-week.")

Run once a week is graded (nflverse posts Monday's game by Tuesday morning):
    python3 review/run_review.py <week> <res folder> [<ladder json saved before kickoff> <espn box json> ...]
It does, in order:
  1. review/pool.py      - every line on the boards posted before kickoff, graded (add the week's boards to pool.BOARDS first)
  2. bt/fit_v7.py        - refits Wedge % v7 (how much of the lens's move away from the market to keep, and line-type offsets),
                            cross-validated week by week against the market and the posted numbers -> bt/cal_v7.json
  3. brain/sig.py        - refits path B's significance test on the same graded lines -> brain/sig.json
  4. review/proj_check.py - Bolder's base projections against Kalshi's medians (when a ladder snapshot is given)
  5. the week's final-line losses with the card's own reasoning -> review/w<week>/losses.json, the list the play-by-play read starts from
The play-by-play read itself (ESPN's summary endpoint, from the browser pane: each loss's plays, the score when they happened, injuries)
and the root cause of each loss (model foresight / happenstance / other) are written up in the "Wedge weekly model review" doc.
Writes review/w<week>/summary.json."""
import json, os, subprocess, sys
import pandas as pd
W = '/home/claude/wedger/'


def sh(cmd, env=None):
    r = subprocess.run(cmd, shell=True, cwd=W, capture_output=True, text=True, env={**os.environ, **(env or {})})
    if r.returncode: print(r.stderr[-2000:]); raise SystemExit(f'failed: {cmd}')
    return r.stdout


def losses(week):
    R = pd.read_csv(W + 'rh/final_record.csv'); L = R[(R.week == week) & (R.outcome == 'Lost')]
    B = {}
    for d in sorted(os.listdir(W + 'bt')):
        if not d.startswith(f'w{week}_') or not d.endswith('board'): continue
        f = W + f'bt/{d}/final_w{week}.json'
        if not os.path.exists(f): continue
        for c in json.load(open(f))['cards']:
            for p in c['plays']:
                if p['decision'] == 'Final line' and not p.get('result'): B[p['line']] = (c['game'], p, d)   # the last board before it was played
    out = []
    for x in L.itertuples():
        g, p, d = B.get(x.line, (x.game, {}, ''))
        out.append({'game': g, 'line': x.line, 'result': x.result, 'price': int(x.price), 'market': p.get('mkt'), 'ours': [p.get('lo'), p.get('mid'), p.get('hi')],
                    'lens_pts': p.get('pts'), 'why': p.get('why'), 'counter': p.get('counter'), 'sample': p.get('sample'), 'board': d})
    return out


if __name__ == '__main__':
    week, res = int(sys.argv[1]), sys.argv[2]; extra = sys.argv[3:]
    os.makedirs(W + f'review/w{week}', exist_ok=True)
    print(sh('python3 review/pool.py', {'REVIEW_RES': res}).strip().splitlines()[-1])
    fit = sh('python3 bt/fit_v7.py'); cal = json.load(open(W + 'bt/cal_v7.json'))
    sig = json.load(open(W + 'brain/sig.json')) if not sh('python3 brain/sig.py') is None else {}
    proj = None
    if extra:
        sh('python3 review/proj_check.py ' + ' '.join([extra[0], str(week)] + extra[1:])); proj = json.load(open(W + f'review/w{week}/projections.json'))
    L = losses(week); json.dump(L, open(W + f'review/w{week}/losses.json', 'w'), indent=1, ensure_ascii=False)
    P = pd.read_csv(W + 'review/pool.csv'); F = P[P.decision == 'Final line']
    summ = {'week': week, 'pool_n': int(len(P)), 'finals_graded': int(len(F)), 'finals_hit': round(float(F.y.mean()), 3), 'finals_ours': round(float(F.mid.mean()), 1),
            'finals_market': round(float(F.mkt.mean()), 1), 'finals_price': round(float(F.price.mean()), 1),
            'v7': {k: cal[k] for k in ('beta', 'a', 'tau_beta', 'tau_a', 'cv_logloss_weeks12plus')}, 'sig': {k: sig.get(k) for k in ('beta', 'se', 'beta_low', 'n_rungs')},
            'projections': proj, 'losses': len(L)}
    json.dump(summ, open(W + f'review/w{week}/summary.json', 'w'), indent=1)
    print(json.dumps(summ, indent=1))
