"""Letter grades for Week 12's finals and leans (Picks Tracker): A won with room, B won narrowly (yards within 5, counts exact) or lost
by a play or two, C lost the way the notes named, D a misread. Loss grades are judged by hand from the written case (LOSS below)."""
import pandas as pd
W = '/home/claude/wedger/'
G = pd.read_csv(W + 'bt/w12_grade/graded.csv')
LOSS = {
 'Germie Bernard under 40 receiving yards (No)': ('B', 'One catch, for 58 yards'),
 'Chase Brown 15+ receiving yards (Yes)': ('C', '1 catch for 3 yards on 2 targets'),
 "Ja'Marr Chase 6+ receptions (Yes)": ('C', '1 catch on 5 targets; Burrow threw 19 times'),
 'Jonathan Taylor under 115 rush + rec yards (No)': ('C', '179 rush + rec yards in a 34–30 game'),
 'Breece Hall 10+ receiving yards (Yes)': ('C', 'No catch on 2 targets, 35% of snaps'),
 'Bijan Robinson under 100 rushing yards (No)': ('C', '151 rushing yards'),
 'Mac Jones under 15 rushing yards (No)': ('B', '18 rushing yards'),
 'Zach Charbonnet under 3 receptions (No)': ('B', 'Exactly 3 catches'),
 'Mike Washington Jr. 20+ rushing yards (Yes)': ('B', '19 rushing yards'),
 'Emeka Egbuka under 60 receiving yards (No)': ('C', '74 yards on 7 catches, 9 targets'),
 'Jalen Coker under 70 receiving yards (No)': ('D', '162 yards on 6 catches, 7 targets'),
 'Savion Williams under 10 rushing yards (No)': ('C', '18 rushing yards'),
 'Darius Cooper 15+ receiving yards (Yes)': ('B', '14 receiving yards'),
 'Joe Burrow under 15 rushing yards (No)': ('C', '35 yards on 8 carries'),
 'J.J. McCarthy 10+ rushing yards (Yes)': ('C', '−1 yard on 3 carries'),
 'Carnell Tate under 70 receiving yards (No)': ('D', '141 yards on 8 catches, 9 targets'),
 'Jaxon Smith-Njigba under 130 receiving yards (No)': ('B', '138 receiving yards'),
}
UNIT = {'receptions': 'catches', 'receiving yards': 'receiving yards', 'rushing yards': 'rushing yards', 'rush + rec yards': 'rush + rec yards', 'rushing attempts': 'carries'}
def rate(r):
    if r.result == 'Void': return '', 'Did not play'
    if r.result == 'Lost': return LOSS[r.line]
    v = int(r.value); u = UNIT[r.stat]
    if u == 'catches' and v == 1: u = 'catch'
    if u == 'carries' and v == 1: u = 'carry'
    narrow = (r.margin == 0) if r.stat in ('receptions', 'rushing attempts') else (r.margin <= 5)
    return ('B' if narrow else 'A'), (f'Exactly {v} {u}' if r.margin == 0 and r.stat == 'receptions' else f'{v:,} {u}'.replace('-', '−'))
F = G[G.group != 'Passed'].copy()
F[['grade', 'res_text']] = F.apply(lambda r: pd.Series(rate(r)), axis=1)
F.to_csv(W + 'bt/w12_grade/rated.csv', index=False)
print(F.groupby(['group', 'result', 'grade']).size())
