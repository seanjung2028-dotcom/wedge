"""Climb the Ladder — Model I (quantitative): a generative, play-volume game simulation for every skill player in one NFL game.

Production chain, per team (the spec's "team plays -> dropbacks -> targets -> receptions -> yards" and "plays -> carries -> yards"):
  1. Team volume. Pass attempts and rushes for each offense come from a regression on point-in-time team tendencies (offense's own
     recent volume, the opponent's volume faced, expected margin and total), plus a jointly drawn residual taken from one historical
     game (both teams' pass and rush residuals together), so the two offenses' volumes and the pass/run split keep their correlation.
  2. Allocation. Targets and carries are split among the active players with a Dirichlet-multinomial whose mean is each player's
     recent share (games he played, exponentially weighted) and an "other" bucket; a participation shock (early exit / reduced role,
     drawn at the position's historical rate) can cut any player's share in a simulated game.
  3. Efficiency. Each target is caught at a shrunk catch rate; each catch and each carry gains yards drawn from the player's own
     weighted history mixed with his position's league pool (empirical Bayes weight n / (n + m)), scaled by the opponent's yards
     allowed per catch / per carry relative to league (exponent BETA, chosen in validation).
  4. Passing yards are the sum of the team's simulated receiving yards; pass attempts are the team's simulated attempts.
Parameter uncertainty: every outer iteration b re-estimates shares, catch rates and yards pools on a Bayesian (exponential-weight)
game-cluster bootstrap of the history; each outer iteration then runs I inner game simulations. Outcomes are stored per simulation, so
probabilities for any rung, and joint probabilities for any set of lines in the same game, come from the same simulated games.
"""
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
D = '/home/claude/wedger/ladder/data/'
SKILL = ('QB', 'RB', 'FB', 'WR', 'TE')


class Store:
    """All history, loaded once. Everything is cut point-in-time by gidx (season*100+week order key) at use."""
    def __init__(self, h_team=6.0):
        self.G = pd.read_parquet(D + 'games.parquet')
        self.TG = pd.read_parquet(D + 'team_games.parquet').sort_values(['posteam', 'gidx'])
        self.PG = pd.read_parquet(D + 'player_games.parquet')
        self.PL = pd.read_parquet(D + 'players.parquet').set_index('player_id')
        self.plays = pd.read_parquet(D + 'plays.parquet')
        self.PG = self.PG[self.PG.pos.isin(SKILL)].copy()
        self.AG = pd.read_parquet(D + 'active_games.parquet')
        self.RA = pd.read_parquet(D + 'roster_act.parquet')
        self._features(h_team)
        # per-catch and per-carry yards with their game, for pools
        P = self.plays
        self.REC = P[(P.kind == 'pass') & (P.comp == 1)][['game_id', 'gidx', 'posteam', 'defteam', 'tgt', 'ryd']].rename(columns={'tgt': 'player_id', 'ryd': 'y'})
        self.CAR = P[P.kind == 'rush'][['game_id', 'gidx', 'posteam', 'defteam', 'car', 'rush_yd']].rename(columns={'car': 'player_id', 'rush_yd': 'y'})
        pos = self.PL.pos.to_dict()
        self.REC['pos'] = self.REC.player_id.map(pos); self.CAR['pos'] = self.CAR.player_id.map(pos)

    def _features(self, h):
        """point-in-time EWMA team tendencies (shifted so a game's features use only earlier games)"""
        T = self.TG.copy()
        a = 1 - 0.5 ** (1 / h)
        f = lambda s: s.shift(1).ewm(alpha=a, min_periods=3).mean()
        T['off_pass'] = T.groupby('posteam').n_pass.transform(f)
        T['off_rush'] = T.groupby('posteam').n_rush.transform(f)
        D_ = T[['game_id', 'defteam', 'gidx', 'n_pass', 'n_rush', 'rec_yd', 'rush_yd', 'n_comp']].sort_values(['defteam', 'gidx']).copy()
        D_['def_pass'] = D_.groupby('defteam').n_pass.transform(f)
        D_['def_rush'] = D_.groupby('defteam').n_rush.transform(f)
        D_['def_ypc'] = D_.groupby('defteam').rec_yd.transform(f) / D_.groupby('defteam').n_comp.transform(f)   # yards per catch allowed
        D_['def_ypr'] = D_.groupby('defteam').rush_yd.transform(f) / D_.groupby('defteam').n_rush.transform(f)  # yards per rush allowed
        T = T.merge(D_[['game_id', 'defteam', 'def_pass', 'def_rush', 'def_ypc', 'def_ypr']], on=['game_id', 'defteam'], how='left')
        g = self.G.set_index('game_id')
        T['home'] = T.game_id.map(g.home) == T.posteam
        sp = T.game_id.map(g.spread)   # nflverse: positive = home favored
        T['margin'] = np.where(T.home, sp, -sp)
        T['total'] = T.game_id.map(g.total)
        self.TF = T
        # latest defensive tendencies per team (for forecasting a new game)
        self.D_ = D_

    def team_last(self, team, cut, h=6.0):
        """a team's point-in-time EWMA tendencies as of a cut (for a game not yet played)"""
        a = 1 - 0.5 ** (1 / h)
        o = self.TG[(self.TG.posteam == team) & (self.TG.gidx < cut)]
        d = self.TG[(self.TG.defteam == team) & (self.TG.gidx < cut)].sort_values('gidx')
        ew = lambda s: s.ewm(alpha=a).mean().iloc[-1]
        return {'off_pass': ew(o.n_pass), 'off_rush': ew(o.n_rush), 'def_pass': ew(d.n_pass), 'def_rush': ew(d.n_rush),
                'def_ypc': ew(d.rec_yd) / ew(d.n_comp), 'def_ypr': ew(d.rush_yd) / ew(d.n_rush)}


class Volume:
    """team pass attempts and rushes: OLS on point-in-time features, fitted on games before the cut; residuals drawn by game"""
    X = ['off_pass', 'def_pass', 'margin', 'total']
    XR = ['off_rush', 'def_rush', 'margin', 'total']

    def __init__(self, store, cut, min_gidx=None):
        T = store.TF[(store.TF.gidx < cut)].dropna(subset=['off_pass', 'def_pass', 'off_rush', 'def_rush', 'margin', 'total'])
        if min_gidx is not None: T = T[T.gidx >= min_gidx]
        self.bp = self._ols(T[self.X].values, T.n_pass.values)
        self.br = self._ols(T[self.XR].values, T.n_rush.values)
        T = T.assign(ep=T.n_pass - self._pred(self.bp, T[self.X].values), er=T.n_rush - self._pred(self.br, T[self.XR].values))
        # residual pairs by game: [team A pass, team A rush, team B pass, team B rush]
        g = T.groupby('game_id').filter(lambda x: len(x) == 2).sort_values(['game_id', 'home'])
        self.R = g[['ep', 'er']].values.reshape(-1, 4)
        self.n = len(T)

    @staticmethod
    def _ols(X, y):
        X1 = np.c_[np.ones(len(X)), X]
        return np.linalg.lstsq(X1, y, rcond=None)[0]

    @staticmethod
    def _pred(b, X): return b[0] + X @ b[1:]

    def means(self, f):
        return float(self._pred(self.bp, np.array([[f['off_pass'], f['def_pass'], f['margin'], f['total']]]))[0]), \
               float(self._pred(self.br, np.array([[f['off_rush'], f['def_rush'], f['margin'], f['total']]]))[0])


class Params:
    """hyperparameters; chosen on the development period (2024) only"""
    def __init__(self, h_player=6.0, alpha=40.0, m_pool=25.0, k_catch=20.0, beta=0.5, shock=1.0, n_games=24, other_floor=0.0, tgt_rate=0.96, n_games_int=None):
        self.h_player, self.alpha, self.m_pool, self.k_catch, self.beta, self.shock, self.n_games, self.other_floor, self.tgt_rate = \
            h_player, alpha, m_pool, k_catch, beta, shock, int(n_games), other_floor, tgt_rate

    def __repr__(self): return str(self.__dict__)


class TeamSim:
    """one offense in one forecast game: point-in-time estimation and simulation"""
    def __init__(self, S, team, opp, cut, actives, prm, qb=None, pos_pools=None, exit_rate=None):
        self.team, self.opp, self.prm = team, opp, prm
        AG = S.AG
        # the team's recent rotation (players who touched the ball in its last 4 games); those not active now are the known outs,
        # and their share is handed to the active players in proportion to their own shares
        tg4 = S.TG[(S.TG.posteam == team) & (S.TG.gidx < cut)].tail(4).game_id
        rot = AG[AG.game_id.isin(tg4) & (AG.posteam == team) & ((AG.targets + AG.carries) > 0)].player_id.unique()
        act = set(actives)
        self.outs = [p_ for p_ in rot if p_ not in act]
        ids = list(actives) + self.outs
        hist = AG[(AG.gidx < cut) & AG.player_id.isin(ids)]
        # each player's last n_games on an active roster (any team), most recent first -> recency weight; games he was active but
        # didn't touch the ball count as zeros, so a backup isn't credited with his share from the few games he did play
        hist = hist.sort_values('gidx', ascending=False)
        hist = hist.groupby('player_id').head(prm.n_games).copy()
        hist['age'] = hist.groupby('player_id').cumcount()
        hist['w'] = 0.5 ** (hist.age / prm.h_player)
        tt = S.TG.set_index(['game_id', 'posteam'])
        idx = list(zip(hist.game_id, hist.posteam))
        hist['team_tgt'] = tt.n_tgt.reindex(idx).values
        hist['team_rush'] = tt.n_rush.reindex(idx).values
        hp = set(hist.player_id)
        self.players = [p for p in actives if p in hp]
        self.out_ids = [p for p in self.outs if p in hp]
        self.n_act = len(self.players)
        self.players = self.players + self.out_ids          # outs ride along in the matrices; params() folds their share in
        pos = S.PL.pos.reindex(self.players).fillna('WR').tolist()
        self.pos = dict(zip(self.players, pos))
        self.qb = qb
        h = hist[hist.player_id.isin(self.players)]
        self.games = sorted(set(h.game_id))
        gi = {g: i for i, g in enumerate(self.games)}
        pi = {p: i for i, p in enumerate(self.players)}
        n, G = len(self.players), len(self.games)
        M = lambda col: np.zeros((n, G))
        self.W, self.TGT, self.REC, self.CAR, self.TT, self.TR = M(0), M(0), M(0), M(0), M(0), M(0)
        r, c = h.player_id.map(pi).values, h.game_id.map(gi).values
        self.W[r, c] = h.w.values; self.TGT[r, c] = h.targets.values; self.REC[r, c] = h.rec.values; self.CAR[r, c] = h.carries.values
        self.TT[r, c] = h.team_tgt.values; self.TR[r, c] = h.team_rush.values
        # yards pools (per catch, per carry) for these players in these games
        RC = S.REC[S.REC.player_id.isin(self.players) & S.REC.game_id.isin(gi)]
        CR = S.CAR[S.CAR.player_id.isin(self.players) & S.CAR.game_id.isin(gi)]
        self.pool_rec = [(RC[RC.player_id == p].y.values.astype(float), RC[RC.player_id == p].game_id.map(gi).values) for p in self.players]
        self.pool_car = [(CR[CR.player_id == p].y.values.astype(float), CR[CR.player_id == p].game_id.map(gi).values) for p in self.players]
        self.pos_pools = pos_pools
        self.exit_rate = exit_rate or {}

    def params(self, gw):
        """re-estimate shares and rates for one bootstrap draw of game weights gw (length G)"""
        p = self.prm
        Wb = self.W * gw[None, :]
        st = (Wb * self.TGT).sum(1) / np.maximum((Wb * self.TT).sum(1), 1e-9)
        sc = (Wb * self.CAR).sum(1) / np.maximum((Wb * self.TR).sum(1), 1e-9)
        cr_pos = {'WR': .64, 'TE': .72, 'RB': .78, 'FB': .75, 'QB': .5}
        p0 = np.array([cr_pos.get(self.pos[x], .65) for x in self.players])
        cr = ((Wb * self.REC).sum(1) + p.k_catch * p0) / ((Wb * self.TGT).sum(1) + p.k_catch)
        n = self.n_act
        def fold(x):
            a, o = x[:n], x[n:].sum()
            return a * (1 + o / a.sum()) if a.sum() > 0 else a
        def fold_car(x):
            # Fri Dec 18: an out runner's carries go to the active non-quarterbacks, and an out quarterback's to the active quarterbacks
            # (before, every active player shared them in proportion, so with Bucky Irving out Baker Mayfield was simulated at 56 rushing
            # yards, 3.6x Kalshi's median); a group with no active share falls back to everyone
            a = x[:n].copy(); outs = x[n:]
            qa = np.array([self.pos[p_] == 'QB' for p_ in self.players[:n]], bool)
            qo = np.array([self.pos[p_] == 'QB' for p_ in self.players[n:]], bool)
            for m, o in ((~qa, outs[~qo].sum() if len(outs) else 0.0), (qa, outs[qo].sum() if len(outs) else 0.0)):
                if o <= 0: continue
                m = m if a[m].sum() > 0 else np.ones(n, bool)
                if a[m].sum() > 0: a[m] = a[m] * (1 + o / a[m].sum())
            return a
        return fold(st), fold_car(sc), cr[:n]

    def draw_yards(self, rng, i, kind, count, gw, factor):
        """sum of `count` per-catch (or per-carry) yards for player i, per simulation; count is an int array (sims,)"""
        K = int(count.max()) if count.size else 0
        if K == 0: return np.zeros(count.shape)
        vals, gidx = (self.pool_rec if kind == 'rec' else self.pool_car)[i]
        keep = self.W[i, gidx] > 0 if len(vals) else np.zeros(0, bool)
        vals, gidx = vals[keep], gidx[keep]
        pos = self.pos[self.players[i]]
        pool = self.pos_pools[(kind, pos)] if (kind, pos) in self.pos_pools else self.pos_pools[(kind, 'ALL')]
        nsim = count.shape[0]
        out = np.empty((nsim, K))
        if len(vals):
            w = self.W[i, gidx] * gw[gidx]
            n_eff = self.W[i, gidx].sum()
            lam = n_eff / (n_eff + self.prm.m_pool)
            cdf = np.cumsum(w); cdf /= cdf[-1]
            own = vals[np.minimum(np.searchsorted(cdf, rng.random((nsim, K))), len(vals) - 1)]
            use_own = rng.random((nsim, K)) < lam
            out = np.where(use_own, own, pool[rng.integers(0, len(pool), (nsim, K))])
        else:
            out = pool[rng.integers(0, len(pool), (nsim, K))]
        out = out * factor
        mask = np.arange(K)[None, :] < count[:, None]
        return (out * mask).sum(1)


def dirmult(rng, n, p, alpha):
    """Dirichlet-multinomial counts: n (sims,) totals, p (k,) mean shares, concentration alpha -> (sims, k)"""
    g = rng.gamma(np.maximum(alpha * p, 1e-6)[None, :], 1.0, (n.shape[0], p.shape[0]))
    q = g / g.sum(1, keepdims=True)
    out = np.zeros((n.shape[0], p.shape[0]), dtype=np.int32)
    rem = n.astype(np.int64).copy(); rest = np.ones(n.shape[0])
    for j in range(p.shape[0] - 1):
        pj = np.clip(q[:, j] / np.maximum(rest, 1e-12), 0, 1)
        x = rng.binomial(rem, pj)
        out[:, j] = x; rem -= x; rest -= q[:, j]
    out[:, -1] = rem
    return out


def pos_pools(S, cut, seasons_back=2):
    lo = cut - 100 * seasons_back
    P = {}
    for kind, T in (('rec', S.REC), ('car', S.CAR)):
        T = T[(T.gidx < cut) & (T.gidx >= lo)]
        for pos in ('WR', 'TE', 'RB', 'QB', 'FB'):
            v = T[T.pos == pos].y.values.astype(float)
            if len(v) > 50: P[(kind, pos)] = v
        P[(kind, 'ALL')] = T.y.values.astype(float)
    return P


def exit_rates(S, cut):
    """share of a regular's games where his snap share fell under half his usual (early exit / reduced role), by position"""
    PG = S.PG[(S.PG.gidx < cut) & S.PG.snap_pct.notna()].sort_values('gidx')
    PG = PG[PG.played == 1].copy()
    PG['typ'] = PG.groupby('player_id').snap_pct.transform(lambda s: s.shift(1).rolling(6, min_periods=3).median())
    PG = PG[PG.typ >= 0.4]
    PG['cut'] = PG.snap_pct < 0.5 * PG.typ
    return PG.groupby('pos').cut.mean().to_dict()


def simulate_game(S, home, away, cut, actives, prm, B=1000, I=1000, f_home=None, f_away=None, margin=None, total=None,
                  vol=None, seed=7, qbs=None, keep=None):
    """Simulate one game B*I times. Returns {(player_id, stat): int16 array (B*I,)} and meta.
    actives: {team: [player_ids]}; f_home/f_away: team tendency dicts (Store.team_last) — the home team's offense uses f_home;
    margin = home expected margin; total = expected total."""
    rng = np.random.default_rng(seed)
    pools = pos_pools(S, cut)
    er = exit_rates(S, cut)
    vol = vol or Volume(S, cut)
    out = {}
    teams = [(home, away, f_home, f_away, margin), (away, home, f_away, f_home, -margin)]
    sims = {t: TeamSim(S, t, o, cut, actives[t], prm, qb=(qbs or {}).get(t), pos_pools=pools, exit_rate=er) for t, o, *_ in teams}
    # volume means
    mu = {}
    for t, o, ft, fo, mg in teams:
        f = {'off_pass': ft['off_pass'], 'def_pass': fo['def_pass'], 'off_rush': ft['off_rush'], 'def_rush': fo['def_rush'], 'margin': mg, 'total': total}
        mu[t] = vol.means(f)
    lg_ypc = (S.TG[S.TG.gidx < cut].rec_yd.sum() / S.TG[S.TG.gidx < cut].n_comp.sum())
    lg_ypr = (S.TG[S.TG.gidx < cut].rush_yd.sum() / S.TG[S.TG.gidx < cut].n_rush.sum())
    fac = {home: ((f_away['def_ypc'] / lg_ypc) ** prm.beta, (f_away['def_ypr'] / lg_ypr) ** prm.beta),
           away: ((f_home['def_ypc'] / lg_ypc) ** prm.beta, (f_home['def_ypr'] / lg_ypr) ** prm.beta)}
    res = {}
    for b in range(B):
        # game-level residual draw: one historical game's (A pass, A rush, B pass, B rush), random orientation
        rr = vol.R[rng.integers(0, len(vol.R), I)]
        flip = rng.random(I) < 0.5
        e = {home: np.where(flip[:, None], rr[:, 2:4], rr[:, 0:2]), away: np.where(flip[:, None], rr[:, 0:2], rr[:, 2:4])}
        for t, o, *_ in teams:
            ts = sims[t]
            npass = np.maximum(np.rint(mu[t][0] + e[t][:, 0]), 8).astype(np.int64)
            nrush = np.maximum(np.rint(mu[t][1] + e[t][:, 1]), 6).astype(np.int64)
            gw = rng.exponential(1.0, len(ts.games))
            st, sc, cr = ts.params(gw)
            k = ts.n_act
            # participation shock: each player keeps his share unless an early exit / reduced role is drawn
            ex = np.array([er.get(ts.pos[p], 0.06) * prm.shock for p in ts.players[:k]])
            mult = np.where(rng.random((I, k)) < ex[None, :], rng.random((I, k)) * 0.6, 1.0)
            ntgt = rng.binomial(npass, prm.tgt_rate)
            res_t = {}
            for kind, share, n_tot in (('tgt', st, ntgt), ('car', sc, nrush)):
                s = np.clip(share, 0, None)
                tot = s.sum()
                # known outs were folded into the active players' shares (TeamSim.params); what's left goes to players with no
                # history (rookies, call-ups); the active shares are only scaled down if they'd leave less than other_floor
                if tot > 1 - prm.other_floor: s = s * (1 - prm.other_floor) / tot
                other = max(1 - s.sum(), 1e-4)
                # per-sim shock: scale each player's share, the lost share goes to everyone else in proportion
                sm = s[None, :] * mult
                lost = (s[None, :] - sm).sum(1, keepdims=True)
                sm = sm + lost * (sm / np.maximum(sm.sum(1, keepdims=True) + other, 1e-9))
                oth = 1 - sm.sum(1)
                # Dirichlet-multinomial with per-sim means: draw gamma with alpha*mean
                pm = np.c_[sm, oth]
                g = rng.gamma(np.maximum(prm.alpha * pm, 1e-6), 1.0)
                q = g / g.sum(1, keepdims=True)
                cnt = np.zeros((I, k + 1), dtype=np.int64); rem = n_tot.copy(); rest = np.ones(I)
                for j in range(k):
                    pj = np.clip(q[:, j] / np.maximum(rest, 1e-12), 0, 1)
                    x = rng.binomial(rem, pj); cnt[:, j] = x; rem -= x; rest -= q[:, j]
                cnt[:, k] = rem
                res_t[kind] = cnt
            team_recyd = np.zeros(I)
            for i, p in enumerate(ts.players[:k]):
                tg = res_t['tgt'][:, i]; ca = res_t['car'][:, i]
                rec = rng.binomial(tg, np.clip(cr[i], 0.05, 0.98))
                ryd = ts.draw_yards(rng, i, 'rec', rec, gw, fac[t][0])
                uyd = ts.draw_yards(rng, i, 'car', ca, gw, fac[t][1])
                team_recyd += ryd
                for stat, v in (('rec', rec), ('recyd', ryd), ('rushyd', uyd), ('rryd', ryd + uyd), ('car', ca), ('tgt', tg)):
                    res.setdefault((p, stat), []).append(np.rint(v).astype(np.int16))
            # "other" catches (players not modeled): position-pool yards at the league catch rate
            oc = rng.binomial(res_t['tgt'][:, k], 0.65)
            K = int(oc.max()) if oc.size else 0
            if K:
                pool = pools[('rec', 'ALL')]
                v = pool[rng.integers(0, len(pool), (I, K))] * fac[t][0]
                team_recyd += (v * (np.arange(K)[None, :] < oc[:, None])).sum(1)
            if ts.qb is not None:
                qexit = rng.random(I) < er.get('QB', 0.04) * prm.shock
                frac = np.where(qexit, rng.random(I) * 0.6, 1.0)
                res.setdefault((ts.qb, 'passyd'), []).append(np.rint(team_recyd * frac).astype(np.int16))
                res.setdefault((ts.qb, 'passatt'), []).append(np.rint(npass * frac).astype(np.int16))
    out = {k_: np.concatenate(v) for k_, v in res.items()}
    meta = {'B': B, 'I': I, 'mu': mu, 'fac': fac, 'players': {t: sims[t].players[:sims[t].n_act] for t in sims}, 'outs': {t: sims[t].out_ids for t in sims},
            'pos': {**sims[home].pos, **sims[away].pos}}
    return out, meta


def prob_ge(x, k):
    """P(X >= k) overall, and per outer iteration (for the spread of the estimate)"""
    return float((x >= k).mean())


def iter_probs(x, k, B):
    return (x.reshape(B, -1) >= k).mean(1)
