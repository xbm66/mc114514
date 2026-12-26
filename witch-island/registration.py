pages=['魔女岛 · 身份簿\n\n右键书写，点完成保存。\n别用原版签名锁住书页。\n\n潜行右键打开登记菜单\n选编号、配点和魔法。\n准备后按入监按钮。\n\n玩家名：\n角色名：','外貌描述\n\n','被带上岛之前\n我的背景故事\n\n','常态魔法的表现\n\n','魔女化时的表现\n\n','岛上的重要经历\n\n','羁绊与宿敌\n\n','备注\n\n']
item='minecraft:writable_book[minecraft:custom_data={wi_card:1b},minecraft:custom_name={text:"身份簿 · 潜行右键登记",italic:false,color:"aqua"},minecraft:writable_book_content='+js(dict(pages=pages))+']'
fn('sheet/book','tag @s add wi.cardgiven',f'execute unless items entity @s inventory.* *[minecraft:custom_data~{{wi_card:1b}}] unless items entity @s hotbar.* *[minecraft:custom_data~{{wi_card:1b}}] unless items entity @s weapon.offhand *[minecraft:custom_data~{{wi_card:1b}}] run give @s {item}',
   note('身份簿 · 右键写人设，点完成保存。潜行右键选编号、属性和魔法。','aqua'))
fn('sheet/open','execute if entity @s[tag=wi.player] run return run dialog show @s wi:inplay','function wi:card')
dialog('inplay','身份簿  /  岛上记录',['数值已锁定，人物描述可以继续写。'],[('查看车卡',1),('魔法菜单',7),('补领放大镜',9) if 'find0' in obj else ('附近调查',9),('补领手册',55),('补领手杖',8),('我的任务',300)])
fn('card','execute if entity @s[tag=wi.draft] run return run tag @s add wi.op_editor',
   'execute if score @s wi.slot matches 0 run return run dialog show @s wi:join',
   say(tx('预备魔女 0','light_purple'),score('wi.slot'),tx('   七项属性 · 40 点' if 'luck' in stats else '六项属性 · 25 点')),
   say(*[c for k,label in stats.items() for c in (tx(' '+label+' '),score('wi.'+k))]),
   [f'execute if score @s wi.pick matches {i} run '+note(n+' · '+desc[i],'aqua') for i,n in enumerate(spells) if i],
   say(btn('技能菜单 ',7),btn('补手杖 ',8),btn('调查簿 ',300) if 'find0' in obj else btn('调查 ',9),btn('补手册 ',55),btn('补身份簿',57)))
fn('zero',[f'scoreboard players set @s wi.{o} 0' for o in stats],('scoreboard players set @s wi.left 40' if 'luck' in stats else 'scoreboard players set @s wi.left 25'))
fn('alloc',[f'scoreboard players set @s wi.{o} {5 if "luck" in stats else 4}' for o in stats],('scoreboard players set @s wi.left 5' if 'luck' in stats else 'scoreboard players set @s wi.left 1'))
