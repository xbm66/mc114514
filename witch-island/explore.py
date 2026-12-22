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
dialog('journal','调查簿  /  岛上委托',['点击委托查看地点和进度。可先拾取再接取。','靠近金白光点，主手放大镜右键。潜行右键翻阅本簿。'],
       [(t[0],340+j) for j,t in enumerate(tasks)]+[('全部进度',345),('补领放大镜',9),('身份簿',56)])
routes=['execute if score @s wi matches 300 run return run dialog show @s wi:journal','execute if score @s wi matches 345 run return run function wi:quest/log']
pulse=[]
search=[]
for j,(x,z,job,item,hint,model,cue) in enumerate(sites):
    title,goal,reward=tasks[j]
    q=f'wi.task{j}'
    found=f'wi.find{j}'
    pos=f'{x+.5} 125.85 {z+.5}'
    proof=f'amethyst_shard[custom_data~{{wi_proof:{j+1}}}]'
    host='wi.dm' if j==4 else f'wi.n{8+j}'
    if j<4:
        dialog(f'desk{j}',job+'  /  '+title,[cue,'交付物 · '+item+'    奖励 · '+reward,'选择编号核验交付，确认现场互动后标记完成。'],
               [(f'预备魔女 0{i}',300+i) for i in range(1,8)]+[('本组进度',333),('在线名单',329),('补领角色道具',330),('共同进度',331)])
        fn(f'field/board{j}',note(title+' · 阶段 0 未接 / 1 进行 / 2 待发 / 3 已发'),
           [say(tx(f'0{i}  '),{'selector':participant(i)},tx('  阶段 '),{'score':{'name':participant(i),'objective':q}},tx('  证物 0 未取 / 1 持有 / 2 已交  '),{'score':{'name':participant(i),'objective':found}}) for i in range(1,8)])
    for k,state in enumerate(['尚未接取','进行中 · 寻找光点','待发奖','已领 · '+reward,'已找到 · 请交付','已交付 · 等待核验']):
        dialog(f'page{j}_{k}',title+'  /  '+state,[job+'  ·  '+goal,f'{hint}附近  X {x}  Y 125  Z {z}','证物 · '+item+'    奖励 · '+reward,'带上证物，到委托人身边 5 格内交付。'],
               ([('接取委托',350+j)] if k==0 else [('交付证物',360+j)] if k==4 else [])+[('调查簿',300)],back=300)
    fn(f'field/page{j}',[f'execute if score @s {q} matches 1 if score @s {found} matches {k} run return run dialog show @s wi:page{j}_{k+3}' for k in (1,2)],
       [f'execute if score @s {q} matches {k} run return run dialog show @s wi:page{j}_{k}' for k in range(4)])
    for op,name in [(340,'page'),(350,'accept'),(360,'submit')]:
        routes.append(f'execute if score @s wi matches {op+j} run return run function wi:field/{name}{j}')
    fn(f'field/accept{j}',day,stop(f'unless score @s {q} matches 0','你已经接过此委托。'),f'scoreboard players set @s {q} 1',f'function wi:field/page{j}')
    fn(f'field/submit{j}',day,stop(f'unless score @s {q} matches 1','请先接取委托。'),
       stop(f'unless score @s {found} matches 1','需要本轮亲自找到的证物。'),
       stop(f'unless entity @a[tag={host},tag=wi.staff,tag=!wi.out,gamemode=!spectator,distance=..5]','请靠近'+job+'再交付。'),
       f'execute store result score @s wi.space run clear @s {proof} 1',stop('unless score @s wi.space matches 1','证物不在背包里。'),
       f'scoreboard players set @s {found} 2',note('已交付'+item+'。请完成现场互动，等待核验。','green'),
       f'tellraw @a[tag={host},distance=..5] '+js(['',{'selector':'@s'},tx(' 已交付'+item+'。'+cue,'aqua')]))
    # Short ray from eyes to sparkle. Stop before the endpoint, never look through walls.
    fn(f'field/ray{j}',f'execute positioned {pos} if entity @s[distance=..2.5] run function wi:field/take{j}')
    fn(f'field/take{j}',f'execute if score @s {found} matches 1.. run return run '+note('此处已调查。'),
       'function wi:field/space',room,
       f'give @s amethyst_shard[item_model="wi:{model}",custom_data={{wi_proof:{j+1}}},custom_name={{text:"{item}",color:"yellow",italic:false}},lore=[{{text:"{title} · 交给{job}",color:"aqua",italic:false}}]]',
       f'scoreboard players set @s {found} 1','playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1.3',
       say(tx('发现 · '+item+'  ','yellow'),btn('查看委托',340+j)))
    search.append(f'execute positioned {pos} if entity @s[distance=..2.5] run return run function wi:field/sight{j}')
    fn(f'field/sight{j}',[f'execute positioned {pos} if entity @s[distance={d/10}..] at @s anchored eyes facing {pos} positioned ^ ^ ^{d/10} unless block ~ ~ ~ #wi:transparent run return run '+note('视线被挡住了，请靠近光点。') for d in range(2,26,2)],f'function wi:field/ray{j}')
    for sense,radius in [('0..3',6),('4..7',10),('8..10',14)]:
        pulse.append(f'execute unless score @s {found} matches 1.. if score @s wi.sense matches {sense} positioned {pos} if entity @s[distance=..{radius}] run particle minecraft:end_rod ~ ~ ~ 0.055 0.09 0.055 0.004 3 force @s')
    pulse.append(f'execute unless score @s {found} matches 1.. positioned {pos} if entity @s[distance=..2.5] run particle minecraft:glow ~ ~ ~ 0.1 0.1 0.1 0 5 force @s')

fn('field/menu',routes)
fn('field/pulse','execute unless dimension minecraft:overworld run return 0',pulse)
fn('field/use','execute if predicate wi:sneak run return run dialog show @s wi:journal',day,search,'function wi:field/pulse',note('再靠近一点，距光点 2.5 格内右键。','aqua'))
