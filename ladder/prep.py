"""Climb the Ladder: data layer. Builds compact play-level and game-level tables from nflverse play-by-play (2023-2026) for the
generative game model (ladder/model.py). Every row keeps its season/week so the backtest can cut history at any point in time.

Writes ladder/data/plays.parquet, games.parquet, players.parquet.
Usage: python3 ladder/prep.py"""
import os
import numpy as np, pandas as pd
import _pq  # noqa: F401  (parquet without pyarrow; see ladder/_pq.py)
L = '/home/claude/wedger/ladder/'
RAW = L + 'raw/'
os.makedirs(L + 'data', exist_ok=True)
COLS = ['game_id', 'season', 'week', 'season_type', 'posteam', 'defteam', 'home_team', 'away_team', 'play_type', 'pass_attempt', 'rush_attempt',
        'sack', 'qb_scramble', 'qb_spike', 'qb_kneel', 'two_point_attempt', 'receiver_player_id', 'rusher_player_id', 'passer_player_id',
        'complete_pass', 'yards_gained', 'receiving_yards', 'rushing_yards', 'spread_line', 'total_line', 'result', 'roof', 'wind', 'temp',
        'aborted_play', 'lateral_reception', 'lateral_rush', 'fumble_lost', 'interception', 'qtr']
FIX = {'LA': 'LAR', 'JAC': 'JAX', 'OAK': 'LV', 'SD': 'LAC', 'STL': 'LAR'}
parts = []
for y in (2023, 2024, 2025, 2026):
    p = pd.read_csv(RAW + f'play_by_play_{y}.csv.gz', usecols=lambda c: c in COLS, low_memory=False)
    p = p[p.season_type == 'REG']
    parts.append(p)
P = pd.concat(parts, ignore_index=True)
for c in ('posteam', 'defteam', 'home_team', 'away_team'): P[c] = P[c].replace(FIX)
P = P[P.posteam.notna() & (P.two_point_attempt != 1) & (P.qb_kneel != 1) & (P.qb_spike != 1)]
# kinds: a pass attempt (targeted or not; sacks are dropbacks without an attempt), a rush (designed run or QB scramble)
P['kind'] = np.where((P.pass_attempt == 1) & (P.sack != 1), 'pass', np.where(P.rush_attempt == 1, 'rush', ''))
P = P[P.kind != '']
P['tgt'] = P.receiver_player_id.where(P.kind == 'pass')
P['car'] = P.rusher_player_id.where(P.kind == 'rush')
P['comp'] = ((P.kind == 'pass') & (P.complete_pass == 1)).astype(np.int8)
# yards credited to the player the way box scores count them
P['ryd'] = np.where(P.comp == 1, P.receiving_yards.fillna(P.yards_gained), 0.0)
P['rush_yd'] = np.where(P.kind == 'rush', P.rushing_yards.fillna(P.yards_gained), 0.0)
P['scramble'] = (P.qb_scramble == 1).astype(np.int8)
plays = P[['game_id', 'season', 'week', 'posteam', 'defteam', 'kind', 'passer_player_id', 'tgt', 'car', 'comp', 'ryd', 'rush_yd', 'scramble', 'qtr']].copy()
plays['gidx'] = (plays.season - 2023) * 100 + plays.week   # point-in-time order key
plays.to_parquet(L + 'data/plays.parquet', index=False)
G = P.groupby('game_id').agg(season=('season', 'first'), week=('week', 'first'), home=('home_team', 'first'), away=('away_team', 'first'),
                             spread=('spread_line', 'first'), total=('total_line', 'first'), result=('result', 'first'), roof=('roof', 'first'),
                             wind=('wind', 'first'), temp=('temp', 'first')).reset_index()
G['gidx'] = (G.season - 2023) * 100 + G.week
G.to_parquet(L + 'data/games.parquet', index=False)
# player names and positions (latest), from weekly stats
S = []
for y in (2023, 2024, 2025):
    S.append(pd.read_csv(RAW + f'stats_player_week_{y}.csv.gz', usecols=['player_id', 'player_display_name', 'position', 'season', 'week', 'team'], low_memory=False))
S.append(pd.read_csv(RAW + 'stats_player_week_2026.csv.gz', usecols=['player_id', 'player_display_name', 'position', 'season', 'week', 'team'], low_memory=False))
S = pd.concat(S).sort_values(['season', 'week'])
pl = S.groupby('player_id').agg(name=('player_display_name', 'last'), pos=('position', 'last'), team=('team', 'last')).reset_index()
pl['team'] = pl.team.replace(FIX)
pl.to_parquet(L + 'data/players.parquet', index=False)
print('plays', len(plays), 'games', len(G), 'players', len(pl))
print(plays.groupby(['season']).game_id.nunique().to_dict(), 'kinds', plays.kind.value_counts().to_dict())

# player-game table: opportunities and production per player per game, with offensive snap share (snap counts, mapped pfr -> gsis)
X = pd.read_csv(RAW + 'players.csv.gz', usecols=['gsis_id', 'pfr_id', 'espn_id', 'display_name', 'position'], low_memory=False)
X.to_parquet(L + 'data/idmap.parquet', index=False)
pf2g = X.dropna(subset=['pfr_id', 'gsis_id']).set_index('pfr_id').gsis_id.to_dict()
SN = pd.concat([pd.read_csv(RAW + f'snap_counts_{y}.csv.gz', usecols=['game_id', 'season', 'game_type', 'week', 'pfr_player_id', 'team', 'offense_snaps', 'offense_pct'])
                for y in (2023, 2024, 2025, 2026)])
SN = SN[SN.game_type == 'REG']
SN['player_id'] = SN.pfr_player_id.map(pf2g); SN['team'] = SN.team.replace(FIX)
SN = SN.dropna(subset=['player_id'])
SN = SN.groupby(['game_id', 'player_id']).agg(team=('team', 'first'), snaps=('offense_snaps', 'sum'), snap_pct=('offense_pct', 'max')).reset_index()
SN.to_parquet(L + 'data/snaps.parquet', index=False)
tg = plays[plays.kind == 'pass'].groupby(['game_id', 'posteam', 'tgt']).agg(targets=('comp', 'size'), rec=('comp', 'sum'), ryd=('ryd', 'sum')).reset_index().rename(columns={'tgt': 'player_id'})
ca = plays[plays.kind == 'rush'].groupby(['game_id', 'posteam', 'car']).agg(carries=('rush_yd', 'size'), rush_yd=('rush_yd', 'sum'), scr=('scramble', 'sum')).reset_index().rename(columns={'car': 'player_id'})
pa = plays[plays.kind == 'pass'].groupby(['game_id', 'posteam', 'passer_player_id']).agg(att=('comp', 'size'), pyd=('ryd', 'sum')).reset_index().rename(columns={'passer_player_id': 'player_id'})
PG = tg.merge(ca, on=['game_id', 'posteam', 'player_id'], how='outer').merge(pa, on=['game_id', 'posteam', 'player_id'], how='outer').fillna(0)
sn = SN.rename(columns={'team': 'posteam'})[['game_id', 'posteam', 'player_id', 'snaps', 'snap_pct']]
PG = PG.merge(sn, on=['game_id', 'posteam', 'player_id'], how='outer')
PG[['targets', 'rec', 'ryd', 'carries', 'rush_yd', 'scr', 'att', 'pyd']] = PG[['targets', 'rec', 'ryd', 'carries', 'rush_yd', 'scr', 'att', 'pyd']].fillna(0)
PG = PG.merge(G[['game_id', 'season', 'week', 'gidx']], on='game_id', how='inner')
PG['played'] = ((PG.snaps.fillna(0) > 0) | (PG.targets + PG.carries + PG.att > 0)).astype(np.int8)
PG = PG.merge(pl[['player_id', 'pos']], on='player_id', how='left')
PG.to_parquet(L + 'data/player_games.parquet', index=False)
TG = plays.groupby(['game_id', 'posteam']).agg(n_pass=('kind', lambda s: (s == 'pass').sum()), n_rush=('kind', lambda s: (s == 'rush').sum()),
                                               n_tgt=('tgt', 'count'), defteam=('defteam', 'first'), gidx=('gidx', 'first'),
                                               rec_yd=('ryd', 'sum'), rush_yd=('rush_yd', 'sum'), n_comp=('comp', 'sum')).reset_index()
TG.to_parquet(L + 'data/team_games.parquet', index=False)
print('player-games', len(PG), 'with snaps', PG.snaps.notna().sum(), 'team-games', len(TG))

# active games: for 2024-26, every week a skill player was on his team's active roster (nflverse weekly rosters, status ACT; known
# before kickoff), whether or not he touched the ball; 2023 (no weekly roster file) falls back to games he played. Shares are
# figured over these games, so a backup who rarely plays isn't credited with his share from the few games he did.
R = []
for y in (2024, 2025, 2026):
    r = pd.read_csv(RAW + f'roster_weekly_{y}.csv.gz', usecols=['season', 'week', 'team', 'gsis_id', 'position', 'status', 'game_type'], low_memory=False)
    r = r[(r.game_type == 'REG') & (r.status == 'ACT') & r.position.isin(['QB', 'RB', 'FB', 'WR', 'TE'])]
    R.append(r)
R = pd.concat(R).rename(columns={'gsis_id': 'player_id'}); R['team'] = R.team.replace(FIX)
TGk = TG.merge(G[['game_id', 'season', 'week']], on='game_id')[['game_id', 'posteam', 'season', 'week', 'gidx']]
AG = R.merge(TGk, left_on=['season', 'week', 'team'], right_on=['season', 'week', 'posteam'])[['game_id', 'posteam', 'player_id', 'gidx']]
P23 = PG[(PG.season == 2023) & (PG.played == 1)][['game_id', 'posteam', 'player_id', 'gidx']]
AG = pd.concat([P23, AG]).drop_duplicates(['game_id', 'player_id'])
cols = ['targets', 'rec', 'ryd', 'carries', 'rush_yd', 'att', 'pyd', 'snap_pct', 'played']
AG = AG.merge(PG[['game_id', 'player_id'] + cols], on=['game_id', 'player_id'], how='left')
AG[cols] = AG[cols].fillna(0)
AG = AG.merge(pl[['player_id', 'pos']], on='player_id', how='left')
AG.to_parquet(L + 'data/active_games.parquet', index=False)
print('active player-games', len(AG), 'by season', AG.gidx.floordiv(100).value_counts().sort_index().to_dict(), 'share with a touch', round((AG.targets + AG.carries > 0).mean(), 3))
R[['season', 'week', 'team', 'player_id', 'position']].to_parquet(L + 'data/roster_act.parquet', index=False)
