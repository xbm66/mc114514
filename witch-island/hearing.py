
# Final hooks for full games. The standalone spell demo has no court.
def hearing():
    def key(k):return 'data/wi/function/'+k+'.mcfunction'
    def before(k,*lines):files[key(k)]='\n'.join(lines)+'\n'+files[key(k)]
    def clear(k):return 'scoreboard players set #'+k+' wi.sys 0'
    def reset(*names):return [clear(n) for n in names]
    init=reset('court','ctLeft','jury','speaker','choices')
    for i in range(1,13):init+=reset(f'back{i}',f'sentence{i}',f'lostNpc{i}',f'busy{i}')
    release=[]
    for j in (1,2):
        for n in range(1,6):
            code=40+10*j+n
            init.append(clear(f'held{code}'))
            release.extend([f'execute if score #held{code} wi.sys = @s wi.seat run '+clear(f'held{code}'),
                            f'clear @s *[custom_data~{{wi_proof:{code}}}]'])
    fn('hearing/return',release)
    for k in ['offline/leave','hunted','out']:before(k,'function wi:hearing/return')
    fn('hearing/execute','execute if entity @s[tag=wi.exchange] run function wi:swap/end','function wi:hearing/return',
       'function wi:buff/clear','tag @s remove wi.actor','tag @s add wi.out','tag @s add wi.fallen','tag @s remove wi.blocked',
       'gamemode spectator @s',note('裁决已执行。你将观战至终评。','red'))
    fn('hearing/key','function wi:field/space',stop('unless score @s wi.space matches 1','请先腾出一个背包格。'),
       'give @s barrier[custom_name={text:"测试钥匙 · 仅限测试档",italic:false,color:"gold"},custom_data={wi_proof:191},max_stack_size=1]',
       note('手持钥匙开启地图外封存箱。测试档中也能打开封存的任务原件，请勿改动。','gold'))
    before('warden/start',*init)
    before('tick','execute if score #court wi.sys matches 3.. run return 0')
    before('warden/tick','execute if score #court wi.sys matches 1.. run return 0')
    before('warden/night','execute if score #court wi.sys matches 1.. run return 0')
    before('welcome','tag @s remove wi.hearing')
    for j in range(4):
        num=8+j
        x,y,z=posts[j]
        gap=f'if score #lostNpc{num} wi.sys matches 1'
        before(f'field/near{j}',f'execute {gap} positioned {x+.5} {y} {z+.5} if entity @s[distance=..5] run return 1')
        for action in ['talk','bond','submit']:
            f=key(f'field/{action}{j}')
            line=next((l for l in files[f].splitlines() if vacant(num) in l),None)
            if line:files[f]=files[f].replace(line,line.replace(vacant(num),gap)+'\n'+line)
    patch_post('aj/report','execute if score #lostNpc8 wi.sys matches 1 run function wi:quest/endbond0',True)
    for j in (1,2):
        other=11-j
        x,y,z=posts[other-8]
        where=f'positioned {x+.5} {y} {z+.5} if entity @s[distance=..5]'
        missing=f'if score #lostNpc{other} wi.sys matches 1'
        name='溯源' if j==1 else '雪莉'
        item=44-j
        fn(f'hearing/farewell{j}',day,
           f'execute unless score @s wi.hearts{j} matches 0 run return 0',
           f'execute unless score @s wi.bond{j} matches 1 run return 0',
           f'execute unless items entity @s weapon.mainhand *[custom_data~{{wi_proof:{item}}}] run return 0',
           f'clear @s *[custom_data~{{wi_proof:{item}}}] 1',
           f'scoreboard players set @s wi.bond{j} 2',note('你把最后的心意留在'+name+'的座位上。','aqua'),f'function wi:quest/endbond{j}')
        before('duo/'+('throw' if j==1 else 'send'),f'execute {missing} {where} run return run function wi:hearing/farewell{j}')
        fn(f'hearing/wish{j}',day,f'execute unless score @s wi.seat = #task{j} wi.sys run return 0',
           f'execute unless score @s wi.task{j} matches 1 run return 0',
           f'execute unless score @s wi.hunt{j} matches 1 run return 0',
           f'scoreboard players set @s wi.hunt{j} 0',f'scoreboard players set @s wi.find{j} 2',
           note('你在空座旁留下了最后一封信。旧委托结束，未获得撤离情报。','aqua'),f'function wi:quest/verify{j}')
        before('field/use',f'execute {missing} if score @s wi.hunt{j} matches 1 {where} run return run function wi:hearing/wish{j}')
        patch_post(f'field/page{j}', '',True)
        before(f'field/page{j}',f'execute {missing} if score @s wi.hunt{j} matches 1 run '+note('遗愿 · 到'+name+'的岗位用放大镜留下告别信。'),
               f'execute {missing} if score @s wi.bond{j} matches 1 if score @s wi.hearts{j} matches 0 run '+note('遗愿 · 去'+name+'岗位，手持'+('墨水瓶' if j==1 else '专用餐')+'右键。'))
        before(f'duo/win{j}',f'execute unless score @s wi.seat = #task{j} wi.sys run return 0')
    # Filter player-facing strings only, never coordinates used by selectors or teleports.
    areas={'-7 126 -81':'食堂北侧','11 125 -43':'大厅东侧','13 126 9':'南侧走廊','1 138 -3':'二楼放映室附近','-6 137 -48':'图书室南侧','-16 139 -42':'二楼西廊',
           '106 124 -42':'东侧','110 124 -42':'热气球下','138 125 -146':'东北角','-4 127 -71':'食堂','45 124 -20':'树林','-15 125 -36':'大厅','-15 125 -11':'中庭附近','16 125 -25':'东廊'}
    for path,data in list(files.items()):
        if not path.endswith(('.mcfunction','.json')):continue
        if not any('/'+d+'/' in path for d in ('field','duo','cake','dialog','kitchen','quest')):continue
        def clean(m):
            text=m[0]
            for coord,area in areas.items():text=text.replace(coord,area)
            return text
        files[path]=re.sub(r'"text"\s*:\s*"(?:\\.|[^"\\])*"',clean,data)
hearing()
