"""Rebuild /home/claude/wedger from the GitHub repo after a container reset (written Thu Dec 17, when the workspace was lost overnight).
The repo keeps code, configs, records and raw Kalshi/ESPN pulls, but not downloads, pickles or generated datasets. This script:
  1. copies the repo clone (/home/claude/wedge) into the workspace;
  2. recovers every published dataset from the live deploy's paid bundle (lib/protected/f0.bin) into rh/ and v2/data/
     (and rh/pub_live/, the fallback), so the site builds before the chain has rerun;
  3. downloads nflverse into nfl<WEEK>/ (stats, weekly rosters, snaps, injuries 2023-2026, depth charts, play-by-play,
     FTN charting, participation, NGS rushing, PFR advanced stats, games, players) and points every old download folder
     (dl4, dl8, dl9, dl18, dl19, dl22, nflverse_dl3) at it;
  4. rebuilds the pickles (mom/build_pg.py, arch/build_plays.py, arch/build_feat.py) and Bolder's data (ladder/raw, ladder/prep.py).
Then run the week's chain as usual (w15/run_chain.sh with the pull), the card build, build_v2, split_v2, build_site.
Usage: python3 /home/claude/wedge/restore_workspace.py <week folder, e.g. nfl15> [res folder to fill, e.g. res1215]"""
import gzip, json, os, shutil, subprocess, sys, tarfile, io
REPO, W = '/home/claude/wedge/', '/home/claude/wedger/'
NFL = sys.argv[1] if len(sys.argv) > 1 else 'nfl15'
RES = sys.argv[2] if len(sys.argv) > 2 else None
REL = 'https://github.com/nflverse/nflverse-data/releases/download/'
def sh(cmd, cwd=W): print('$', cmd); subprocess.run(cmd, shell=True, check=True, cwd=cwd)

# 1. the repo into the workspace
os.makedirs(W, exist_ok=True)
sh(f"tar --exclude=.git -cf - . | (cd {W} && tar xf -)", cwd=REPO)
# 2. published datasets back from the deploy
src = open(W + 'v2/build_site.py').read(); ns = {}
exec(src[src.index('DS = {'):src.index('def ds_path')], {'W': W}, ns)
d = json.loads(gzip.decompress(open(W + 'lib/protected/f0.bin', 'rb').read()))
os.makedirs(W + 'rh/pub_live', exist_ok=True)
for k, v in ns['DS'].items():
    p = v if v.startswith('/') else W + 'rh/' + v
    open(W + f'rh/pub_live/{k}.csv', 'w', encoding='utf-8').write(d['ds'][k])
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(d['ds'][k])
# 3. nflverse
D = W + NFL + '/'; os.makedirs(D, exist_ok=True)
files = []
for y in (2023, 2024, 2025, 2026):
    files += [('stats_player', f'stats_player_week_{y}.csv'), ('weekly_rosters', f'roster_weekly_{y}.csv'), ('snap_counts', f'snap_counts_{y}.csv'),
              ('injuries', f'injuries_{y}.csv'), ('pbp', f'play_by_play_{y}.csv.gz'), ('ftn_charting', f'ftn_charting_{y}.csv'),
              ('pfr_advstats', f'advstats_week_rush_{y}.csv'), ('pfr_advstats', f'advstats_week_def_{y}.csv')]
    if y < 2026: files.append(('pbp_participation', f'pbp_participation_{y}.csv'))
files += [('depth_charts', 'depth_charts_2026.csv'), ('nextgen_stats', 'ngs_rushing.csv.gz'), ('players', 'players.csv')]
lst = '\n'.join(f'{REL}{t}/{f} {D}{f}' for t, f in files) + f'\nhttps://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv {D}games.csv\n'
open('/tmp/wedge_dl.txt', 'w').write(lst)
sh("xargs -P 6 -n 2 sh -c 'curl -sfL --max-time 600 -o \"$1\" \"$0\" || echo FAIL $1' < /tmp/wedge_dl.txt")
sh(f"gunzip -kf {D}play_by_play_2026.csv.gz")
for link in ('dl4', 'dl8', 'dl9', 'dl18', 'dl19', 'dl22', 'nflverse_dl3'):
    p = W + link
    if os.path.islink(p): os.remove(p)
    elif os.path.isdir(p): shutil.rmtree(p)
    os.symlink(NFL, p)
if RES:
    os.makedirs(W + RES, exist_ok=True)
    for f in ('stats_player_week_2026.csv', 'games.csv', 'snap_counts_2026.csv'): shutil.copy(D + f, W + RES + '/' + f)
# 4. pickles and Bolder's data
sh('python3 build_pg.py', cwd=W + 'mom'); sh('python3 build_plays.py', cwd=W + 'arch'); sh('python3 build_feat.py', cwd=W + 'arch')
R = W + 'ladder/raw/'; os.makedirs(R, exist_ok=True)
for y in (2023, 2024, 2025, 2026):
    if not os.path.exists(R + f'play_by_play_{y}.csv.gz'): os.symlink(f'../../{NFL}/play_by_play_{y}.csv.gz', R + f'play_by_play_{y}.csv.gz')
    for k in ('stats_player_week', 'snap_counts', 'roster_weekly'): sh(f'gzip -c {D}{k}_{y}.csv > {R}{k}_{y}.csv.gz')
sh(f'gzip -c {D}players.csv > {R}players.csv.gz')
sh('python3 ladder/prep.py')
print('workspace restored; next: the chain with the latest pull (it rebuilds rh/ inputs), then the card and the site build')
