package wi;

import static wi.Powers.*;
import static wi.Court.get;
import static wi.Court.put;
import static wi.Court.server;
import net.minecraft.commands.Commands;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.network.chat.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.*;
import net.minecraft.world.level.ClipContext;

public final class Masquerade {
    private static boolean enabled(ServerPlayer p){return Court.alive(p)&&disguised(p);}
    private static boolean disguised(ServerPlayer p){
        var s=server(p);
        return has(p,"n8")&&has(p,"staff")&&val(p,"seat")==8&&Rules.managed(p)&&!has(p,"out")&&!has(p,"fallen")&&!p.isSpectator()
            &&!has(p,"exchange")&&val(p,"proxy")!=-1&&get(s,"started")==1&&get(s,"aj")==2
            &&get(s,"ajDead")==0&&get(s,"lostNpc8")==0&&get(s,"phase")>=1&&get(s,"phase")<=2;
    }
    private static boolean rite(DamageSource src){
        return src.getEntity() instanceof ServerPlayer a&&src.getDirectEntity()==a&&src.is(DamageTypes.PLAYER_ATTACK)
            &&val(a,"witch")==1&&a.getMainHandItem().getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getIntOr("wi_proof",0)==35;
    }
    public static void survive(ServerPlayer p,DamageSource src,float before){
        if(before<=0||p.getHealth()>0||!disguised(p)||get(server(p),"insured")!=0||rite(src)
                ||src.is(DamageTypes.GENERIC_KILL)||src.is(DamageTypes.FELL_OUT_OF_WORLD))return;
        put(server(p),"insured",1);p.setHealth(1);
        tell(p,"§d最后的保险 · 花瓣替你承受了致命伤。仅此一次。");
    }
    public static void fall(ServerPlayer p,DamageSource src){
        if(!has(p,"n8")||!rite(src))return;
        var s=server(p);var a=(ServerPlayer)src.getEntity();
        if(get(s,"started")==1&&get(s,"shatter")==1&&get(s,"collapse")==0&&get(s,"betrayed")==0&&get(s,"thorn")==val(a,"seat")
                &&val(a,"risk")==2&&val(a,"thorn")==4&&Island.active(a))put(s,"reverse",1);
    }
    static int exam(ServerPlayer p,int condition){
        if(condition==1||!enabled(p)||get(server(p),"alibi")!=0)return condition;
        put(server(p),"alibi",1);tell(p,"§d不在场证明 · 本次验伤已改写，下一次将如实记录。");return 1;
    }
    static void use(ServerPlayer p){
        if(!enabled(p)||Court.locked(p))return;
        var s=server(p);
        int kind=p.getMainHandItem().getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getIntOr("wi_secret",0);
        if(kind==1){
            int left=get(s,"mag");
            if(left<=0||p.isShiftKeyDown()){tell(p,"弹匣 · "+left+" / 6");return;}
            if(get(s,"pistolCd")>0)return;
            put(s,"pistolCd",20);put(s,"mag",left-1);
            story(p,"mask/shot");gun(p,7,12);tell(p,"剩余 "+(left-1)+" 发");return;
        }
        if(kind!=2||get(s,"seedUsed")!=0)return;
        var start=p.getEyePosition();
        var end=p.level().clip(new ClipContext(start,start.add(p.getLookAngle().scale(6)),ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,p)).getLocation();
        ServerPlayer target=null;
        for(var q:players(p)){
            if(q==p||q.level()!=p.level()||!Court.alive(q))continue;
            var hit=q.getBoundingBox().clip(start,end);
            if(hit.isPresent()){target=q;end=hit.get();}
        }
        if(target==null||!free(target)||val(target,"witch")==1||val(target,"seat")>7){
            tell(p,"对准六格内尚未魔女化的学生。");return;
        }
        put(s,"seedUsed",1);p.getMainHandItem().shrink(1);
        story(target,"awaken");tell(p,"§5黑花在 "+target.getGameProfile().name()+" 的心里生根。");
    }
    private static MutableComponent link(String label,String op){
        return Component.literal(" §d〔"+label+"〕").withStyle(st->st.withClickEvent(new ClickEvent.RunCommand("/wi_secret "+op)));
    }
    static void menu(ServerPlayer p){
        if(!enabled(p)||Court.locked(p))return;
        tell(p,"§5伪装 · 仅你可见。虚假记忆只会送给选中的人。");
        p.sendSystemMessage(link("花的耳语","flowers"));
        for(int i=1;i<=7;i++){
            var q=Court.person(server(p),i);if(q==null)continue;
            p.sendSystemMessage(Component.literal("0"+i+" "+q.getGameProfile().name()).append(link("窥视","read "+i)).append(link("虚假记忆","lie "+i)));
        }
    }
    static int act(ServerPlayer p,String mode,int seat){
        if(!enabled(p)||Court.locked(p))return 0;
        var s=server(p);
        if(mode.equals("flowers")){
            story(p,"aj/scan");int count=0;
            for(var q:players(p))if(q!=p&&Court.alive(q)&&val(q,"flowers")>0&&q.level()==p.level()){
                double x=q.getX()-p.getX(),z=q.getZ()-p.getZ();
                String dir=new String[]{"东","东南","南","西南","西","西北","北","东北"}[Math.floorMod((int)Math.round(Math.atan2(z,x)*4/Math.PI),8)];
                tell(p,"§d"+q.getGameProfile().name()+" · "+dir+" · "+val(q,"flowers")+" 朵");count++;
            }
            if(count==0)tell(p,"没有听见其他持花人的回声。");return 1;
        }
        var q=Court.person(s,seat);
        if(q==null||!free(q)){tell(p,"对方暂时不在场。");return 0;}
        String cd=mode+"Cd";
        if(get(s,cd)>0){tell(p,"还需 "+((get(s,cd)+19)/20)+" 秒。");return 0;}
        put(s,cd,1200);
        if(mode.equals("read")){
            int id=val(q,"pick");boolean hidden=has(q,"veiled");
            tell(p,q.getGameProfile().name()+" · "+(id>=1&&id<names.length?names[id]:"未知")+" · 侵蚀 "+(hidden?0:val(q,"rot")/10)+"% · "+(!hidden&&val(q,"witch")==1?"已魔女化":"未魔女化"));
        }else{
            String[] scenes={"你想起昨夜的钟声。有人在医务室门外，反复念着你的编号。","一瞬间，你记得自己把一封信藏在了厨房。信封上有一枚血指印。","你分明记得，典狱长曾在毕业名单上划掉你的名字。"};
            tell(q,"§5记忆残片 · "+scenes[p.getRandom().nextInt(scenes.length)]);tell(p,"回忆已经送达。");
        }
        return 1;
    }
    static void register(Commands c){
        var cmd=Commands.literal("wi_secret").executes(ctx->{menu(ctx.getSource().getPlayerOrException());return 1;})
            .then(Commands.literal("flowers").executes(ctx->act(ctx.getSource().getPlayerOrException(),"flowers",0)));
        for(String mode:new String[]{"read","lie"})cmd.then(Commands.literal(mode).then(Commands.argument("seat",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1,7))
            .executes(ctx->act(ctx.getSource().getPlayerOrException(),mode,ctx.getArgument("seat",Integer.class)))));
        c.getDispatcher().register(cmd);
    }
}
