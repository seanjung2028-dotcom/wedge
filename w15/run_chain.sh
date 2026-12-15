#!/bin/bash
# Week 15 line pipeline, whole slate, in order (Tue Nov 17 evening). Pull first: pull1215/raw/<SERIES>.txt from the browser,
# then `python3 pull1215/convert.py`. Usage: W15_PULL=pull1215 bash w15/run_chain.sh
set -e
W=/home/claude/wedger
export W15_PULL=${W15_PULL:-pull1215}
# Sun Dec 13: the injury table (dl18/injuries_w15.csv, w15/espn_inj_1215.csv) is rebuilt from the pull's ESPN file on every run
export W15_INJ=${W15_INJ:-$W15_PULL}
cd $W/w15 && python3 build_inj.py | tail -1
cd $W/w15 && python3 build_inputs.py | tail -3
cd $W/mom && python3 pg_next_w15.py 2>&1 | tail -1 | cut -c1-160
cd $W/arch && python3 defadj_w15.py 2>&1 | tail -1 | cut -c1-160 && python3 build_feat_w15.py 2>&1 | tail -1 | cut -c1-160
cd $W/bt && python3 rff_w15.py 2>&1 | tail -1 | cut -c1-160
cd $W/rh
for s in w15_events w15_analyze w15_build_inband w15_categorize w15_atd w15_keep_certs w15_totals w15_splits w15_matchup; do echo "== $s"; python3 $s.py 2>&1 | tail -2 | cut -c1-220; done
cd $W/arch && python3 now_w15.py > /dev/null 2>&1 && echo "== roles ok"
cd $W/rh
for s in w15_reads_cand w15_model w15_proj_exp w15_build_all w15_injflags w15_game_reads; do echo "== $s"; python3 $s.py 2>&1 | tail -3 | cut -c1-220; done
cd $W/v2 && echo "== data_v2_w15" && python3 data_v2_w15.py 2>&1 | tail -2 | cut -c1-220
cd $W/final15 && echo "== final15" && python3 build.py 2>&1 | tail -6 | cut -c1-220 && python3 make_final_js.py 2>&1 | tail -2 | cut -c1-220
