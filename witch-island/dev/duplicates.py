
from props import scan,Path
import collections,re
world=Path('dev/魔女岛 · 任务大厅 0.16.0-alpha5')
items=collections.defaultdict(list)
for place,contents in scan(world).items():
    dim,kind,x,y,z=place
    if dim!='.' or not any(t in kind for t in ['barrel','chest','shulker_box','shelf','lectern']):continue
    for (title,id),count in contents.items():
        if not title:continue
        items[title,id].append(f'{kind} ({x}, {y}, {z}) ×{count}')
lines=['# 主持人核对 · 容器重复物与任务候选','', '本轮只读扫描主世界。相同名称和类型并不代表内容相同。下表包括可能与任务重叠的原件，未删除或搬动。未展开套箱。','','|名称|原版类型|位置|','|---|---|---|']
for (title,id),places in sorted(items.items()):
    if len(places)>1 or re.search('日记|档案|唱片|碎片|记忆|蜂蜜|蛋糕|围巾|奶油|旧约|残片|录音|牛奶|糖霜|蜡烛|配方',title):
        lines.append('|'+title.replace('|','／').replace(chr(10),' ')+'|'+id+'|'+'、'.join(places)+'|')
Path('容器重复物核对-alpha3.md').write_text(chr(10).join(lines),'utf8')
print(len(lines)-6)
