# AJ's irreversible bond line
def thorn():
    def path(k):return 'data/wi/function/'+k+'.mcfunction'
    def get(k):return files[path(k)]
    def setf(k,*parts):
        files.pop(path(k),None)
        fn(k,*parts)
    def pre(k,*parts):setf(k,*parts,get(k))
    def post(k,*parts):setf(k,get(k),*parts)
    def drop(k,match):setf(k,[l for l in get(k).splitlines() if match not in l])
    def msg(t):return 'tellraw @a[tag=wi.clerk] '+js(tx(t,'yellow'))
    def fail(cond,t):return ['execute '+cond+' run '+msg(t),'execute '+cond+' run return run '+note(t,'red')]
    for o in ('thorn','deadline'):
        pre('load',f'scoreboard objectives add wi.{o} dummy')
        pre('init',f'scoreboard players set @s wi.{o} 0')
    pre('init','tag @s remove wi.expired','tag @s remove wi.oathActive','tag @s remove wi.eclipseDrank')
    post('aj/reset',[f'scoreboard players set #{x} wi.sys 0' for x in ('thorn','ttl','shatter','collapse','bloom')])
    # #aj controls memory and endings. #bloom only controls future assignments.
    put('data/wi/advancement/flower_route.json',{
       'criteria':{'pickup':{'trigger':'minecraft:inventory_changed','conditions':{'items':[
          {'items':'minecraft:open_eyeblossom','components':{'minecraft:custom_name':'任务道具——ajwl的记忆之花'}}]}}},
       'rewards':{'function':'wi:thorn/flower'}})
    fn('thorn/flower','advancement revoke @s only wi:flower_route',
       'execute if score #started wi.sys matches 1 if score #phase wi.sys matches 1..2 if entity @s[tag=!wi.bot,scores={wi.seat=1..12}] run scoreboard players set #bloom wi.sys 1')
    # Also cover reloads, reconnects, and a publish in the inventory update tick.
    post('aj/count','execute if score @s wi.flowers matches 1.. if score #started wi.sys matches 1 if score #phase wi.sys matches 1..2 run scoreboard players set #bloom wi.sys 1')
    drop('aj/tick','wi:aj/recall')
    setf('aj/summary',get('aj/summary').replace('沉睡 · 按日常计划行事','当前无人持花'))
    post('aj/summary','execute if score #bloom wi.sys matches 1 run '+note('本局已转入特殊路线。当前普通任务可交完，之后只发布特殊好感和离岛契约。'))
    potion,sword=[l for l in get('aj/accept').splitlines() if l.startswith('give @s ')]
    sword=sword.replace('iron_sword[','iron_sword[attribute_modifiers=[{type:"minecraft:attack_damage",amount:31,id:"minecraft:base_attack_damage",operation:"add_value",slot:"mainhand"},{type:"minecraft:attack_speed",amount:-2.4,id:"minecraft:base_attack_speed",operation:"add_value",slot:"mainhand"}],')
    key=next(l for l in get('aj/raid').splitlines() if l.startswith('give @s '))
    seal='give @s '+get('aj/steal').split('run give @s ')[1].splitlines()[0]
    guard=get('aj/accept').splitlines()[:3]
    for i in range(1,8):
        k=f'quest/do{i}_0'
        line=next(l for l in get(k).splitlines() if 'wi matches 334 ' in l)
        setf(k,get(k).replace(line,line+'\n'+line.replace('334 ','337 ').replace('quest/offerbond0','thorn/start')))
        subject=line.split(' as ')[1].split(' at ')[0]
        check='execute unless score @s wi matches 320 run return 0'
        setf(k,get(k).replace(check,check+'\nexecute if score '+subject+' wi.thorn matches 1.. as '+subject+' run return run function wi:thorn/status'))
        d=f'data/wi/dialog/quest_{i}_0.json'
        obj=json.loads(files[d])
        obj['actions'].append(dict(label=tx('发布特殊好感','light_purple'),width=143,action=dict(type='minecraft:run_command',command='/trigger wi set 337')))
        files[d]=js(obj)
    def status(text):
        return 'tellraw @a[tag=wi.n8,tag=wi.staff] '+js([dict(selector='@s'),tx(' · '+text,'gold')])
    fn('thorn/status','execute if score @s wi.risk matches 2 run return run '+status('离岛契约已生效'),
       'execute if score @s wi.thorn matches 4 run return run '+status('已交付碎印，可以发布委托'),
       'execute if entity @s[tag=wi.oathActive] run return run tellraw @a[tag=wi.n8,tag=wi.staff] '+js([dict(selector='@s'),tx(' · 特殊好感第 '),score('wi.thorn'),tx(' 段进行中')]),
       status('已交回信物，等待下一段'))
    pre('quest/menu','execute if entity @s[tag=wi.n8,tag=wi.staff,tag=!wi.out,gamemode=!spectator] if score @s wi matches 337 run return run function wi:quest/check0')
    pre('aj/seal',stop('unless score @s wi.risk matches 2','碎印还没有回应你。'), 'execute unless score @s wi.thorn matches 4 run return 0','execute unless items entity @s container.* carrot_on_a_stick[custom_data~{wi_proof:32}] run return 0')
    pre('quest/offerbond0','function wi:aj/scan','execute if score @s wi.thorn matches 1.. run return run function wi:thorn/start','execute if score #bloom wi.sys matches 1 run return run function wi:thorn/start')
    pre('quest/issue0','function wi:aj/scan','execute if score @s wi.thorn matches 1.. run return run '+msg('请先完成三段特殊好感，已签约者无需重发。'),'execute if score #bloom wi.sys matches 1 run return run '+msg('请先发布特殊好感。'))
    pre('quest/issue0','execute if score @s wi.thorn matches 4 if score @s wi.risk matches 0 run return run function wi:thorn/sign')
    for k in ('aj/raid','aj/invite'):setf(k,'function wi:thorn/start')
    for k in ('missions/drop_bond0','missions/quit_bond0','aj/cancelraid','aj/recallbond','aj/recallquest','missions/drop_task0','aj/cancel','aj/decline','quest/verify0','field/take0','quest/endbond0','field/submit0','quest/reward0'):
        if path(k) in files:pre(k,'execute if score @s wi.thorn matches 1.. run return 0')
    pre('quest/offerday0','execute if score @s wi.thorn matches 2.. run return run '+note('阿基暂时没有别的日常。'),'execute if entity @s[tag=wi.oathActive] run return run '+note('先完成当前的约定。'))
    pre('aj/log','execute if score @s wi.thorn matches 1..4 run return run function wi:thorn/view')
    pre('aj/seal','execute if score #shatter wi.sys matches 1 run return 0')
    pre('aj/glow','execute if score @s wi.thorn matches 1.. run return 0')
    # Publishing later stages requires a live recipient, not a free slot or daily progress.
    publish=[guard[0].replace('tag=!wi.blocked,',''),guard[2]]
    fn('thorn/start',publish,'function wi:aj/scan','scoreboard players add @s wi.thorn 0',
       'execute unless score #bloom wi.sys matches 1 run return run '+msg('记忆之花尚未被拾起。'),
       fail('if score #thorn wi.sys matches 1.. unless score #thorn wi.sys = @s wi.seat','本局已有缔约人。'),
       fail('if score @s wi.thorn matches 3..','最后一段已经发出。'),
       fail('if entity @s[tag=wi.oathActive]','上一段尚未交回。'),
       fail('if score @s wi.thorn matches 0 if score #bond0 wi.sys matches 1..','先结束进行中的普通约定。'),
       fail('if score @s wi.thorn matches 0 if score @s wi.task0 matches 1..2','先交完当前普通委托。'),
       fail('if score @s wi.thorn matches 0..1 unless score #day wi.sys matches 3.. unless score @s wi.total0 matches 2..','先累计完成两次日常。'),
       fail('unless score #day wi.sys matches 3.. if score @s wi.thorn matches 1 unless score @s wi.twice0 matches 1','先完成第二天的日常。'),
       'scoreboard players operation #thorn wi.sys = @s wi.seat','scoreboard players add @s wi.thorn 1',
       'tag @s add wi.oathActive',
       'execute if score @s wi.thorn matches 2 unless entity @s[tag=wi.eclipseDrank] run scoreboard players set #ttl wi.sys 2400',
       'execute if score @s wi.thorn matches 2 unless entity @s[tag=wi.eclipseDrank] run scoreboard players set @s wi.deadline 2400',
       'execute if score @s wi.thorn matches 3 run scoreboard players set #ttl wi.sys 6000',
       'execute if score @s wi.thorn matches 3 run scoreboard players set @s wi.deadline 6000','scoreboard players set @s wi.stolen 0',
       'execute if score @s wi.thorn matches 3 run scoreboard players set @s wi.raid 1','execute if score @s wi.thorn matches 3 if function wi:round/space run '+key,
       'execute if score @s wi.thorn matches 1 run '+msg('约定已发布，本段不限时。'),
       'execute if score @s wi.thorn matches 1 run '+note('阿基轻声说：「能帮我找一页病历吗？我想知道，那天住在医务室的人后来怎么样了。」'),
       'execute if score @s wi.thorn matches 2 unless entity @s[tag=wi.eclipseDrank] run '+msg('第二段已发布。对方须在两分钟内亲自喝完无声月蚀。'),
       'execute if score @s wi.thorn matches 2 if entity @s[tag=wi.eclipseDrank] run '+msg('对方已提前饮下无声月蚀，可调查墓碑。'),
       'execute if score @s wi.thorn matches 3 run '+msg('第三段已发布。限时五分钟，超时永久死亡。'),
       'execute if score @s wi.thorn matches 3 run '+note('最后的约定 · 五分钟内交回印章，否则永久死亡。','red'),'function wi:thorn/view')
    waiting='if score @s wi.thorn matches 2 if entity @s[tag=wi.oathActive,tag=!wi.eclipseDrank]'
    warn='两分钟内手持无声月蚀，按住右键喝完，否则永久死亡。'
    fn('thorn/view','execute '+waiting+' run return run '+note(warn,'red'),'execute if score @s wi.thorn matches 4 run return run '+note('离岛契约 · 不限时。在典狱长六格内使用碎印，亲手杀死他。我带你离开。'),
       'execute unless entity @s[tag=wi.oathActive] run return run '+note('约定已落定。'),
       'execute if score @s wi.stolen matches 1 run return run '+say(tx('回到阿基身边，手持信物右键或'),btn('【交给阿基】',347)))
    # Retire the old optional contract screen, including its decline action.
    drop('field/page0','dialog show @s wi:contract')
    files.pop('data/wi/dialog/contract.json')
    setf('aj/accept','function wi:thorn/turn')
    fn('thorn/turn',guard,'execute '+waiting+' run return run function wi:thorn/view','execute unless entity @s[tag=wi.oathActive] run return 0','execute if score @s wi.thorn matches 3 unless score #ttl wi.sys matches 1.. run return 0',
       'execute unless score @s wi.stolen matches 1 run return run function wi:thorn/view',
       stop('unless entity @s[tag=wi.practice] unless function wi:field/near0','请靠近阿基本人。'))
    # All player entry points share the same state-dependent actions.
    fn('thorn/panel',guard,
       'execute '+waiting+' run return run dialog show @s wi:oath_drink',
       'execute if score @s wi.risk matches 2 run return run dialog show @s wi:oath_hunt',
       'execute unless entity @s[tag=wi.oathActive] run return run dialog show @s wi:oath_wait',
       'execute if score @s wi.away matches 1 if score @s wi.thorn matches 3 run return run dialog show @s wi:oath_room',
       'execute if score @s wi.stolen matches 1 run return run dialog show @s wi:oath_return',
       'execute if score @s wi.thorn matches 3 run return run dialog show @s wi:oath_key',
       'execute if score @s wi.thorn matches 2 run return run dialog show @s wi:oath_tomb',
       'dialog show @s wi:oath_chart')
    for k in ('field/viewbond0','field/page0','missions/manage0'):
        pre(k,'execute if score @s wi.thorn matches 1..4 run return run function wi:thorn/panel')
    for name,title,body,actions in [
        ('chart','被遗忘的病人','用放大镜查看医务室书架旁的金光。',[]),
        ('drink','无声月蚀',warn,[]),
        ('tomb','没有名字的墓碑','去南部花田旁的林中，用放大镜查看无名墓。',[]),
        ('key','笼子的钥匙','五分钟内交回印章。背包满时也可在这里使用钥匙。',[('进入密室',349)]),
        ('room','屋檐下','用放大镜找到印章，带回阿基身边。',[('用钥匙返回',349)]),
        ('return','交回信物','靠近阿基后提交，或手持信物右键她。',[('交给阿基',347)]),
        ('wait','回音','信物已交回，等阿基再来找你。',[]),
        ('hunt','离岛契约','不限时。在典狱长六格内使用碎印。亲手击杀他，履行契约。',[])]:
        dialog('oath_'+name,'阿基 · '+title,[body],actions+[('当前进度',345),('日常详情',315)])
    pre('handoff/0','execute if entity @s[tag=wi.oathActive,scores={wi.stolen=1}] run return run function wi:thorn/turn')
    pre('missions/quit_task0','execute if score @s wi.risk matches 2 run return run '+note('契约已经生效。'))
    pre('field/viewdaily0','execute if score @s wi.daily0 matches 0 if score @s wi.thorn matches 2.. run return run '+note('阿基暂时没有别的日常。'))

    for i,(coord,icon,name,task,memory,reward) in enumerate([
      ('-31.8 125.8 -5.5','chart','被撕毁的诊疗记录','被遗忘的病人 · 用放大镜检查医务室书架旁。','受试者精神稳定，魔女化 100%。外观与常规检测无异常。已返回学生群体。请勿告知其他受试者。',potion),
      ('55.5 126.6 98.5','sheath','生锈的剑鞘','没有名字的墓碑 · 用放大镜调查南部花田旁林中的无名墓。','献给第一位毕业生。愿她的牺牲换来其余人的明天。愿她永远不知道，她保护的人最终也走上了相同的道路。',sword),
      ('25.5 157 -41.5','shackle','破损的拘束印章','笼子的钥匙 · 右键折返钥匙进密室，用放大镜查金光，再用钥匙返回。','印章下压着一页名单。你找到了自己的名字。上一行的「阿基维利」早已被红墨水划去。',seal)],1):
        cond=f'if score @s wi.thorn matches {i} if entity @s[tag=wi.oathActive] if score @s wi.stolen matches 0 positioned {coord}'
        if i==2:cond='if entity @s[tag=wi.eclipseDrank] '+cond
        pre('field/pulse',f'execute {cond} if entity @s[distance=..10] run wi_dot 16760112')
        pre('field/use',f'execute {cond} if entity @s[distance=..2.6] at @s run return run function wi:thorn/find{i}')
        proof='carrot_on_a_stick[custom_data~{wi_proof:'+str(80+i)+'}]'
        pre('click',f'execute if items entity @s weapon.mainhand {proof} run return run function wi:thorn/turn')
        post('aj/clear','clear @s '+proof)
        post('thorn/view',f'execute if score @s wi.thorn matches {i} run '+note(task))
        fn(f'thorn/find{i}',guard,'execute '+waiting+' run return run function wi:thorn/view',stop('unless function wi:round/space','背包已满，请空一格。'),
            f'give @s carrot_on_a_stick[unbreakable={{}},item_model="wi:{icon}",custom_data={{wi_proof:{80+i}}},custom_name={{text:"{name}",italic:false,color:"gold"}}]',
            'scoreboard players set @s wi.stolen 1',note(memory,'light_purple'),
            ['tellraw @a[tag=wi.dm] {"text":"秘密房间入侵警报！屋檐 28 157 -42","color":"red"}',note('快用钥匙返回！')] if i==3 else [],'function wi:thorn/view')
        for slot in ('container.*','weapon.offhand'):
            post('thorn/turn',f'execute if score @s wi.thorn matches {i} if items entity @s {slot} {proof} run return run function wi:thorn/done{i}')
        fn(f'thorn/done{i}','clear @s '+proof,'tag @s remove wi.oathActive','scoreboard players set #ttl wi.sys 0','scoreboard players set @s wi.deadline 0',
           'scoreboard players set @s wi.stolen 0',reward,'function wi:thorn/contract' if i==3 else note('阿基把纸页仔细折好。「谢谢你。这个，留在身边吧。」' if i==1 else '阿基收下剑鞘，递给你一把剑。'),msg(f'第{i}段已完成。').replace('tag=wi.clerk','tag=wi.n8'))
    post('thorn/turn',note('未找到对应的信物，请检查背包和副手。','red'))
    pre('field/pulse','execute if score @s wi.thorn matches 2 if entity @s[tag=wi.eclipseDrank] positioned 55 126 98 if entity @s[distance=..16] if block ~ ~ ~ air if block ~ ~-1 ~ moss_block run setblock ~ ~ ~ mossy_stone_brick_wall')
    fn('thorn/contract','clear @s carrot_on_a_stick[custom_data~{wi_proof:31}]','scoreboard players set @s wi.raid 0','scoreboard players set @s wi.thorn 4',note('你收下了碎印。等待阿基的最后一句话。'),
       'execute if entity @s[tag=wi.watchFound,scores={wi.pick=8}] run '+note('怀表突然走动。身穿囚服的阿基站在审判庭中央，手里握着沾满鲜血的仪礼剑，脚边是破碎的印章。她望向你。「这一次，终于轮到你替我做了。」滴答声戛然而止。','light_purple'))
    fn('thorn/sign',publish,'execute unless score #thorn wi.sys = @s wi.seat run return 0','scoreboard players set @s wi.risk 2','scoreboard players set @s wi.task0 1',msg('契约已生效，不限时。'),'function wi:thorn/view')
    pre('thorn/view','execute if score @s wi.thorn matches 4 unless score @s wi.risk matches 2 run return run '+note('等待阿基的消息。'))
    post('thorn/view','execute if score @s wi.thorn matches 3 run '+say(btn('【使用折返钥匙】',349)))
    pre('thorn/view','execute if score @s wi.thorn matches 3 if score @s wi.away matches 1 if score @s wi.stolen matches 1 run '+say(btn('【用钥匙返回】',349)))
    setf('aj/key',get('aj/key').replace('wi.bond0 matches 1','wi.thorn matches 3').replace('execute unless items entity @s weapon.mainhand','execute unless score @s wi matches 349 unless items entity @s weapon.mainhand'))
    drop('aj/key','if score @s wi matches 349 run return 0')
    pre('aj/key','execute unless entity @s[tag=wi.oathActive] run return 0')
    drop('aj/key','field/near0')
    setf('aj/steal','function wi:thorn/view')
    setf('event/eclipse',get('event/eclipse').replace('wi.risk matches 2','wi.thorn matches 1..4'))
    post('event/eclipse','tag @s add wi.eclipseDrank')
    pre('event/eclipse','execute if score @s wi.thorn matches 2 if score @s wi.deadline matches 1.. unless score #ttl wi.sys matches 1.. run return run function wi:thorn/timer')
    post('event/eclipse','execute if score @s wi.thorn matches 2 if entity @s[tag=wi.oathActive] run function wi:thorn/sipped')
    fn('thorn/sipped','scoreboard players set #ttl wi.sys 0','scoreboard players set @s wi.deadline 0',
       note('药效已经生效。接下来的调查不限时。'),'function wi:thorn/view')
    drop('aj/tick','run function wi:aj/cancel')
    post('aj/tick','execute if score #ttl wi.sys matches 1.. run scoreboard players remove #ttl wi.sys 1','execute as @a[tag=wi.player,tag=!wi.out,scores={wi.thorn=2..3,wi.deadline=1..}] at @s run function wi:thorn/timer')
    fn('thorn/timer','scoreboard players operation @s wi.deadline = #ttl wi.sys','execute if score @s wi.deadline matches 1.. run return 0','execute if score @s wi.thorn matches 2 run '+note('两分钟已过。你没有喝下无声月蚀。','red'),'execute if score @s wi.thorn matches 3 run '+note('五分钟已过。约定收走了你的生命。','red'),'tag @s remove wi.oathActive','scoreboard players set @s wi.thorn 5','scoreboard players set @s wi.raid 0','tag @s add wi.expired','kill @s')
    post('aj/break_seal','effect give @s glowing infinite 0 true','scoreboard players set #shatter wi.sys 1','scoreboard players set #pause wi.sys 1','scoreboard players set #phase wi.sys 1','scoreboard players set #sealed wi.sys 0','function wi:hall/open_rooms','tellraw @a {"text":"钟声停了。典狱长倒下之时，契约将迎来终章。","color":"red"}')
    for k in 'tick night dawn enter_night nightfall final clock backup auto meet endmeet call curfew sleep seal resume'.split():
        if path('warden/'+k) in files:pre('warden/'+k,'execute if score #shatter wi.sys matches 1 run return 0')
    setf('event/fall_of_warden',get('event/fall_of_warden').replace('if score #aj wi.sys matches 1 ','if score @s wi.thorn matches 4 '))
    fn('thorn/fallen','scoreboard players set #collapse wi.sys 1')
    pre('tick','execute if score #collapse wi.sys matches 1 run function wi:thorn/end')
    fn('thorn/end','scoreboard players set #collapse wi.sys 0','execute unless score #shatter wi.sys matches 1 run return 0','scoreboard players set #shatter wi.sys 0','scoreboard players set #phase wi.sys 4','scoreboard players set #pause wi.sys 1','scoreboard players set #autoplay wi.sys 0','function wi:final/freeze','function wi:warden/endgather','dialog clear @a',get('ending/yes3')[get('ending/yes3').index('tellraw @a '):])
    # Secret route. The order is latched once, when the ninth flower is counted.
    reset=['lateFlowers','reverse','betrayed','insured','alibi','mag','seedUsed','kitGun','kitSeed','pistolCd','readCd','lieCd']
    post('aj/reset',[f'scoreboard players set #{k} wi.sys 0' for k in reset])
    pre('init','tag @s remove wi.lastAgent','clear @s *[custom_data~{wi_secret:1}]','clear @s *[custom_data~{wi_secret:2}]')
    clerk='@a[tag=wi.n8,tag=wi.staff,tag=!wi.bot,tag=!wi.out,tag=!wi.fallen,gamemode=!spectator,scores={wi.seat=8},nbt=!{Health:0.0f}]'
    post('aj/scan','execute if score #aj wi.sys matches 2 unless score #oldaj wi.sys matches 2 if score #thorn wi.sys matches 1..7 run scoreboard players set #lateFlowers wi.sys 1',
        'execute if score #started wi.sys matches 1 if score #phase wi.sys matches 1..2 if score #aj wi.sys matches 2 unless score #ajDead wi.sys matches 1 unless score #lostNpc8 wi.sys matches 1 as '+clerk+' unless entity @s[tag=wi.exchange] run function wi:mask/kit')
    post('aj/status','execute if score #aj wi.sys matches 2 run tag @s add wi.op_secretMenu')
    fn('mask/kit','execute unless score #kitGun wi.sys matches 1 if function wi:round/space run function wi:mask/gun',
       'execute unless score #kitSeed wi.sys matches 1 if function wi:round/space run function wi:mask/seed')
    for slot,key,model,name,hint in [(1,'Gun','wi:naeka','秘书的袖珍手枪','右键射击 · 潜行查弹 · 仅六发'),(2,'Seed','minecraft:wither_rose','第十朵花','对准六格内学生右键 · 令其魔女化 · 一次')]:
        fn('mask/'+key.lower(),f'give @s carrot_on_a_stick[unbreakable={{}},item_model="{model}",custom_data={{wi_secret:{slot}}},custom_name={{text:"{name}",italic:false,color:"light_purple"}},lore=[{{text:"{hint}",italic:false,color:"gray"}}]]',
           'scoreboard players set #kit'+key+' wi.sys 1',
           'scoreboard players set #mag wi.sys 6' if slot==1 else note('羽毛笔 → 记忆之花，查看私密能力。','light_purple'))
    fn('mask/shot','execute at @s run playsound minecraft:entity.firework_rocket.blast player @a ~ ~ ~ 1 0.6')
    post('quest/use','execute if items entity @s weapon.mainhand *[custom_data~{wi_secret:1}] run tag @s add wi.op_secret',
         'execute if items entity @s weapon.mainhand *[custom_data~{wi_secret:2}] run tag @s add wi.op_secret')
    post('aj/tick',[f'execute if score #{k} wi.sys matches 1.. run scoreboard players remove #{k} wi.sys 1' for k in ('readCd','lieCd','pistolCd')])
    # Reserve the collapse before the vanilla advancement awards immediate departure.
    live='unless score #ajDead wi.sys matches 1 unless score #lostNpc8 wi.sys matches 1 if entity '+clerk
    pre('aj/escape','execute if score #shatter wi.sys matches 1 if score #thorn wi.sys = @s wi.seat if score #reverse wi.sys matches 1 run return 0',
        'execute if score #shatter wi.sys matches 1 if score #thorn wi.sys = @s wi.seat if score #lateFlowers wi.sys matches 1 '+live+' run return run scoreboard players set #betrayed wi.sys 1')
    pre('thorn/end','execute if score #shatter wi.sys matches 1 if score #reverse wi.sys matches 1 run return run function wi:mask/end12',
        'execute if score #shatter wi.sys matches 1 if score #betrayed wi.sys matches 1 run return run function wi:mask/end11')
    for num,title,line,story in [
       (11,'最后的助手','离岛许可只有一张。新任典狱长，请接过钥匙。','阿基把碎印按进你的掌心。船上只有她一个人。你想起医务室那页病历，背面是你的任命书。'),
       (12,'无人继任','仪礼剑落下。钥匙掉在地上，没有人去捡。','阿基最后一次合上怀表。你斩断了缠在手腕上的红线，把那封任命书撕成两半。广播问了三遍，还有谁愿意留下。整座岛都没有人回答。')]:
        fn(f'mask/end{num}','scoreboard players set #betrayed wi.sys 0','scoreboard players set #collapse wi.sys 0','scoreboard players set #shatter wi.sys 0',
           'scoreboard players set #phase wi.sys 4','scoreboard players set #pause wi.sys 1','scoreboard players set #autoplay wi.sys 0',
           f'scoreboard players set #ending wi.sys {num}','scoreboard players set #credits wi.sys 200',
           'execute as @a[tag=wi.player] if score @s wi.seat = #thorn wi.sys run function wi:mask/settle',
           'execute as '+clerk+' run function wi:aj/depart' if num==11 else 'execute as @a[tag=wi.lastAgent] run function wi:mask/free',
           'function wi:final/freeze','function wi:warden/endgather','dialog clear @a',
           'title @a times 10 120 30','title @a title '+js(tx(f'END {num} · {title}','light_purple')),
           'title @a subtitle '+js(tx(line,'gold')),'tellraw @a '+js(tx(story,'white')),
           'execute as @a[tag=wi.player,tag=!wi.bot] run function wi:final/deliver')
        pre('final/private',f'execute if score #ending wi.sys matches {num} run return run '+note(f'END {num} · {title}  '+story,'light_purple'))
    fn('mask/settle','tag @s add wi.lastAgent','scoreboard players set @s wi.task0 3','scoreboard players set @s wi.risk 3','scoreboard players operation #quest0 wi.sys = #round wi.sys')
    fn('mask/free','scoreboard players set @s wi.escaped 1','tag @s add wi.out','tag @s add wi.departed','tag @s add wi.fallen','tag @s remove wi.actor','gamemode spectator @s')
thorn()
