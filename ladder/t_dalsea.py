import time, numpy as np, pandas as pd, sys
sys.path.insert(0, '/home/claude/wedger/ladder')
import model as M
t0 = time.time(); S = M.Store(); print('load', round(time.time() - t0, 1))
cut = 313
def recent_actives(team, n=4, out=()):
    tg = S.TG[(S.TG.posteam == team) & (S.TG.gidx < cut)].tail(n)
    p = S.PG[S.PG.game_id.isin(tg.game_id) & (S.PG.posteam == team) & (S.PG.played == 1)]
    names = S.PL.name.to_dict()
    ids = [x for x in p.player_id.unique() if names.get(x) not in out]
    return ids
outs = {'DAL': ('Jake Ferguson', 'Jonathan Mingo', 'KaVontae Turpin'), 'SEA': ('Jadarian Price', 'Drew Lock')}
act = {t: recent_actives(t, out=outs[t]) for t in ('DAL', 'SEA')}
qbs = {}
for t in ('DAL', 'SEA'):
    tg = S.TG[(S.TG.posteam == t) & (S.TG.gidx < cut)].tail(1).game_id.iloc[0]
    q = S.PG[(S.PG.game_id == tg) & (S.PG.posteam == t)].sort_values('att', ascending=False).player_id.iloc[0]; qbs[t] = q
print({t: S.PL.name.get(q) for t, q in qbs.items()})
fh, fa = S.team_last('SEA', cut), S.team_last('DAL', cut)
prm = M.Params()
t0 = time.time()
out, meta = M.simulate_game(S, 'SEA', 'DAL', cut, act, prm, B=50, I=400, f_home=fh, f_away=fa, margin=7.0, total=51.5, qbs=qbs)
print('sim', round(time.time() - t0, 1), 's; mu', meta['mu'])
names = S.PL.name.to_dict()
rows = []
for (p, st), x in out.items():
    rows.append((names.get(p), st, np.percentile(x, 10), np.median(x), np.percentile(x, 90), x.mean()))
R = pd.DataFrame(rows, columns=['name', 'stat', 'p10', 'med', 'p90', 'mean'])
print(R[R.stat.isin(['rec', 'recyd', 'rushyd', 'passyd'])].sort_values(['stat', 'mean'], ascending=[True, False]).groupby('stat').head(6).round(1).to_string())
for nm, st, k in [('Javonte Williams', 'rushyd', 80), ('Zach Charbonnet', 'recyd', 25), ('George Pickens', 'rec', 4), ('Cooper Kupp', 'rec', 2), ('AJ Barner', 'recyd', 15), ('Zach Charbonnet', 'rushyd', 60)]:
    p = [k_ for k_ in out if names.get(k_[0]) == nm and k_[1] == st]
    if p: x = out[p[0]]; print(nm, st, k, 'P(>=k)=', round((x >= k).mean(), 3))
