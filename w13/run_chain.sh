#!/bin/bash
# Week 13 line pipeline, whole slate, in order (Tue Nov 17 evening). Pull first: pull1202/raw/<SERIES>.txt from the browser,
# then `python3 pull1202/convert.py`. Usage: W13_PULL=pull1202 bash w13/run_chain.sh
set -e
W=/home/claude/wedger
export W13_PULL=${W13_PULL:-pull1202}
cd $W/w13 && python3 build_inputs.py | tail -3
cd $W/mom && python3 pg_next_w13.py 2>&1 | tail -1 | cut -c1-160
cd $W/arch && python3 defadj_w13.py 2>&1 | tail -1 | cut -c1-160 && python3 build_feat_w13.py 2>&1 | tail -1 | cut -c1-160
cd $W/bt && python3 rff_w13.py 2>&1 | tail -1 | cut -c1-160
cd $W/rh
for s in w13_events w13_analyze w13_build_inband w13_categorize w13_atd w13_keep_certs w13_totals w13_splits w13_matchup; do echo "== $s"; python3 $s.py 2>&1 | tail -2 | cut -c1-220; done
cd $W/arch && python3 now_w13.py > /dev/null 2>&1 && echo "== roles ok"
cd $W/rh
for s in w13_reads_cand w13_model w13_proj_exp w13_build_all w13_injflags w13_game_reads; do echo "== $s"; python3 $s.py 2>&1 | tail -3 | cut -c1-220; done
cd $W/v2 && echo "== data_v2_w13" && python3 data_v2_w13.py 2>&1 | tail -2 | cut -c1-220
cd $W/final13 && echo "== final13" && python3 build.py 2>&1 | tail -6 | cut -c1-220 && python3 make_final_js.py 2>&1 | tail -2 | cut -c1-220
