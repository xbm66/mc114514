
package wi;

import static wi.Powers.*;
import net.minecraft.world.phys.Vec3;
import java.util.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.network.chat.*;
import net.minecraft.commands.Commands;
import net.minecraft.world.level.GameType;
import net.minecraft.world.scores.ScoreHolder;

// The round, phase, remaining ticks, ballots and return points survive a clean server restart.
public final class Court {
    private static final int[][] SEATS={{-6,-109},{-4,-109},{-2,-108},{-1,-106},{-1,-104},{-1,-102},{-4,-99},{-6,-99},{-8,-99},{-11,-102},{-11,-104},{-11,-106}};
    static int get(MinecraftServer s,String k){return Island.global(s,k);}
    static void put(MinecraftServer s,String k,int v){
        var b=s.getScoreboard();b.getOrCreatePlayerScore(ScoreHolder.forNameOnly("#"+k),b.getObjective("wi.sys")).set(v);
    }
    static MinecraftServer server(ServerPlayer p){return p.level().getServer();}
    static int seat(ServerPlayer p){return val(p,"seat");}
    static boolean alive(ServerPlayer p){
        return Rules.managed(p)&&!has(p,"bot")&&!has(p,"out")&&!has(p,"fallen")&&!p.isSpectator()&&p.isAlive()&&seat(p)>0&&seat(p)<=12;
    }
    static ServerPlayer person(MinecraftServer s,int i){
        for(var p:s.getPlayerList().getPlayers())if(seat(p)==i&&alive(p))return p;
        return null;
    }
    static String label(MinecraftServer s,int i){
        var p=person(s,i);return i+"号 "+(p==null?"离线":p.getGameProfile().name());
    }
    static void all(MinecraftServer s,String text){
        for(var p:s.getPlayerList().getPlayers())if(Rules.managed(p))p.sendSystemMessage(Component.literal("§6圆厅  §f"+text));
    }
    static void link(ServerPlayer p,String title,String action){
        p.sendSystemMessage(Component.literal("§b〔"+title+"〕").withStyle(st->st.withClickEvent(new ClickEvent.RunCommand("/wi_court "+action))));
    }
    public static boolean locked(ServerPlayer p){return get(server(p),"court")>=3&&Rules.managed(p);}
    public static boolean mute(ServerPlayer p){
        if(!locked(p))return false;
        var s=server(p);
        if(alive(p)&&(seat(p)==12||get(s,"court")==4||get(s,"court")==3&&seat(p)==get(s,"speaker")))return false;
        p.sendSystemMessage(Component.literal("§7当前不是你的发言时间。"));return true;
    }
    public static void mark(ServerPlayer p){
        for(var e:p.level().getEntities(p,p.getBoundingBox().inflate(2),x->x.getTags().contains("wi.body."+p.getUUID())&&!x.getTags().contains("wi.reported")))e.addTag("wi.reportable");
        if(seat(p)>=8&&seat(p)<=11)put(server(p),"lostNpc"+seat(p),1);
    }
    static boolean valid(ServerPlayer p,Entity e){
        return e!=null&&e.isAlive()&&e.getTags().contains("wi.reportable")&&!e.getTags().contains("wi.reported")&&e.distanceToSqr(p)<=25;
    }
    public static boolean inspect(ServerPlayer p,Entity e){
        if(!alive(p)||!valid(p,e))return false;
        if(p.isShiftKeyDown()&&p.getMainHandItem().isEmpty()&&get(server(p),"court")==0&&get(server(p),"phase")==1)return Trace.clean(p,e);
        p.sendSystemMessage(Component.literal("§7潜行空手右击可掩盖血迹，遗体仍可被上报。"));
        p.sendSystemMessage(Component.literal("§c警告 · 上报后将召开审判。全员弃票则无人出局。"));
        link(p,"我想报告这具遗体","ask "+e.getUUID());return true;
    }
    private static final class Dot {
        int id,expires,sense,color;
        boolean visible;
        net.minecraft.network.protocol.game.ClientboundAddEntityPacket spawn;
        net.minecraft.network.protocol.game.ClientboundSetEntityDataPacket meta;
        void show(ServerPlayer p,boolean on){
            if(visible==on)return;
            if(on){p.connection.send(spawn);p.connection.send(meta);}
            else p.connection.send(new net.minecraft.network.protocol.game.ClientboundRemoveEntitiesPacket(id));
            visible=on;
        }
    }
    private static final Map<ServerPlayer,Map<Vec3,Dot>> dots=new WeakHashMap<>();
    static int dot(ServerPlayer p,Vec3 pos,int color){
        if(!Island.active(p)||p.isSpectator()||p.distanceToSqr(pos)>4096)return 0;
        var active=dots.computeIfAbsent(p,key->new HashMap<>());
        int expires=server(p).getTickCount()+28;
        var prev=active.get(pos);
        int sense=Math.clamp(val(p,"sense"),0,20);
        if(prev!=null){
            if(prev.sense==sense&&prev.color==color){prev.expires=expires;return 1;}
            prev.show(p,false);
        }
        var label=new net.minecraft.world.entity.Display.TextDisplay(net.minecraft.world.entity.EntityType.TEXT_DISPLAY,p.level());
        var tag=new net.minecraft.nbt.CompoundTag();
        var text=new net.minecraft.nbt.CompoundTag();
        text.putString("text","◆");text.putString("color",String.format("#%06x",color));tag.put("text",text);
        tag.putString("billboard","center");tag.putInt("background",0);
        var brightness=new net.minecraft.nbt.CompoundTag();brightness.putInt("sky",15);brightness.putInt("block",15);tag.put("brightness",brightness);
        float scale=.42f+1.55f*(float)Math.pow(sense/20f,1.2);
        var mat=new net.minecraft.nbt.ListTag();
        for(int i=0;i<16;i++)mat.add(net.minecraft.nbt.FloatTag.valueOf(i==15?1:i%5==0?scale:0));
        tag.put("transformation",mat);
        label.load(net.minecraft.world.level.storage.TagValueInput.create(net.minecraft.util.ProblemReporter.DISCARDING,p.registryAccess(),tag));
        label.setPos(pos.add(0,-.13*scale,0));
        var data=label.getEntityData().getNonDefaultValues();
        if(data==null)return 0;
        var dot=new Dot();
        dot.id=label.getId();dot.expires=expires;dot.sense=sense;dot.color=color;
        dot.spawn=new net.minecraft.network.protocol.game.ClientboundAddEntityPacket(label.getId(),label.getUUID(),label.getX(),label.getY(),label.getZ(),0,0,label.getType(),0,Vec3.ZERO,0);
        dot.meta=new net.minecraft.network.protocol.game.ClientboundSetEntityDataPacket(label.getId(),data);
        dot.show(p,true);
        active.put(pos,dot);return 1;
    }
    static void expire(ServerPlayer p,int now){
        var map=dots.get(p);if(map==null)return;
        map.values().removeIf(dot->{
            boolean keep=dot.expires>now&&alive(p)&&!locked(p);
            dot.show(p,keep&&Math.floorMod(now+dot.id*7,34)<(dot.sense<4?18:27));
            return !keep;
        });
    }
    static void clock(MinecraftServer s){
        if(get(s,"shatter")==1)return;
        if(get(s,"hall")!=1||get(s,"started")!=1)return;
        int phase=get(s,"phase"),remain=get(s,"remain");
        if(phase!=1&&phase!=2)return;
        int t=phase==1?500+Math.clamp(1800-remain,0,1800)*11000/1800:
            get(s,"day")==3?13000+Math.clamp(300-remain,0,300)*9500/300:
            get(s,"sealed")==1?20000+Math.clamp(60-remain,0,60)*3000/60:13000+Math.clamp(120-remain,0,120)*7000/120;
        var world=s.overworld();
        world.setDayTime(Math.floorDiv(world.getDayTime(),24000L)*24000L+t);
    }

    public static void commands(Commands c){
        c.getDispatcher().register(Commands.literal("wi_dot").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
            .then(Commands.argument("rgb",com.mojang.brigadier.arguments.IntegerArgumentType.integer(0,16777215))
            .executes(ctx->dot(ctx.getSource().getPlayerOrException(),ctx.getSource().getPosition(),ctx.getArgument("rgb",Integer.class)))));
        c.getDispatcher().register(Commands.literal("wi_court").then(Commands.argument("action",com.mojang.brigadier.arguments.StringArgumentType.greedyString())
            .executes(ctx->act(ctx.getSource().getPlayerOrException(),ctx.getArgument("action",String.class)))));
        Journal.commands(c);
    }
    public static int act(ServerPlayer p,String cmd){
        var s=server(p);int stage=get(s,"court"),id=seat(p);
        if(cmd.equals("record")&&stage>=3&&get(s,"cases")>0){
            Trace.send(p,Trace.report(s));return 1;
        }
        if(!alive(p))return 0;
        if(id==12&&has(p,"dm")&&stage>=3){
            if(cmd.equals("skip")&&stage<=4){startVote(s,5,get(s,"jury"));return 1;}
            if(cmd.equals("pause")||cmd.equals("resume")||cmd.equals("more")||cmd.equals("less")){
                if(cmd.equals("pause")||cmd.equals("resume"))put(s,"ctPause",cmd.equals("pause")?1:0);
                else put(s,"ctLeft",Math.clamp(get(s,"ctLeft")+(cmd.equals("more")?600:-600),20,36000));
                all(s,"主持调整 · 余 "+get(s,"ctLeft")/20+" 秒"+(get(s,"ctPause")==1?"（暂停）":""));
                return 1;
            }
        }
        if(stage==0&&(get(s,"phase")<1||get(s,"phase")>2)){
            p.sendSystemMessage(Component.literal("§7请在终评开始前报告。"));return 0;
        }
        if(cmd.equals("open")&&stage==1&&id==12){announce(s);return 1;}
        if(cmd.equals("ballot")&&stage>=5){ballot(p);return 1;}
        if(cmd.startsWith("vote ")&&stage>=5){
            String[] fields=cmd.split(" ");
            if(fields.length!=3||!fields[1].equals(""+get(s,"poll"))||!fields[2].matches("[0-9]|1[01]"))return 0;
            int target=Integer.parseInt(fields[2]);
            if(target==0?stage==7:(get(s,"choices")&(1<<target))==0)return 0;
            if(stage==7){if(id!=12)return 0;finish(s,target);return 1;}
            if(id==12||(get(s,"jury")&(1<<id))==0||get(s,"vote"+id)!=0)return 0;
            put(s,"vote"+id,target==0?12:target);p.sendSystemMessage(Component.literal("§a选票已封存。"));return 1;
        }
        if(stage>=3)return 0;
        if(cmd.equals("near")){
            var closest=p.level().getEntities(p,p.getBoundingBox().inflate(5),x->valid(p,x)).stream().min(java.util.Comparator.comparingDouble(e->p.distanceToSqr(e)));
            if(closest.isPresent()&&inspect(p,closest.get()))return 1;
            p.sendSystemMessage(Component.literal("§7五格内没有可上报的永久遗体。"));return 0;
        }
        String[] a=cmd.split(" ");if(a.length!=2)return 0;
        Entity e;
        try{e=p.level().getEntity(UUID.fromString(a[1]));}catch(IllegalArgumentException ex){return 0;}
        if(!valid(p,e)){p.sendSystemMessage(Component.literal("§7请回到遗体五格内，已上报的遗体不能重复上报。"));return 0;}
        
        if(s.getPlayerList().getPlayers().stream().noneMatch(q->alive(q)&&seat(q)<12)){
            p.sendSystemMessage(Component.literal("没有可参审人员，无法报告。"));return 0;
        }
        String token="wi.ask."+p.getUUID();
        if(a[0].equals("ask")){
            e.addTag(token);link(p,"最后确认 · 点击上报，审判可弃票","report "+e.getUUID());return 1;
        }
        if(!a[0].equals("report")||!e.removeTag(token))return 0;
        int jury=0;
        for(var q:s.getPlayerList().getPlayers())if(alive(q)&&seat(q)<12)jury|=1<<seat(q);
        put(s,"reportedJury",jury);
        if(stage==0)put(s,"caseCount",0);
        Trace.file(s,e);e.addTag("wi.reported");
        if(stage>0){
            if(stage==1)put(s,"extraWait",get(s,"extraWait")+30);
            else put(s,"ctLeft",get(s,"ctLeft")+600);
            all(s,"新增遗体报告，开庭延后 30 秒。本案共 "+get(s,"caseCount")+" 份报告。");
            return 1;
        }
        put(s,"extraWait",0);stage(s,1,120);
        all(s,"收到遗体报告，等待主持人召集。请做好投票准备。");
        var dm=person(s,12);
        if(dm==null)announce(s);else link(dm,"通知所有人一分钟后开庭 · 最迟两分钟自动公告","open");
        return 1;
    }
    static void stage(MinecraftServer s,int stage,int sec){put(s,"ctPause",0);
        if(stage>=3){
            var dm=person(s,12);
            if(dm!=null){
                link(dm,"暂停","pause");link(dm,"继续","resume");link(dm,"加 30 秒","more");link(dm,"减 30 秒","less");
                if(stage<=4)link(dm,"跳过发言，直接投票","skip");
            }
        }
        put(s,"court",stage);put(s,"ctLeft",sec*20);}
    static void announce(MinecraftServer s){int delay=60+get(s,"extraWait");stage(s,2,delay);all(s,delay+" 秒后传送至北侧圆厅。允许弃票。");}
    static void seatAt(ServerPlayer p){
        int[] pos=SEATS[seat(p)-1];double x=pos[0]+.5,z=pos[1]+.5;
        p.teleportTo(x,126,z);p.setYRot((float)Math.toDegrees(Math.atan2(x+5.5,-103.5-z)));p.setXRot(0);p.setDeltaMovement(0,0,0);
    }
    static void remember(MinecraftServer s,ServerPlayer p){
            int i=seat(p);
            p.addTag("wi.hearing");p.closeContainer();p.stopUsingItem();p.stopRiding();
            put(s,"rx"+i,(int)Math.round(p.getX()*1000));put(s,"ry"+i,(int)Math.round(p.getY()*1000));put(s,"rz"+i,(int)Math.round(p.getZ()*1000));
            put(s,"ryaw"+i,(int)p.getYRot());put(s,"rpitch"+i,(int)p.getXRot());put(s,"back"+i,1);
            put(s,"fire"+i,p.getRemainingFireTicks());p.setRemainingFireTicks(0);
    }
    static void gate(MinecraftServer s,boolean close){
        var level=s.overworld();
        for(int z=-105;z<=-103;z++)for(int y=126;y<=128;y++){
            var pos=new net.minecraft.core.BlockPos(10,y,z);
            var state=level.getBlockState(pos);
            var block=net.minecraft.world.level.block.Blocks.BARRIER;
            String key="ctDoor"+y+"_"+(-z);
            if(close&&state.isAir()){level.setBlockAndUpdate(pos,block.defaultBlockState());put(s,key,1);}
            if(!close&&get(s,key)==1){
                if(state.is(block))level.setBlockAndUpdate(pos,net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());
                put(s,key,0);
            }
        }
    }
    static String totals(MinecraftServer s){
        int[] n=new int[13];
        for(int i=1;i<=11;i++)n[get(s,"vote"+i)]++;
        StringBuilder line=new StringBuilder("  ");
        for(int i=1;i<=11;i++)if(n[i]>0)line.append(i+"号 "+n[i]+"票  ");
        return line+"弃票 "+n[12];
    }
    static void gather(MinecraftServer s){
        gate(s,true);Trace.read(s);
        int mask=get(s,"reportedJury");
        for(var q:s.getPlayerList().getPlayers())if(seat(q)>0&&seat(q)<12&&has(q,"out"))mask&=~(1<<seat(q));
        for(var p:s.getPlayerList().getPlayers())if(alive(p)){
            int i=seat(p);if(i<12)mask|=1<<i;
            remember(s,p);seatAt(p);
        }
        put(s,"jury",mask);put(s,"speaker",0);next(s);
    }
    static void next(MinecraftServer s){
        for(int i=get(s,"speaker")+1;i<=11;i++)if((get(s,"jury")&(1<<i))!=0&&person(s,i)!=null){
            put(s,"speaker",i);stage(s,3,45);all(s,label(s,i)+" 发言 · 45 秒");return;
        }
        stage(s,4,180);all(s,"自由讨论 · 3 分钟。稍后在聊天框匿名投票。");
    }
    static void ballot(ServerPlayer p){
        var s=server(p);boolean tie=get(s,"court")==7;
        if(tie?seat(p)!=12:(get(s,"jury")&(1<<seat(p)))==0)return;
        var msg=Component.literal(tie?"§6裁决 ":"§6投票 ");
        for(int i=1;i<=11;i++)if((get(s,"choices")&(1<<i))!=0){
            String cmd="/wi_court vote "+get(s,"poll")+" "+i;
            msg.append(Component.literal("§b["+label(s,i)+"]  ").withStyle(st->st.withClickEvent(new ClickEvent.RunCommand(cmd))));
        }
        if(!tie)msg.append(Component.literal("§7[弃票]").withStyle(st->st.withClickEvent(new ClickEvent.RunCommand("/wi_court vote "+get(s,"poll")+" 0"))));
        p.sendSystemMessage(msg);
    }
    static void startVote(MinecraftServer s,int step,int choices){
        if(choices==0){finish(s,0);return;}
        put(s,"choices",choices);put(s,"poll",get(s,"poll")+1);
        for(int i=1;i<=11;i++)put(s,"vote"+i,0);
        stage(s,step,45);all(s,(step==5?"匿名投票":step==6?"同票复投":"请典狱长裁决，超时抽签")+" · 45 秒");
        for(var p:s.getPlayerList().getPlayers())if(alive(p))ballot(p);
    }
    static void count(MinecraftServer s){
        int[] n=new int[13];int best=-1,mask=0;
        for(int i=1;i<=11;i++)n[get(s,"vote"+i)]++;
        for(int i=1;i<=11;i++)if((get(s,"choices")&(1<<i))!=0){
            if(n[i]>best){best=n[i];mask=0;}
            if(n[i]==best)mask|=1<<i;
        }
        if(best<=0){finish(s,0);return;}
        if(Integer.bitCount(mask)==1){finish(s,Integer.numberOfTrailingZeros(mask));return;}
        if(get(s,"court")==5){startVote(s,6,mask);return;}
        if(get(s,"court")==6&&person(s,12)!=null){startVote(s,7,mask);return;}
        for(int skip=new Random().nextInt(Integer.bitCount(mask)),i=1;i<=11;i++)
            if((mask&(1<<i))!=0&&skip--==0){finish(s,i);return;}
    }
    static void restore(ServerPlayer p){
        var s=server(p);int i=seat(p);
        if(i<1||i>12||val(p,"epoch")!=get(s,"round"))return;
        if(get(s,"back"+i)==0){
            if(get(s,"sentence"+i)==1){put(s,"sentence"+i,0);story(p,"hearing/execute");}
            return;
        }
        put(s,"back"+i,0);p.removeTag("wi.hearing");p.setRemainingFireTicks(get(s,"fire"+i));
        p.teleportTo(get(s,"rx"+i)/1000.,get(s,"ry"+i)/1000.,get(s,"rz"+i)/1000.);
        p.setYRot(get(s,"ryaw"+i));p.setXRot(get(s,"rpitch"+i));p.fallDistance=0;
        if(get(s,"sentence"+i)==1){
            put(s,"sentence"+i,0);story(p,"hearing/execute");
            if(i>=8)put(s,"lostNpc"+i,1);
        }
    }
    static void finish(MinecraftServer s,int i){
        all(s,i==0?"没有有效指认票，无人出局。":"裁决 · "+label(s,i)+" 被处刑。审判结束。");
        if(i>0){
            Finale.sentence(s,i);
            put(s,"sentence"+i,1);
            if(i>=8)put(s,"lostNpc"+i,1);
            for(String kind:new String[]{"bond","task"})for(int j=0;j<4;j++)if(get(s,kind+j)==i){
                put(s,kind+j,0);put(s,"off"+kind+j,0);
                if(kind.equals("task")&&j==1){put(s,"war",0);
                    for(var q:s.getPlayerList().getPlayers())if(val(q,"hunt2")==1)story(q,"duo/restore");
                }
            }
        }
        gate(s,false);stage(s,0,0);
        for(var p:s.getPlayerList().getPlayers())if(Rules.managed(p))restore(p);
    }
    public static boolean tick(MinecraftServer s){
        if(get(s,"started")!=1||get(s,"hall")!=1)return false;
        int phase=get(s,"court");
        if(phase==0){
            for(var p:s.getPlayerList().getPlayers())if(Rules.managed(p))restore(p);
            return false;
        }
        boolean paused=phase>=3&&get(s,"ctPause")==1&&person(s,12)!=null;int left=get(s,"ctLeft")-(paused?0:1);put(s,"ctLeft",left);
        if(phase>=3)for(var p:s.getPlayerList().getPlayers())if(alive(p)){
            if(get(s,"back"+seat(p))==0){
                remember(s,p);seatAt(p);
            }
            if(!has(p,"hearing"))p.addTag("wi.hearing");
            var trigger=s.getScoreboard().getObjective("wi");
            if(trigger!=null)s.getScoreboard().getOrCreatePlayerScore(p,trigger).set(0);
            if(Math.hypot(p.getX()+5.5,p.getZ()+103.5)>16.5||p.getX()>=10||p.getY()<123||p.getY()>140)seatAt(p);
            p.fallDistance=0;
        }
        if(left>0&&(paused?s.getTickCount()%20==0:left%20==0)){
            String[] hints={"","等待召集","准备开庭","轮流发言 · "+label(s,get(s,"speaker")),"自由讨论","匿名投票","同票复投","主持裁决"};
            for(var p:s.getPlayerList().getPlayers())if(Rules.managed(p)){
                if(phase>=3)Journal.sync(p);
                p.displayClientMessage(Component.literal("§6"+hints[phase]+"  §f"+left/20+" 秒"+(paused?" · 暂停":"")+(phase==5||phase==6?totals(s):"")),true);
                if(!paused&&phase>=5&&left%300==0&&alive(p))ballot(p);
            }
        }
        if(paused)return true;
        if(left<=0||phase==3&&person(s,get(s,"speaker"))==null)switch(phase){
            case 1->announce(s);case 2->gather(s);case 3->next(s);case 4->startVote(s,5,get(s,"jury"));default->count(s);
        }
        return phase>=3;
    }
}
