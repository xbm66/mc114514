"""Approximate walking connectivity in the prepared map. Does not simulate collision shapes."""
from collections import deque,Counter
from functools import lru_cache
from pathlib import Path
import mapcheck
mapcheck.r=Path('dev/魔女岛 · 任务大厅 0.16.0-alpha5')
block=lru_cache(None)(mapcheck.block)
def clear(x,y,z):
    t=block(x,y,z)
    return t in ('air','light','cave_air','ladder','wall_torch','torch','water','short_grass') or t.endswith(('_carpet','_sign','_button','_pressure_plate','_banner','_torch'))
start=(-34,108,-11)
queue=deque([start])
seen={start:0}
while queue:
    x,y,z=queue.popleft()
    for a,b in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
        if not (-65<a<56 and -95<b<36):continue
        for h in (y,y+1,y-1):
            p=(a,h,b)
            if p in seen:break
            if clear(*p) and clear(a,h+1,b) and not clear(a,h-1,b) and (h<=y or clear(x,y+2,z)) and (h>=y or clear(a,y+1,b)):
                seen[p]=seen[x,y,z]+1
                queue.append(p)
                break
print('Approximate reachable cells',len(seen),Counter(p[1] for p in seen))
for x,z in [(-15,-36),(15,-45),(16,-25),(-7,-71),(-12,-20),(-15,-40),(12,-45),(17,-22),(-7,-67),(-9,-20)]:
    print(x,z,seen.get((x,125,z)),min(seen,key=lambda p:abs(p[0]-x)+abs(p[2]-z)+abs(p[1]-125)))
