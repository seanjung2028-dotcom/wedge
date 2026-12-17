"""Thu Dec 17: rebuild the research folder's player files (game logs and splits) on current nflverse data, for the same players the
Wednesday card published. The splits had read nfl8/ (a Week 10 download) since Week 8, so every chart in the folder stopped at
Week 10. Runs rh/w15_splits.py (now on nfl15/, through Week 14) in probe mode, rebuilds each published player's file, writes
rh/sit_w15.csv, then adds the head-coach, game-result and home/away splits exactly as v2/data_v2_w15.py does (v2/data/sit_w15_v2.csv).
The full chain (w15/run_chain.sh) does the same thing on its next run; this is for rebuilding between pulls."""
import sys, csv, json, os, collections
csv.field_size_limit(10 ** 9)
W = '/home/claude/wedger/'
sys.argv.append('probe')
os.chdir(W + 'rh')
exec(open(W + 'rh/w15_splits.py').read())
pub = list(csv.DictReader(open(W + 'rh/pub_live/sit.csv')))
done = miss = 0
for r in pub:
    d0 = json.loads(r['detail'])
    det = build(r['key'], d0['team'], d0['opp'])
    if det: done += 1
    else: miss += 1; print('no file now for', r['player'], d0['team'])
with open(W + 'rh/sit_w15.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'player', 'team', 'pos', 'detail'])
    for g, det in sorted(PLAYERS.items(), key=lambda x: (x[1] or {}).get('p') or ''):
        if det: w.writerow([g, det['p'], det['team'], det['pos'], json.dumps(det, separators=(',', ':'), ensure_ascii=False)])
print('player files', done, 'missing', miss)
# the extra splits, as in v2/data_v2_w15.py (its second half)
src = open(W + 'v2/data_v2_w15.py').read()
head = src[:src.index('# ---------------- players we need')]
tail = src[src.index('# ---------------- extra history splits'):]
ns = {}
exec(head, ns)
ns['SIT'] = {r['key']: r for r in csv.DictReader(open(W + 'rh/sit_w15.csv'))}
exec(tail, ns)
