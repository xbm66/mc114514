def island_extras():
    points=[(-62, 124, -116), (-61, 124, -86), (-60, 124, -62), (-62, 124, -44), (-59, 124, -19), (-62, 124, 32), (-56, 124, 49), (-58, 124, 72), (-59, 124, 99), (-62, 124, 114), (-37, 124, -104), (-35, 124, -81), (-42, 124, -18), (-35, 124, 11), (-41, 124, 35), (-33, 124, 56), (-42, 124, 79), (-41, 124, 99), (-10, 124, 30), (-15, 124, 51), (-17, 124, 72), (11, 124, 33), (6, 124, 52), (6, 124, 76), (8, 124, 90), (10, 124, 114), (23, 124, 34), (23, 124, 58), (29, 126, 72), (21, 124, 104), (30, 126, 116), (54, 124, -117), (49, 124, -93), (43, 124, -70), (47, 124, -48), (57, 124, -17), (47, 124, 1), (54, 124, 29), (45, 126, 52), (44, 126, 76), (51, 126, 90), (44, 126, 119), (79, 124, -113), (74, 124, -81), (77, 124, -64), (74, 124, -46), (72, 124, -15), (77, 124, 5), (78, 124, 21), (74, 126, 52), (69, 126, 79), (70, 126, 102), (70, 126, 115), (94, 124, -117), (96, 124, -93), (97, 124, -64), (97, 124, -40), (97, 124, -14), (98, 124, 12), (87, 124, 29), (90, 126, 57), (91, 126, 75), (98, 126, 99), (96, 126, 120)]
    points+=[(-46, 124, -124), (-55, 124, -102), (-44, 124, -50), (-48, 124, -34), (-51, 124, -3), (-50, 124, 20), (-46, 124, 63), (-64, 124, 60), (-61, 124, 87), (-62, 124, 106), (-35, 124, -118), (-37, 124, -65), (-34, 124, -30), (-35, 124, -5), (-25, 124, 35), (-31, 124, 70), (-52, 124, 79), (-49, 124, 97), (-4, 124, 42), (-5, 124, 63), (-5, 124, 86), (17, 124, 45), (10, 124, 64), (22, 124, 86), (0, 124, 102), (20, 124, 122), (39, 124, 22), (35, 124, 42), (37, 126, 88), (35, 126, 102), (46, 126, 106), (66, 124, -101), (39, 124, -107), (59, 124, -62), (39, 124, -32), (63, 124, -33), (61, 124, 13), (70, 124, 35), (59, 126, 62), (40, 126, 64), (57, 126, 102), (56, 126, 115), (81, 124, -97), (58, 124, -79), (89, 124, -78), (82, 124, -30), (62, 124, -3), (85, 124, -7), (86, 124, 13), (78, 126, 66), (83, 126, 91), (84, 126, 106), (82, 126, 121), (106, 124, -105), (106, 124, -79), (105, 124, -52), (105, 124, -26), (105, 124, -2), (106, 124, 28), (99, 124, 43), (106, 126, 63), (105, 126, 83), (106, 126, 107), (106, 126, 120)]
    assert len(points)==len(set(points))==128
    def key(n):return 'data/wi/function/'+n+'.mcfunction'
    def prepend(n,lines):files[key(n)]='\n'.join(lines)+'\n'+files[key(n)]
    def menu(n,label,code):
        k='data/wi/dialog/'+n+'.json'
        d=json.loads(files[k])
        d['actions'].append(dict(label=tx(label,'gold'),width=143,action=dict(type='minecraft:run_command',command=f'/trigger wi set {code}')))
        files[k]=js(d)
    stats='spots dig digTime digs gems deals stains wounds cause nose'.split()
    prepend('load',['scoreboard objectives add wi.'+k+' dummy' for k in stats])
    prepend('init',['scoreboard players set @s wi.'+k+' 0' for k in stats])
    reset=['scoreboard players set #'+k+' wi.sys 0' for k in ['weatherAge','manualOnly','news','festival','cases','caseId','caseCause','caseMarks']]
    reset+=['scoreboard players set #isle wi.sys 1']
    first_site=len(reset)
    glow=[];find=[];check=[]
    # Each sector reserves one curio all round. Refill only yesterday's empty sites.
    # 8 is vacant, 9 is looted, 1..7 are ordinary visibility tiers.
    refill=['scoreboard players set @a wi.dig 0','scoreboard players set @a wi.digTime 0']
    for j in range(8):
        reset.append(f'execute store result score #sector{j} wi.sys run random value 0..15')
        refill += ['scoreboard players set #need wi.sys 7','scoreboard players set #left wi.sys 15',
                   'execute if score #restocked wi.sys matches 1 run scoreboard players set #left wi.sys 8',
                   'execute store result score #tier wi.sys run random value 1..7']
        for slot in range(16):
            i=j*8+slot%8+(64 if slot>=8 else 0)
            k=f'#cache{i} wi.sys'
            reset += [f'scoreboard players set {k} 8',f'execute if score #sector{j} wi.sys matches {slot} run scoreboard players set {k} 0']
            refill.append(f'execute unless score #sector{j} wi.sys matches {slot} run function wi:isle/roll{i}')
            fn(f'isle/roll{i}',f'execute unless score {k} matches 8 run return run scoreboard players set {k} 8',
               'execute if score #need wi.sys matches 0 run return 0',
               'execute store result score #draw wi.sys run random value 0..360359',
               'scoreboard players operation #draw wi.sys %= #left wi.sys',
               'scoreboard players remove #left wi.sys 1',
               'execute if score #draw wi.sys >= #need wi.sys run return 0',
               f'scoreboard players operation {k} = #tier wi.sys',
               'scoreboard players remove #need wi.sys 1','scoreboard players add #tier wi.sys 1',
               'execute if score #tier wi.sys matches 8 run scoreboard players set #tier wi.sys 1')
    fn('isle/refill',refill,'scoreboard players set #restocked wi.sys 1')
    reset+=['scoreboard players set #restocked wi.sys 0','function wi:isle/refill']
    files[key('morning')]+='\nfunction wi:isle/refill\n'
    fn('isle/range','scoreboard players set @s wi.spots 4',
       [f'execute if score @s wi.sense matches {threshold}.. run scoreboard players set @s wi.spots {tier}' for threshold,tier in [(4,5),(8,6),(12,7)]])
    for i,(x,y,z) in enumerate(points):
        k=f'#cache{i} wi.sys'
        loc=f'positioned {x+.5} {y+.55} {z+.5}'
        for v,particle in [('0','dust{color:[0.85,0.15,1.0],scale:1.25}'),('1..7','end_rod')]:
            glow.append(f'execute {loc} if entity @s[distance=..12] if score {k} matches {v} if score {k} <= @s wi.spots run particle {particle} ~ ~ ~ .09 .12 .09 0 5 force @s')
        find.append(f'execute {loc} if entity @s[distance=..2.5] if score {k} matches 0..7 if score {k} <= @s wi.spots at @s run return run function wi:isle/start{i}')
        fn(f'isle/start{i}',f'scoreboard players set @s wi.dig {i+1}','function wi:isle/start')
        check.append(f'execute if score @s wi.dig matches {i+1} run return run function wi:isle/check{i}')
        fn(f'isle/check{i}',f'execute {loc} unless entity @s[distance=..2.5] run return run function wi:isle/stop',
           f'execute unless score {k} matches 0..7 run return run function wi:isle/stop',
           'execute if score @s wi.digTime matches 1.. run return 0',
           'scoreboard players set @s wi.dig 0','function wi:field/space',stop('unless score @s wi.space matches 1','请空一格再翻找。'),
           f'scoreboard players operation @s wi.tmp = {k}',f'scoreboard players set {k} 9',
           'scoreboard players add @s wi.digs 1',
           'execute if score @s wi.tmp matches 0 run return run function wi:isle/rare','function wi:isle/plain')
    fn('isle/reset',reset)
    fn('isle/seed',reset[first_site:])
    prepend('warden/start',['function wi:isle/reset'])
    live='@a[tag=wi.player,tag=!wi.out,tag=!wi.bot,tag=!wi.blocked,tag=!wi.exchange,gamemode=!spectator]'
    fn('isle/pulse','function wi:isle/range',glow)
    files[key('field/pulse')]+='\nexecute if score #phase wi.sys matches 1 run function wi:isle/pulse\n'
    files[key('field/use')]=files[key('field/use')].replace('function wi:field/pulse','execute if score #phase wi.sys matches 1 if function wi:isle/find run return 1\nfunction wi:field/pulse')
    fn('isle/find','function wi:isle/range','execute if score @s wi.dig matches 1.. run return 1',find,'return 0')
    fn('isle/start','scoreboard players set @s wi.digTime 40','execute if score @s wi.pick matches 10 run scoreboard players set @s wi.digTime 20',
       'execute if score #festival wi.sys matches 1 run scoreboard players set @s wi.digTime 20',
       'title @s actionbar {"text":"✦ 翻找中 · 请留在光点旁","color":"gold"}','return 1')
    fn('isle/stop','scoreboard players set @s wi.dig 0','title @s actionbar {"text":"翻找中断 · 已离开或被人取走","color":"gray"}')
    fn('isle/check','execute unless entity '+live.replace('@a','@s')+' run return run function wi:isle/stop',
       'scoreboard players remove @s wi.digTime 1','execute if score @s wi.digTime matches 20 run title @s actionbar {"text":"✦ 翻找中 · 还剩 1 秒","color":"yellow"}',check)
    heal='potion[item_model="wi:tonic",potion_contents={potion:"minecraft:healing"},custom_name={text:"小瓶瞬间治疗药水",italic:false}]'
    glove='leather[custom_data={wi_glove:1b},custom_name={text:"夜色手套",italic:false,color:"light_purple"},lore=[{text:"放副手 · 挡一次近身飞溅，清理血迹也不会沾血",italic:false}]]'
    def loot(name,items):
        fn('isle/'+name,['scoreboard players add @s wi.gems 1'] if name=='rare' else [],
           f'execute store result score @s wi.tmp run random value 1..{len(items)}',
           ['execute if score @s wi.pick matches 13 if score @s wi.tmp matches 3 run scoreboard players set @s wi.tmp 1'] if name=='plain' else [],
           [f'execute if score @s wi.tmp matches {i+1} run give @s {item}' for i,(item,label) in enumerate(items)],
           [f'execute if score @s wi.tmp matches {i+1} run '+note('翻到 · '+label,'light_purple' if name=='rare' else 'aqua') for i,(item,label) in enumerate(items)],
           'return 1')
    loot('plain',[(heal,'小瓶瞬间治疗药水'),('cookie','饼干'),('apple','苹果'),('wooden_sword[damage=42]','旧木剑'),('bread','面包'),('carrot','胡萝卜'),('baked_potato','烤土豆'),('potion[potion_contents={custom_effects:[{id:"minecraft:speed",duration:300}]}]','短效迅捷药水'),
         ('cooked_cod','烤鳕鱼'),('pumpkin_pie','南瓜派'),('sweet_berries','甜浆果'),
         ('potion[potion_contents={custom_effects:[{id:"minecraft:regeneration",duration:160}]}]','短效再生药水'),
         ('potion[potion_contents={custom_effects:[{id:"minecraft:night_vision",duration:600}]}]','短效夜视药水'),
         ('snowball','雪球'),('honey_bottle','蜂蜜瓶'),('rabbit_hide[custom_name={text:"旧皮夹"},enchantment_glint_override=true]','旧皮夹 · 纪念品')])
    loot('rare',[(glove,'夜色手套 · 放在副手'),(glove,'夜色手套 · 放在副手'),('goat_horn[instrument="minecraft:sing_goat_horn",custom_name={text:"雾港汽笛"}]','雾港汽笛 · 右键吹响'),('spyglass[custom_name={text:"船长的单筒镜"}]','船长的单筒镜'),('tinted_glass[custom_name={text:"落日碎片"},enchantment_glint_override=true]','落日碎片 · 纪念藏品')])
    for n in ['warden','warden_again']:menu(n,'☀ 岛上小事',900)
    events=['顺风 · 翻找只需一秒','星潮 · 更远就能看见光点','花雨 · 岛上飘起花瓣','失序时钟 · 时间忽快忽慢，钟面隐去']
    dialog('isle_news','岛上小事',['白天每 5 分钟有 12% 机会发生，持续一分钟。','手动选择将替换当前事件。'],[(v,907 if i==3 else 901+i) for i,v in enumerate(events)]+[('开启自动',904),('仅手动',905),('立即结束',906)],1,back=400)
    fn('isle/event','scoreboard players set #news wi.sys 60',
       [f'execute if score #festival wi.sys matches {i+1} run tellraw @a '+js(tx('岛上小事 · '+v+'（60秒）','yellow')) for i,v in enumerate(events)])
    fn('isle/auto','scoreboard players set #weatherAge wi.sys 0',
       'execute if score #manualOnly wi.sys matches 1 run return 0','execute if score #news wi.sys matches 1.. run return 0',
       'execute store result score #chance wi.sys run random value 1..100','execute if score #chance wi.sys matches 13.. run return 0',
       'execute store result score #festival wi.sys run random value 1..4','function wi:isle/event')
    fn('isle/host','execute unless entity @s[tag=wi.dm,tag=!wi.out] run return 0',
       'execute if score @s wi matches 900 run return run dialog show @s wi:isle_news',
       'execute if score @s wi matches 904..905 run scoreboard players set #manualOnly wi.sys 0',
       'execute if score @s wi matches 905 run scoreboard players set #manualOnly wi.sys 1',
       'execute if score @s wi matches 904 run return run '+note('自动事件已开启。'),
       'execute if score @s wi matches 905 run return run '+note('已切换为手动。'),
       'execute if score @s wi matches 906 run scoreboard players set #news wi.sys 0',
       'execute if score @s wi matches 906 run return run scoreboard players set #festival wi.sys 0',
       stop('unless score #phase wi.sys matches 1','仅限白天触发。'),
       'execute if score @s wi matches 907 run scoreboard players set #festival wi.sys 4',
       [f'execute if score @s wi matches {901+i} run scoreboard players set #festival wi.sys {1+i}' for i in range(3)],'function wi:isle/event')
    prepend('load',['scoreboard objectives add wi.health health'])
    fn('isle/blood','particle dust{color:[0.58,0.035,0.05],scale:0.9} ~ ~1 ~ .18 .24 .18 0 6 normal')
    fn('isle/trace','scoreboard players add @s wi.digTime 1',
       'execute if score @s wi.digTime matches ..90 unless entity @s[tag=wi.cleaned] run particle dust{color:[0.48,0.02,0.02],scale:0.8} ~ ~.12 ~ .42 .04 .42 0 6 normal',
       'execute if score @s wi.digTime matches 91.. unless entity @s[tag=wi.cleaned] run function wi:isle/smell',
       'execute if score @s wi.digTime matches 211.. if entity @s[tag=wi.cleaned] run function wi:isle/smell')
    fn('isle/smell','execute as @a[tag=!wi.out,gamemode=!spectator,distance=..8] unless score @s wi.nose matches 1.. run function wi:isle/notice')
    fn('isle/notice','scoreboard players set @s wi.nose 30',note('空气里飘来一股异味，似乎就在这附近。','gray'))
    fn('isle/traces','scoreboard players remove @a[scores={wi.nose=1..}] wi.nose 1',
       'execute as @e[type=mannequin,tag=wi.reportable,tag=!wi.reported] at @s run function wi:isle/trace',
       'execute as @a[scores={wi.stains=1..}] at @s if block ~ ~ ~ water run scoreboard players set @s wi.stains 0',
       'execute as @a[scores={wi.stains=1..},gamemode=!spectator] at @s run function wi:isle/blood',
       'scoreboard players remove @a[scores={wi.stains=1..}] wi.stains 1',
       'execute as @a[tag=wi.actor,tag=!wi.out,gamemode=!spectator,scores={wi.health=1..5}] at @s run function wi:isle/blood')
    fn('isle/second','function wi:isle/traces','execute if score #pause wi.sys matches 1 run return 0','scoreboard players add #weatherAge wi.sys 1',
       'execute if score #news wi.sys matches 1.. run scoreboard players remove #news wi.sys 1',
       'execute if score #news wi.sys matches 0 run scoreboard players set #festival wi.sys 0',
       'execute if score #weatherAge wi.sys matches 300.. run function wi:isle/auto',
       'execute if score #festival wi.sys matches 3 as '+live+' at @s run particle cherry_leaves ~ ~3 ~ 2 1 2 0 10 force @s',
       'execute if score #festival wi.sys matches 2 as '+live+' at @s run function wi:isle/far')
    fn('isle/far','function wi:isle/range',[l.replace('..12','12.01..24') for l in glow])
    fn('isle/tick','execute unless score #isle wi.sys matches 1 run function wi:isle/reset',
       'execute unless score #restocked wi.sys matches 1 run function wi:isle/seed',
       'execute unless score #phase wi.sys matches 1 run return run scoreboard players set @a[scores={wi.dig=1..}] wi.dig 0',
       'execute as @a[scores={wi.dig=1..}] at @s run function wi:isle/check',
       'execute if score #tick wi.sys matches 0 run function wi:isle/second')
    files[key('tick')]+='\nexecute if score #started wi.sys matches 1 if score #hall wi.sys matches 1 run function wi:isle/tick\n'
    menu('review_log','✦ 毕业纪念册',920)
    dialog('isle_album','海风留影 · 毕业纪念册',['那天，我们把口袋里的小东西倒在窗台上。','后来每次听到海浪，我都记得它们滚动的声音。'],[('回看结局与点评',389)],1,back=853)
    album='data/wi/dialog/isle_album.json'
    page=json.loads(files.pop(album))
    page['body'].insert(0,dict(type='minecraft:item',item=dict(id='minecraft:writable_book',count=1),show_tooltip=False,width=20,height=20))
    fields=[]
    for label,obj,who in [('翻找次数','wi.digs','@s'),('其中找到藏品','wi.gems','@s'),('圆厅开庭','wi.sys','#cases')]:
        page['body'].append(dict(type='minecraft:plain_message',contents=tx(label+'    $('+obj[3:]+')','gold'),width=280))
        fields.append(f'execute store result storage wi:album current.{obj[3:]} int 1 run scoreboard players get {who} {obj}')
    fn('isle/show_album','$dialog show @s '+js(page))
    fn('isle/album',stop('unless score #ending wi.sys matches 1..','结局公布后再来翻阅吧。'),
       ['scoreboard players add @s wi.'+k+' 0' for k in stats[2:5]],
       fields,'function wi:isle/show_album with storage wi:album current','data remove storage wi:album current')
    prepend('route',['execute if score @s wi matches 900..907 run return run function wi:isle/host',
       'execute if score @s wi matches 910..914 run return run function wi:gift/menu',
       'execute if score @s wi matches 920 run return run function wi:isle/album'])
    k='data/wi/dialog/supplies.json'
    d=json.loads(files[k])
    d['body'].append(dict(type='minecraft:plain_message',contents=tx('✦ 白光是补给，紫光是藏品。放大镜右键后停留两秒。','gold'),width=300))
    files[k]=js(d)
    for page,item in [('isle_news','clock'),('supplies','spyglass'),('review_log','book')]:
        k='data/wi/dialog/'+page+'.json'
        d=json.loads(files[k])
        d['body'].insert(0,dict(type='minecraft:item',item=dict(id='minecraft:'+item,count=1),show_tooltip=False,width=20,height=20))
        files[k]=js(d)
island_extras()

# Keep trigger radii, recipients and spawn coordinates. Apply after vision builds its own scan.
def soften_markers():
    colors={'end_rod':'0.94,0.97,1.0','glow':'1.0,0.74,0.19','witch':'0.75,0.35,0.92','cloud':'0.81,0.92,1.0'}
    def dim(m):
        kind=m[1].removeprefix('minecraft:')
        if kind.startswith('dust{'):
            kind=re.sub(r'scale:[\d.f]+','scale:0.62',kind)
        else:
            kind='dust{color:['+colors[kind]+'],scale:0.62}'
        return 'particle minecraft:'+kind+' '+m[2]+' 0.032 0.045 0.032 0 2 '
    for name in ('field/pulse','isle/pulse','isle/far','aj/table','aj/glow','duo/glow','kitchen/glow','vision/scan'):
        k='data/wi/function/'+name+'.mcfunction'
        before=files[k]
        files[k],count=re.subn(r'particle (\S+) (\S+ \S+ \S+) (?:\S+ ){5}',dim,before)
        assert count==before.count('particle ') and count>0,name
soften_markers()
