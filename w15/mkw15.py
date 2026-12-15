"""Make the Week 15 copies of the Week 14 pipeline scripts (Tue Dec 15, the scheduled weekly review): same code, week numbers and file names
moved on by one. Data come from nfl15/ (nflverse through Week 14, Monday night included; dl18 and dl19 point there). final15/build.py
keeps Week 14's Wedge % v7 block (on) and rules v3.3 (owner, Sun Dec 13: apply the corrected model to Week 15). The card builder and the
research layer are then patched by hand (Week 14's locks, research entries and dates removed)."""
import re
W = '/home/claude/wedger/'
PAIRS = [('w14/build_inj.py', 'w15/build_inj.py'), ('w14/build_inputs.py', 'w15/build_inputs.py'), ('w14/run_chain.sh', 'w15/run_chain.sh'),
         ('mom/pg_next_w14.py', 'mom/pg_next_w15.py'), ('arch/build_feat_w14.py', 'arch/build_feat_w15.py'), ('arch/now_w14.py', 'arch/now_w15.py'),
         ('arch/defadj_w14.py', 'arch/defadj_w15.py'), ('bt/rff_w14.py', 'bt/rff_w15.py'), ('v2/data_v2_w14.py', 'v2/data_v2_w15.py'),
         ('final14/build.py', 'final15/build.py'), ('final14/book_ladders.py', 'final15/book_ladders.py'), ('final14/make_final_js.py', 'final15/make_final_js.py'),
         ('final14/brain_layer.py', 'final15/brain_layer.py')] + \
        [(f'rh/w14_{n}.py', f'rh/w15_{n}.py') for n in ('events', 'analyze', 'build_inband', 'build_inband_ko', 'categorize', 'atd', 'keep_certs', 'totals', 'splits',
                                                         'matchup', 'reads_cand', 'model', 'proj_exp', 'build_all', 'injflags', 'game_reads')]
def gen(t):
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(<=|>)(\s*)13\b", r'\1\2\3\g<4>14', t)
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(==)(\s*)14\b", r'\1\2\3\g<4>15', t)
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(<)(\s*)14\b", r'\1\2\3\g<4>15', t)
    t = t.replace("'week': 14,", "'week': 15,").replace("'week'] = 14", "'week'] = 15")
    t = t.replace('v6.tables(14)', 'v6.tables(15)').replace('lens_block(a, h, 14,', 'lens_block(a, h, 15,').replace('v6.WEEK = 14', 'v6.WEEK = 15')
    t = t.replace('thru13', 'thru14').replace('pull1208', 'pull1215').replace('espn_inj_1208', 'espn_inj_1215').replace('nfl14', 'nfl15')
    t = t.replace('Weeks 1–13', 'Weeks 1–14').replace('Weeks 1-13', 'Weeks 1-14').replace('through Week 13', 'through Week 14')
    t = t.replace('final14', 'final15').replace('w14', 'w15').replace('W14', 'W15').replace('Week 14', 'Week 15').replace('week-14', 'week-15')
    return t
import os
for a, b in PAIRS:
    os.makedirs(os.path.dirname(W + b), exist_ok=True)
    open(W + b, 'w').write(gen(open(W + a).read()))
print('generated', len(PAIRS))
