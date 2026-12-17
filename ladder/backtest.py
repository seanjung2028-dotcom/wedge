"""Climb the Ladder — walk-forward backtest. For every game in a period, the model is estimated only on games before that week
(the cut), simulated, and scored on a fixed grid of ladder rungs per player and stat; outcomes come from that game's box score.
Point-in-time reconstruction: active players = those who took an offensive snap in the game (a stand-in for the pregame inactive
list); the starting quarterback = the passer on his team's first pass play; game lines = nflverse schedule spread and total.

Usage: python3 ladder/backtest.py <name> <gidx_from> <gidx_to> [B I] [param=value ...]   -> ladder/bt/<name>.parquet"""
import sys, time, json
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
from multiprocessing import Pool
sys.path.insert(0, '/home/claude/wedger/ladder')
import model as M

GRID = {'rec': list(range(1, 12)), 'recyd': list(range(10, 160, 10)), 'rushyd': list(range(10, 160, 10)),
        'rryd': list(range(20, 220, 20)), 'car': list(range(5, 30, 5)), 'passyd': list(range(150, 375, 25)), 'passatt': list(range(25, 50, 5))}
ACT = {'rec': 'rec', 'recyd': 'ryd', 'rushyd': 'rush_yd', 'car': 'carries', 'passyd': 'pyd', 'passatt': 'att'}
S = None


def init():
    global S
    S = M.Store()


def one_game(args):
    gid, prm_d, B, I, seed = args
    prm = M.Params(**prm_d)
    g = S.G.set_index('game_id').loc[gid]
    cut, home, away = int(g.gidx), g.home, g.away
    PGg = S.PG[(S.PG.game_id == gid)]
    AGg = S.AG[S.AG.game_id == gid]   # the active roster for this game (known before kickoff)
    act = {t: AGg[AGg.posteam == t].player_id.tolist() for t in (home, away)}
    pl = S.plays[(S.plays.game_id == gid) & (S.plays.kind == 'pass')]
    qbs = {t: pl[pl.posteam == t].passer_player_id.iloc[0] for t in (home, away) if (pl.posteam == t).any()}
    try:
        fh, fa = S.team_last(home, cut), S.team_last(away, cut)
    except Exception:
        return None
    if np.isnan(g.spread) or np.isnan(g.total): return None
    vol = VOLS.get(cut) if 'VOLS' in globals() else None
    out, meta = M.simulate_game(S, home, away, cut, act, prm, B=B, I=I, f_home=fh, f_away=fa, margin=float(g.spread), total=float(g.total),
                                seed=seed, qbs=qbs, vol=vol)
    rows = []
    actual = PGg.set_index('player_id')
    for (p, st), x in out.items():
        if st not in GRID: continue
        if st == 'rryd': a = actual.ryd.get(p, 0) + actual.rush_yd.get(p, 0)
        else: a = actual[ACT[st]].get(p, 0)
        a = float(a) if not isinstance(a, pd.Series) else float(a.sum())
        xb = x.reshape(B, -1)
        for k in GRID[st]:
            pb = (xb >= k).mean(1); pr = float(pb.mean())
            if 0.02 <= pr <= 0.98:
                rows.append((gid, cut, p, meta['pos'].get(p, 'QB'), st, k, pr, float(np.quantile(pb, 0.1)), float(np.quantile(pb, 0.9)), int(a >= k), a,
                             home if p in meta['players'][home] or qbs.get(home) == p else away))
    return rows


VOLS = {}
if __name__ == '__main__':
    name, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    B = int(sys.argv[4]) if len(sys.argv) > 4 else 30
    I = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    prm_d = {}
    for kv in sys.argv[6:]:
        k, v = kv.split('='); prm_d[k] = float(v)
    init()
    games = S.G[(S.G.gidx >= a) & (S.G.gidx <= b)].sort_values('gidx').game_id.tolist()
    t0 = time.time()
    with Pool(2, initializer=init) as pool:
        res = pool.map(one_game, [(g, prm_d, B, I, i) for i, g in enumerate(games)], chunksize=4)
    rows = [r for x in res if x for r in x]
    df = pd.DataFrame(rows, columns=['game_id', 'gidx', 'player_id', 'pos', 'stat', 'k', 'p', 'p_lo', 'p_hi', 'y', 'actual', 'team'])
    import os; os.makedirs('/home/claude/wedger/ladder/bt', exist_ok=True)
    df.to_parquet(f'/home/claude/wedger/ladder/bt/{name}.parquet', index=False)
    eps = 1e-6
    ll = -(df.y * np.log(df.p.clip(eps, 1 - eps)) + (1 - df.y) * np.log((1 - df.p).clip(eps, 1 - eps))).mean()
    print(f"{name}: {len(games)} games, {len(df)} forecasts, {time.time() - t0:.0f}s; Brier {((df.p - df.y) ** 2).mean():.4f} logloss {ll:.4f}; params {prm_d}")
    print(df.groupby('stat').apply(lambda d: pd.Series({'n': len(d), 'brier': ((d.p - d.y) ** 2).mean(), 'mean_p': d.p.mean(), 'hit': d.y.mean()})).round(4).to_string())
