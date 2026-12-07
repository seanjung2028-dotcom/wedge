// written by v2/build_site.py: the paid files the /p function serves (path under /p/ -> [gzipped body, type, level needed])
import f0 from './f0.bin';
import f1 from './f1.bin';
import f2 from './f2.bin';
import f3 from './f3.bin';
export const FILES = {
  "t1/52e502da7e72a97f/data.json": [f0, "application/json; charset=utf-8", 1],
  "t2/f9f2e15a7b510495/final.js": [f1, "application/javascript; charset=utf-8", 2],
  "t2/f9f2e15a7b510495/brain.js": [f2, "application/javascript; charset=utf-8", 2],
  "t2/f9f2e15a7b510495/ladder.js": [f3, "application/javascript; charset=utf-8", 2],
};
