"""Make the Week 13 copies of the Week 12 pipeline scripts (Wed Dec 2): same code, week numbers and file names moved on by one.
Data come from nfl13/ (nflverse through Week 12, Monday night included; dl18 and dl19 point there). The card builder and the research
layer are then patched by hand (Week 12's locks, research entries and dates removed)."""
import re
W = '/home/claude/wedger/'
PAIRS = [('w12/build_inj.py', 'w13/build_inj.py'), ('w12/build_inputs.py', 'w13/build_inputs.py'), ('w12/run_chain.sh', 'w13/run_chain.sh'),
         ('mom/pg_next_w12.py', 'mom/pg_next_w13.py'), ('arch/build_feat_w12.py', 'arch/build_feat_w13.py'), ('arch/now_w12.py', 'arch/now_w13.py'),
         ('arch/defadj_w12.py', 'arch/defadj_w13.py'), ('bt/rff_w12.py', 'bt/rff_w13.py'), ('v2/data_v2_w12.py', 'v2/data_v2_w13.py'),
         ('final12/build.py', 'final13/build.py'), ('final12/book_ladders.py', 'final13/book_ladders.py'), ('final12/make_final_js.py', 'final13/make_final_js.py')] + \
        [(f'rh/w12_{n}.py', f'rh/w13_{n}.py') for n in ('events', 'analyze', 'build_inband', 'build_inband_ko', 'categorize', 'atd', 'keep_certs', 'totals', 'splits',
                                                         'matchup', 'reads_cand', 'model', 'proj_exp', 'build_all', 'injflags', 'game_reads')]
def gen(t):
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(<=|>)(\s*)11\b", r'\1\2\3\g<4>12', t)
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(==)(\s*)12\b", r'\1\2\3\g<4>13', t)
    t = re.sub(r"(week'\]|\.week|\bweek|\bwk)(\s*)(<)(\s*)12\b", r'\1\2\3\g<4>13', t)
    t = t.replace("'week': 12,", "'week': 13,").replace("'week'] = 12", "'week'] = 13")
    t = t.replace('v6.tables(12)', 'v6.tables(13)').replace('lens_block(a, h, 12,', 'lens_block(a, h, 13,').replace('v6.WEEK = 12', 'v6.WEEK = 13')
    t = t.replace('thru11', 'thru12').replace('pull1124', 'pull1202').replace('espn_inj_1124', 'espn_inj_1202')
    t = t.replace('Weeks 1–11', 'Weeks 1–12').replace('Weeks 1-11', 'Weeks 1-12').replace('through Week 11', 'through Week 12')
    t = t.replace('final12', 'final13').replace('w12', 'w13').replace('W12', 'W13').replace('Week 12', 'Week 13').replace('week-12', 'week-13')
    return t
for a, b in PAIRS:
    open(W + b, 'w').write(gen(open(W + a).read()))
print('generated', len(PAIRS))
