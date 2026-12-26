"""Cook's two tastings, scavenger errands and island-wide graduation cake."""
def kitchen():
    def add(key,*parts):fn('kitchen/'+key,*parts)
    chef='@a[tag=wi.n11,tag=wi.staff,tag=!wi.out]'
    def buff(key,seconds,level=0):return f'effect give @s {key} {seconds} {level} true'
    def mp(n):return [f'scoreboard players add @s wi.mp {n}','execute if score @s wi.mp > @s wi.max run scoreboard players operation @s wi.mp = @s wi.max']
    dishes=[
      ('白米特制便当','cooked_beef','恢复生命与饥饿值',[buff('instant_health',1),buff('saturation',1)]),
      ('热牛奶','milk_bucket','清除反胃、虚弱与中毒',['effect clear @s '+key for key in ['nausea','weakness','poison']]),
      ('魔力曲奇','cookie','回复30 MP',mp(30)),
      ('浓缩咖啡','potion','加速与急迫20秒',[buff('speed',20),buff('haste',20)]),
      ('爱心蘑菇汤','mushroom_stew','再生10秒',[buff('regeneration',10)]),
      ('特制能量饮料','honey_bottle','缩短冷却5秒',[f'execute if score @s wi.cd{k} matches 1..5 run scoreboard players set @s wi.cd{k} 0' for k in range(1,14)]+[f'execute if score @s wi.cd{k} matches 6.. run scoreboard players remove @s wi.cd{k} 5' for k in range(1,14)]),
      ('超辣烤肉','cooked_porkchop','力量15秒，反胃6秒',[buff('strength',15),buff('nausea',6)]),
      ('安神茶','honey_bottle','侵蚀降低3个百分点',['scoreboard players remove @s wi.rot 30','execute if score @s wi.rot matches ..-1 run scoreboard players set @s wi.rot 0']),
      ('附魔金苹果','enchanted_golden_apple','短暂获得护盾与再生',[buff('absorption',30,1),buff('regeneration',8)]),
      ('魔女的晚餐','cooked_mutton','回复60 MP，侵蚀增加3个百分点',mp(60)+['scoreboard players set @s wi.inc 30','function wi:corrupt']),
      ('不可名状之物','suspicious_stew','一阵怪味……',['execute store result score @s wi.taste run random value 1..3']+[f'execute if score @s wi.taste matches {i} run '+buff(k,7) for i,k in enumerate(['jump_boost','glowing','nausea'],1)]),
      ('急救套餐','golden_apple','缓解复活后的虚弱与迟缓',['execute if entity @s[tag=wi.weak] run effect clear @s weakness','execute if entity @s[tag=wi.weak] run effect clear @s slowness','tag @s remove wi.weak']),
      ('深海套餐','cooked_salmon','水下呼吸与海豚恩惠30秒',[buff('water_breathing',30),buff('dolphins_grace',30)]),
      ('隐秘布丁','pumpkin_pie','隐身10秒',[buff('invisibility',10)]),
      ('幸运饼干','cookie','夹着一张纸条',['execute store result score @s wi.taste run random value 1..3']+[f'execute if score @s wi.taste matches {i} run '+note(line) for i,line in enumerate(['图书室书架里有一份配方。','厨房还收其他老师的委托奖励。','今天的幸运数字是零。'],1)]),
      ('盐罐打翻了','dried_kelp','过咸，饥饿10秒',[buff('hunger',10,1)]),
      ('冻硬的布丁','slime_ball','冻得走不快，迟缓8秒',[buff('slowness',8)]),
      ('焦黑吐司','bread','一脸黑烟，黑暗5秒',[buff('darkness',5)]),
      ('漏魔汽水','glass_bottle','漏掉15 MP',['scoreboard players remove @s wi.mp 15','execute if score @s wi.mp matches ..-1 run scoreboard players set @s wi.mp 0']),
      ('酸掉牙的果酱','sweet_berries','虚弱12秒',[buff('weakness',12)]),
      ('发光鱼丸','tropical_fish','忍不住发光20秒',[buff('glowing',20)])]
    flags=['baked','feast','honey','loop','loopwait','batch']+[f'mix{i}' for i in (1,2,3,6)]+[f'line{i}' for i in range(4)]+[f'dailyline{i}' for i in range(4)]
    add('reset',[f'scoreboard players set #{k} wi.sys 0' for k in flags])
    add('newday','clear @s cookie[custom_data~{wi_proof:71}]','scoreboard players set @s wi.taste 0')
    add('clean','function wi:kitchen/newday',[f'clear @s *[custom_data~{{wi_proof:{i}}}]' for i in [72,73]],'clear @s *[custom_data~{wi_honey:1b}]')
    roll=[f'execute store result score @s wi.taste run random value 1..{len(dishes)}']
    for i,(name,model,hint,ops) in enumerate(dishes,1):
        roll.append(f'execute if score @s wi.taste matches {i} run return run function wi:kitchen/serve{i}')
        add('serve'+str(i),f'give @s cookie[item_model="minecraft:{model}",custom_name={{text:"试吃 · {name}",color:"light_purple",italic:false}},food={{nutrition:2,saturation:0.2f,can_always_eat:true}},custom_data={{wi_proof:71,dish:{i}}},max_stack_size=1]',
            clerk('已送出'+name+'，试吃后自动结算。'),note('小白米递来了'+name+'。主手长按右键吃掉，满饱食也能尝。'))
        event('taste'+str(i),'consume_item',dict(item=dict(items='minecraft:cookie',predicates={'minecraft:custom_data':f'{{wi_proof:71,dish:{i}}}'})),
              'execute unless score @s wi.daily3 matches 1 run return 0',f'execute unless score @s wi.taste matches {i} run return 0',
              'scoreboard players set @s wi.daily3 2',*ops,'scoreboard players set @s wi.taste 0',note(name+' · '+hint),
              'function wi:quest/endday3',tell(chef,{'selector':'@s'},tx(' 已尝过'+name+'。')))
    add('roll',roll)
    glow=[];use=[]
    for index,(label,model,xyz) in enumerate([('皇家蜂蜜','honey_bottle','87.5 126.65 102.5'),('冰库蓝冰','blue_ice','-23.5 109.15 -127.5')]):
        cond=f'if score @s wi.bond3 matches 1 if score @s wi.hearts3 matches {index} if score @s wi.pantry matches 0 positioned {xyz}'
        glow.append(f'execute {cond} if entity @s[distance=..12] run particle minecraft:glow ~ ~ ~ .16 .12 .16 0 14 force @s')
        use.append(f'execute {cond} if entity @s[distance=..2.5] at @s run return run function wi:kitchen/get{index}')
        add('get'+str(index),[stop('unless block -24 108 -128 blue_ice','冰块不见了，请联系主持人。')] if index else [],
            'function wi:field/space',room,f'give @s amethyst_shard[item_model="minecraft:{model}",custom_name={{text:"待交付 · {label}",italic:false,color:"gold"}},custom_data={{wi_proof:{72+index}}}]',
            f'scoreboard players set @s wi.pantry {index+1}',say(tx('找到了'+label+'，带回小白米身边。'),btn(' 交付',383)),'return 1')
    add('glow',glow);add('lens',use,'return 0')
    add('hand',*[cmd for i in range(2) for cmd in [
        f'execute if score @s wi.hearts3 matches {i} unless score @s wi.pantry matches {i+1} run '+note('先用放大镜调查指定金光。'),
        f'execute if score @s wi.hearts3 matches {i} unless score @s wi.pantry matches {i+1} run return 0',
        f'execute if score @s wi.hearts3 matches {i} store result score @s wi.space run clear @s amethyst_shard[custom_data~{{wi_proof:{72+i}}}] 1']],
        'execute unless score @s wi.space matches 1 run return 0','scoreboard players set @s wi.pantry 0','return 1')
    add('souvenir','execute if score #honey wi.sys matches 1 run return run '+note('蜂蜜和纪念品已经发放，本次好感照常结算。'),'scoreboard players set @s wi.pantry 3','function wi:kitchen/claim')
    add('claim',day,'execute if score #honey wi.sys matches 1 if score @s wi.pantry matches 3 run return run scoreboard players set @s wi.pantry 0','execute unless score @s wi.pantry matches 3 run return 0',
        'scoreboard players set @s wi.space 0',[f'execute unless items entity @s {s} * run scoreboard players add @s wi.space 1' for s in slots],
        'execute unless score @s wi.space matches 2.. run return run '+say(tx('蜂蜜与纪念蛋糕待领，空出两格。'),btn(' 补领',781)),
        'give @s paper[item_model="minecraft:honey_bottle",custom_name={text:"皇家蜂蜜",italic:false,color:"gold"},custom_data={wi_honey:1b}]',
        'give @s paper[item_model="wi:role16",custom_name={text:"纪念蛋糕",italic:false,color:"light_purple"},lore=[{text:"旧日的味道 · 不能用于毕业评审",italic:false}],custom_data={wi_keepsake:1b}]',
        'scoreboard players set #honey wi.sys 1','scoreboard players set @a[scores={wi.pantry=3}] wi.pantry 0',note('收到皇家蜂蜜与纪念蛋糕。毕业仍需完成正式蛋糕委托。'))
    students='@a[tag=wi.player,tag=!wi.out,tag=!wi.bot,tag=!wi.offline,gamemode=!spectator]'
    scan=[];desc=[]
    for i,label in [(1,'星形蜡烛'),(2,'蓝色糖霜'),(3,'特制奶油'),(6,'皇家蜂蜜')]:
        tag=f'wi_reward:{i}' if i!=6 else 'wi_honey:1b'
        add(f'holds{i}',[f'execute if items entity @s {slot} paper[custom_data~{{{tag}}}] run return 1'
                        for slot in ('hotbar.*','inventory.*','weapon.offhand')],'return 0')
        add(f'credit{i}',f'execute if score #mix{i} wi.sys matches 1 run return 0',
            f'scoreboard players set #mix{i} wi.sys 1','scoreboard players add #batch wi.sys 1','function wi:grade/mix')
        scan.extend([f'scoreboard players set #mix{i} wi.sys 0',
                     f'execute as {students} if function wi:kitchen/holds{i} run function wi:kitchen/credit{i}'])
        add(f'any{i}',f'execute as {students} if function wi:kitchen/holds{i} run return 1','return 0')
        desc.append(f'execute unless function wi:kitchen/any{i} run '+note('尚未携带 · '+label,'gray'))
    add('status','execute if entity @s run dialog clear @s','execute if score @s wi.pantry matches 3 run '+say(btn('补领皇家蜂蜜与纪念蛋糕',781)),
        'execute if score #feast wi.sys matches 1 run return run '+note('12人毕业蛋糕已出炉。','gold'),
        'execute if score #baked wi.sys matches 1 run return run '+note('毕业蛋糕已出炉。','green'),
        note('领取毕业蛋糕时检查全岛同学随身的配料，可分开携带，无需上交。'),desc)
    add('bake','execute if score #baked wi.sys matches 1 run return 0',
        'scoreboard players set #batch wi.sys 0','scoreboard players set #feast wi.sys 0',scan,
        'scoreboard players set #baked wi.sys 1',
        'execute if score #batch wi.sys matches 4 run scoreboard players set #feast wi.sys 1',
        'execute if score #feast wi.sys matches 1 run return run '+tell('@a',tx('12人毕业蛋糕出炉了。小白米点亮星形蜡烛。「这次，桌边每个人都有一份了。」','light_purple')),
        tell('@a',tx('毕业蛋糕出炉了。「这一次，一定要等所有人都到齐再切哦。」','gold')))
kitchen()
