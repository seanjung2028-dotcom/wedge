"""Make the Week 14 copies of the Week 13 pipeline scripts (Tue Dec 8): same code, week numbers and file names moved on by one.
Data come from nfl14/ (nflverse through Week 13, Monday night included; dl18 and dl19 point there). The card builder and the research
layer are then patched by hand (Week 13's locks, research entries and dates removed)."""
import re
W = '/home/claude/wedger/'
PAIRS = [('w13/build_inj.py', 'w14/build_inj.py'), ('w13/build_inputs.py', 'w14/build_inputs.py'), ('w13/run_chain.sh', 'w14/run_chain.sh'),
         ('mom/pg_next_w13.py', 'mom/pg_next_w14.py'), ('arch/build_feat_w13.py', 'arch/build_feat_w14.py'), ('arch/now_w13.py', 'arch/now_w14.py'),
         ('arch/defadj_w13.py', 'arch/defadj_w14.py'), ('bt/rff_w13.py', 'bt/rff_w14.py'), ('v2/data_v2_w13.py', 'v2/data_v2_w14.py'),
         ('final13/build.py', 'final14/build.py'), ('final13/book_ladders.py', 'final14/book_ladders.py'), ('final13/make_final_js.py', 'final14/make_final_js.py'),
         ('final13/brain_layer.py', 'final14/brain_layer.py')] + \
        [(f'rh/w13_{n}.py', f'rh/w14_{n}.py') for n in ('events', 'analyze', 'build_inband', 'build_inband_ko', 'categorize', 'atd', 'keep_certs', 'totals', 'splits',
                                                         'matchup', 'reads_cand', 'model', 'proj_exp', 'build_all', 'injflags', 'game_reads')]
def gen(t):
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(<=|>)(\s*)12\b", r'\1\2\3\g<4>13', t)
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(==)(\s*)13\b", r'\1\2\3\g<4>14', t)
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(<)(\s*)13\b", r'\1\2\3\g<4>14', t)
    t = t.replace("'week': 13,", "'week': 14,").replace("'week'] = 13", "'week'] = 14")
    t = t.replace('v6.tables(13)', 'v6.tables(14)').replace('lens_block(a, h, 13,', 'lens_block(a, h, 14,').replace('v6.WEEK = 13', 'v6.WEEK = 14')
    t = t.replace('thru12', 'thru13').replace('pull1202', 'pull1208').replace('espn_inj_1202', 'espn_inj_1208').replace('nfl13', 'nfl14')
    t = t.replace('Weeks 1–12', 'Weeks 1–13').replace('Weeks 1-12', 'Weeks 1-13').replace('through Week 12', 'through Week 13')
    t = t.replace('final13', 'final14').replace('w13', 'w14').replace('W13', 'W14').replace('Week 13', 'Week 14').replace('week-13', 'week-14')
    return t
for a, b in PAIRS:
    open(W + b, 'w').write(gen(open(W + a).read()))
print('generated', len(PAIRS))
