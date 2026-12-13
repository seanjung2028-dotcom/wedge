#!/bin/bash
# Week 14 line pipeline, whole slate, in order (Tue Nov 17 evening). Pull first: pull1208/raw/<SERIES>.txt from the browser,
# then `python3 pull1208/convert.py`. Usage: W14_PULL=pull1208 bash w14/run_chain.sh
set -e
W=/home/claude/wedger
export W14_PULL=${W14_PULL:-pull1208}
# Sun Dec 13: the injury table (dl18/injuries_w14.csv, w14/espn_inj_1208.csv) is rebuilt from the pull's ESPN file on every run
export W14_INJ=${W14_INJ:-$W14_PULL}
cd $W/w14 && python3 build_inj.py | tail -1
cd $W/w14 && python3 build_inputs.py | tail -3
cd $W/mom && python3 pg_next_w14.py 2>&1 | tail -1 | cut -c1-160
cd $W/arch && python3 defadj_w14.py 2>&1 | tail -1 | cut -c1-160 && python3 build_feat_w14.py 2>&1 | tail -1 | cut -c1-160
cd $W/bt && python3 rff_w14.py 2>&1 | tail -1 | cut -c1-160
cd $W/rh
for s in w14_events w14_analyze w14_build_inband w14_categorize w14_atd w14_keep_certs w14_totals w14_splits w14_matchup; do echo "== $s"; python3 $s.py 2>&1 | tail -2 | cut -c1-220; done
cd $W/arch && python3 now_w14.py > /dev/null 2>&1 && echo "== roles ok"
cd $W/rh
for s in w14_reads_cand w14_model w14_proj_exp w14_build_all w14_injflags w14_game_reads; do echo "== $s"; python3 $s.py 2>&1 | tail -3 | cut -c1-220; done
cd $W/v2 && echo "== data_v2_w14" && python3 data_v2_w14.py 2>&1 | tail -2 | cut -c1-220
cd $W/final14 && echo "== final14" && python3 build.py 2>&1 | tail -6 | cut -c1-220 && python3 make_final_js.py 2>&1 | tail -2 | cut -c1-220
