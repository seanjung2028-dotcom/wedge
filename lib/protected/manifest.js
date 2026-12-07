// written by v2/build_site.py: the paid files the /p function serves (path under /p/ -> [gzipped body, type, level needed])
import f0 from './f0.bin';
import f1 from './f1.bin';
import f2 from './f2.bin';
import f3 from './f3.bin';
export const FILES = {
  "t1/5e986758f65cc1f3/data.json": [f0, "application/json; charset=utf-8", 1],
  "t2/7c4294c408277f0d/final.js": [f1, "application/javascript; charset=utf-8", 2],
  "t2/7c4294c408277f0d/brain.js": [f2, "application/javascript; charset=utf-8", 2],
  "t2/7c4294c408277f0d/ladder.js": [f3, "application/javascript; charset=utf-8", 2],
};
