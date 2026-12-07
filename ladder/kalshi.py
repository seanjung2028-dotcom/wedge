"""Kalshi player-prop ladders from a converted pull (pullXXXX/kalshi_props_wNN.json): one row per listed rung with both sides' asks,
matched to nflverse player ids by name and team. Stats map to the model's: REC -> rec, RECYDS -> recyd, RSHYDS -> rushyd,
RRYDS -> rryd, PASSYDS -> passyd. (Touchdowns and passing touchdowns are not modeled; attempts come from kalshi_extra.)"""
import json, re, unicodedata
import pandas as pd
SER = {'KXNFLREC': 'rec', 'KXNFLRECYDS': 'recyd', 'KXNFLRSHYDS': 'rushyd', 'KXNFLRRYDS': 'rryd', 'KXNFLPASSYDS': 'passyd'}
EXTRA = {'KXNFLRSHATT': 'car', 'KXNFLPASSATT': 'passatt'}
TEAM = {'WSH': 'WAS', 'LA': 'LAR', 'JAC': 'JAX'}   # Kalshi -> nflverse
SITE = {'WAS': 'WSH'}                              # nflverse -> the site's abbreviations


def nn(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r"[.'’\-]", '', s)
    s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def split_game(code, teams):
    """'DALSEA' -> ('DAL', 'SEA') using the known team list"""
    for t in teams:
        if code.startswith(t) and code[len(t):] in teams: return t, code[len(t):]
    return None


def ladders(pull_dir, week, players, teams):
    """rows: game (away@home, nflverse abbreviations), team, player_id, name, stat, k, yes_ask, no_ask"""
    P = json.load(open(f'{pull_dir}/kalshi_props_w{week}.json'))
    names = P.get('n', {})
    kteams = sorted(set(teams) | {'WSH', 'LA', 'JAC'}, key=len, reverse=True)
    pl = players.copy(); pl['key'] = pl.name.map(nn) + '|' + pl.team
    by = pl.drop_duplicates('key').set_index('key').player_id.to_dict()
    byname = pl.groupby(pl.name.map(nn)).player_id.apply(list).to_dict()
    rows = []
    for ser, stat in SER.items():
        for item in (P['q'].get(ser) or '').split(';'):
            if not item: continue
            f = item.split('|')
            g, code_k, ya = f[0], f[1], f[2]
            na = f[4] if len(f) > 4 else ''
            code, k = code_k.rsplit('-', 1)
            gm = split_game(g, kteams)
            if not gm: continue
            a, h = (TEAM.get(x, x) for x in gm)
            tm = TEAM.get(code[:3], code[:3]) if code[:3] in kteams else TEAM.get(code[:2], code[:2])
            nm = names.get(code, '')
            pid = by.get(nn(nm) + '|' + tm)
            if pid is None and len(byname.get(nn(nm), [])) == 1: pid = byname[nn(nm)][0]
            rows.append({'game': f'{a} @ {h}', 'team': tm, 'player_id': pid, 'name': nm, 'stat': stat, 'k': int(k),
                         'yes_ask': int(ya) if ya.isdigit() else None, 'no_ask': int(na) if na.isdigit() else None, 'at': P['at']})
    return pd.DataFrame(rows)
