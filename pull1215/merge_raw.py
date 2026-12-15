"""Merge the browser's paged Kalshi pull (one localStorage key per series and page) into raw/<series>.txt, the format convert.py reads."""
import json, re, sys
t = ''.join(x['text'] for x in json.load(open(sys.argv[1])))
s = re.search(r'K14S<<(.*)>>END', t, re.S).group(1)
try: o = json.loads(s)
except Exception: o = json.loads(json.loads('"' + s + '"'))
by = {}
for k, v in sorted(o.items()):
    by.setdefault((k[len('wz15s_'):] if k.startswith(('wz14s_', 'wz15s_')) else k).rsplit('_', 1)[0], []).append(v)
for ser, vs in by.items():
    head = None; groups = {}; order = []; names = {}
    for v in vs:
        first, _, rest = v.partition('\n'); head = head or first
        body, _, nm = rest.partition('\n#\n')
        for g in filter(None, body.split(';')):
            if ser == 'KXNFLGAME':
                key = '|'.join(g.split('|')[:2]); groups[key] = [g.split('|', 2)[2]]
                if key not in order: order.append(key)
                continue
            a1, b1, c1 = g.split('|', 2); key = a1 + '|' + b1
            if key not in groups: groups[key] = []; order.append(key)
            groups[key] += c1.split(',')
        for kv in filter(None, nm.split(';')):
            x, _, y = kv.partition('='); names[x] = y
    body = ';'.join(k + '|' + (groups[k][0] if ser == 'KXNFLGAME' else ','.join(groups[k])) for k in order)
    out = re.sub(r' page=\d+', ' pages=%d' % len(vs), head) + '\n' + body + ('\n#\n' + ';'.join(f'{x}={y}' for x, y in names.items()) if names else '')
    open(f'raw/{ser}.txt', 'w').write(out)
    print(ser, len(vs), 'groups', len(groups), 'rungs', sum(len(v) for v in groups.values()))
