"""Paired story: dialogue and all rewards are authoritative on the server."""
def duo():
    raw=json.loads(Path('diaries.json').read_text('utf8'))
    raw['完整的作战记录']=['行动 0721 · 阴\n据两人的日记整理\n\n记录员橘雪莉在后方记录魔力波动。出发前，姐姐还在通讯里说，回来要抢她藏的橘子糖。',
        '画面刺白，通讯中断。溯源僵在原地。姐姐将她推开，独自挡下暴走的魔力冲击。通讯机从身上飞出。',
        '搜救队带回损坏的记录仪。溯源生还，随后申请退役。\n\n附记：姐姐生前想带两人一起去买苹果糖。']
    spots={1:[(9,126,-72),(-20,126,-49),(-17,126,-21),(-15,125,-11),(-10,139,-30)],
           2:[(5,128,-34),(5,127,15),(-20,125,-15),(-4,138,-63),(11,140,-15),(1,127,-21)]}
    who={1:'雪莉',2:'溯源'}
    def host(j):return f'@a[tag=wi.staff,tag=wi.n{8+j},tag=!wi.out,gamemode=!spectator]'
    players='@a[tag=wi.player,tag=!wi.bot,tag=!wi.out,tag=!wi.exchange,tag=!wi.blocked,gamemode=!spectator]'
    def setv(k,v=0):return f'scoreboard players set #{k} wi.sys {v}'
    def me(k,v=0):return f'scoreboard players set @s wi.{k} {v}'
    def check(cond,msg):
        return ['execute '+cond+' run '+note(msg,'red'),'execute '+cond+' run return 0']
    def action(code,path):return f'execute if score @s wi matches {code} run return run function wi:duo/{path}'
    def has(code):return f'*[custom_data~{{wi_proof:{code}}}]'
    def give(i,item,name,extra=''):return f'give @s {item}[custom_data={{wi_proof:{i}}},custom_name={{text:"{name}",italic:false,color:"gold"}},enchantment_glint_override=true{extra}]'
    def write(path,*parts):fn('duo/'+path,*parts)
    def piece(j,k):return ('档案' if j==1 else '唱片')+'残片'+str(k)
    def story(j,k):return '橘雪梨的日记'+str(k) if j==1 else '溯源的日记'+str(k) if k<=3 else ['姐姐的日记','完整的作战记录'][k-4]
    glow=[];lens=[];log=[];menu=[];shared=[]
    def point(where,cond,path,r=2.6):
        glow.append(f'execute {cond} positioned {where} if entity @s[distance=..10] run particle minecraft:glow ~ ~ ~ .09 .09 .09 0 7 force @s')
        lens.append(f'execute {cond} positioned {where} if entity @s[distance=..{r}] at @s run return run function wi:duo/{path}')
    keys=['peace','war','count1','count2','open','left','used1','used2','armed','ship','shipload','shipwait']
    write('clear',[f'clear @s {has(i)}' for i in [40,41,42,43,44,*range(51,56),*range(61,66)]])
    write('day',me('lost'),me('artbook'),me('outside'),*[f'clear @s {has(i)}' for i in [40,41]])
    # Prefer the player's assigned book over nearby public collectibles.
    locations=[('中庭','-9 125 -20'),('医务室','-31 125 -6'),('大厅','-15 125 -36')]
    hints=[]
    for k,(name,xyz) in enumerate(locations,1):
        x,y,z=map(int,xyz.split())
        hints.append(f'execute if score @s wi.lost matches {k} run '+note(f'遗失的书 · {name}，放大镜右键金光。'))
        point(f'{x+.5} {y+.8} {z+.5}',f'if score @s wi.daily1 matches 1 if score @s wi.today1 matches 0 if score @s wi.lost matches {k}','book1')
    write('start1d','execute unless score @s wi.today1 matches 0 run return 0','execute store result score @s wi.lost run random value 1..3',hints)
    log+=hints
    write('start2d',me('outside'),me('artbook'),'execute if score @s wi.today2 matches 0 run '+note('走出监狱外墙即可开始，东侧 45 124 -20 一带也可以。'))
    point('-1.5 137.8 -64.5','if score @s wi.daily2 matches 1 if score @s wi.today2 matches 1 if score @s wi.artbook matches 0','book2')
    for j in (1,2):
        write(f'book{j}','function wi:field/space',room,give(39+j,'book',['遗失的书','借给溯源的书'][j-1]),me('lost' if j==1 else 'artbook',4),note('书找到了。带回给'+who[j]+'，打开任务页报告。'),'return 1')
    def consume(code,cond,msg):
        return check(cond+' unless items entity @s container.* '+has(code)+' unless items entity @s weapon.offhand '+has(code),msg)+['execute '+cond+' run clear @s '+has(code)+' 1']
    write('report1d',consume(40,'if score @s wi.today1 matches 0','先取回指定的书。'),consume(30,'if score @s wi.today1 matches 1','请从食堂带一碗糊粥。'),me('lost'),'return 1')
    write('report2d',check('if score @s wi.today2 matches 0 unless score @s wi.outside matches 1200..','请在户外停留到计时结束。'),consume(41,'if score @s wi.today2 matches 1','先到图书室借书。'),me('artbook'),'return 1')
    write('outside','execute unless score #phase wi.sys matches 1..2 run return 0','execute if score #pause wi.sys matches 1 run return 0','execute unless entity '+alive+' run return 0',
        'execute if dimension minecraft:overworld if predicate wi:outside_height unless entity @s[x=-36,y=-64,z=-96,dx=68,dy=383,dz=122] run return run function wi:duo/walk',
        'execute if score @s wi.inthefield matches 1 run '+note('采风暂停，回到户外继续。'),me('inthefield'))
    put('data/wi/predicate/outside_height.json',dict(condition='minecraft:location_check',predicate=dict(position=dict(y=dict(min=122)))))
    write('walk',me('inthefield',1),timed_work('outside','采风','agi',(11,12)),'execute if score @s wi.outside matches 1200 if score @s wi.daily2 matches 1 if score @s wi.today2 matches 0 run function wi:missions/timed2')
    for j in (1,2):
        noun=['档案','唱片'][j-1]
        status=[say(tx(noun+'归档 · '),global_score(f'#count{j}'),tx(' / 5'))]
        exchanges=[]
        for k in range(1,6):
            key=f'part{j}{k}';keys.append(key)
            idn=40+10*j+k
            name=piece(j,k);title=story(j,k)
            pages=[]
            for text in raw[title]:
                while text:
                    length=0;lines=0
                    for c in text:
                        lines+=1 if c=='\n' else 0
                        if length//11+lines>=12:break
                        length+=1
                    pages.append(dict(text=text[:length]));text=text[length:]
            if j==2 and k==4:title='「她」的日记'
            data=js(dict(title=title.replace('雪梨','雪莉'),author='魔女岛档案室',resolved=True,pages=pages))
            status.append(f'execute unless score #{key} wi.sys matches 1 run '+note('待交 · '+name,'gray'))
            write('pick'+str(idn),day,stop(f'if score #{key} wi.sys matches 1','这一份已经归档。'),stop(f'if score #held{idn} wi.sys matches 1..','已有同学取走了这份残片。'),stop(f'if score @s wi.read{j}{k} matches 1','你已经换过这本书了。'),
                stop(f'if items entity @s container.* {has(idn)}','已取得这份残片。'),stop(f'if items entity @s weapon.offhand {has(idn)}','已取得这份残片。'),
                'function wi:field/space',room,f'scoreboard players operation #held{idn} wi.sys = @s wi.seat',give(idn,'paper' if j==1 else 'disc_fragment_5',name),
                note(f'找到{name}！听说岛上有人在收集这个。','aqua'),'return 1')
            exchanges.append(f'execute if items entity @s container.* {has(idn)} run return run function wi:duo/trade{idn}')
            exchanges.append(f'execute if items entity @s weapon.offhand {has(idn)} run return run function wi:duo/trade{idn}')
            write(f'trade{idn}',stop(f'if score #{key} wi.sys matches 1','已归档。'),stop(f'unless score #held{idn} wi.sys = @s wi.seat','这份残片已归位，请重新调查。'),stop(f'if score @s wi.read{j}{k} matches 1','这本已兑换。'),'function wi:field/space',room,f'clear @s {has(idn)} 1',f'give @s written_book[custom_data={{wi_proof:{100+idn}}},written_book_content='+data+']',
                me(f'read{j}{k}',1),note('已兑换《'+title.replace('雪梨','雪莉')+'》。'),clerk('兑换成功 · '+name),
                f'execute if score #{key} wi.sys matches 1 run return run '+note('重复编号不再增加全岛进度。'),
                setv(key,1),f'scoreboard players add #count{j} wi.sys 1',f'function wi:grade/frag{j}',
                note('对方小心地收下了这份残片。'),
                f'execute if score #count{j} wi.sys matches 5 as {players} at @s run function wi:duo/auto{j}')
        for index,(x,y,z) in enumerate(spots[j],1):
            k=4 if index==6 else index
            idn=40+10*j+k
            key=f'part{j}{k}'
            cond=f'unless score #{key} wi.sys matches 1 unless score #held{idn} wi.sys matches 1.. unless score @s wi.read{j}{k} matches 1 unless items entity @s container.* {has(idn)} unless items entity @s weapon.offhand {has(idn)}'
            point(f'{x+.5} {y+.5} {z+.5}',cond,'pick'+str(idn),3.25)
        write(f'status{j}',status)
        write(f'exchange{j}',day,stop(f'unless function wi:field/near{j}','请先靠近'+who[j]+'。'),exchanges,clerk('对方没有相应残片。'),note('没有可兑换的'+noun+'残片。'))
        # Island collection is shared. Credit only the assigned second bond.
        write(f'auto{j}','execute unless entity '+alive+' run return 0',f'execute unless score #count{j} wi.sys matches 5 run return 0',
              f'execute unless score @s wi.bond{j} matches 1 run return 0',
              f'execute unless score @s wi.twice{j} matches 1 run return 0',
              f'execute unless score @s wi.hearts{j} matches 1 run return 0',
              f'execute unless score @s wi.seat = #bond{j} wi.sys run return 0',
              me(f'bond{j}',2),f'function wi:quest/endbond{j}')
        write(f'finish{j}',f'execute if score @s wi.hearts{j} matches 2 run function wi:duo/bonus{j}')
        write(f'bonus{j}', ['execute if score #scarfGiven wi.sys matches 1 run return run '+note('围巾已经领走，本次好感照常结算。')] if j==2 else [],
              [me('scarf',1),'function wi:duo/claim'] if j==2 else [])
        write(f'start{j}b',f'execute if score @s wi.hearts{j} matches 1 run return run function wi:duo/auto{j}',me('ink' if j==1 else 'foodask'),
              ['function wi:duo/bottle'] if j==1 else [note('餐桌在 -4 127 -71。点绿光领专用餐。')])
        log.append(f'execute if score @s wi.bond{j} matches 1 if score @s wi.hearts{j} matches 1 run function wi:duo/status{j}')
    # Chest uses the same locked-container advancement as the original archive barrel.
    check_pos=dict(condition='minecraft:location_check',predicate=dict(position={axis:dict(min=v,max=v+.99) for axis,v in zip('xyz',(-20,125,-15))},block=dict(blocks=['minecraft:chest'])))
    put('data/wi/advancement/duochest.json',dict(criteria=dict(open=dict(trigger='minecraft:default_block_use',conditions=dict(location=[check_pos]))),rewards=dict(function='wi:duo/chest')))
    write('chest','advancement revoke @s only wi:duochest','function wi:duo/pick63')
    write('glow',glow)
    write('lens',lens,'return 0')
    # The diner answers the actual visitor; several requests may coexist.
    write('bottle',day,'execute unless score @s wi.bond1 matches 1 run return 0','execute unless score @s wi.hearts1 matches 0 run return 0',
          'execute if score @s wi.ink matches 1 run return 0',f'execute if items entity @s container.* {has(43)} run return 0',f'execute if items entity @s weapon.offhand {has(43)} run return 0',
          'function wi:field/space',room,give(43,'carrot_on_a_stick','雪莉特制墨水瓶 · 瞄准溯源右键',',item_model="minecraft:splash_potion",potion_contents={custom_color:1710647},unbreakable={}'))
    write('meal','function wi:field/space',room,give(42,'carrot_on_a_stick','溯源的专用餐 · 右击雪莉',',item_model="wi:gruel",unbreakable={}'),note('举起专用餐，在三格内对准雪莉右键。'))
    for j in (1,2):
        flag='ink' if j==1 else 'foodask'
        write(f'report{j}b',check(f'if score @s wi.hearts{j} matches 1','等全岛交齐五种残片，系统自动结算。'),
              check(f'unless score @s wi.{flag} matches 2','还没命中溯源。' if j==1 else '请先让雪莉回应。'),'return 1')
        item=44-j
        trace=[]
        for k in range(1,25 if j==1 else 13):
            prefix=f'execute anchored eyes positioned ^ ^ ^{k/4} '
            trace.extend([prefix+'unless block ~ ~ ~ #wi:transparent run return run '+note('前方有遮挡，请换个位置。'),
                prefix+f'positioned ~-0.5 ~-0.5 ~-0.5 if entity @a[tag=wi.n{11-j},tag=wi.staff,tag=!wi.out,gamemode=!spectator,dx=0,dy=0,dz=0,x_rotation=-90..90] run return run function wi:duo/contact{j}'])
            if j==1:trace.append(prefix+'run particle minecraft:squid_ink ~ ~ ~ 0 0 0 0 1')
        write('throw' if j==1 else 'send',day,f'execute unless items entity @s weapon.mainhand {has(item)} run return 0',
              f'execute unless score @s wi.bond{j} matches 1 run return 0',f'execute unless score @s wi.hearts{j} matches 0 run return 0',
              f'execute if score @s wi.{flag} matches 2 run return 0',trace,note('请对准溯源，六格内再试。' if j==1 else '请对准雪莉，三格内再试。'))
    write('contact1',me('ink',2),'clear @s '+has(43)+' 1',
          'execute at @a[tag=wi.n10,tag=wi.staff,distance=..8,limit=1] run particle minecraft:squid_ink ~ ~1.4 ~ .3 .2 .3 .02 30',
          tell(host(2),tx('啪！一瓶墨水在你面前炸开了。')),note('命中！回去向雪莉报告。'))
    write('contact2','dialog show @s wi:offer_food')
    dialog('offer_food','溯源的心意',['把食堂的专用餐递给雪莉？她有权拒绝。'],[('递给她',704)])
    write('ask',day,'execute unless score @s wi.bond2 matches 1 run return 0','execute unless score @s wi.hearts2 matches 0 run return 0',
          'execute unless items entity @s weapon.mainhand '+has(42)+' run return 0',stop('unless function wi:field/near1','请站到雪莉身边。'),
          me('foodask',1),
          [f'execute if score @s wi.seat matches {i} run '+tell(host(1),{'selector':'@s'},tx(f'（0{i}）送来了溯源的餐。'),btn(' 接受',710+i),btn(' 拒绝',720+i,'red')) for i in range(1,8)],
          note('已递出，等待雪莉选择。'))
    for a in (1,2):
        write('reply'+str(a),day,stop('unless score @s wi.foodask matches 1','没有待回复的送餐。'),
              'execute unless score @s wi.bond2 matches 1 run return 0','execute unless score @s wi.hearts2 matches 0 run return 0',
              stop('unless items entity @s container.* '+has(42)+' unless items entity @s weapon.offhand '+has(42),'先领专用餐。'),me('foodask',2),'clear @s '+has(42)+' 1',
              note('雪莉'+('接过了餐。' if a==1 else '摇摇头，没有收下。')+'你已转达心意，任务完成。'),
              me('bond2',2),'function wi:quest/endbond2',tell(host(1),tx('已回应送餐。')))
    for i in range(1,8):
        target=participant(i)
        for j in (1,2):
            menu.append(f'execute if score @s wi matches 700 if entity @s[tag=wi.staff,tag=wi.n{8+j}] if score @s wi.targetq matches {i} run return run function wi:duo/desk{j}_{i}')
            write(f'desk{j}_{i}',stop('unless entity '+target,'对方不在线或暂不能办理。'),'tag @s add wi.clerk',
                  'execute unless entity '+target.replace('limit=1','distance=..5,limit=1')+' run '+note('请让对方来到五格内。'),
                  f'execute as {target} at @s run function wi:duo/exchange{j}','tag @s remove wi.clerk',f'function wi:duo/status{j}')
            menu.extend([f'execute if score @s wi matches {code} if entity @s[tag=wi.n9,tag=wi.staff] '+extra+f'run return run execute as {target} at @s run function wi:duo/reply{j}' for code,extra in [(700+j,f'if score @s wi.targetq matches {i} '),(700+j*10+i,'')]])
    menu.extend([action(703,'claim'),action(704,'ask'),action(705,'bottle'),action(783,'install')])
    write('menu','execute unless score #phase wi.sys matches 1..2 run return 0','execute if entity @s[gamemode=spectator] run return 0',menu)
    write('claim',day,'execute if score #scarfGiven wi.sys matches 1 run return run scoreboard players set @s wi.scarf 0',stop('unless score @s wi.scarf matches 1','尚无待领取的围巾。'),
          'function wi:field/space','execute unless score @s wi.space matches 1 run return run '+say(tx('背包满了，空出一格后'),btn(' 补领奖励',703)),note('溯源将她的围巾交到了你手上。'),'give @s leather_helmet[dyed_color=11546150,custom_name={text:"她的围巾",italic:false,color:"red"},custom_data={id:"her_scarf",wi_proof:44},enchantment_glint_override=true]',
          setv('scarfGiven',1),'scoreboard players set @a[scores={wi.scarf=1}] wi.scarf 0',me('scarf',2),'function wi:duo/peace')
    log.extend(['execute if score @s wi.scarf matches 1 run '+say(btn('补领溯源的奖励',703)),
                'execute if score @s wi.bond1 matches 1 if score @s wi.hearts1 matches 0 run '+say(btn('补领墨水瓶',705))])
    write('peace','execute if score #peace wi.sys matches 1 run return 0',setv('peace',1),'function wi:grade/peace',setv('fact0',1),setv('war'),
          tell('@a',tx('「这条围巾，她总是分给我一半。」雪莉接过围巾的一角。两人和好，所有未完成的暗杀撤销。','light_purple')),
          'execute as @a[tag=wi.player] at @s run function wi:duo/truce')
    write('truce','execute if score @s wi.hunt1 matches 1 run function wi:duo/accept',
          'execute if score @s wi.hunt2 matches 1 run function wi:duo/restore')
    write('accept',me('hunt1'),me('task1',2),me('find1',2),'scoreboard players operation #quest1 wi.sys = #round wi.sys','function wi:grade/quest1',
          say(tx('接受和好 · 雪莉请你留下来一起毕业。'),btn(' 到她身边领取蓝色糖霜',366)))
    write('restore',me('hunt2'),note('停战。溯源恢复毕业合照委托，已有的底片进度保留。'),'function wi:field/directions2')
    write('switch','execute unless score @s wi.task2 matches 1 run return 0','execute if score @s wi.hunt2 matches 1 run return 0','function wi:duo/issue2')
    for j in (1,2):
        victim=who[3-j];name=who[j]
        line=name+'的委托 · 亲手击杀'+victim+'，完成后获得撤离线索。'
        dialog('hunt'+str(j),name+' · 秘密委托',[line,'有人领走围巾，未完成的暗杀立即撤销。'],[('日常',315+j),('好感任务',325+j),('好感与领奖',346),('接取日常',800+j),('任务管理',810+j)],back=300)
        write(f'issue{j}',(['execute if score #peace wi.sys matches 1 run return run function wi:duo/accept',setv('war',1),
              'execute as @a[tag=wi.player] at @s run function wi:duo/switch',tell(host(2),tx('雪莉已发布追杀委托。未核验的毕业合照改为反击雪莉。'))] if j==1 else []),
              me('task'+str(j),1),me('hunt'+str(j),1),note(line,'red'),clerk('委托已送达。'))
        log.append(f'execute if score @s wi.hunt{j} matches 1 run '+note(line,'red'))
        hint='第三天中午12点开放60秒。'+('热气球入口 106 124 -42，穿过屏障到 110 124 -42，限2人。' if j==1 else '直升机坪 138 125 -146，站在 H 圆圈内（含边缘），限4人。')+'先到先得。'
        log.append(f'execute if score @s wi.hunt{j} matches 2 run '+note(hint))
        event('duel'+str(j),'player_killed_entity',identity('n'+str(11-j)),f'function wi:duo/win{j}')
        write(f'win{j}',day,'execute if score #peace wi.sys matches 1 run return 0',f'execute unless score @s wi.hunt{j} matches 1 run return 0',
              f'execute unless score @s wi.task{j} matches 1 run return 0',me('hunt'+str(j),2),me('task'+str(j),2),me('find'+str(j),2),
              ['clear @s amethyst_shard[custom_data~{wi_proof:3}]'] if j==2 else [],f'scoreboard players operation #quest{j} wi.sys = #round wi.sys',f'function wi:grade/quest{j}',note(hint,'aqua'),
              say(tx('委托完成。'),btn(' 到'+name+'身边领取'+tasks[j][2],365+j)))
    write('log',log,'execute if score #day wi.sys matches 3 if score #phase wi.sys matches 1 unless score #festival wi.sys matches 4 run '+say(tx('第三天白昼剩余 '),global_score('#remain'),tx(' 秒 · 900 秒时为正午。')))
    # Phase clock is 1800 seconds. Keep the door chunk loaded until the last block is restored.
    chef='@a[tag=wi.staff,tag=wi.n11,tag=!wi.out,scores={wi.seat=11}]'
    button='-74 125 76'
    anchor='-75 125 76'
    door='-75 124 77'
    write('install','dialog clear @s','execute unless score #started wi.sys matches 1 run return 0',
          'execute unless entity @s[tag=wi.staff,tag=wi.n11,tag=!wi.out,tag=!wi.exchange,gamemode=!spectator,scores={wi.seat=11}] run return 0',
          *check('if score #ship wi.sys matches 2','本局已安装，学生按按钮进舱即可撤离。'),
          *check('if score #ship wi.sys matches 1','正在安装，请稍候。'),
          'execute in minecraft:overworld store success score #shipload wi.sys run forceload add -74 76',
          setv('shipwait',200),setv('ship',1),'execute in minecraft:overworld run function wi:duo/mount')
    write('unload','execute if score #shipload wi.sys matches 1 run forceload remove -74 76',setv('shipload'))
    write('mount','scoreboard players remove #shipwait wi.sys 1',
          'execute if score #shipwait wi.sys matches 1.. unless loaded '+button+' run return 0',
          'execute if block '+anchor+' chiseled_tuff_bricks if block '+door+' iron_door if block '+button+' air run setblock '+button+' stone_button[face=wall,facing=east]',
          setv('ship'),'execute if block '+button+' stone_button[face=wall,facing=east] run '+setv('ship',2),
          'execute if score #ship wi.sys matches 2 run '+tell(chef,tx('船舱按钮已安装在西岸 -74 125 76。按下开门，进舱撤离，不限人数。','green')),
          'execute unless score #ship wi.sys matches 2 run '+tell(chef,tx('未能安装。请检查船舱铁门及雕纹砖前的空位，再试一次。','red')),
          'function wi:duo/unload')
    write('ship','execute if score #ship wi.sys matches 1 run function wi:duo/mount',
          'execute unless score #ship wi.sys matches 2 run return 0',
          'scoreboard players set @a[scores={wi.leftDock=1..}] wi.aboard 0',
          'scoreboard players reset @a[scores={wi.leftDock=1..}] wi.leftDock',
          'execute as @a[scores={wi.aboard=1..}] at @s unless predicate wi:cabin run function wi:duo/ashore',
          'execute as @a[scores={wi.aboard=1..}] unless entity @s'+players[2:]+' run scoreboard players set @s wi.aboard 0',
          'execute as '+players+' at @s if predicate wi:cabin run function wi:duo/aboard')
    # Feet inside the west wall of the iron door. Include both ends of the cabin.
    put('data/wi/predicate/cabin.json',dict(condition='minecraft:location_check',predicate=dict(
        dimension='minecraft:overworld',position=dict(x=dict(min=-83,max=-75.00001),
        y=dict(min=123.5,max=127.99),z=dict(min=68,max=83.99999)))))
    write('ashore',me('aboard'), 'title @s actionbar '+js(tx('已离开船舱 · 撤离倒计时重置','yellow')))
    write('aboard','execute if entity @s[nbt={Health:0.0f}] run return run '+me('aboard'),
          'scoreboard players add @s wi.aboard 1',
          'execute if score @s wi.aboard matches 600.. run return run function wi:duo/sail',
          [f'execute if score @s wi.aboard matches {1+i*20} run title @s actionbar '+js(tx(f'船舱撤离 · {30-i} 秒  |  离开重计 · 撤离后仅可旁观','gold')) for i in range(30)])
    write('sail','execute if entity @s[nbt={Health:0.0f}] run return 0',me('route',3),
          'tag @s add wi.out','tag @s add wi.fallen','tag @s remove wi.actor','gamemode spectator @s',
          'title @s title '+js(tx('撤离成功 · 船舱','gold')),note('已乘船离岛。进入观战，等全场结束一起结算。'))
    put('data/wi/tags/block/helipad.json',dict(values=['minecraft:'+key+'_concrete' for key in ('black','gray','white')]))

    gate='106 124 -44 108 128 -40'
    write('reset','execute in minecraft:overworld run function wi:duo/shut','execute in minecraft:overworld run function wi:duo/unload',[setv(k) for k in keys])
    write('shut','execute unless score #armed wi.sys matches 1 run return 0',
          'execute if score #open wi.sys matches 1 as @a[tag=!wi.out,gamemode=!spectator,x=106,y=124,z=-44,dx=27,dy=4,dz=5] run tp @s 104.5 124 -41.5',
          'fill '+gate+' barrier replace air','forceload remove 106 -42',setv('armed'),setv('left'),setv('open',2))
    write('arm','forceload add 106 -42',setv('armed',1))
    write('open','time set noon','fill '+gate+' air replace barrier',setv('left',1200),setv('open',1))
    write('clock','execute unless score #phase wi.sys matches 1 run return run function wi:duo/shut',
          'execute if score #pause wi.sys matches 1 run return 0',
          'execute if score #open wi.sys matches 2 run return 0',
          'execute if score #remain wi.sys matches ..960 unless score #armed wi.sys matches 1 run function wi:duo/arm',
          'execute if score #remain wi.sys matches ..900 if score #open wi.sys matches 0 if block 106 124 -42 barrier run function wi:duo/open',
          'execute unless score #open wi.sys matches 1 run return 0',
          'function wi:duo/board','scoreboard players remove #left wi.sys 1',
          'execute if score #left wi.sys matches ..0 run function wi:duo/shut')
    board=[]
    for j,(pos,r,cap,name) in enumerate([('110 124 -42',2,2,'热气球'),('138.5 125 -145.5',5,4,'直升机')],1):
        if j==2:
            board.append('execute as '+players.replace(']',',x=132,y=125,z=-152,dx=12,dy=1,dz=12]')+' at @s positioned ~ 124 ~ if block ~ ~ ~ #wi:helipad run function wi:duo/ride2')
        else:board.append(f'execute positioned {pos} as '+players.replace(']',f',distance=..{r}]')+f' at @s run function wi:duo/ride{j}')
        board.append(f'execute if score #tick wi.sys matches 0 positioned {pos} run title @a[distance=..10,tag=wi.player,tag=!wi.out] actionbar '+js(['',tx(name+' · 已登乘 '),global_score('#used'+str(j)),tx('/'+str(cap)+' · '),global_score('#secs'),tx('秒')]))
        write(f'ride{j}','execute if entity @s[nbt={Health:0.0f}] run return 0',f'execute if score #used{j} wi.sys matches {cap}.. run return 0',
              f'scoreboard players add #used{j} wi.sys 1',me('route',j),'tag @s add wi.out','tag @s add wi.fallen','tag @s remove wi.actor',
              'gamemode spectator @s','title @s title '+js(tx('撤离成功 · '+name,'gold')),note('进入观战。等全场结束一起结算。'))
    write('board','scoreboard players operation #secs wi.sys = #left wi.sys','scoreboard players add #secs wi.sys 19','scoreboard players set #twenty wi.sys 20','scoreboard players operation #secs wi.sys /= #twenty wi.sys',board)
    write('tick','execute if score #day wi.sys matches 3 run function wi:duo/clock',
          'execute unless score #phase wi.sys matches 1..2 run return 0',
          'execute if score #ship wi.sys matches 1.. run function wi:duo/ship',
          'execute as @a[tag=wi.player,scores={wi.daily2=1,wi.today2=0,wi.outside=..1199}] at @s run function wi:duo/outside',
          'execute unless score #tick wi.sys matches 0 run return 0',
          ['execute unless score #peace wi.sys matches 1 as @a[tag=wi.player] if items entity @s '+where+' leather_helmet[custom_data~{id:"her_scarf"}] run function wi:duo/peace' for where in ['container.*','weapon.offhand','armor.head']],
          'execute if score #peace wi.sys matches 1 as @a[tag=wi.player] at @s run function wi:duo/truce',
          'execute if score #war wi.sys matches 1 as @a[tag=wi.player,scores={wi.task2=1,wi.hunt2=0}] at @s run function wi:duo/switch',
          [f'execute if score #count{j} wi.sys matches 5 as {players} at @s run function wi:duo/auto{j}' for j in (1,2)])
duo()
