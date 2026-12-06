"""Save an ESPN box-score export (BX<<json>>END, from the browser pane) as w13/espn_box/<name>.json. Usage: save_box.py <tool result file> <out json>"""
import json, re, sys
t = ''.join(x['text'] for x in json.load(open(sys.argv[1])))
s = re.search(r'BX<<(.*)>>END', t, re.S).group(1)
try: o = json.loads(s)
except Exception: o = json.loads(json.loads('"' + s + '"'))
json.dump(o, open(sys.argv[2], 'w'), indent=0)
print(o['at'], {g: (b['status'][7:], b['away'], b['home'], len(b['players'])) for g, b in o['games'].items()})
