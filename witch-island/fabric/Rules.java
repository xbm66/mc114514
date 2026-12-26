package wi;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.*;
import net.minecraft.world.level.GameType;
import net.minecraft.world.entity.Entity;
import net.minecraft.network.chat.Component;
import static wi.Powers.*;

public final class Rules {
    private Rules(){}
    // Only alpha builds register the moderator tools, never a public trigger.
    public static void commands(net.minecraft.commands.Commands registry){
        if(!net.fabricmc.loader.api.FabricLoader.getInstance().getModContainer("witch_island").orElseThrow()
            .getMetadata().getVersion().getFriendlyString().contains("alpha"))return;
        var root=net.minecraft.commands.Commands.literal("witest")
            .requires(net.minecraft.commands.Commands.hasPermission(net.minecraft.commands.Commands.LEVEL_GAMEMASTERS))
            .executes(c->{
                var help=Component.literal("§6魔女岛 · 测试台  §7点击执行，修改数值请指定玩家");
                for(String entry:new String[]{"pause 暂停","resume 继续","night 入夜","seal 碎印","heal 恢复","cd 清冷却","witch 魔女化","omen 隐匿魔女","kill 普通死亡","dead 永久死亡"}){
                    var pair=entry.split(" ");
                    help.append(Component.literal("  ["+pair[1]+"]").withStyle(st->st.withColor(0x57e7d3)
                        .withClickEvent(new net.minecraft.network.chat.ClickEvent.RunCommand("/witest "+pair[0]))));
                }
                help.append("\n§7/witest hunger 玩家 0~20   /witest mp 玩家 0~999");
                help.append("\n§b/witest key 测试钥匙  ·  skip 跳过审判阶段\n/witest take @s 编号 接日常 · hand 提交领奖 · trade 兑换 · visit 自动派发\n/witest daily|bond|quest 玩家 编号  ·  favor 玩家 编号 数值  ·  dawn\n§70 阿基  1 雪莉  2 溯源  3 小白米");
                c.getSource().sendSuccess(()->help,false);return 1;
            });
        for(String action:new String[]{"pause","resume","night","seal","heal","cd","witch","omen","kill","dead","hunger","mp"}){
            var cmd=net.minecraft.commands.Commands.literal(action);
            var target=net.minecraft.commands.Commands.argument("player",net.minecraft.commands.arguments.EntityArgument.player());
            if(action.equals("mp")||action.equals("hunger"))
                target.then(net.minecraft.commands.Commands.argument("value",com.mojang.brigadier.arguments.IntegerArgumentType.integer(0,action.equals("mp")?999:20))
                  .executes(c->debug(net.minecraft.commands.arguments.EntityArgument.getPlayer(c,"player"),action,c.getArgument("value",Integer.class))));
            else{
                cmd.executes(c->debug(c.getSource().getPlayerOrException(),action,0));
                target.executes(c->debug(net.minecraft.commands.arguments.EntityArgument.getPlayer(c,"player"),action,0));
            }
            root.then(cmd.then(target));
        }
        root.then(net.minecraft.commands.Commands.literal("dawn").executes(c->{
            var p=c.getSource().getPlayerOrException();
            int phase=Island.global(p.level().getServer(),"phase");
            if(!managed(p)||Island.global(p.level().getServer(),"court")!=0||phase<1||phase>2)return 0;
            story(p,"warden/dawn");return 1;
        }));
        for(String action:new String[]{"daily","bond","quest","favor","take","visit","trade","hand"}){
            var npc=net.minecraft.commands.Commands.argument("npc",com.mojang.brigadier.arguments.IntegerArgumentType.integer(0,3));
            if(action.equals("favor"))npc.then(net.minecraft.commands.Commands.argument("value",com.mojang.brigadier.arguments.IntegerArgumentType.integer(0,100))
                .executes(c->testQuest(net.minecraft.commands.arguments.EntityArgument.getPlayer(c,"player"),action,c.getArgument("npc",Integer.class),c.getArgument("value",Integer.class))));
            else npc.executes(c->testQuest(net.minecraft.commands.arguments.EntityArgument.getPlayer(c,"player"),action,c.getArgument("npc",Integer.class),0));
            root.then(net.minecraft.commands.Commands.literal(action).then(net.minecraft.commands.Commands.argument("player",net.minecraft.commands.arguments.EntityArgument.player()).then(npc)));
        }
        root.then(net.minecraft.commands.Commands.literal("key").executes(ctx->{
            var p=ctx.getSource().getPlayerOrException();if(!managed(p)||wi.Court.locked(p))return 0;
            story(p,"hearing/key");return 1;
        }));
        root.then(net.minecraft.commands.Commands.literal("skip").executes(ctx->{
            var p=ctx.getSource().getPlayerOrException();if(!managed(p)||!wi.Court.locked(p)&&Island.global(p.level().getServer(),"court")==0)return 0;
            Court.put(p.level().getServer(),"ctLeft",1);return 1;
        }));
        registry.getDispatcher().register(root);
    }
    private static int testQuest(ServerPlayer p,String action,int j,int amount){
        if(!managed(p)||Court.locked(p)||!Island.active(p)||!actor(p)||Island.global(p.level().getServer(),"phase")!=1)return 0;
        switch(action){
            case "favor" -> set(p,"favor"+j,amount);
            case "visit","hand","take","trade" -> {
                if(!has(p,"practice"))return 0;
                story(p,"solo/"+action+j);
            }
            case "daily" -> story(p,"missions/testday"+j);
            case "bond" -> story(p,"quest/offerbond"+j);
            case "quest" -> story(p,"quest/issue"+j);
        }
        return 1;
    }
    public static boolean talk(ServerPlayer p,ServerPlayer q){
        int j=val(q,"seat")-8;
        if(j<0||j>3||!managed(p)||!Island.active(p)||!actor(p)||!actor(q)
            ||!has(q,"staff")||has(p,"blocked")||has(p,"exchange")||p.level()!=q.level()||p.distanceToSqr(q)>25||!p.hasLineOfSight(q))return false;
        int phase=Island.global(p.level().getServer(),"phase");
        if(phase<1||phase>2)return false;
        var item=p.getMainHandItem();
        var data=item.get(net.minecraft.core.component.DataComponents.CUSTOM_DATA);
        if(!item.isEmpty()&&(data==null||!data.copyTag().contains("wi_proof")))return false;
        story(p,"handoff/"+j);return true;
    }
    private static int debug(ServerPlayer p,String action,int value){
        var s=p.level().getServer();
        if(!managed(p)||Court.locked(p)||has(p,"out")||Island.global(s,"phase")>2)return 0;
        switch(action){
            case "hunger" -> { p.getFoodData().setFoodLevel(value);p.getFoodData().setSaturation(0);set(p,"starving",0); }
            case "mp" -> set(p,"mp",Math.min(value,val(p,"max")));
            case "heal" -> { p.setHealth(p.getMaxHealth());p.getFoodData().setFoodLevel(20);set(p,"mp",val(p,"max")); }
            case "cd" -> {for(int i=1;i<=13;i++)set(p,"cd"+i,0);}
            case "pause","resume" -> {
                if(Island.global(s,"phase")!=1)return 0;
                var board=s.getScoreboard();
                board.getOrCreatePlayerScore(net.minecraft.world.scores.ScoreHolder.forNameOnly("#pause"),board.getObjective("wi.sys")).set(action.equals("pause")?1:0);
            }
            case "night" -> {if(Island.global(s,"phase")!=1)return 0;story(p,"warden/night");}
            case "seal" -> {for(var q:players(p))if(has(q,"dm")&&!has(q,"out"))story(q,"aj/break_seal");}
            case "omen" -> {if(!Island.active(p)||val(p,"witch")!=0)return 0;story(p,"omen/awaken");}
            case "witch" -> {if(!Island.active(p))return 0;story(p,"awaken");}
            case "dead","kill" -> {
                if(action.equals("dead")&&Island.active(p))story(p,"out");
                else p.kill(p.level());
            }
            default -> {return 0;}
        }
        p.sendSystemMessage(Component.literal("§6测试 · "+action));return 1;
    }
    public static boolean managed(ServerPlayer p){
        var s=p.level().getServer();
        return (has(p,"player")||has(p,"staff"))&&s.getScoreboard().getObjective("wi.mealclock")!=null
            && Island.global(s,"started")==1 && Island.global(s,"hall")==1;
    }
    public static boolean island(ServerPlayer p){
        var s=p.level().getServer();
        return s.getScoreboard().getObjective("wi.sys")!=null&&Island.global(s,"hall")==1;
    }
    public static boolean operator(ServerPlayer p){
        return island(p)&&val(p,"seat")>=8&&val(p,"seat")<=12&&!has(p,"bot")&&!has(p,"out")&&!has(p,"fallen")
            &&(has(p,"staff")||has(p,"waiting")&&val(p,"ready")==1);
    }
    private static final java.util.Map<ServerPlayer,Boolean> roles=new java.util.WeakHashMap<>();
    static void role(ServerPlayer p){
        if(has(p,"bot"))return;
        boolean enabled=operator(p);
        Boolean old=roles.put(p,enabled);
        if(old!=null&&old==enabled)return;
        if(enabled||Boolean.TRUE.equals(old))p.level().getServer().getCommands().sendCommands(p);
        if(enabled)p.sendSystemMessage(Component.literal("§6工作人员 · 已开放光影设置和本局游戏管理指令。"));
    }
    public static boolean egg(Entity e){
        var pos=e.blockPosition();
        return (pos.getX()==-45&&pos.getY()==126&&(pos.getZ()==-114||pos.getZ()==-94||pos.getZ()==-74))||e.getTags().contains("wi.egg")||e.getTags().contains("wi.easter")||
            pos.equals(new net.minecraft.core.BlockPos(-31,126,-29))||pos.equals(new net.minecraft.core.BlockPos(1,140,-62));
    }
    public static boolean protect(Entity e){
        if(!(e.level() instanceof net.minecraft.server.level.ServerLevel l)||l.getServer().getScoreboard().getObjective("wi.sys")==null||Island.global(l.getServer(),"hall")!=1)return false;
        return e.getType()==net.minecraft.world.entity.EntityType.PAINTING||e instanceof net.minecraft.world.entity.decoration.ItemFrame&&!egg(e);
    }
    public static boolean shield(ServerPlayer target,Entity from){
        if(island(target)&&Island.global(target.level().getServer(),"started")==0)return true;
        if(from instanceof ServerPlayer a && a!=target && has(a,"staff")&&managed(a)){
            if(val(a,"guard")>0)set(a,"guard",0);
            if(Island.active(target)&&bound(a.getMainHandItem())&&
                (a.getMainHandItem().is(net.minecraft.world.item.Items.BLACK_DYE)||a.getMainHandItem().is(net.minecraft.world.item.Items.SPYGLASS))
                &&!a.getCooldowns().isOnCooldown(a.getMainHandItem())){
                a.getCooldowns().addCooldown(a.getMainHandItem(),400);
                target.addEffect(new MobEffectInstance(MobEffects.BLINDNESS,40,0,false,false,true));
            }
        }
        return managed(target)&&has(target,"staff")&&val(target,"guard")>0&&from!=target&&from!=null;
    }
    public static void alert(ServerPlayer p){
        if(!has(p,"staff")||val(p,"alert")>0||!managed(p)||!actor(p))return;
        set(p,"alert",600);
        p.addEffect(new MobEffectInstance(MobEffects.SPEED,60,0,false,false,true));
        p.sendSystemMessage(Component.literal("§c受到袭击！§f 短暂加速，注意躲避。"));
    }
    private static void perk(ServerPlayer p,net.minecraft.core.Holder<MobEffect> kind,int amp){
        var e=p.getEffect(kind);
        if(e==null||e.getAmplifier()<amp)p.addEffect(new MobEffectInstance(kind,-1,amp,false,false,true));
    }
    public static void tick(ServerPlayer p){
        if(!managed(p)||has(p,"out")||!p.isAlive())return;
        var s=p.level().getServer();
        if(Island.global(s,"restarting")!=0)return;
        int phase=Island.global(s,"phase");
        if(phase!=1&&phase!=2)return;
        if(!p.isSpectator()&&p.level()==s.overworld()&&p.getX()>=-29&&p.getX()<-14&&p.getZ()>=-144&&p.getZ()<-126&&p.getY()>=107&&p.getY()<116){
            int cold=val(p,"cold")+1;set(p,"cold",cold);
            if(cold==1||cold==3000)p.sendSystemMessage(Component.literal(cold==1?"§b冰窟刺骨。连续停留三分钟后会冻伤。":"§b指尖已失去知觉。还剩 30 秒。"));
            if(cold>3600&&(cold-3601)%40==0){
                p.displayClientMessage(Component.literal("§b冻伤 · 尽快离开冰窟"),true);
                p.hurtServer(p.level(),p.damageSources().freeze(),2);
            }
        }else if(val(p,"cold")!=0)set(p,"cold",0);
        if(has(p,"staff")){
            if(val(p,"guard")>0)set(p,"guard",val(p,"guard")-1);
            if(val(p,"alert")>0)set(p,"alert",val(p,"alert")-1);
            boolean dm=has(p,"dm");
            if(dm&&val(p,"broken")==1){
                perk(p,MobEffects.GLOWING,0);
                p.removeTag("wi.patrol");p.removeTag("wi.watch");
                if(p.gameMode.getGameModeForPlayer()!=GameType.ADVENTURE)p.setGameMode(GameType.ADVENTURE);
                var ab=p.getAbilities();
                if(ab.flying||ab.mayfly){
                    ab.flying=false;ab.mayfly=false;p.onUpdateAbilities();
                    p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,80,0,false,false,false));
                }
                p.removeEffect(MobEffects.REGENERATION);
                var e=p.getEffect(MobEffects.RESISTANCE);
                if(e!=null&&e.getAmplifier()>1)p.removeEffect(MobEffects.RESISTANCE);
                perk(p,MobEffects.RESISTANCE,1);perk(p,MobEffects.WEAKNESS,1);perk(p,MobEffects.SLOWNESS,0);
            }else{
                perk(p,MobEffects.REGENERATION,dm?1:0);
                if(dm)perk(p,MobEffects.RESISTANCE,4);
            }
            p.getFoodData().setFoodLevel(20);
            return;
        }
        if(!actor(p)||p.isCreative()||phase!=1||Island.global(s,"pause")!=0)return;
        var food=p.getFoodData();
        int clock=val(p,"mealclock")+1,run=val(p,"runclock")+(p.isSprinting()?1:0),casts=val(p,"spellmeal");
        int due=clock/1800+run/900+casts/5;
        set(p,"mealclock",clock%1800);
        if(p.isSprinting())set(p,"runclock",run%900);
        if(casts>=5)set(p,"spellmeal",casts%5);
        if(due>0){
            int old=food.getFoodLevel();
            food.setFoodLevel(Math.max(0,old-due));
            food.setSaturation(0);
            if(old>10&&food.getFoodLevel()<=10)p.sendSystemMessage(Component.literal("§6肚子有点饿了。去食堂点绿光领一碗糊粥吧。"));
        }
        int left=food.getFoodLevel();
        if(left<=6&&p.isSprinting())p.setSprinting(false);
        if(left<=3&&clock%20==0){
            for(var effect:java.util.List.of(MobEffects.SLOWNESS,MobEffects.WEAKNESS))
                p.addEffect(new MobEffectInstance(effect,25,0,false,false,true));
        }
        int timer=left==0?val(p,"starving")+1:0;
        if(timer>=200&&p.getHealth()>1)p.setHealth(Math.max(1,p.getHealth()-1));
        if(timer!=0||val(p,"starving")!=0)set(p,"starving",timer%200);
    }
}
