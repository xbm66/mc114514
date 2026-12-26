"""Inventory author props in saved blocks and display entities. No world writes."""
from audit_final import chunks,read,Path,collections
def label(i):
    c=i.get('components',{})
    name=c.get('minecraft:custom_name') or c.get('minecraft:written_book_content',{}).get('title') or ''
    if isinstance(name,dict):name=name.get('text',name.get('raw',''))
    return (str(name),str(i.get('id','')).removeprefix('minecraft:'))
def scan(r):
    places={}
    for p,idx,raw in chunks(r):
        if not any(k in raw for k in (b'Items',b'Item',b'Book',b'RecordItem',b'HandItems',b'equipment',b'minecraft:barrel',b'minecraft:chest',b'minecraft:shulker_box')):continue
        ch=read(raw)
        for e in ch.get('block_entities',ch.get('Entities',[])):
            kind=str(e['id'])[10:]
            items=list(e.get('Items',[]))
            for key in ('Item','Book','RecordItem','item'):
                if key in e and isinstance(e[key],dict):items.append(e[key])
            items.extend(e.get('equipment',{}).values())
            if not items and kind not in ('barrel','chest','shulker_box'):continue
            xyz=tuple(int(e[k]) for k in 'xyz') if 'x' in e else tuple(round(float(f),2) for f in e['Pos'])
            loc=(str(p.parent.parent.relative_to(r)),kind,*xyz)
            counts=places.setdefault(loc,collections.Counter())
            for it in items:
                if it.get('id') and it['id']!='minecraft:air':counts[label(it)]+=int(it.get('count',1))
    return places
if __name__=='__main__':
    current=scan(Path('dev/魔女岛 · 任务大厅 0.10.1'))
    old=scan(Path('dev/魔女岛 · 任务大厅 0.10.0'))
    report=['# 终版地图 · 道具位置与改动（主持人用，含剧透）','',
        '只读对比 0.10.0 和 0.10.1 的干净地图。按存档内物品名称、原版类型和堆叠数量统计。展示实体按坐标合并，未递归展开物品内的容器。','',
        '仓库木箱（−20 125 −15）已有唱片残片 3。0.10.2 起雪莉改用木桶（−15 125 −11）的档案残片4，原件封存，按人查阅。0.10.3 起小白米改用六处原料，详见 ingredients.py。','',
        '登记大厅附近 X 34、Y 107 的潜影盒含多份相同道具和日记，可能是建图备份。已保留。X 35 的黑色混凝土墙将它们与正常登记区隔开。未实测所有绕路。','',
        '## 容器总览','','| 类型 | 总数 | 有物品 | 物品件数 |','|---|---:|---:|---:|']
    for kind,title in [('barrel','木桶'),('chest','箱子'),('shulker_box','潜影盒')]:
        boxes=[v for k,v in current.items() if k[1]==kind]
        report.append(f'| {title} | {len(boxes)} | {sum(map(bool,boxes))} | {sum(sum(v.values()) for v in boxes)} |')
    def fmt(c):
        return '、'.join(f'{name}（{kind}）×{v}' if name else f'{kind} ×{v}' for (name,kind),v in c.items()).replace('|','／').replace('\n',' ') or '—'
    def location(k):
        dim,kind,x,y,z=k
        return f'{kind} | {"" if dim=="." else dim+" "}{x} {y} {z}'
    report+=['','## 与上一张地图相比','','| 来源 | X Y Z | 增加 | 减少 |','|---|---|---|---|']
    for k in sorted(set(current)|set(old)):
        a=current.get(k,collections.Counter());b=old.get(k,collections.Counter())
        if a!=b:report.append(f'| {location(k)} | {fmt(a-b)} | {fmt(b-a)} |')
    report+=['','## 新图有物品的位置','','| 来源 | X Y Z | 物品 |','|---|---|---|']
    for k,v in sorted(current.items()):
        if v:report.append(f'| {location(k)} | {fmt(v)} |')
    Path('终版道具清单.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    print('\n'.join(report[10:13]))
