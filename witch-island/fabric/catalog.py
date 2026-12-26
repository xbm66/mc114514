import re,zipfile
def generate():
    # Use the actual item components, including quest proof IDs and models.
    items={}
    with zipfile.ZipFile('dist/WitchIsland-1.21.11.zip') as pack:
        for path in sorted(pack.namelist()):
            if not path.endswith('.mcfunction'):continue
            for line in pack.read(path).decode().splitlines():
                m=re.search(r'(?:give @\S+ | with )((?:minecraft:)?\w+\[.*\])',line)
                if not m:continue
                item=m[1]
                if any(s in item for s in ('book[','wi_desk','测试钥匙','wi_launch_test')):continue
                if 'wi_reward:' in item:
                    if 'wi_feast:' in item:continue
                    item=re.sub(r'text:"0[1-7] · ', 'text:"',item)
                    item=re.sub(r',wi_owner:[1-7](?=\})','',item)
                name=re.search(r'custom_name=\{[^{}]*?text"?:\s*"([^"]+)"',item)
                if name:items.setdefault(name[1],item)
                elif item.startswith('potion['):items.setdefault(item,item)
    items['无限风弹']='wind_charge[custom_name={text:"无限风弹",italic:false},custom_data={wi_gust:1b},max_stack_size=1,use_cooldown={seconds:5.0f,cooldown_group:"wi:gust"},lore=[{text:"漂浮专属 · 无限使用 · 冷却 5 秒"}]]'
    assert sum('wi_wand' in item for item in items.values())==13
    def order(name):
        item=items[name]
        if 'wi_wand' in item:return 0
        if name in ('检查 · 放大镜','奈叶香的枪','无限风弹','岛屿颜料','仪礼剑','折柄小刀'):return 1
        if name.startswith('试吃'):return 4
        if "wi_reward:" in item:return 5
        return 3 if 'wi_proof' in item else 2
    print('creative items:',len(items))
    return '\n'.join(items[name] for name in sorted(items,key=order))
