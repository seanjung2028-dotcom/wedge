#!/bin/bash
# Tue Dec 8 morning: Monday night's DAL @ SEA is final; nflverse has all of Week 13 (res1208). Grade it (record, analyst picks, cards) and rebuild.
set -e
W=/home/claude/wedger; cd $W
export W13_PULL=pull1207a W13_INJ=pull1207a W13_INJ_AT='Mon Dec 7, 8:02 AM CT' W13_PREV=bt/w13_mon_board W13_RES=res1208 \
  W13_BRAIN_BOARDS=bt/w13_thu_board/brain_w13.json,bt/w13_sun_board/brain_w13.json,bt/w13_sun_pm_board/brain_w13.json,bt/w13_sun_night_board/brain_w13.json,bt/w13_mon_board/brain_w13.json W13_DRAFT_GAMES="" W13_LOCK="" \
  W13_LOCK_TEXT='Kicked off before this update: the card stays as published before kickoff.' W13_ESPN_BOX=w13/espn_box/box_1208.json W13_GRADED_THRU='Monday night (nflverse box scores)'
python3 bt/w13_record/add_w13_picks.py res1208 > /tmp/w13_picks.log && head -1 /tmp/w13_picks.log
python3 bt/w13_record/add_w13.py res1208
cd final13 && python3 build.py > /tmp/final13_build.log 2>&1 && python3 make_final_js.py | tail -2
