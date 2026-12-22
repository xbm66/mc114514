package wi;

import java.util.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.network.chat.Component;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.protocol.game.*;
import net.minecraft.network.syncher.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.decoration.Mannequin;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.phys.Vec3;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;

public final class Powers {
    public static boolean bound(ItemStack stack){
        var data=stack.get(DataComponents.CUSTOM_DATA);
        if(data==null)return false;
        var tag=data.copyTag();
        return tag.getBooleanOr("wi_lens",false)||tag.contains("wi_proof")||tag.getBooleanOr("wi_wand",false)||tag.getBooleanOr("wi_desk",false)
            ||tag.getBooleanOr("wi_camera",false)||tag.getBooleanOr("wi_paint",false);
    }
    static int val(ServerPlayer p,String k){return Island.score(p.level().getServer(),p,k);}
    static void set(ServerPlayer p,String k,int n){
        var b=p.level().getServer().getScoreboard();var o=b.getObjective("wi."+k);
        if(o!=null)b.getOrCreatePlayerScore(p,o).set(n);
    }
    static boolean has(ServerPlayer p,String k){return p.getTags().contains("wi."+k);}
    static boolean actor(ServerPlayer p){
        return (has(p,"actor")||npc(p)) && !has(p,"out")&&!p.isSpectator()&&p.isAlive();
    }
    public static boolean npc(ServerPlayer p){
        return has(p,"npc")||has(p,"n8")||has(p,"n9")||has(p,"n10")||has(p,"n11");
    }
    static List<ServerPlayer> players(ServerPlayer p){return p.level().getServer().getPlayerList().getPlayers();}
    static ServerPlayer find(ServerPlayer p,String tag){
        for(var q:players(p))if(q!=p&&has(q,tag))return q;
        return null;
    }
    static ServerPlayer owner(ServerPlayer p,String key){
        for(var q:players(p))if(q!=p&&Island.active(q)&&val(q,"slot")==val(p,key))return q;
        return null;
    }
    static void tell(ServerPlayer p,String msg){p.sendSystemMessage(Component.literal(msg));}
    static final String[] names={"无","魔女杀手","死亡回溯","洗脑","操控液体","视线诱导","灵魂互换","模仿","幻视","点火","怪力","漂浮","千里眼","治疗"};
    static final Map<ServerPlayer,State> states=new WeakHashMap<>();
    static class State {
        Map<UUID,Integer> glow=new HashMap<>();
        Set<UUID> touching=new HashSet<>();
        Deque<Hit> hits=new ArrayDeque<>();
        UUID tracking; int track; int stun;
        boolean duck;
    }
    record Hit(int tick,UUID from,float amount){}
    static State state(ServerPlayer p){return states.computeIfAbsent(p,x->new State());}
    public static void damage(ServerPlayer p,Entity attacker,float amount){
        if(amount<=0||attacker==null||attacker==p||!Island.active(p))return;
        if(val(p,"pick")==2||val(p,"pick")==7)state(p).hits.add(new Hit(p.level().getServer().getTickCount(),attacker.getUUID(),amount));
    }
    static void reflect(ServerPlayer p){
        int now=p.level().getServer().getTickCount();
        Map<UUID,Float> amounts=new HashMap<>();
        for(var h:state(p).hits)if(now-h.tick<200)amounts.merge(h.from,h.amount,Float::sum);
        state(p).hits.clear();
        amounts.forEach((id,amount)->{
            if(p.level().getEntity(id) instanceof LivingEntity e&&e.isAlive()){
                e.invulnerableTime=0;
                e.hurtServer(p.level(),p.damageSources().indirectMagic(p,p),amount);
            }
        });
    }
    public static Component mask(net.minecraft.world.entity.player.Player p){
        var c=p.getCustomName();
        return c!=null&&c.getStyle().getInsertion()!=null&&c.getStyle().getInsertion().startsWith("wi:")?c:null;
    }
    static void display(ServerPlayer p,Component c){
        p.setCustomName(c);
        p.level().getServer().getPlayerList().broadcastAll(new ClientboundPlayerInfoUpdatePacket(ClientboundPlayerInfoUpdatePacket.Action.UPDATE_DISPLAY_NAME,p));
    }
    static Component face(ServerPlayer p){
        return mask(p)!=null?mask(p):Component.literal(p.getGameProfile().name()).withStyle(s->s.withInsertion("wi:"+p.getUUID()));
    }
    static void exchange(ServerPlayer a,ServerPlayer b){
        a.closeContainer();b.closeContainer();
        var x=a.getInventory();var y=b.getInventory();
        for(int i=0;i<x.getContainerSize();i++){
            var first=x.removeItemNoUpdate(i);var second=y.removeItemNoUpdate(i);
            x.setItem(i,second);y.setItem(i,first);
        }
        x.setChanged();y.setChanged();
        a.inventoryMenu.broadcastFullState();b.inventoryMenu.broadcastFullState();
    }
    static void pair(ServerPlayer a,ServerPlayer b){
        exchange(a,b);
        a.addTag("wi.peer."+b.getUUID());b.addTag("wi.peer."+a.getUUID());
        display(a,face(b));display(b,Component.literal(a.getGameProfile().name()).withStyle(s->s.withInsertion("wi:"+a.getUUID())));
    }
    public static void release(ServerPlayer a){
        if(!has(a,"exchange"))return;
        for(var b:players(a))if(b!=a&&has(a,"peer."+b.getUUID())&&has(b,"peer."+a.getUUID())){
            exchange(a,b);
            for(var p:List.of(a,b)){
                p.removeTag("wi.peer."+(p==a?b:a).getUUID());
                p.removeTag("wi.exchange");set(p,"pick",val(p,"borrow"));set(p,"mode",0);set(p,"timer",0);
                display(p,null);tell(p,"身份、背包和魔法已归还。");
            }
            break;
        }
    }
    static void take(ServerPlayer a,ServerPlayer b){
        display(a,face(b));
        // Leave the possessor's old belongings at the site, without cloning the victim's items.
        a.closeContainer();b.closeContainer();
        var x=a.getInventory();
        for(int i=0;i<x.getContainerSize();i++){
            var stack=x.removeItemNoUpdate(i);
            if(!stack.isEmpty()&&!bound(stack))a.drop(stack,false,false);
        }
        exchange(a,b);
        b.addTag("wi.perma");
    }
    static void corpse(ServerPlayer p){
        if(!p.addTag("wi.bodyMade"))return;
        var level=p.level();
        var m=new Mannequin(EntityType.MANNEQUIN,level);
        m.setPos(p.position());m.setYRot(p.getYRot());m.setNoGravity(true);m.setInvulnerable(true);
        m.setComponent(DataComponents.PROFILE,ResolvableProfile.createResolved(p.getGameProfile()));
        if(has(p,"bot"))m.addTag("wi.test");
        m.setPose(Pose.SLEEPING);m.setCustomName(Component.literal(p.getGameProfile().name()+" 的遗体"));
        m.setCustomNameVisible(true);m.addTag("wi.corpse");m.addTag("wi.body."+p.getUUID());
        level.addFreshEntity(m);
    }
    public static void death(ServerPlayer p,Entity killer){
        release(p);
        // The new story pack owns the respawn decision. Keep older worlds on
        // their original contract, including the standalone magic trial.
        if(p.level().getServer().getScoreboard().getObjective("wi.revive")!=null){
            boolean hunted=killer instanceof ServerPlayer q && q!=p && Island.active(q)
                && (val(q,"witch")==1 || q.hasEffect(Island.witch));
            set(p,"revive",hunted?1:0);
            p.removeTag("wi.perma");
            if(hunted && killer instanceof ServerPlayer q && has(q,"possessing") && has(p,"target")){
                display(q,face(p));set(q,"hit",1);
            }
            return;
        }
        if(killer instanceof ServerPlayer q && has(q,"possessing") && has(p,"target")){
            take(q,p);set(q,"hit",1);
        }
        if(has(p,"bot")&&!has(p,"perma"))return;
        if(npc(p)||has(p,"perma")||Island.active(p)&&(val(p,"witch")==1||killer instanceof ServerPlayer q&&has(q,"witch"))){
            p.addTag("wi.perma");corpse(p);
        }
    }
    static void drop(ServerPlayer p){
        var q=owner(p,"by");if(q==null)return;
        var inv=p.getInventory();int slot=inv.getSelectedSlot();
        if(inv.getItem(slot).isEmpty())slot=40;
        if(inv.getItem(slot).isEmpty())for(int i=0;i<36;i++)if(!inv.getItem(i).isEmpty()){slot=i;break;}
        var stack=inv.getItem(slot);var data=stack.get(DataComponents.CUSTOM_DATA);
        if(stack.isEmpty()||data!=null&&data.copyTag().keySet().stream().anyMatch(k->k.startsWith("wi_")||k.startsWith("wi."))){
            tell(q,"目标手上没有可交出的普通物品。");return;
        }
        var item=p.drop(inv.removeItemNoUpdate(slot),false,false);
        if(item!=null){
            var toward=q.position().subtract(p.position());
            item.setDeltaMovement(toward.scale(Math.min(.15,1.6/Math.max(1,toward.length()))).add(0,.21,0));
            item.setPickUpDelay(5);
        }
        inv.setChanged();p.inventoryMenu.broadcastChanges();
    }
    static void glow(ServerPlayer p,ServerPlayer q,int ticks){
        if(q==null||p==q||!actor(q))return;
        state(p).glow.put(q.getUUID(),ticks);
        outline(p,q,true);
    }
    static void outline(ServerPlayer p,ServerPlayer q,boolean on){
        if(p.level()!=q.level())return;
        byte flags=q.getEntityData().get(new EntityDataAccessor<Byte>(0,EntityDataSerializers.BYTE));
        var value=new SynchedEntityData.DataValue<Byte>(0,EntityDataSerializers.BYTE,(byte)(on?flags|64:flags));
        p.connection.send(new ClientboundSetEntityDataPacket(q.getId(),List.of(value)));
    }
    static String subject(ItemStack item){
        var tag=item.get(DataComponents.CUSTOM_DATA);
        return tag==null?"":tag.copyTag().getStringOr("wi_subject","");
    }
    static void photo(ServerPlayer p,ServerPlayer q){
        if(q==null)q=p;
        var item=new ItemStack(Items.CARROT_ON_A_STICK);
        var tag=new CompoundTag();tag.putBoolean("wi_photo",true);tag.putString("wi_subject",q.getUUID().toString());
        item.set(DataComponents.CUSTOM_DATA,CustomData.of(tag));
        item.set(DataComponents.ITEM_MODEL,Identifier.fromNamespaceAndPath("wi","photo"));
        item.set(DataComponents.CUSTOM_NAME,Component.literal("照片 · "+face(q).getString()));
        if(!p.getInventory().add(item))p.drop(item,false,false);
        set(p,"hit",1);
    }
    static void view(ServerPlayer p){
        if(val(p,"cd12")>0||val(p,"hush")>0||has(p,"blocked")){tell(p,"定位冷却中或无法使用。");return;}
        var id=subject(p.getMainHandItem());
        for(var q:players(p))if(q.getUUID().toString().equals(id)&&actor(q)){
            glow(p,q,40);set(p,"cd12",20);
            p.displayClientMessage(Component.literal(face(q).getString()+" · "+q.blockPosition().toShortString()),true);
            state(p).tracking=q.getUUID();state(p).track=40;
            return;
        }
        tell(p,"照片中的角色不在场。");
    }
    static void scan(ServerPlayer p){
        for(var q:players(p))if(p!=q&&actor(q)){
            if(has(q,"target"))glow(p,q,40);
            var bag=q.getInventory();
            for(int i=0;i<bag.getContainerSize();i++)if(subject(bag.getItem(i)).equals(p.getUUID().toString())){glow(p,q,40);break;}
        }
    }
    static void move(ServerPlayer p){
        ServerPlayer best=null;double threshold=0.985;
        for(var q:players(p))if(q!=p&&actor(q)&&p.level()==q.level()){
            double dot=p.getLookAngle().dot(q.getEyePosition().subtract(p.getEyePosition()).normalize());
            if(dot>threshold){threshold=dot;best=q;}
        }
        if(best!=null){
            var pos=p.position();p.teleportTo(best.getX(),best.getY(),best.getZ());
            best.teleportTo(pos.x,pos.y,pos.z);set(p,"hit",1);
        }
    }
    static void impulse(ServerPlayer p,ServerPlayer from,double speed,double y){
        if(from==null)return;
        var dir=(speed>2?from.getLookAngle():p.position().subtract(from.position())).multiply(1,0,1).normalize();
        if(dir.lengthSqr()<.01)dir=from.getLookAngle().multiply(1,0,1).normalize();
        p.setDeltaMovement(dir.scale(speed).add(0,y,0));p.hurtMarked=true;
    }
    static final String[] CARD={"hp","fit","agi","sense","mag","mind"};
    // Only pre-game reservations lapse. A live character survives disconnects.
    public static void leaveLobby(ServerPlayer p){
        if(!has(p,"draft")&&!has(p,"waiting"))return;
        var b=p.level().getServer().getScoreboard();
        var global=b.getObjective("wi.sys");
        if(global==null||b.getObjective("wi.seat")==null)return;
        int slot=val(p,"slot"),seat=val(p,"seat"),spell=val(p,"pick");
        if(slot>=1&&slot<=7){
            b.getOrCreatePlayerScore(net.minecraft.world.scores.ScoreHolder.forNameOnly("#s"+slot),global).set(0);
            if(has(p,"waiting")&&spell>0)b.getOrCreatePlayerScore(net.minecraft.world.scores.ScoreHolder.forNameOnly("#p"+spell),global).set(0);
        }
        if(seat>=8&&seat<=12)b.getOrCreatePlayerScore(net.minecraft.world.scores.ScoreHolder.forNameOnly("#staff"+(seat-8)),global).set(0);
        p.removeTag("wi.draft");p.removeTag("wi.waiting");
        set(p,"epoch",0);set(p,"seat",0);set(p,"slot",0);set(p,"ready",0);set(p,"pick",0);
    }
    public static int submit(ServerPlayer p,String form){
        if(!has(p,"draft")||has(p,"out")||has(p,"waiting")||has(p,"bot")||p.isSpectator()||
           !form.matches("[1-7][0-9a]{6}(0[1-9]|1[0-3])")||form.charAt(0)-48!=val(p,"slot"))return 0;
        int total=0;
        for(int i=1;i<=6;i++)total+=Character.digit(form.charAt(i),11);
        if(total!=25){tell(p,"六项合计必须为 25。");return 0;}
        var server=p.level().getServer();
        var functions=server.getFunctions();
        var input=functions.get(Identifier.fromNamespaceAndPath("wi","input"));
        var b=server.getScoreboard();
        if(input.isEmpty()||b.getObjective("wi")==null||b.getObjective("wi.sys")==null)return 0;
        int spell=Integer.parseInt(form.substring(7));
        for(int i=0;i<6;i++)set(p,CARD[i],Character.digit(form.charAt(i+1),11));
        set(p,"left",0);
        if(taken(p,spell)){
            set(p,"pick",0);
            tell(p,names[spell]+" 已被选走。配点已保留，请换一种魔法。");
            editor(p);
            return 0;
        }
        set(p,"pick",spell);
        // Resolve this form in command order. The next tick visits players in list order.
        b.getOrCreatePlayerScore(p,b.getObjective("wi")).set(5);
        functions.execute(input.get(),functions.getGameLoopSender().withEntity(p).withLevel(p.level()).withPosition(p.position()));
        return 1;
    }
    private static boolean taken(ServerPlayer p,int spell){
        var b=p.level().getServer().getScoreboard();
        var score=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#p"+spell),b.getObjective("wi.sys"));
        return score!=null&&score.value()==1;
    }
    // Manual chair score changes carry a reason and stay in a searchable per-round log.
    public static int review(ServerPlayer p,int seat,int delta,String reason){
        var server=p.level().getServer();
        var b=server.getScoreboard();
        var sys=b.getObjective("wi.sys");
        if(sys==null||!has(p,"dm")||!has(p,"staff")||has(p,"out")||val(p,"seat")!=12)return 0;
        var started=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#started"),sys);
        if(started==null||started.value()!=1)return 0;
        if(delta!=1&&delta!=-1&&delta!=5&&delta!=-5){tell(p,"改分幅度只能是 ±1 或 ±5。");return 0;}
        ServerPlayer target=null;
        for(var q:players(p))if(q!=p&&has(q,"player")&&!has(q,"bot")&&!has(q,"out")&&!has(q,"exchange")
            &&!q.isSpectator()&&val(q,"seat")==seat){target=q;break;}
        if(target==null){tell(p,"该编号离线、未入岛或互换中。");return 0;}
        int before=val(target,"grade"),after=Math.max(0,Math.min(100,before+delta));
        set(target,"grade",after);
        String why=reason==null?"":reason.trim();
        if(why.isEmpty())why="未填写理由";
        if(why.length()>60)why=why.substring(0,60);
        var storage=server.getCommandStorage();
        var id=Identifier.fromNamespaceAndPath("wi","review");
        var root=storage.get(id);
        var entry=new CompoundTag();
        entry.putInt("seat",seat);
        var day=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#day"),sys);
        entry.putInt("day",day==null?1:day.value());
        entry.putInt("before",before);
        entry.putInt("after",after);
        entry.putString("reason",why);
        entry.putString("by",p.getScoreboardName());
        var keys=new ArrayList<String>(List.of("history","seat"+seat));
        if(day!=null&&day.value()>=1&&day.value()<=3)keys.add("day"+day.value());
        for(String key:keys){
            var list=root.getListOrEmpty(key);
            list.add(0,entry.copy());
            root.put(key,list);
        }
        storage.set(id,root);
        tell(p,"已改 0"+seat+" 号评分："+before+" → "+after+"（"+why+"）。");
        var functions=server.getFunctions();
        var file=functions.get(Identifier.fromNamespaceAndPath("wi","warden/file"+seat));
        file.ifPresent(f->functions.execute(f,functions.getGameLoopSender().withEntity(p).withLevel(p.level()).withPosition(p.position())));
        return 1;
    }
    static void editor(ServerPlayer p){
        if(!has(p,"draft"))return;
        var data=new StringBuilder("wi:edit:").append(val(p,"slot"));
        for(String key:CARD)data.append(Character.forDigit(val(p,key),11));
        int m=val(p,"pick");data.append(m<10?"0":"").append(m);
        for(int i=1;i<=13;i++)data.append(taken(p,i)?'1':'0');
        p.connection.send(new ClientboundSetActionBarTextPacket(Component.literal("分配属性 · 选择魔法").withStyle(s->s.withInsertion(data.toString()))));
    }
    public static boolean op(ServerPlayer p,String op){
        switch(op){
            case "editor" -> editor(p);
            case "reset" -> {p.removeTag("wi.bodyMade");if(mask(p)!=null)display(p,null);state(p).hits.clear();state(p).touching.clear();}
            case "corpse" -> corpse(p);
            case "reflect" -> reflect(p);
            case "duck" -> {state(p).duck=true;p.setShiftKeyDown(true);p.setPose(Pose.CROUCHING);}
            case "drop" -> drop(p);
            case "pair" -> {var q=find(p,"target");if(q!=null)pair(p,q);}
            case "return" -> release(p);

            case "heal" -> p.heal(10);
            case "stun" -> {state(p).stun=20;
                p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS,20));
                p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS,20,10));}
            case "throw" -> {var q=owner(p,"mark");if(q!=null){
                p.hurtServer(p.level(),p.damageSources().indirectMagic(q,q),8);impulse(p,q,2.15,.92);}}
            case "fire" -> p.igniteForSeconds(2);
            case "blast" -> {p.igniteForSeconds(2);impulse(p,find(p,"caster"),1.35,.55);}
            case "scan" -> scan(p);
            case "seen" -> {var q=find(p,"focus");if(q!=null)glow(q,p,40);}
            case "photo" -> photo(p,find(p,"target"));
            case "view" -> view(p);
            case "move" -> move(p);
            case "all" -> {for(var q:players(p))glow(p,q,24);}
            
            default -> {return false;}
        }
        return true;
    }
    public static void tick(ServerPlayer p){
        var s=p.level().getServer();
        boolean patrol=has(p,"dm")&&has(p,"staff")&&has(p,"patrol")&&!has(p,"out");
        var ability=p.getAbilities();
        if(patrol&&!p.isSpectator()&&!p.isCreative()&&!ability.mayfly){
            p.addTag("wi.patrolLoan");ability.mayfly=true;ability.flying=true;p.onUpdateAbilities();
        }else if(!patrol&&p.removeTag("wi.patrolLoan")&&!p.isSpectator()&&!p.isCreative()){
            ability.flying=false;ability.mayfly=false;p.onUpdateAbilities();
            p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,80,0,false,false,false));
        }
        if(npc(p)&&!has(p,"out")&&!has(p,"actor"))p.addTag("wi.actor");
        var st=state(p);
        if(st.duck){
            st.duck=val(p,"dur")>0&&val(p,"lead")==3&&actor(p);
            p.setShiftKeyDown(st.duck);
            if(st.duck)p.setPose(Pose.CROUCHING);
            else if(p.getPose()==Pose.CROUCHING)p.setPose(Pose.STANDING);
        }
        if(st.stun>0){st.stun--;p.setDeltaMovement(Vec3.ZERO);p.stopUsingItem();set(p,"hush",Math.max(2,val(p,"hush")));}
        while(!st.hits.isEmpty()&&s.getTickCount()-st.hits.peek().tick>=200)st.hits.remove();
        if(st.track>0){
            st.track--;var q=s.getPlayerList().getPlayer(st.tracking);
            if(q!=null&&actor(q))p.displayClientMessage(Component.literal(face(q).getString()+" · "+q.blockPosition().toShortString()),true);
        }
        var iter=st.glow.entrySet().iterator();
        while(iter.hasNext()){
            var e=iter.next();var q=s.getPlayerList().getPlayer(e.getKey());
            int n=e.getValue()-1;
            boolean on=n>0&&actor(p)&&q!=null&&actor(q);
            if(q!=null)outline(p,q,on);
            if(!on)iter.remove();else e.setValue(n);
        }
        if(actor(p)&&val(p,"pick")==7&&val(p,"witch")==1){
            var near=new HashSet<UUID>();
            for(var q:players(p))if(q!=p&&actor(q)&&q.level()==p.level()&&p.getBoundingBox().inflate(.22).intersects(q.getBoundingBox())){
                near.add(q.getUUID());int skill=val(q,"pick");
                if(!st.touching.contains(q.getUUID())&&skill>0&&skill<=13&&skill!=7){
                    if(val(p,"mode")>=4)set(p,"mode",4);set(p,"echo",skill);tell(p,"复刻栏已更新 · "+names[skill]);
                }
            }
            st.touching=near;
        }else st.touching.clear();
    }
}
