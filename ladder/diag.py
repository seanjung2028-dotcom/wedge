import sys, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/wedger/ladder')
import model as M
S = M.Store()
prm = M.Params(**{k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])})
games = S.G[(S.G.gidx >= int(sys.argv[1])) & (S.G.gidx <= int(sys.argv[2]))].game_id.tolist()
rows = []
for gid in games:
    g = S.G.set_index('game_id').loc[gid]; cut = int(g.gidx)
    PGg = S.PG[S.PG.game_id == gid]
    act = {t: PGg[(PGg.posteam == t) & (PGg.played == 1)].player_id.tolist() for t in (g.home, g.away)}
    pl = S.plays[(S.plays.game_id == gid) & (S.plays.kind == 'pass')]
    qbs = {t: pl[pl.posteam == t].passer_player_id.iloc[0] for t in (g.home, g.away)}
    out, meta = M.simulate_game(S, g.home, g.away, cut, act, prm, B=10, I=200, f_home=S.team_last(g.home, cut), f_away=S.team_last(g.away, cut), margin=float(g.spread), total=float(g.total), qbs=qbs)
    TG = S.TG[S.TG.game_id == gid].set_index('posteam')
    for t in (g.home, g.away):
        rows.append(('team', t, 'npass', meta['mu'][t][0], TG.n_pass[t])); rows.append(('team', t, 'nrush', meta['mu'][t][1], TG.n_rush[t]))
    A = PGg.set_index('player_id')
    for (p, st), x in out.items():
        col = {'rec': 'rec', 'recyd': 'ryd', 'rushyd': 'rush_yd', 'car': 'carries', 'tgt': 'targets', 'passyd': 'pyd', 'passatt': 'att'}.get(st)
        if col is None: continue
        rows.append((meta['pos'].get(p, 'QB'), p, st, x.mean(), float(A[col].get(p, 0))))
D = pd.DataFrame(rows, columns=['pos', 'who', 'stat', 'pred', 'act'])
print(D.groupby(['stat']).agg(n=('pred', 'size'), pred=('pred', 'mean'), act=('act', 'mean')).round(2).to_string())
print(D[D.stat.isin(['tgt', 'recyd', 'rushyd'])].groupby(['stat', 'pos']).agg(n=('pred', 'size'), pred=('pred', 'mean'), act=('act', 'mean')).round(2).to_string())
