"""Mon Nov 30 evening: replace CAR @ TB in Saturday's raw pull with a fresh pull of that one game (Kalshi, event_ticker <SER>-26NOV30CARTB).
Usage: python3 merge_mon.py <tool-result json with K12M<<...>>END>"""
import json, re, sys, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
t = ''.join(x['text'] for x in json.load(open(sys.argv[1])))
s = re.search(r'K12M<<(.*?)>>END', t, re.S).group(1)
try: o = json.loads(s)
except Exception: o = json.loads(json.loads('"' + s + '"'))
for ser, v in o.items():
    p = D + f'raw/{ser}.txt'
    old = open(p).read()
    ohead, _, orest = old.partition('\n'); obody, _, onames = orest.partition('\n#\n')
    nhead, _, nrest = v.partition('\n'); nbody, _, nnames = nrest.partition('\n#\n')
    keep = [g for g in obody.split(';') if g and not g.startswith('CARTB|')]
    new = [g for g in nbody.split(';') if g]
    names = dict(kv.partition('=')[::2] for kv in filter(None, onames.split(';')))
    names.update(dict(kv.partition('=')[::2] for kv in filter(None, nnames.split(';'))))
    at = nhead.split()[0]
    head = at + ' ' + ser + f' n=mixed (CAR @ TB re-pulled {at}; other games {ohead.split()[0]})'
    out = head + '\n' + ';'.join(keep + new) + ('\n#\n' + ';'.join(f'{a}={b}' for a, b in names.items()) if names else '')
    open(p, 'w').write(out)
    print(ser, 'kept', len(keep), 'new CARTB groups', len(new))
