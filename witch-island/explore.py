"""Story-only exploration. Executed after quests.py creates the task definitions."""
# Block positions in the original island, one per host. Keep QA in sync.
sites=[
    (-15,-36,'秘书','封蜡旧约','红毯南端','seal','核对七人署名，询问她还记得谁。'),
    (15,-45,'档案员','档案散页','黑石地砖','leaf','请对方说明散页出处和缺口，再核对页码。'),
    (16,-25,'摄影师','旧底片','白桦木过道','film','核对底片，召集同伴拍摄毕业合照。'),
    (-26,5,'厨娘','手写食谱','灰色花砖','recipe','核对食谱，邀请七人同桌。'),
    (-12,-20,'典狱长','巡场记录','橙色地毯','report','核对巡场记录，听取本次调查见闻。')]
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
dialog('journal','调查簿 · 顺利毕业',['主线  /  三天内帮助同伴，控制侵蚀，参加最终评审。','先拜访工作人员做日常。白光里有小物件，第二天也可直接找人谈委托。','只有本人收到委托后才可搜证。选名字查岗位、进度和下一步。'],
       [(name+' · '+place,340+j) for j,(name,place,*_) in enumerate(arcs)]+[('主线与全部进度',345),('补放大镜',9),('回看个人结局',389)])
routes=[route(300,'field/home'),route(345,'quest/log')]
fn('field/home','dialog show @s wi:journal')
pulse=[];search=[];remind=[]
log=[say(tx('主线 · 顺利毕业    第 '),{'score':{'name':'#day','objective':'wi.sys'}},tx(' 天   侵蚀 '),score('wi.rot'),tx('‰')),
     note('参加最终评审，侵蚀须低于 80%。保护同伴，避免禁闭。')]
containers={1:(-20,125,-15,'chest','仓库木箱'),3:(-20,126,-17,'barrel','仓库上层木桶')}
for j,(x,z,job,item,hint,model,cue) in enumerate(sites):
    name,place,hx,hz,token,tease,daily,errand,bond,trust,after=arcs[j]
    title,goal,reward=tasks[j]
    q,fav,d,b,found,h=[f'wi.{k}{j}' for k in ('task','favor','daily','bond','find','hint')]
    pos=f'{x+.5} 125.85 {z+.5}'
    proof=f'amethyst_shard[custom_data~{{wi_proof:{j+1}}}]'
    host='wi.dm' if j==4 else f'wi.n{8+j}'
    nearby=f'@a[tag={host},tag=wi.staff,tag=!wi.out,gamemode=!spectator,distance=..5]'
    station=f'{place} · {hx} 125 {hz}'
    if j in containers:
        cx,cy,cz,kind,box=containers[j]
        where=f'空手打开{box}（{cx} {cy} {cz}），检查夹层。'
        test=dict(condition='minecraft:location_check',predicate=dict(position={k:dict(min=n,max=n+.99) for k,n in zip('xyz',(cx,cy,cz))},block=dict(blocks=['minecraft:'+kind])))
        put(f'data/wi/advancement/cache{j}.json',dict(criteria=dict(open=dict(trigger='minecraft:default_block_use',conditions=dict(location=[test]))),rewards=dict(function=f'wi:field/cache{j}')))
        fn(f'field/cache{j}',f'advancement revoke @s only wi:cache{j}',f'execute unless score @s {q} matches 1 run return 0',
           f'execute unless score @s {found} matches 0 run return 0',day,f'function wi:field/take{j}')
    else:where=f'用放大镜检查{hint}的金光（{x} 125 {z}）。'
    fn(f'field/directions{j}',f'execute if score @s {q} matches 1 run '+note(where+'找到后回到'+name+'身边交付。','aqua'))

    def notify_host(msg):
        return f'tellraw @a[tag={host},tag=!wi.out] '+js(['',tx('0'),score('wi.seat'),tx(' 号 '),{'selector':'@s'},tx(' · '+msg,'yellow')])
    for code,path in [(340,'page'),(350,'talk'),(360,'submit'),(370,'daily'),(380,'bond')]:
        routes.append(route(code+j,f'field/{path}{j}'))
    fn(f'field/talk{j}',day,stop('unless entity '+nearby,'前往'+station+'，靠近'+name+'再打招呼。'),
       stop('if score @s wi.hello matches 1..','稍等片刻，让对方先回应。'),'scoreboard players set @s wi.hello 8',
       notify_host('想和你聊聊，请打开角色任务台按编号发布。'),note('已通知'+name+'。请当面交谈，等待对方向你发布。'))
    fn(f'field/near{j}',f'execute if entity {nearby} run return 1','return 0')
    for kind,state,label,content in [('daily',d,daily,errand),('bond',b,bond,trust)]:
        view=(315 if kind=='daily' else 325)+j
        routes.append(route(view,f'field/view{kind}{j}'))
        cat='日常' if kind=='daily' else '好感任务'
        locked='找对方聊聊，每天可做一次。换日会刷新。' if kind=='daily' else '完成委托并取得信任，再找对方谈心。'
        for stage,details in enumerate([locked,content+' 完成后回到对方身边报告。','已经报告，等待对方核验。','今天已经完成。' if kind=='daily' else after]):
            dialog(f'{kind}{j}_{stage}',name+' · '+cat+(' / '+label if stage else ' / 未发布'),
                   [station,details],([('报告'+cat,(370 if kind=='daily' else 380)+j)] if stage==1 else [('打招呼',350+j)])+[('回到该角色',340+j)],back=340+j)
        fn(f'field/view{kind}{j}',[f'execute if score @s {state} matches {stage} run return run dialog show @s wi:{kind}{j}_{stage}' for stage in range(4)])
        fn(f'field/{kind}{j}',day,stop(f'unless score @s {state} matches 1','暂无可报告的任务。'),
           stop(f'unless function wi:field/near{j}','回到'+station+'，在发布人身边报告。'),
           f'scoreboard players set @s {state} 2',notify_host('已报告「'+label+'」，请核验互动。'),note('已报告，等待'+name+'核验。'))
    fn(f'field/submit{j}',day,stop(f'unless score @s {q} matches 1','暂无可交付的任务。'),
       stop(f'unless score @s {found} matches 1','需要本轮亲自找到的证物。'),
       stop(f'unless function wi:field/near{j}','请靠近'+name+'再交付。岗位在'+station),
       f'execute store result score @s wi.space run clear @s {proof} 1',stop('unless score @s wi.space matches 1','证物不在背包里。'),
       f'scoreboard players set @s {found} 2',note('已交付'+item+'。'+goal+'，再请对方核验。','green'),notify_host('已交付'+item+'。'+cue))
    fn(f'field/take{j}',day,f'execute unless score @s {q} matches 1 run return 0',
       f'execute unless score @s {found} matches 0 run return 0','function wi:field/space',room,
       f'give @s amethyst_shard[item_model="wi:{model}",custom_data={{wi_proof:{j+1}}},custom_name={{text:"{item}",color:"yellow",italic:false}},lore=[{{text:"{title} · 交给{name}",color:"aqua",italic:false}}]]',
       f'scoreboard players set @s {found} 1','playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1.3',
       say(tx('发现 · '+item+'  回到'+station,'yellow'),btn('  查看委托',340+j)))
    fn(f'field/curio{j}','function wi:field/space',room,
       f'give @s flint[custom_data={{wi_proof:{11+j}}},custom_name={{text:"{token}",italic:false,color:"aqua"}},lore=[{{text:"{tease}",italic:false,color:"gray"}}]]',
       f'scoreboard players set @s {h} 1',say(tx('捡到'+token+' · '+tease,'aqua'),btn('  找'+name,340+j)))
    special=f'if score @s {q} matches 1 if score @s {found} matches 0'
    public=f'if score @s {h} matches 0'
    search.append(f'execute positioned {pos} if entity @s[distance=..2.5] run return run function wi:field/sight{j}')
    fn(f'field/sight{j}',[f'execute positioned {pos} if entity @s[distance={k/10}..] at @s anchored eyes facing {pos} positioned ^ ^ ^{k/10} unless block ~ ~ ~ #wi:transparent run return run '+note('视线被挡住了，请靠近光点。') for k in range(2,26,2)],
       [f'execute {special} run return run function wi:field/take{j}'] if j not in containers else [],
       f'execute {public} run return run function wi:field/curio{j}',
       f'execute {special} run return run function wi:field/directions{j}',note('这里已经找过了。去找'+name+'聊聊。'))
    for sense,radius in [('0..3',6),('4..7',10),('8..10',14)]:
        at=f'if score @s wi.sense matches {sense} positioned {pos} if entity @s[distance=..{radius}]'
        pulse.append(f'execute {public} {at} run particle minecraft:end_rod ~ ~ ~ 0.06 0.09 0.06 0.004 3 force @s')
        if j not in containers:pulse.append(f'execute {special} {at} run particle minecraft:glow ~ ~ ~ 0.13 0.16 0.13 0 10 force @s')
    fn(f'field/available{j}',f'scoreboard players set @s wi.alert{j} 1',f'execute if score @s {h} matches 1 run '+notify_host('已满足委托开放条件。请在任务台选择本人发布。'),f'execute if score @s {h} matches 1 run '+say(tx(name+'现在愿意谈委托了。','green'),btn('  去'+place,340+j)))
    fn(f'field/close{j}',f'scoreboard players set @s wi.alert{j} 2',notify_host('好感任务可以发布。'),note(name+'还有件私事想和你聊聊。','light_purple'))
    for cond in [f'if score @s {h} matches 1','if score #day wi.sys matches 2..']:
        remind.append(f'execute if score @s wi.alert{j} matches 0 if score @s {q} matches 0 {cond} run function wi:field/available{j}')
    remind.append(f'execute if score @s wi.alert{j} matches ..1 if score @s {q} matches 2.. if score @s {fav} matches 2.. if score @s {b} matches 0 run function wi:field/close{j}')
    # Each page is selected server-side. A locked page has no mission text or coordinates.
    pages=[]
    for k,(label,detail) in enumerate([('拜访','先聊日常，或检查附近白光。找到小物件或第二天后可谈委托。'),('可以洽谈','已满足开放条件，等对方向你发布委托。'),(title,goal+'。'+where),('已找到'+item,'到发布人 5 格内交付。'+goal+'。'),('已交付',goal+'。请发布人核验。'),('已核验','请发布人发放'+reward+'。'),('已领'+reward,'再做日常，获得信任后和对方谈心。')]):
        dialog(f'page{j}_{k}',name+' · '+label,[station,detail,'点击日常或好感任务查看要求、报告进度。'],
             [('查看三线进度',345),('打招呼',350+j),('日常',315+j),('好感任务',325+j)]+([('交付'+item,360+j)] if k==3 else [])+[('调查簿',300)],back=300)
    for condition,k in [(f'if score @s {q} matches 3',6),(f'if score @s {q} matches 2',5),*[(f'if score @s {q} matches 1 if score @s {found} matches {v}',2+v) for v in range(3)],(f'if score @s {h} matches 1',1),('if score #day wi.sys matches 2..',1)]:
        pages.append(f'execute {condition} run return run dialog show @s wi:page{j}_{k}')
    fn(f'field/page{j}',pages,f'dialog show @s wi:page{j}_0')
    log.append(say(btn(name+' · '+station,340+j),tx('  点我追踪','gray')))
    for state,label,content in [(d,daily,errand),(b,bond,trust)]:
        log.extend([f'execute if score @s {state} matches {k} run '+note(label+' · '+detail,'aqua') for k,detail in enumerate(['',content+' 然后回去报告。','已报告，等核验','已完成']) if k])
    log.extend([f'execute if score @s {q} matches 1 if score @s {found} matches {k} run '+note(title+' · '+detail,'aqua') for k,detail in enumerate([where,'返回交付',goal+'，等核验'])])
    log.extend([f'execute if score @s {q} matches {k} run '+note(title+' · '+text,'green') for k,text in [(2,'等发奖'),(3,'已完成')]])
fn('field/menu',routes)
fn('quest/log',log)
fn('field/remind','execute if score @s wi.hello matches 1.. run scoreboard players remove @s wi.hello 1',remind)
fn('field/pulse','execute unless dimension minecraft:overworld run return 0',pulse)
fn('field/use','execute if predicate wi:sneak run return run dialog show @s wi:journal',day,search,'function wi:field/pulse',note('再靠近一点，距光点 2.5 格内右键。','aqua'))
