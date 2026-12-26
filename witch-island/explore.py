"""Story-only exploration. Executed after quests.py creates the task definitions."""
# Block positions in the original island, one per host. Keep QA in sync.
sites=[
    (-15,-36,'秘书','封蜡旧约','红毯南端','seal','核对七人署名，询问她还记得谁。'),
    (15,-45,'档案员','档案残片4·查阅记录','黑石地砖','leaf','请对方说明散页出处和缺口，再核对页码。'),
    (16,-25,'摄影师','旧底片','白桦木过道','film','核对底片，召集同伴拍摄毕业合照。'),
    (-7,-71,'厨娘','六处备料单','餐厅过道','recipe','核对六处备料，请等大家到齐再切蛋糕。')]
slots=['hotbar.'+str(i) for i in range(9)]+['inventory.'+str(i) for i in range(27)]
fn('field/space','scoreboard players set @s wi.space 0',
   [f'execute unless items entity @s {s} * run return run scoreboard players set @s wi.space 1' for s in slots])
room=stop('unless score @s wi.space matches 1','请先空出一个背包格，再试一次。')
lens='carrot_on_a_stick[custom_data~{wi_lens:1b}]'
fn('field/lens',stop('if entity @s[tag=wi.exchange]','互换结束后再补领。'),
   [f'execute if items entity @s {s} {lens} run return run '+note('放大镜已经在你的背包中。') for s in ('inventory.*','hotbar.*','weapon.offhand')],
   'function wi:field/space',room,
   'give @s carrot_on_a_stick[item_model="wi:lens",custom_data={wi_lens:1b},unbreakable={},custom_name={text:"检查 · 放大镜",color:"aqua",italic:false},lore=[{text:"靠近星光右键检查  /  潜行右键打开调查簿",color:"gold",italic:false}]]')
alive='@s[tag=wi.player,tag=!wi.out,tag=!wi.exchange,tag=!wi.blocked,gamemode=!spectator]'
day=['execute unless entity '+alive+' run return 0','execute unless dimension minecraft:overworld run return 0',
     stop('unless score #phase wi.sys matches 1..2','评估期间暂时停止探索。')]
# The public sparkle never awards a quest item. The NPC's signature enables a
# second search, or an exact container interaction. No shared inventory edits.
dialog('journal','调查簿  /  顺利毕业',['选择一个栏目，或按 J 追踪当前目标。'],
       [('日常联系',850),('进度与来信',851),('随身物品',852),('评审记录',853)])
dialog('contacts','调查簿  /  日常',['选一位联系人查看详情。日常完成后自动发奖。'],[(a[0],340+j) for j,a in enumerate(arcs[:4])],back=300)
dialog('progress','调查簿  /  进度与来信',['选择要查看的记录。'],[('当前进度',345),('好感与回礼',346),('典狱长留言',344)],back=300)
dialog('supplies','调查簿  /  随身物品',['背包满时日常奖励会暂存，腾出空位后自动送达。'],[('补放大镜',9),('补领任务用品',705),('厨房事务',782)],back=300)
dialog('review_log','调查簿  /  评审记录',['评审结束后可以回看本轮记录。'],[('回看结局与点评',389)],back=300)
for i,key in enumerate(['contacts','progress','supplies','review_log']):
    fn('field/nav'+str(i),'dialog show @s wi:'+key)
relations=[note('好感与领奖 · 到发布人身边领取。','light_purple')]
fn('field/myjobs','dialog clear @s','tag @s add wi.readJobs')
routes=[route(344,'field/myjobs'),route(346,'field/relations'),route(300,'field/home'),route(345,'quest/log')]
fn('field/home',say(tx('身份 0'),score('wi.seat'),tx(' · 绑定牢房 0','gold'),score('wi.room')), 'dialog show @s wi:journal')
pulse=[];search=[];remind=[]
# Reserved vanilla bases allow a real survival 2x2 recipe, including shift-click.
put('data/wi/recipe/nightfall.json',dict(type='minecraft:crafting_shapeless',category='misc',
    ingredients=['minecraft:ominous_trial_key']+['minecraft:echo_shard']*3,
    result=dict(id='minecraft:carrot_on_a_stick',count=1,components={
      'minecraft:custom_data':{'wi_elixir':1},'minecraft:item_model':'wi:vial',
      'minecraft:custom_name':dict(text='暮色药剂 · 右键饮用',color='light_purple',italic=False),
      'minecraft:lore':[dict(text='侵蚀 +35%　不可逆，请慎用',color='red',italic=False)]})))
fn('brew/roll',[f'execute store result score #hut{j} wi.sys run random value 1..5' for j in range(3)],
   'execute if score #hut0 wi.sys matches 5 if score #hut1 wi.sys matches 5 if score #hut2 wi.sys matches 5 run scoreboard players set #hut1 wi.sys 1')
for j,z in enumerate((-68,-88,-108)):
    gate=f'if score #hut{j} wi.sys matches 1..4 unless score @s wi.formula matches 1 positioned -43.7 126.4 {z+.5}'
    pulse.append(f'execute {gate} if entity @s[distance=..10] run particle witch ~ ~ ~ 0.1 0.12 0.1 0 6 force @s')
    search.append(f'execute {gate} if entity @s[distance=..2.5] run return run function wi:brew/find')
fn('brew/find','function wi:field/space',room,
   'give @s ominous_trial_key[item_model="wi:formula",custom_name={text:"暮色药方",italic:false,color:"light_purple"},lore=[{text:"背包四格 · 药方与三份回声灰，单次消耗",italic:false}]]',
   'scoreboard players set @s wi.formula 1','recipe give @s wi:nightfall',
   note('暮色药方 · 把这张药方和三份光点里的回声灰分放背包四格。药方会消耗，饮用会加重侵蚀。','light_purple'))
fn('brew/drink',day,stop('if score @s wi.pick matches 1','魔女杀手无法吸收药剂。'),
   stop('if score @s wi.witch matches 1','侵蚀已经到达极限。'),
   'item replace entity @s weapon.mainhand with air','playsound entity.generic.drink player @s ~ ~ ~ 1 0.85',
   'scoreboard players add @s wi.rot 350',note('暮色药剂 · 侵蚀增加 35 个百分点。','red'),
   'execute if score @s wi.rot matches 1000.. run function wi:awaken')

log=[say(tx('本局绑定牢房 0'),score('wi.room'),tx(' 号')),say(tx('主线 · 顺利毕业    第 '),{'score':{'name':'#day','objective':'wi.sys'}},tx(' 天   侵蚀 '),score('wi.rot'),tx('‰')),
     note('参加最终评审，争取成为品学兼优、乐于助人的优秀毕业生。')]
containers={1:(-15,125,-11,'barrel','档案木桶')}
for j,(x,z,job,item,hint,model,cue) in enumerate(sites):
    name,place,hx,hz,token,tease,daily,errand,bond,trust,after=arcs[j]
    title,goal,reward=tasks[j]
    q,fav,d,b,found,h=[f'wi.{k}{j}' for k in ('task','favor','daily','bond','find','hint')]
    pos=f'{x+.5} 125.85 {z+.5}'
    proof=f'amethyst_shard[custom_data~{{wi_proof:{j+1}}}]'
    host='wi.dm' if j==4 else f'wi.n{8+j}'
    nearby=f'@a[tag={host},tag=wi.staff,tag=!wi.out,gamemode=!spectator,distance=..5]'
    station='岛上巡行' if j==0 else place
    if j in containers:
        cx,cy,cz,kind,box=containers[j]
        where=f'空手打开{box}（{cx} {cy} {cz}），检查夹层。'
        if j==1:where=f'空手右键封存的{box}（{cx} {cy} {cz}）。显示上锁属正常，查阅后看调查簿。'
        test=dict(condition='minecraft:location_check',predicate=dict(position={k:dict(min=n,max=n+.99) for k,n in zip('xyz',(cx,cy,cz))},block=dict(blocks=['minecraft:'+kind])))
        put(f'data/wi/advancement/cache{j}.json',dict(criteria=dict(open=dict(trigger='minecraft:default_block_use',conditions=dict(location=[test]))),rewards=dict(function=f'wi:field/cache{j}')))
        fn(f'field/cache{j}',f'advancement revoke @s only wi:cache{j}', ['execute if score #phase wi.sys matches 1..2 run return run function wi:duo/pick54'] if j==1 else [],f'execute unless score @s {q} matches 1 run return 0',
           f'execute unless score @s {found} matches 0 run return 0',day,f'function wi:field/take{j}')
    elif j==3:where='用放大镜右键六处金光。点「查看三线进度」查看剩余坐标。'
    else:where=f'用放大镜检查{hint}的金光（{x} 125 {z}）。'
    fn(f'field/directions{j}',f'execute if score @s {q} matches 1 run '+note(where+'找到后回到'+name+'身边交付。','aqua'),['function wi:cake/list'] if j==3 else [])

    def notify_host(msg):
        return f'tellraw @a[tag={host},tag=!wi.out] '+js(['',tx('0'),score('wi.seat'),tx(' 号 '),{'selector':'@s'},tx(' · '+msg,'yellow')])
    for code,path in [(340,'page'),(350,'talk'),(360,'submit'),(370,'daily'),(380,'bond')]:
        routes.append(route(code+j,f'field/{path}{j}'))
    fn(f'field/talk{j}',day,stop('unless entity '+nearby,'前往'+station+'，靠近'+name+'再打招呼。'),
       stop('if score @s wi.hello matches 1..','稍等片刻，让对方先回应。'),'scoreboard players set @s wi.hello 8',

       notify_host('想和你聊聊，请打开角色任务台按编号发布。'),note('已通知'+name+'。请当面交谈，等待对方向你发布。'))
    fn(f'field/near{j}',f'execute if entity {nearby} run return 1','return 0')
    if j<4:
        a1,a2,a3,a4,food,gift=extras[j]
        routes.extend([route(355+j,f'field/gift{j}'),route(365+j,f'field/prize{j}')])
        near=stop(f'unless function wi:field/near{j}','请到'+station+'，靠近'+name+'领取。')
        fn(f'field/gift{j}',day,stop(f'unless score @s wi.owed{j} matches 1..','没有待领的日常奖励。'),
           'function wi:field/space',room,'give @s potion[item_model="wi:tonic",potion_contents={potion:"minecraft:healing"},custom_name={text:"小瓶瞬间治疗药水",italic:false}]' if j==3 else f'give @s minecraft:potion[potion_contents={{custom_effects:[{{id:"minecraft:{food}",duration:{[400,1200,900,1][j]},amplifier:0}}]}},custom_name={{text:"{gift}",italic:false}}] 1',f'scoreboard players remove @s wi.owed{j} 1','function wi:field/mana','function wi:field/roll',
           f'execute if score @s wi.owed{j} matches 0 run '+note('收到'+gift+' ×1。','green'),
            f'execute if score @s wi.owed{j} matches 1.. run '+note('收到'+gift+' ×1，余下奖励将自动送达。','green'))
        fn(f'field/prize{j}',day,near,f'function wi:quest/reward{j}')
        fn(f'field/unlock{j}',f'execute unless score @s wi.hearts{j} matches 2 run return 0',f'execute if score #quest{j} wi.sys = #round wi.sys run return 0',f'execute unless score @s {fav} matches 100 run return 0',
           f'execute unless score @s {q} matches 0 run return 0',

           f'execute if score @s wi.alert{j} matches 0 run scoreboard players set @s wi.alert{j} 1',
           f'execute unless score @s wi.alert{j} matches 1 run return 0',
           f'execute unless entity @a[tag={host},tag=wi.staff,tag=!wi.out,gamemode=!spectator] run return 0',
           notify_host('好感已满 100，查看记忆之花后发布对应委托。' if j==0 else '好感已满 100，请为此人发布「'+title+'」。'),f'scoreboard players set @s wi.alert{j} 2')
        remind.append(f'execute if score @s {fav} matches 100 if score @s wi.alert{j} matches ..1 if score @s {q} matches 0 run function wi:field/unlock{j}')
        relations.extend([say(btn(name+'  ',340+j),score(fav),tx('/100  今日 '),score(f'wi.today{j}'),tx('/2  累计 '),score(f'wi.total{j}'),tx(' 次')),
           f'execute if score @s {q} matches 2 run '+say(btn('领取'+reward,365+j),tx(' · '+station)),
           f'execute if score @s wi.owed{j} matches 1.. run '+say(tx('日常奖励暂存 ×'),score(f'wi.owed{j}'),tx('  空位足够后自动送达')), 
           ])
    for kind,state,label,content in [('daily',d,daily,errand),('bond',b,bond,trust)]:
        view=(315 if kind=='daily' else 325)+j
        routes.append(route(view,f'field/view{kind}{j}'))
        cat='日常' if kind=='daily' else '好感任务'
        locked='找对方聊聊，每天可做一次。换日会刷新。' if kind=='daily' else '完成委托并取得信任，再找对方谈心。'
        if j<4:
            isday=kind=='daily'
            counter=f'wi.today{j}' if isday else f'wi.hearts{j}'
            variants=[(label,content),(a1,a2) if isday else (a3,a4)]
            locked='在本人 3 格内点「接取日常」。' if isday else '多和对方来往，也许会有新发现。'
            checks=[]
            for index,(topic,objective) in enumerate(variants):
                key=f'{kind}{j}_active{index}'
                if j==3:
                    dialog(key,name+' · '+topic,[station,objective],([] if isday else [('交给小白米',383)])+[('厨房清单',782)],back=343)

                else:
                    auto=(isday and (j==0 or (j==2 and index==0))) or (j in (1,2) and not isday and (index or j==2))
                    actions=[] if auto else [('交付物品' if isday else '报告进度',(370 if isday else 380)+j)]
                    dialog(key,name+' · '+topic,[objective,'完成后自动结算。' if auto else '带回本人身边交付。'],actions+[('查看进度',345)],back=340+j)
                checks.append(f'execute if score @s {state} matches 1 if score @s {counter} matches {index} run return run dialog show @s wi:{key}')
            for stage,details in [(0,locked),(2,'已报告，请等对方确认。'),(3,'今天两次都已完成。' if isday else after)]:
                key=f'{kind}{j}_{stage}'
                dialog(key,name+' · '+cat,[station,details],[('打招呼',350+j),('好感与领奖',346)],back=340+j)
                checks.append(f'execute if score @s {state} matches {stage} run return run dialog show @s wi:{key}')
            if j==0 and not isday:checks.insert(0,'execute if score @s wi.raid matches 1 if score @s wi.bond0 matches 1 run return run dialog show @s wi:raid')
            fn(f'field/view{kind}{j}',checks)
            if j==3 and isday:
                fn('field/daily3',day,note('吃下随机料理后自动完成，不必手动报告。'))
                continue
            fn(f'field/{kind}{j}',day,stop(f'unless score @s {state} matches 1','暂无可报告的任务。'),
               stop(f'unless function wi:field/near{j}','回到'+station+'，在发布人身边报告。'),
               ([stop('unless score @s wi.clean matches 1200..','打扫尚未完成，请在指定位置停留到计时结束。')] if isday else ['execute if score @s wi.raid matches 1 run return run function wi:aj/report',stop('if score @s wi.hearts0 matches 1 unless items entity @s container.* rabbit_hide[custom_data~{wi_proof:33}] unless items entity @s weapon.offhand rabbit_hide[custom_data~{wi_proof:33}]','请先找回兔子玩具。')]) if j==0 else [],
               [f'execute unless function wi:duo/report{j}'+('d' if isday else 'b')+' run return 0'] if j in (1,2) else [],
               ['execute unless function wi:kitchen/hand run return 0'] if j==3 else [],
               f'scoreboard players set @s {state} 2',
               [f'return run function wi:quest/endday{j}'] if isday else [],
               [] if j==3 else [f'execute if score @s {counter} matches {index} run '+notify_host('已报告「'+topic+'」，请核验。') for index,(topic,_) in enumerate(variants)],
               ['function wi:quest/endbond3'] if j==3 else [note('已报告，等待'+name+'确认。')])
            continue
        for stage,details in enumerate([locked,content+' 完成后回到对方身边报告。','已经报告，等待对方核验。','今天已经完成。' if kind=='daily' else after]):
            dialog(f'{kind}{j}_{stage}',name+' · '+cat+(' / '+label if stage else ' / 未发布'),
                   [station,details],([('报告'+cat,(370 if kind=='daily' else 380)+j)] if stage==1 else [('打招呼',350+j)])+[('回到该角色',340+j)],back=340+j)
        fn(f'field/view{kind}{j}',[f'execute if score @s {state} matches {stage} run return run dialog show @s wi:{kind}{j}_{stage}' for stage in range(4)])
        fn(f'field/{kind}{j}',day,stop(f'unless score @s {state} matches 1','暂无可报告的任务。'),
           stop(f'unless function wi:field/near{j}','回到'+station+'，在发布人身边报告。'),
           f'scoreboard players set @s {state} 2',notify_host('已报告「'+label+'」，请核验互动。'),note('已报告，等待'+name+'核验。'))
    fn(f'field/submit{j}',day,([f'execute if score @s wi.hunt{j} matches 1 run return 0'] if j in (1,2) else []),stop(f'unless score @s {q} matches 1','暂无可交付的任务。'),
       stop(f'unless score @s {found} matches 1','需要本轮亲自找到的证物。'),
       stop(f'unless function wi:field/near{j}','请靠近'+name+'再交付。岗位在'+station),
       [] if j in (1,3) else [f'execute store result score @s wi.space run clear @s {proof} 1',stop('unless score @s wi.space matches 1','证物不在背包里。')],
       f'scoreboard players set @s {found} 2',['function wi:grade/base'] if j==3 else [],([note('已交付'+item+'。','green'),f'return run function wi:quest/verify{j}'] if j in (0,3) else [note('已交付'+item+'。'+goal+'，再请对方核验。','green'),notify_host('已交付'+item+'。'+cue)]))
    fn(f'field/take{j}',day,(['return 0'] if j==1 else ['execute if score @s wi.hunt2 matches 1 run return 0'] if j==2 else []),f'execute unless score @s {q} matches 1 run return 0',
       f'execute unless score @s {found} matches 0 run return 0',
       [stop('unless data block -15 125 -11 Items[{id:"minecraft:paper",components:{"minecraft:custom_name":"档案残片4"}}]','原件不在桶中，请联系主持人检查档案残片4。')] if j==1 else [stop('unless score @s wi.portions matches 6','备料尚未齐全。')] if j==3 else ['function wi:field/space',room,
       f'give @s amethyst_shard[item_model="wi:{model}",custom_data={{wi_proof:{j+1}}},custom_name={{text:"{item}",color:"yellow",italic:false}},lore=[{{text:"{title} · 交给{name}",color:"aqua",italic:false}}]]'],
       f'scoreboard players set @s {found} 1','playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1.3',
       say(tx('发现 · '+item+'  回到'+station,'yellow'),btn('  查看委托',340+j)))
    fn(f'field/curio{j}','function wi:field/space',room,
       f'give @s flint[custom_data={{wi_proof:{11+j}}},item_model="wi:clue{j}",custom_name={{text:"{token}",italic:false,color:"aqua"}},lore=[{{text:"{tease}",italic:false,color:"gray"}}]]',
       f'execute unless score @s {h} matches 1 run function wi:grade/clue',f'scoreboard players set @s {h} 1','function wi:field/bonus',say(tx('捡到'+token+' · '+tease,'aqua'),btn('  找'+name,340+j)))
    special=f'if score @s {q} matches 1 if score @s {found} matches 0'+(' if score @s wi.risk matches 0' if j==0 else '')
    if j==2:special+=' unless score @s wi.hunt2 matches 1'
    public=f'if score @s {h} matches 0'
    search.append(f'execute positioned {pos} if entity @s[distance=..2.5] run return run function wi:field/sight{j}')
    fn(f'field/sight{j}',[f'execute positioned {pos} if entity @s[distance={k/10}..] at @s anchored eyes facing {pos} positioned ^ ^ ^{k/10} unless block ~ ~ ~ #wi:transparent run return run '+note('视线被挡住了，请靠近光点。') for k in range(2,26,2)],
       [f'execute {special} run return run function wi:field/take{j}'] if j!=3 and j not in containers else [],
       f'execute {public} run return run function wi:field/curio{j}',
       f'execute {special} run return run function wi:field/directions{j}',note('这里已经找过了。去找'+name+'聊聊。'))
    for sense,radius in [('0..3',6),('4..7',9),('8..11',12),('12..15',15),('16..19',18),('20',21)]:
        at=f'if score @s wi.sense matches {sense} positioned {pos} if entity @s[distance=..{radius}]'
        for scout in (8,12):
            pulse.append(f'execute {public} if score @s wi.pick matches {scout} if score @s wi.sense matches {sense} positioned {pos} if entity @s[distance={radius+.01}..{radius+5}] run particle end_rod ~ ~ ~ .1 .1 .1 0 4 force @s')
        pulse.append(f'execute {public} {at} run particle minecraft:end_rod ~ ~ ~ 0.06 0.09 0.06 0.004 3 force @s')
        if j!=3 and j not in containers:pulse.append(f'execute {special} {at} run particle minecraft:glow ~ ~ ~ 0.13 0.16 0.13 0 10 force @s')
    if j==4:
        fn(f'field/available{j}',f'scoreboard players set @s wi.alert{j} 1',f'execute if score @s {h} matches 1 run '+notify_host('已满足委托开放条件。请在任务台选择本人发布。'),f'execute if score @s {h} matches 1 run '+say(tx(name+'现在愿意谈委托了。','green'),btn('  去'+place,340+j)))
        fn(f'field/close{j}',f'scoreboard players set @s wi.alert{j} 2',notify_host('好感任务可以发布。'),note(name+'还有件私事想和你聊聊。','light_purple'))
        for cond in [f'if score @s {h} matches 1','if score #day wi.sys matches 2..']:
            remind.append(f'execute if score @s wi.alert{j} matches 0 if score @s {q} matches 0 {cond} run function wi:field/available{j}')
        remind.append(f'execute if score @s wi.alert{j} matches ..1 if score @s {q} matches 2.. if score @s {fav} matches 2.. if score @s {b} matches 0 run function wi:field/close{j}')
    # Each page is selected server-side. A locked page has no mission text or coordinates.
    pages=[]
    for k,(label,detail) in enumerate([('拜访','先聊日常，或检查附近白光。找到小物件或第二天后可谈委托。'),('可以洽谈','已满足开放条件，等对方向你发布委托。'),(title,goal+'。'+where),('已找到'+item,'到发布人 5 格内交付。'+goal+'。'),('已交付',goal+'。请发布人核验。'),('已核验','请发布人发放'+reward+'。'),('已领'+reward,'再做日常，获得信任后和对方谈心。')]):
        if j<4:
            if k==0:detail='在本人 3 格内点「接取日常」。'
            if k==1:detail='好感已满，打招呼请对方发布专属委托。'
            if k==5:detail='靠近发布人领取'+reward+'。'
            if k==6:detail='委托已完成。可以继续做日常。'
        if j==1 and k in (2,3,4):detail='请查看雪莉的最新私信。'
        dialog(f'page{j}_{k}',name+' · '+label,[station,detail,'点击日常或好感任务查看要求、报告进度。'],
             [('查看三线进度',345),('打招呼',350+j),('日常',315+j),('好感任务',325+j)]+([('交付'+item,360+j)] if k==3 else [])+([('接取日常',800+j),('好感与领奖',346),('任务管理',810+j)]+([('领取'+reward,365+j)] if k==5 else []) if j<4 else [])+[('调查簿',300)],back=300)
    for condition,k in [(f'if score @s {q} matches 3',6),(f'if score @s {q} matches 2',5),*[(f'if score @s {q} matches 1 if score @s {found} matches {v}',2+v) for v in range(3)],*([(f'if score @s wi.hearts{j} matches 2 unless score #quest{j} wi.sys = #round wi.sys if score @s {fav} matches 100',1)] if j<4 else [(f'if score @s {h} matches 1',1),('if score #day wi.sys matches 2..',1)])]:
        pages.append(f'execute {condition} run return run dialog show @s wi:page{j}_{k}')
    if j==0:
        pages.insert(0,'execute if score @s wi.risk matches 1.. run return run dialog show @s wi:contract')
    if j in (1,2):pages.insert(0,f'execute if score @s wi.hunt{j} matches 1 run return run dialog show @s wi:hunt{j}')
    fn(f'field/page{j}',pages,f'dialog show @s wi:page{j}_0')
    log.append(say(btn(name,340+j)))
    for state,label,content in [(d,daily,errand),(b,bond,trust)]:
        if j<4:
            counter=f'wi.today{j}' if state==d else f'wi.hearts{j}'
            for idx,(topic,objective) in enumerate([(label,content),(a1,a2) if state==d else (a3,a4)]):
                normal='if score @s wi.raid matches 0 ' if j==0 and state==b else ''
                log.append(f'execute {normal}if score @s {state} matches 1 if score @s {counter} matches {idx} run '+note(topic+' · '+objective,'aqua'))
            log.append(f'execute if score @s {state} matches 2 run '+note(('日常' if state==d else '好感任务')+'已报告，等核验。'))
            continue
        log.extend([f'execute if score @s {state} matches {k} run '+note(label+' · '+detail,'aqua') for k,detail in enumerate(['',content+' 然后回去报告。','已报告，等核验','已完成']) if k])
    if j==0:log.append('function wi:aj/log')
    branch='if score @s wi.risk matches 0 ' if j==0 else ''
    if j in (1,2):branch=f'unless score @s wi.hunt{j} matches 1 '
    if j!=1:log.extend([f'execute {branch}if score @s {q} matches 1 if score @s {found} matches {k} run '+note(title+' · '+detail,'aqua') for k,detail in enumerate([where,'返回交付',goal+'，等核验'])])
    log.extend([f'execute if score @s {q} matches {k} run '+note(title+' · '+text,'green') for k,text in [(2,'请从好感与领奖领取' if j<4 else '等发奖'),(3,'已完成')]])
# Personal reservations leave the original supplies in place for every group member.
from ingredients import supplies,supply_name
pending='if score @s wi.task3 matches 1 if score @s wi.find3 matches 0'
directions=[]
for i,((cx,cy,cz),(x,y,z),kind,count,label) in enumerate(supplies):
    point=f'{x+.5} {y+.85} {z+.5}'
    missing=f'{pending} if score @s wi.cake{i} matches 0'
    pulse.append(f'execute {missing} positioned {point} if entity @s[distance=..12] run particle minecraft:glow ~ ~ ~ 0.15 0.2 0.15 0 12 force @s')
    search.insert(0,f'execute {missing} positioned {point} if entity @s[distance=..2.5] at @s run return run function wi:cake/check{i}')
    directions.append(f'execute {missing} run '+note(f'◇ {label} ×{count}   {x} {y} {z}','aqua'))
    fn(f'cake/check{i}',day,f'execute unless score @s wi.task3 matches 1 run return 0',
       f'execute unless score @s wi.cake{i} matches 0 run return 0',
       f'execute positioned {point} unless entity @s[distance=..2.5] run return 0',
       [f'execute positioned {point} if entity @s[distance={k/10}..] at @s anchored eyes facing {point} positioned ^ ^ ^{k/10} unless block ~ ~ ~ #wi:transparent run return run '+note('视线被挡住了，请靠近金光。') for k in range(2,26,2)],
       f'execute if data block {cx} {cy} {cz} Items[{{id:"minecraft:{kind}",count:{count},components:{{"minecraft:custom_name":"{supply_name}"}}}}] run return run function wi:cake/credit{i}',
       note('原料缺失，请联系主持人。','red'))
    fn(f'cake/credit{i}',
       f'scoreboard players set @s wi.cake{i} 1','scoreboard players add @s wi.portions 1',
       say(tx(f'备好{label} ×{count}  ·  '),score('wi.portions'),tx(' / 6 处'),btn('  剩余地点',345)),
       'execute if score @s wi.portions matches 6 run function wi:field/take3')
fn('cake/list',directions)
log.append('function wi:cake/list')
routes.extend([route(347,'aj/accept'),route(348,'aj/decline'),route(349,'aj/key')])
# Start with a time credit once per uninterrupted attempt. Both tasks retain the same completion contract.
def timed_work(key,title,stat,skills):
    counter='wi.'+key
    fn('field/start_'+key,
       f'scoreboard players operation @s {counter} = @s wi.{stat}',
       f'scoreboard players operation @s {counter} *= #ten wi.sys',
       [f'execute if score @s wi.pick matches {i} run scoreboard players add @s {counter} 200' for i in skills],
       'scoreboard players set @s wi.tmp 1200',f'scoreboard players operation @s wi.tmp -= @s {counter}',
       'scoreboard players operation @s wi.tmp /= #ten wi.sys','scoreboard players add @s wi.tmp 1','scoreboard players operation @s wi.tmp /= #two wi.sys',
       say(tx(title+'开始 · 本次需约 '),score('wi.tmp'),tx(' 秒，离开暂停，回来继续。')))
    return [f'execute if score @s {counter} matches 0 run function wi:field/start_{key}',f'scoreboard players add @s {counter} 1',
            *[f'execute if score @s {counter} matches {n*20} run '+note(f'{title}中 · 还需 {60-n} 秒。','aqua') for n in range(10,60,10)]]
fn('field/menu',routes)
fn('field/relations',relations,'execute if score @s wi.pantry matches 3 run '+say(btn('补领皇家蜂蜜和纪念蛋糕',781)),'function wi:duo/log')
fn('quest/log',log,'function wi:duo/log',say(btn('查看好感与待领奖励',346)))
fn('field/auto_rewards',*[f'execute if score @s wi.owed{j} matches 1.. run function wi:field/retry{j}' for j in range(4)])
for i in range(4):
    fn(f'field/retry{i}','function wi:field/space',f'execute if score @s wi.space matches 1 run function wi:field/gift{i}')
fn('field/remind','function wi:field/auto_rewards','execute if score @s wi.hello matches 1.. run scoreboard players remove @s wi.hello 1',remind)
fn('field/lucky','function wi:field/space',
   'execute if score @s wi.space matches 1 run give @s potion[item_model="wi:tonic",potion_contents={potion:"minecraft:healing"},custom_name={text:"小瓶瞬间治疗药水",italic:false}]',
   'execute if score @s wi.space matches 1 run '+note('幸运发现 · 额外获得一瓶小治疗药水。','green'),
   'execute unless score @s wi.space matches 1 run function wi:field/mana')
fn('field/mana','scoreboard players operation @s wi.mp += @s wi.mag','scoreboard players operation @s wi.mp < @s wi.max')
fn('field/roll','execute store result score @s wi.tmp run random value 1..50','function wi:field/roll_check')
fn('field/roll_check','execute if score @s wi.tmp <= @s wi.luck run function wi:field/lucky')
fn('field/bonus','give @s echo_shard[item_model="wi:ash",custom_name={text:"回声灰",italic:false,color:"light_purple"},lore=[{text:"灰烬里还留着余温。也许能用来调制某种药剂。",italic:false}]]',
   'execute store result score @s wi.tmp run random value 1..3',
   'execute if score @s wi.pick matches 4 unless entity @s[tag=wi.foundPaint] if score @s wi.hint0 matches 1 if score @s wi.hint1 matches 1 if score @s wi.hint2 matches 1 if score @s wi.hint3 matches 1 run scoreboard players set @s wi.tmp 2',
   'execute if score @s wi.tmp matches 2.. run tag @s add wi.foundPaint',
   'execute if score @s wi.tmp matches 1 run give @s potion[item_model="wi:tonic",potion_contents={potion:"minecraft:healing"},custom_name={text:"小瓶瞬间治疗药水",italic:false}]',
   'execute if score @s wi.tmp matches 2.. run function wi:paint',
   'function wi:field/roll','execute store result score @s wi.tmp run random value 1..6',
   'execute if score @s wi.tmp matches 1 run give @s wooden_sword[custom_name={text:"旧木剑",italic:false},damage=24]')
fn('field/watch','function wi:field/space','execute unless entity @s[tag=wi.watchFound] unless score @s wi.space matches 1 run return run '+note('请先空出一个背包格。'),'execute unless entity @s[tag=wi.watchFound] run give @s flint[item_model="wi:timepiece",custom_data={wi_proof:15},custom_name={text:"阿基的旧怀表",italic:false}]',
   'tag @s add wi.watchFound',note('表针倒着走。表盖内侧刻着「阿基维利」。','aqua'),'function wi:hook/watch')
fn('field/stack','execute unless score @s wi.read23 matches 1 unless items entity @s container.* *[custom_data~{wi_proof:63}] unless items entity @s weapon.offhand *[custom_data~{wi_proof:63}] run return run function wi:duo/pick63',
   'scoreboard players add @s wi.depth 1',
   'execute if score @s wi.depth matches 1 run return run '+note('箱底还有一个搭扣。再检查一次。'),
   'execute if score @s wi.depth matches 2 run return run '+note('第二层空空的，底板下传来纸响。'),
   'execute if score @s wi.depth matches 3 run return run '+note('第三层有张纸条「你闲的没事掏这里干嘛」。纸下还有暗格。'),
   stop('unless items block -20 122 -15 container.13 ender_eye[custom_data~{wi_eye:1b}]','最底下的暗格已经空了。'),
   'function wi:field/space',room,
   [f'execute unless items entity @s {slot} * run return run function wi:field/eye{idx}' for idx,slot in enumerate(slots)])
for idx,slot in enumerate(slots):
    fn(f'field/eye{idx}',f'item replace entity @s {slot} from block -20 122 -15 container.13',
       'item replace block -20 122 -15 container.13 with air',note('那只眼睛还在转。地下焚化炉的火应该够热。','aqua'))
# The author's barrel stays locked. Copy its marked charge only to the floating role.
gust_test=dict(condition='minecraft:location_check',predicate=dict(position={k:dict(min=v,max=v+.99) for k,v in zip('xyz',(28,162,-41))},block=dict(blocks=['minecraft:barrel'])))
put('data/wi/advancement/gust.json',dict(criteria=dict(open=dict(trigger='minecraft:default_block_use',conditions=dict(location=[gust_test]))),rewards=dict(function='wi:field/gust')))
fn('field/gust','advancement revoke @s only wi:gust',day,
   stop('unless score @s wi.pick matches 11','木桶刻着一对翅膀，只有会漂浮的人能打开。'),
   stop('if entity @s[tag=wi.gustClaimed]','已经领过无限风弹了。'),
   'execute unless items block 28 162 -41 container.0 wind_charge[custom_data~{wi_gust:1b}] run return 0',
   'function wi:field/space',room,
   [f'execute unless items entity @s {slot} * run return run function wi:field/gust{idx}' for idx,slot in enumerate(slots)])
for idx,slot in enumerate(slots):
    fn(f'field/gust{idx}',f'item replace entity @s {slot} from block 28 162 -41 container.0',f'execute unless items entity @s {slot} wind_charge[custom_data~{{wi_gust:1b}}] run return 0','tag @s add wi.gustClaimed',
       note('获得无限风弹 · 冷却 5 秒。风弹炸开时，强劲的气流能把人掀离地面。','aqua'))
fn('field/pulse','execute if entity @s[x=28,y=162,z=-41,distance=..9,tag=!wi.gustClaimed,scores={wi.pick=11}] run particle cloud 28.5 163.3 -40.5 0.13 0.1 0.13 0.01 4 force @s','execute if entity @s[x=-3,y=125,z=-21,distance=..10,tag=!wi.watchFound] run particle end_rod -2.6 125.85 -20.5 0.09 0.1 0.09 0 3 force @s',
   'execute if entity @s[x=14,y=141,z=-9,distance=..9,scores={wi.pick=4,wi.witch=0}] run particle end_rod 14.5 142.3 -8.5 0.12 0.1 0.12 0 4 force @s','function wi:kitchen/glow','function wi:duo/glow','function wi:aj/glow','execute unless dimension minecraft:overworld run return 0',pulse)
fn('gun/find',day,'execute unless score @s wi.vision matches 1 run return 0',
   'execute unless score @s wi.firearm matches 0 run return 0','function wi:field/space',room,
   note('【残影】一排少女围着审判席坐下。有人问「今天，又要选出谁是魔女？」','gray'),
   note('最后一排的少女把枪托抵在肩上。钟响了，她却迟迟没有扣下扳机。','light_purple'),
   'give @s carrot_on_a_stick[item_model="wi:naeka",unbreakable={},custom_data={wi_gun:1b},custom_name={text:"奈叶香的枪",italic:false,color:"light_purple"},lore=[{text:"主手右键开枪 · 潜行右键查弹",italic:false},{text:"初始 1 发，每过一天补 1 发，最多 6 发。",italic:false},{text:"枪声很响。枪击致死将直接出局。",color:"red",italic:false}]]',
   'scoreboard players set @s wi.firearm 1','scoreboard players set @s wi.bullets 1','scoreboard players set @s wi.hit 1',
   note('冰下的残影松开了手。你拾起奈叶香的枪，已装入一发子弹。跨日补 1 发。','light_purple'))
fn('gun/count',say(tx('奈叶香的枪 · '),score('wi.bullets'),tx(' / 6 发')))
fn('gun/day','execute unless score @s wi.firearm matches 1 run return 0',
   'scoreboard players operation @s wi.tmp = #day wi.sys','scoreboard players operation @s wi.tmp -= @s wi.sun',
   'execute unless score @s wi.tmp matches 1.. run return 0',
   'scoreboard players operation @s wi.bullets += @s wi.tmp',
   'execute if score @s wi.bullets matches 7.. run scoreboard players set @s wi.bullets 6','function wi:gun/count')
fn('gun/use',day,'execute unless score @s wi.firearm matches 1 run return 0',
   'execute if predicate wi:sneak run return run function wi:gun/count',
   'execute unless score @s wi.bullets matches 1.. run return run playsound minecraft:block.dispenser.fail player @a[distance=..8] ~ ~ ~ 0.6 1.3',
   'scoreboard players remove @s wi.bullets 1',
   'playsound minecraft:entity.generic.explode player @a[distance=..144] ~ ~ ~ 9 1.65',
   'playsound minecraft:entity.firework_rocket.blast player @a[distance=..96] ~ ~ ~ 6 0.72',
   'execute anchored eyes run particle smoke ^ ^ ^0.7 0.06 0.04 0.06 0.02 9',
   'tag @s add wi.op_gun','function wi:gun/count')
fn('field/use','execute if predicate wi:sneak run return run function wi:field/home',day,
   'execute positioned 28.5 162.5 -40.5 if entity @s[distance=..2.7] at @s run return run function wi:field/gust',
   'execute positioned -2.6 125.85 -20.5 if entity @s[distance=..2.5] run return run function wi:field/watch',
   'execute positioned 14.5 141.5 -8.5 if entity @s[distance=..2.6,scores={wi.pick=4,wi.witch=0}] run return run function wi:hook/painting',
   'execute positioned -19.5 125.5 -14.5 if entity @s[distance=..2.1] at @s run return run function wi:field/stack','execute if score @s wi.raid matches 1 positioned 25.5 157 -41.5 if entity @s[distance=..2.6] run return run function wi:aj/steal',
   'execute if score @s wi.bond0 matches 1 if score @s wi.raid matches 0 if score @s wi.hearts0 matches 1 positioned -23.5 108.8 -61.5 if entity @s[distance=..2.5] run return run function wi:aj/rabbit',
   'execute if function wi:kitchen/lens run return 1','execute if function wi:duo/lens run return 1',search,'function wi:field/pulse',note('再靠近一点，距光点 2.5 格内右键。','aqua'))
