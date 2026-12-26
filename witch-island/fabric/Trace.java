package wi;

import net.minecraft.core.component.DataComponents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.network.chat.Component;
import static wi.Powers.*;
import static wi.Court.*;

// Only wound categories cross the court boundary. No attacker identity is stored.
public final class Trace {
    private static final String[] CAUSES={"无法判定","枪击","近身打击","火焰灼伤","坠落撞伤","魔法损伤","投射物穿刺","溺水","爆炸冲击","窒息挤压","其他损伤"};
    static int kind(ServerPlayer p,DamageSource src){
        if(has(p,"shot"))return 1;
        return switch(src.getMsgId()){
            case "player","mob","mobNoAggro","sting","mace_smash"->2;
            case "inFire","onFire","lava","hotFloor","campfire","fireball"->3;
            case "fall","flyIntoWall","stalagmite"->4;
            case "magic","indirectMagic","wither","sonic_boom"->5;
            case "arrow","trident","thrown","mobProjectile"->6;
            case "drown"->7;
            case "explosion","explosion.player","fireworks"->8;
            case "inWall","cramming","anvil","fallingBlock"->9;
            default->10;
        };
    }
    static boolean enabled(ServerPlayer p){
        return Rules.managed(p)&&get(server(p),"phase")>=1&&get(server(p),"phase")<=2&&!has(p,"out")&&server(p).getScoreboard().getObjective("wi.wounds")!=null;
    }
    public static void hit(ServerPlayer p,DamageSource src,float loss){
        if(loss>0&&src.is(net.minecraft.world.damagesource.DamageTypes.FALL))Powers.state(p).tossed=0;
        if(loss<=0||!enabled(p))return;
        set(p,"wounds",val(p,"wounds")|(1<<kind(p,src)));
        if(loss>=2)story(p,"isle/blood");
    }
    public static void last(ServerPlayer p,DamageSource src){
        if(enabled(p))set(p,"cause",kind(p,src));
        // Record at death, before teleport/respawn. The marker carries no names or UUIDs.
        var s=server(p);
        if(!Rules.managed(p)||has(p,"out")||has(p,"bot")||get(s,"phase")<1||get(s,"phase")>2
                ||s.getScoreboard().getObjective("wi.memDone")==null)return;
        int why=echoCause(p,src);
        var echo=new net.minecraft.world.entity.Marker(net.minecraft.world.entity.EntityType.MARKER,p.level());
        echo.setPos(p.position());
        echo.addTag("wi.memory");
        echo.addTag("wi.why"+why);
        if(why!=13&&p.hasEffect(net.minecraft.world.effect.MobEffects.POISON))echo.addTag("wi.poisoned");
        if(p.level().addFreshEntity(echo))set(p,"memDone",1);
    }
    public static int echoCause(ServerPlayer p,DamageSource src){
        if(has(p,"shot"))return 4;
        return switch(src.getMsgId()){
            case "wither" -> 10;
            case "starve" -> 11;
            case "freeze" -> 12;
            case "poison" -> 13;
            case "fallingStalactite","stalactite" -> 9;
            case "dragonBreath","witherSkull" -> 5;
            default -> switch(kind(p,src)){
                case 2 -> 3;
                case 3 -> 1;
                case 4 -> 2;
                case 5 -> 5;
                case 6 -> 7;
                case 7 -> 6;
                case 8 -> 8;
                case 9 -> 9;
                default -> 0;
            };
        };
    }
    public static void clear(ServerPlayer p){
        if(!Rules.managed(p))return;
        set(p,"cause",0);set(p,"wounds",0);set(p,"stains",0);
    }
    static void bind(ServerPlayer p,Entity body){
        if(!Rules.managed(p))return;
        body.addTag("wi.trace."+seat(p)+"."+val(p,"cause")+"."+val(p,"wounds"));
    }
    static void stain(ServerPlayer p){
        var stack=p.getOffhandItem();
        if(stack.getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getBooleanOr("wi_glove",false)){
            stack.shrink(1);
            p.sendSystemMessage(Component.literal("§7手套挡住了飞溅，已经不能再用了。"));
        }else{
            set(p,"stains",25);
            p.sendSystemMessage(Component.literal("§c袖口沾了血，触水可洗净。"));
        }
    }
    static boolean clean(ServerPlayer p,Entity e){
        if(!e.addTag("wi.cleaned")){
            p.sendSystemMessage(Component.literal("§7附近已经清理过了。"));return true;
        }
        stain(p);
        p.sendSystemMessage(Component.literal("§7擦掉了遗体旁的血迹。遗体仍在，气味迟早会散开。"));
        return true;
    }
    static void file(MinecraftServer s,Entity e){
        put(s,"caseId",0);put(s,"caseMarks",0);put(s,"caseCause",0);
        for(String tag:e.getTags())if(tag.matches("wi\\.trace\\.\\d{1,2}\\.\\d{1,2}\\.\\d{1,5}")){
            String[] a=tag.split("\\.");
            put(s,"caseId",Integer.parseInt(a[2]));put(s,"caseCause",Integer.parseInt(a[3]));put(s,"caseMarks",Integer.parseInt(a[4]));
            break;
        }
        int index=get(s,"caseCount")+1;
        put(s,"caseCount",index);
        for(String key:new String[]{"caseId","caseCause","caseMarks"})put(s,key+index,get(s,key));
    }
    // Preserve only visible conditions at court opening for the case replay.
    public static void capture(MinecraftServer s){
        for(int i=1;i<=12;i++)put(s,"lastExam"+i,0);
        for(var p:s.getPlayerList().getPlayers()){
            if(!alive(p)&&!(Rules.managed(p)&&seat(p)==12&&has(p,"dm")&&p.isAlive()
                &&!has(p,"bot")&&!has(p,"fallen")&&!has(p,"out")))continue;
            float ratio=p.getHealth()/p.getMaxHealth();
            int condition=ratio>=1?1:ratio>.5?2:ratio>.25?3:4;
            if(val(p,"stains")>0)condition|=8;
            if(p.isOnFire())condition|=16;
            if(p.isInWater())condition|=32;
            put(s,"lastExam"+seat(p),Masquerade.exam(p,condition));
        }
    }
    static String condition(int bits){
        if(bits==0)return "未记录";
        String health=switch(bits&7){
            case 1->"健康";case 2->"轻伤";case 3->"重伤";default->"濒危";
        };
        return health+((bits&8)!=0?"·袖口带血":"")+((bits&16)!=0?"·着火":"")+((bits&32)!=0?"·水中":"");
    }
    static String roster(MinecraftServer s){
        var text=new StringBuilder("§6✦ 生还者状态 §7· 开庭时");
        for(int i=1;i<=12;i++){
            int state=get(s,"lastExam"+i)&63;
            if(state==0)continue;
            text.append("\n§e").append(i).append("号");
            if(i>=8)text.append(" ").append(Journal.names[i-8]);
            text.append(" §f").append(condition(state));
        }
        return text.toString();
    }
    static void read(MinecraftServer s){
        capture(s);
        put(s,"cases",get(s,"cases")+1);
        var report=report(s);
        for(var p:s.getPlayerList().getPlayers())send(p,report);
    }
    static void send(ServerPlayer p,String report){
        p.sendSystemMessage(Component.literal(report));
        link(p,"重看本案报告","record");
    }
    static String report(MinecraftServer s){
        var text=new StringBuilder(roster(s));
        int count=get(s,"caseCount");
        for(int i=1;i<=count;i++)text.append("\n").append(detail(s,i));
        return text.toString();
    }
    static String detail(MinecraftServer s,int iCase){
        int id=get(s,"caseId"+iCase),cause=get(s,"caseCause"+iCase),mask=get(s,"caseMarks"+iCase);
        var list=new java.util.ArrayList<String>();
        for(int i=1;i<CAUSES.length;i++)if((mask&(1<<i))!=0)list.add(CAUSES[i]);
        String report="§6✦ 死亡报告 · "+(id>0?id+" 号":"身份未确认")+"\n§f直接死因　"+(cause>=0&&cause<CAUSES.length?CAUSES[cause]:CAUSES[0])+
            "\n§7此前伤情　"+(list.isEmpty()?"无其他记录":String.join("、",list));
        return report;
    }
}
