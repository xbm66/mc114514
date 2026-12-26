# Multiplayer playtest integration. Apply after all module route decorators.
def playtest_fixes():
    import re,json
    def path(k):return 'data/wi/function/'+k+'.mcfunction'
    def get(k):return files[path(k)]
    def write(k,s):files[path(k)]=s.strip()+'\n'
    def pre(k,s):write(k,s+'\n'+get(k))
    def post(k,s):write(k,get(k)+'\n'+s)
    def replace(k,a,b):
        assert a in get(k),(k,a)
        write(k,get(k).replace(a,b))
    pre('load','gamerule minecraft:show_death_messages false\ngamerule minecraft:show_advancement_messages false\n'+'\n'.join('scoreboard objectives add wi.'+v+' dummy' for v in ('aboard','pulse','giftcd','liftpass','proxy','lease')))
    pre('spell/3','execute if score @s wi.mode matches 5 if score @s wi.witch matches 0 run return run function wi:suggest\nexecute if score @s wi.mode matches 6 if score @s wi.witch matches 1 run return run function wi:suggest')
    fn('suggest',[f'execute if score @s wi.witch matches {w} run effect give @s {e} {t} 0 true' for w,t in enumerate((5,10)) for e in ('strength','regeneration','resistance')], 'scoreboard players set @s wi.hit 1')
    post('carry','execute unless entity @s[tag=wi.held] run effect give @s slow_falling 3 0 true')
    echoes=('破咒的刃，正指向你。','钟走回原点，你却没能回来。','你还没开口，她已经说了「是」。','血管里的潮汐也听你号令。','你一眨眼，所有目光都熄灭了。','镜子里的人，先你一步笑了。','你忘了自己原来的声音。','这一次，残影也看见了你。','你呼出的气里飘着灰烬。','只是轻轻一握，铁就碎了。','脚下的影子没能跟上来。','整座岛在你的瞳孔里转动。','伤口合拢，痛却转到了别处。')
    replace('awaken','title @s title','\n'.join(f'execute if score @s wi.pick matches {i} run title @s subtitle '+json.dumps(dict(text=t,color="light_purple"),ensure_ascii=False) for i,t in enumerate(echoes,1))+'\ntitle @s title')
    # During cooldown keep a trickle of mana even at high casting frequency.
    for k in list(files):
        if k.endswith('.mcfunction') and 'run scoreboard players set @s wi.regen 0' in files[k]:
            files[k]=files[k].replace('execute if score @s wi.recover matches 1.. run scoreboard players set @s wi.regen 0',"""execute if score @s wi.recover matches 1.. run scoreboard players set @s wi.regen 0
execute unless score @s wi.vision matches 1.. run scoreboard players add @s wi.pulse 1
execute if score @s wi.recover matches 1.. unless score @s wi.vision matches 1.. if score @s wi.pulse matches 3.. unless score @s wi.fatigue matches 1.. run scoreboard players set @s wi.regen 1
execute if score @s wi.recover matches 1.. unless score @s wi.vision matches 1.. if score @s wi.pulse matches 6.. run scoreboard players set @s wi.regen 1
execute if score @s wi.regen matches 1.. run scoreboard players set @s wi.pulse 0""")
    pre('hud','execute if score @s wi.aboard matches 1.. run return 0')
    pre('load','scoreboard objectives add wi.leftDock minecraft.custom:minecraft.leave_game')
    pre('init','tag @s remove wi.departed\nscoreboard players set @s wi.aboard 0')
    for route in ('duo/sail','duo/ride1','duo/ride2','aj/escape','aj/depart'):
        replace(route,'tag @s add wi.out','tag @s add wi.out\ntag @s add wi.departed\ntag @s remove wi.watch\nscoreboard players set @s wi.aboard 0')
    replace('warden/endseat','@s[tag=wi.fallen] run gamemode adventure','@s[tag=wi.fallen,tag=!wi.departed] run gamemode adventure')
    pre('tick','execute if score #started wi.sys matches 1 as @a[tag=wi.out,tag=wi.departed,gamemode=!spectator] run gamemode spectator @s')
    write('warden/final',get('warden/final').split('tellraw @a ')[0]+'dialog clear @a\nscoreboard players set #autoplay wi.sys 20')
    fn('final/autoplay',get('warden/backup')[get('warden/backup').index('function wi:final/audit'):])
    post('tick',"""execute unless score #phase wi.sys matches 4 run scoreboard players set #autoplay wi.sys 0
execute if score #autoplay wi.sys matches 1 unless score #ending wi.sys matches 1.. run function wi:final/autoplay
execute if score #autoplay wi.sys matches 1.. run scoreboard players remove #autoplay wi.sys 1
execute as @a[scores={wi.giftcd=1..}] run scoreboard players remove @s wi.giftcd 1""")
    for j in range(4):
        for k in (f'quest/offerbond{j}',f'quest/issue{j}'):
            write(k,re.sub(r'run return run tellraw @s .*','run return 0',get(k)))
        fn(f'handoff/{j}',f'execute if score @s wi.bond{j} matches 1 run return run function wi:field/bond{j}',
           f'execute if score @s wi.task{j} matches 1 if score @s wi.find{j} matches 1 run return run function wi:field/submit{j}',f'function wi:field/page{j}')
    post('aj/invite','dialog show @s wi:contract')
    write('aj/steal',get('aj/steal').rsplit('tellraw @s',1)[0]+"""function wi:aj/back
scoreboard players set @s wi.bond0 2
function wi:quest/endbond0
title @s actionbar {"text":"已取得碎印 · 已返回安全处","color":"gold"}""")

    # Hand in the active daily before opening a conversation.
    for j in range(4):
        for k in (f'missions/start_task{j}',f'missions/start_bond{j}',f'quest/offerday{j}'):
            write(k,re.sub(r'run return run tellraw @s .*','run return 0',get(k)))
            write(k,re.sub(r'(?:^|(?<=run ))tellraw @s .*$', 'title @s actionbar {"text":"新任务已记入 J 任务栏","color":"gold"}',get(k),flags=re.M))
        for n in range(1,8):
            k=f'quest/do{n}_{j}'
            replace(k,'tag @s remove wi.clerk','tag @s remove wi.clerk\nexecute unless score @s wi matches 320 run return 0')
        pre(f'handoff/{j}' ,f'execute if score @s wi.daily{j} matches 1 run return run function wi:field/daily{j}')
        if j==3:
            pre("handoff/3","execute if score @s wi.pantry matches 1..2 if score @s wi.bond3 matches 1 run return run function wi:field/bond3")
        for k in (f'field/directions{j}',):
            if path(k) in files:
                write(k,re.sub(r'tellraw @s ', 'title @s actionbar ',get(k)))
        book='staff/book'+str(j+8)
        page='data/wi/dialog/quest_1_'+str(j)+'.json'
        info=json.loads(files[page])['body']
        for n in range(1,8):
            d=f'data/wi/dialog/quest_{n}_{j}.json'
            raw=json.loads(files[d])
            raw['body']=[dict(type='minecraft:plain_message',contents=tx('选中学生后办理。条件未满足时只提示操作者。'))]
            files[d]=js(raw)
        insert=[dict(text=x['contents']['text'],color="black") for x in info if 'contents' in x and 'text' in x['contents']]
        s=get(book)
        pos=s.index(',"pages":[')+9
        pages,end=json.JSONDecoder().raw_decode(s[pos:])
        write(book,s[:pos]+js(pages+insert)+s[pos+end:])
    fn('loot/n9','give @s paper[custom_name={text:"雪莉的笔记 · 东侧热气球",italic:false,color:"gold"},lore=[{text:"沿东边的路走到尽头，留意升空的时机。"}]]')
    fn('loot/n10','give @s paper[custom_name={text:"溯源的底片 · 直升机",italic:false,color:"gold"},lore=[{text:"岛上的停机坪，或许还有机会等到救援。"}]]')
    fn('loot/n11','execute unless score #ship wi.sys matches 1.. run give @s carrot_on_a_stick[item_model="minecraft:stone_button",custom_data={wi_launch:1b},custom_name={text:"船舱按钮 · 持有时右键安装",italic:false,color:"gold"}]')
    fn('loot/install','execute unless entity @s[tag=wi.player,tag=!wi.out,gamemode=!spectator] run return 0','execute unless score #phase wi.sys matches 1..2 run return 0','execute if score #ship wi.sys matches 1.. run return 0','execute unless items entity @s weapon.mainhand *[custom_data~{wi_launch:1b}] run return 0','clear @s *[custom_data~{wi_launch:1b}] 1',get('duo/install')[get('duo/install').index('execute in minecraft:overworld store success'):])
    # Give directly to the closest eligible student. No token or shop inventory.
    goods=[('两块饼干','cookie 2'),('苹果','apple'),('夜视药水','potion[potion_contents={custom_effects:[{id:"minecraft:night_vision",duration:900}]}]'),('单筒镜','spyglass')]
    dialog('gifts','随身小物',['送给五格内距离最近的学生。每分钟一次。'],[(name,911+i) for i,(name,_) in enumerate(goods)])
    nearby='@a[tag=wi.player,tag=!wi.out,tag=!wi.bot,gamemode=!spectator,distance=..5,sort=nearest,limit=1]'
    fn('gift/menu','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0','execute unless score #phase wi.sys matches 1..2 run return 0','execute if score @s wi matches 910 run return run dialog show @s wi:gifts',
       stop('if score @s wi.giftcd matches 1..','稍后再赠送。'),stop('unless entity '+nearby,'五格内没有学生。'),
       [f'execute if score @s wi matches {911+i} run give {nearby} {item}' for i,(_,item) in enumerate(goods)],'scoreboard players set @s wi.giftcd 1200','tellraw @s ["已送给 ",{"selector":"'+nearby+'"}]')
    pre("click","execute if items entity @s weapon.mainhand *[custom_data~{wi_launch:1b}] run scoreboard players set @s wi.use 0\nexecute if items entity @s weapon.mainhand *[custom_data~{wi_launch:1b}] run return run function wi:loot/install")
    post('tick','scoreboard players remove @a[tag=wi.staff,scores={wi.wait=1..}] wi.wait 1')
    post('tick','execute as @a[scores={wi.lease=1..}] run scoreboard players remove @s wi.lease 1')
    pre('route',"""execute if entity @s[tag=wi.staff,tag=!wi.dm,tag=!wi.out] if score @s wi matches 51 run return run function wi:swap/yes
execute if entity @s[tag=wi.staff] if score @s wi matches 52 run return run function wi:swap/no
execute if entity @s[tag=wi.staff,scores={wi.proxy=-1,wi.lease=1..,wi=300..335}] run return 0
execute if entity @s[tag=wi.player,tag=!wi.out,tag=!wi.blocked,gamemode=!spectator,scores={wi.proxy=8..11,wi.lease=1..,wi=300..335}] run return run function wi:swap/panel""")
    replace('spell/6','unless entity @a[tag=wi.target,tag=wi.bot]','unless entity @a[tag=wi.target,tag=wi.bot] unless entity @a[tag=wi.target,tag=wi.staff,tag=!wi.dm,tag=!wi.out]')
    pre('spell/6','execute if score @s wi.lease matches 1.. run return 0')
    replace('spell/6','execute if score @s wi.witch matches 1 run return run function wi:swap/take',"""execute if entity @a[tag=wi.target,scores={wi.lease=1..}] run return 0
execute if score @s wi.witch matches 1 if entity @a[tag=wi.target,tag=wi.staff,tag=!wi.dm] run return run function wi:swap/staff
execute if score @s wi.witch matches 1 run return run function wi:swap/take""")
    pre('swap/start','execute if entity @a[tag=wi.target,tag=wi.staff,tag=!wi.dm] run return run function wi:swap/staff')
    fn('swap/staff','execute if score @s wi.lease matches 1.. run return 0','execute if entity @a[tag=wi.target,scores={wi.lease=1..}] run return 0','execute if score @s wi.witch matches 1 run scoreboard players set @s wi.hit 1','execute if score @s wi.witch matches 0 run function wi:swap/charge','tag @s add wi.op_mirror')
    fn('swap/charge','scoreboard players set @s wi.paid 30','function wi:pay/6')
    fn('swap/panel','execute unless score #phase wi.sys matches 1..2 run return 0',[f'execute if score @s wi.proxy matches {i} run function wi:swap/panel{i}' for i in range(8,12)])
    for i in range(8,12):
        j=i-8
        fn(f'swap/panel{i}',f'tag @s add wi.n{i}',f'execute if score @s wi matches 300 run dialog show @s wi:proxy{j}',f'execute if score @s wi matches 328 run dialog show @s wi:proxy{j}',
           [f'execute if score @s wi matches {300+n} run function wi:quest/select{n}' for n in range(1,8)],
           [f'execute if score @s wi matches {c} if score @s wi.desk matches {j+1} run function wi:quest/check{j}' for c in (320,321,322,326,334,335)],f'tag @s remove wi.n{i}')
        dialog(f'proxy{j}','任务控制台',['选择学生编号。'],[(f'学生 {n:02}',300+n) for n in range(1,8)])
    for k in list(files):
        if k.startswith('data/wi/') and k.endswith(('.json','.mcfunction')):
            files[k]=files[k].replace('进舱即可撤离','进舱停留30秒撤离').replace('进舱撤离','进舱停留30秒撤离').replace('短抛','高抛')
    pre('quest/home','execute if entity @s[scores={wi.proxy=-1,wi.lease=1..}] run return 0')
    pre('quest/use','execute if entity @s[scores={wi.proxy=-1,wi.lease=1..}] run return run scoreboard players set @s wi.use 0')
    # A student's direct handoff should not be masked by a second, unrelated job.
    for j in range(4):
        pre(f'handoff/{j}',f'execute if score @s wi.task{j} matches 1 if score @s wi.find{j} matches 1 run return run function wi:field/submit{j}')
    pre('handoff/0','execute if score @s wi.bond0 matches 1 if items entity @s container.* *[custom_data~{wi_proof:33}] run return run function wi:field/bond0')
    replace('field/directions3','点「当前进度」查看剩余坐标。','在任务栏查看进度。')
    replace('field/directions3','function wi:cake/list','')
    pre('handoff/3','execute if score @s wi.pantry matches 1..2 if score @s wi.bond3 matches 1 run return run function wi:field/bond3')
    for page,desc in {
        'm3_0':'短令控制目标。自我暗示使自己获得抗性、力量和恢复 5 秒。',
        'm3_1':'自我暗示延长到 10 秒。自定义喊话仅发言。',
        'm5_0':'锁定目标视线，同时定身 2 秒。',
        'm5_1':'持续锁定视线并定身，同时造成伤害。',
        'm6_0':'同意后互换 3 分钟。对工作人员只换外貌，不转移道具与守则。',
        'm6_1':'对工作人员互换外貌并接管任务台 3 分钟。按 J 进入调查簿。',
        'm10_0':'举起后再右键抛高。不抛出则 4 秒后安全放下。'
    }.items():
        k='data/wi/dialog/'+page+'.json'
        d=json.loads(files[k]);d['body'][0]['contents']['text']=desc;files[k]=js(d)
    # Relics use only the paid, personal vision scan and the wand interaction.
    relics=[
        ('watchFound','timepiece','阿基的旧怀表','-2.6 126.1 -20.5','一阵逆行的滴答声。','阿基把第九朵花夹进表盖。毕业名单被合上了。','有人在玻璃上刻下遗言：在一切发生之前，亲手结束她的生命。'),
        ('bookmark','catmark','雪莉的猫耳书签','-3.5 137.8 -64.5','有一页书在自己翻动。','雪莉在借阅卡上写了两个人的名字，后来又擦掉一个。','纸背还留着「溯源」的笔痕。那本书她一直没催还。'),
        ('film','negfilm','溯源的半格底片','12.5 141.8 -8.5','暗处闪过一道白光。','溯源剪掉了合照最左边的半格。','对着光，你看见她把那半格悄悄收进了贴身口袋。'),
        ('spoon','sugarspoon','小白米的糖匙','84.5 126.8 101.5','风里有一股焦糖味。','小白米数了七遍盘子，最后还是多摆了一副。','她说，万一明天还有人回来，总得有一口热的。'),
        ('roster','redseal','典狱长的旧印章','26.5 125.8 85.5','落叶底下，露出一圈褪色的朱印。','典狱长练习盖了整晚的「准予毕业」。','到清晨，桌上多了一张被她揉皱又展平的空白许可。')]
    for key in ['field/pulse','field/use','vision/detect']:
        write(key,'\n'.join(l for l in get(key).splitlines() if 'wi.watchFound' not in l and 'wi:field/watch' not in l))
    for i,(tag,model,name,pos,hint,a,b) in enumerate(relics,4):
        cond=f'execute unless entity @s[tag=wi.{tag}] positioned {pos} if entity @s[distance=..'
        replace('vision/detect','scoreboard players set @s wi.nearby 0\n','scoreboard players set @s wi.nearby 0\n'+cond+f'7] run return run scoreboard players set @s wi.nearby {i}\n')
        prefix=f'execute if score @s wi.nearby matches {i} '
        replace('vision/scan','function wi:vision/detect\n','function wi:vision/detect\n'+prefix+'positioned '+pos+' run particle minecraft:dust{color:[0.03f,0.015f,0.05f],scale:0.64f} ~ ~ ~ 0.04 0.06 0.04 0 5 force @s\n'+prefix+'unless score @s wi.nearby = @s wi.lastnear run '+note('幻视 · '+hint+'靠近黑点，持杖右键。','aqua')+'\n')
        replace('vision/read','function wi:aim',cond+f'2.5] at @s run return run function wi:vision/relic{i}\nfunction wi:aim')
        if i!=4:post('init','tag @s remove wi.'+tag)
        proof='wi_proof:15' if i==4 else 'wi_relic:'+str(i)
        fn(f'vision/relic{i}',
           [f'execute positioned {pos} if entity @s[distance={k/10}..] at @s anchored eyes facing {pos} positioned ^ ^ ^{k/10} unless block ~ ~ ~ #wi:transparent run return run '+note('残影被挡住了，绕到另一侧试试。') for k in range(2,26,2)],
           'function wi:field/space','execute unless score @s wi.space matches 1 run return run '+note('请先空出一个背包格。'),
           f'give @s flint[item_model="wi:{model}",custom_data={{{proof}}},custom_name='+js(tx(name,'light_purple'))+',lore='+js([tx(x,'gray') for x in [a,b]])+']',
           'tag @s add wi.'+tag,note(name+' · '+a+b,'light_purple'),['function wi:hook/watch'] if i==4 else [])
    write('field/watch','return 0')
    # A watch that finishes awakening shouldn't cast the new spell on the same click.
    replace('cast','execute if score @s wi.pick matches 8 if score @s wi.witch matches 0 run function wi:vision/use','execute if score @s wi.pick matches 8 if score @s wi.witch matches 0 run return run function wi:vision/click')
    fn('vision/click','function wi:vision/use','function wi:cleanup')
    post('hall/start','function wi:omen/roll')
    fn('omen/roll','execute store result score #omen wi.sys run random value 1..100',
       'execute if score #omen wi.sys matches 1 run function wi:omen/select')
    fn('omen/select','execute as @a[tag=wi.player,tag=!wi.bot,tag=!wi.out,gamemode=!spectator,scores={wi.seat=1..7,wi.witch=0},sort=random,limit=1] at @s run function wi:omen/awaken')
    fn('omen/awaken','tag @s add wi.veiled','function wi:awaken',
       'give @s minecraft:stone_sword[item_model="wi:nightknife",unbreakable={},custom_name={text:"折柄小刀",italic:false},custom_data={wi_knife:1b}]',
       'tellraw @s {"text":"藏好你的身份。没有人能看见这道裂痕。","color":"gray"}',
       note('入狱的瞬间，未知的冲击撕裂了你的精神。你已是魔女。探查无法识别你，每日猎杀规则仍然有效。','light_purple'))
    # Staff reads a masked copy, actual counters still drive daily rules.
    for stat in ['rot','witch','kills']:
        pre('load','scoreboard objectives add wi.pub'+stat+' dummy')
    for key in ['dm']+['warden/file'+str(i) for i in range(1,8)]:
        for stat in ['rot','witch','kills']:
            write(key,get(key).replace('"objective":"wi.'+stat+'"','"objective":"wi.pub'+stat+'"'))
            pre(key,f'execute as @a[tag=wi.player,tag=!wi.veiled] run scoreboard players operation @s wi.pub{stat} = @s wi.{stat}\nscoreboard players set @a[tag=wi.player,tag=wi.veiled] wi.pub{stat} 0')
    for key in ['memDone','mem8','mem9','mem10','mem11']:
        pre('load',f'scoreboard objectives add wi.{key} dummy')
        pre('init',f'scoreboard players set @s wi.{key} 0')
    pre('memory/write','execute if score @s wi.memDone matches 1 run return run function wi:memory/recorded')
    fn('memory/recorded','scoreboard players set @s wi.memDone 0','scoreboard players set @s wi.why 0')
    # A watching chair retains the task console, but other spectators stay locked out.
    replace('quest/menu','execute if entity @s[tag=wi.dm,tag=wi.watch] run return run function wi:warden/home',
        'execute if entity @s[tag=wi.dm,tag=wi.watch,tag=!wi.out,scores={wi.seat=12}] unless score @s wi matches 301..332 run return run function wi:warden/home')
    replace('quest/menu','execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0',
        'execute unless entity @s[tag=wi.staff,tag=!wi.out,gamemode=!spectator] unless entity @s[tag=wi.staff,tag=wi.dm,tag=wi.watch,tag=!wi.out,scores={wi.seat=12}] run return 0')
    replace('quest/menu','execute if score @s wi matches 329 ',
        'execute if entity @s[tag=wi.dm] if score @s wi matches 328 run return run dialog show @s wi:quest_home\nexecute if score @s wi matches 329 ')
    for k in ('list','shared','reissue'):
        post('quest/'+k,'execute if entity @s[tag=wi.dm] run tellraw @s {"text":"‹ 返回参与者名单","color":"gold","click_event":{"action":"run_command","command":"/trigger wi set 401"}}')
    # Below the basement and ice cave. Use the permanent elimination path, not fall damage.
    files['data/wi/predicate/sea_drop.json']=json.dumps(dict(condition='minecraft:location_check',predicate=dict(position=dict(y=dict(max=106)))))
    pre('init','tag @s remove wi.sea')
    fn('sea/check','execute unless dimension minecraft:overworld run return 0',
       'execute if score @s wi.escaped matches 1 run return 0',
       'execute unless predicate wi:sea_drop run return 0',
       'execute if block ~ ~ ~ minecraft:water run return run function wi:sea/fall',
       'execute if entity @s[y=-64,dy=163] run function wi:sea/fall')
    fn('sea/fall','execute if entity @s[tag=wi.exchange] run function wi:swap/end','tag @s add wi.sea','function wi:hunted')
    replace('hunted','gamemode spectator @s','gamemode spectator @s\nexecute if entity @s[tag=wi.sea] run return run tellraw @s {"text":"跳海撤离 · 海水吞没了你。你已死亡，本局进入观战。","color":"gray"}')
    pre('final/private','execute if entity @s[tag=wi.sea] run return run tellraw @s {"text":"个人结局 · 跳海撤离（死亡）","color":"gray"}')
    post('tick','execute if score #hall wi.sys matches 1 if score #started wi.sys matches 1 if score #phase wi.sys matches 1..2 as @a[tag=wi.actor,tag=!wi.out,tag=!wi.dm,gamemode=adventure] at @s run function wi:sea/check')
    # Keep feedback visible for unavailable seats and actions that return immediately.
    for seat in range(1,8):
        key=f'warden/person{seat}'
        script=get(key).splitlines()
        guard=next(l for l in script if '该编号离线' in l)
        script.insert(script.index(guard),guard.split(' run return')[0]+' run dialog clear @s')
        for op in range(412,416):
            clear=f'execute if score @s wi matches {op} run dialog clear @s'
            script.remove(clear)
            script.insert(next(i for i,l in enumerate(script) if f'matches {op} run return' in l),clear)
        write(key,'\n'.join(script))
    pre('quest/menu','execute if entity @s[tag=wi.dm,tag=!wi.out,scores={wi.seat=12,wi=399}] run return run function wi:warden/home')
    exec(compile(open('round2.py',encoding='utf-8-sig').read(),'round2.py','exec'),globals())
    feedback(get,write,pre,post,replace)
    signs=[]
    for i in range(1,8):
        z=-8*i-5
        text=js(dict(front_text=dict(messages=["",dict(text=f"0{i} 号牢房",bold=True), "",""],color="yellow",has_glowing_text=True),is_waxed=True))
        signs.append(f'execute in minecraft:overworld positioned -30 110 {z} if loaded ~ ~ ~ if block ~ ~ ~ air if block ~-1 ~ ~ spruce_shelf run setblock ~ ~ ~ dark_oak_wall_sign[facing=east]'+text)
    fn('hall/plates',signs)
    pre('second','function wi:hall/plates')
    for j,xyz in enumerate([(-62,117,-94),(-57,116,-96),(-41,109,-141),(-36,108,-143)]):
        test=dict(condition='minecraft:location_check',predicate=dict(position={k:dict(min=v,max=v+.99) for k,v in zip('xyz',xyz)},block=dict(blocks=['minecraft:stone_button'])))
        put(f'data/wi/advancement/lift{j}.json',dict(criteria=dict(push=dict(trigger='minecraft:default_block_use',conditions=dict(location=[test]))),rewards=dict(function=f'wi:lift/push{j}')))
        fn(f'lift/push{j}',f'advancement revoke @s only wi:lift{j}',f'scoreboard players set @s wi.liftpass {400 if j<2 else 1400}')
    pre('tick','scoreboard players remove @a[scores={wi.liftpass=1..}] wi.liftpass 1\nscoreboard players set @a[scores={wi.liftpass=1000}] wi.liftpass 0')
    for j,(src,target,score) in enumerate([('-62 117 -94','-41 108 -140','1..400'),('-41 108 -140','-36 108 -140','1..400'),('-41 109 -141','-55 116 -92','1001..1400'),('-55 116 -92','-62 116 -92','1001..1400')]):
        fn(f'lift/step{j}',f'execute positioned {src} as @a[distance=..9,gamemode=!spectator,scores={{wi.liftpass={score}}}] run function wi:lift/ride{j}')
        fn(f'lift/ride{j}',f'tp @s {target}','scoreboard players set @s wi.liftpass 0' if j%2 else '')
playtest_fixes()
