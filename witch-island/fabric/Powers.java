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
        return tag.contains("wi_secret")||tag.getBooleanOr("wi_record",false)||tag.getBooleanOr("wi_defense",false)||tag.getBooleanOr("wi_gun",false)||tag.getBooleanOr("wi_gust",false)||tag.getBooleanOr("wi_lens",false)||tag.contains("wi_proof")||tag.getBooleanOr("wi_wand",false)||tag.getBooleanOr("wi_desk",false)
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
        Vec3 gaze;
        int tossed;
        UUID sight;
        Map<UUID,Integer> glow=new HashMap<>();
        Set<UUID> touching=new HashSet<>();
        Deque<Hit> hits=new ArrayDeque<>();
        UUID tracking; int track; int stun;
        boolean duck;
        int ledge, airborne, gustJump;
        Vec3 lastPosition;
        void cancelLeap(){ledge=airborne=gustJump=0;lastPosition=null;}
    }
    record Hit(int tick,UUID from,float amount){}
    static State state(ServerPlayer p){return states.computeIfAbsent(p,x->new State());}
    public static void damage(ServerPlayer p,Entity attacker,float amount){
        if(amount>0&&attacker!=null&&attacker!=p)Rules.alert(p);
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
        state(a).cancelLeap();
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
    static void story(ServerPlayer p,String path){
        var s=p.level().getServer();
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withLevel(p.level()).withEntity(p).withPosition(p.position()).withSuppressedOutput(),"function wi:"+path);
    }
    static boolean free(ServerPlayer p){
        return Island.active(p)&&!p.isSpectator()&&p.isAlive()&&!has(p,"blocked")&&!has(p,"exchange");
    }
    public static boolean smear(ServerPlayer p,ServerPlayer q,ItemStack stack){
        if(p.level().getServer().getScoreboard().getObjective("wi.depth")==null||!stack.is(Items.CYAN_DYE)||!stack.getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getBooleanOr("wi_paint",false)
            ||p==q||!free(p)||!permitted(p,q)||!actor(q)||p.distanceToSqr(q)>16||!p.hasLineOfSight(q))return false;
        stack.shrink(1);
        q.addEffect(new MobEffectInstance(MobEffects.SLOWNESS,20,0));
        tell(q,"衣服上沾到了颜料 · 迟缓 1 秒");
        return true;
    }
    public static void burn(net.minecraft.world.entity.item.ItemEntity item){
        var pos=item.blockPosition();
        if(pos.getX() < -4 || pos.getX() > -2 || pos.getZ() < -29 || pos.getZ() > -27 || pos.getY()!=108
           ||item.level().dimension()!=net.minecraft.world.level.Level.OVERWORLD
           ||!item.level().getFluidState(pos).is(net.minecraft.tags.FluidTags.LAVA))return;
        if(item.getItem().is(Items.ENDER_EYE)&&item.getItem().getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getBooleanOr("wi_eye",false)
            &&item.getOwner() instanceof ServerPlayer p && free(p)&&val(p,"pick")==12)story(p,"hook/furnace");
    }
    public static int shout(ServerPlayer p,String line){
        if(Court.locked(p))return 0;
        if(!free(p)||val(p,"pick")!=3||val(p,"hush")>0||val(p,"hold")>0)return 0;
        var s=p.level().getServer();
        var board=s.getScoreboard();var sys=board.getObjective("wi.sys");
        if(sys==null||board.getObjective("wi.luck")==null)return 0;
        var phase=board.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#phase"),sys);
        if(phase==null||phase.value()<1||phase.value()>2)return 0;
        line=line.strip();
        if(!validLine(line)){tell(p,"请填写 1 到 96 个字的单行台词。");return 0;}
        s.getPlayerList().broadcastSystemMessage(p.getDisplayName().copy().append(Component.literal("  【"+line+"】").withColor(0x55ffff)),false);
        return 1;
    }
    static boolean validLine(String line){
        return !line.isBlank()&&line.length()<=96&&line.indexOf(0x2028)<0&&line.indexOf(0x2029)<0&&line.codePoints().noneMatch(c->Character.isISOControl(c)||c==167||Character.getType(c)==Character.FORMAT);
    }
    static boolean permitted(ServerPlayer p,ServerPlayer q){
        return !has(q,"dm")||val(p,"witch")==1;
    }
    public static int voice(ServerPlayer p,int seat,String line){
        if(Court.locked(p))return 0;
        if(seat==12&&val(p,"witch")!=1)return 0;
        if(!free(p)||val(p,"pick")!=7||val(p,"hush")>0||val(p,"hold")>0)return 0;
        var s=p.level().getServer();
        var board=s.getScoreboard();
        var sys=board.getObjective("wi.sys");
        if(sys==null||board.getObjective("wi.depth")==null)return 0;
        var phase=board.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#phase"),sys);
        if(phase==null||phase.value()<1||phase.value()>2)return 0;
        line=line.strip();
        if(!validLine(line)){
            tell(p,"请填写 1 到 96 个字的单行台词。");return 0;
        }
        int cost=val(p,"witch")==1?30:10;
        if(val(p,"mp")<cost){story(p,"mana/empty");return 0;}
        if(val(p,"cd7")>0){tell(p,"魔力不足或模仿还在冷却。");return 0;}
        var dead=board.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#ajDead"),sys);
        boolean echo=seat==8&&dead!=null&&dead.value()==1;
        String name=echo?"阿基维利":null;
        for(var q:players(p))if(q!=p&&val(q,"seat")==seat&&(has(q,"player")||has(q,"staff"))){
            name=seat<8?q.getGameProfile().name():new String[]{"阿基维利","橘雪莉","溯源","小白米","典狱长"}[seat-8];break;
        }
        if(name==null){tell(p,"请选择另一位已入场角色。");return 0;}
        s.getPlayerList().broadcastSystemMessage(Component.literal("<"+name+"> "+line),false);
        set(p,"paid",cost);story(p,"pay/7");
        if(echo&&val(p,"witch")==0)story(p,"hook/echo_dead");
        return 1;
    }
    static void belongings(ServerPlayer p){
        if(!has(p,"player")||!p.addTag("wi.looted"))return;
        p.closeContainer();
        var inv=p.getInventory();
        for(int i=0;i<inv.getContainerSize();i++){
            var item=inv.getItem(i);
            if(item.isEmpty()||item.is(net.minecraft.world.item.Items.WRITTEN_BOOK))continue;
            var d=item.get(DataComponents.CUSTOM_DATA);
            if(bound(item)&&!(d!=null&&d.copyTag().contains("wi_paint")))continue;
            var drop=p.drop(inv.removeItemNoUpdate(i),false,false);
            if(drop!=null){drop.setPos(p.position());drop.setDeltaMovement(Vec3.ZERO);drop.setDefaultPickUpDelay();}
        }
    }
    static void corpse(ServerPlayer p){
        if(!p.addTag("wi.bodyMade"))return;
        var level=p.level();
        var m=new Mannequin(EntityType.MANNEQUIN,level);
        m.setPos(p.position());m.setYRot(p.getYRot());m.setNoGravity(true);m.setInvulnerable(true);
        m.setComponent(DataComponents.PROFILE,ResolvableProfile.createResolved(p.getGameProfile()));
        if(has(p,"bot"))m.addTag("wi.test");
        m.setPose(Pose.SLEEPING);m.setCustomName(Component.literal(p.getGameProfile().name()+" 的遗体"));
        if(npc(p)&&!has(p,"dm")&&Rules.managed(p))m.addTag("wi.reportable");
        m.setCustomNameVisible(true);m.addTag("wi.corpse");m.addTag("wi.body."+p.getUUID());
        Trace.bind(p,m);
        level.addFreshEntity(m);
    }
    static void gun(ServerPlayer p){gun(p,12f,24f);}
    static void gun(ServerPlayer p,float body,float critical){
        var start=p.getEyePosition();
        var end=start.add(p.getLookAngle().scale(48));
        var wall=p.level().clip(new net.minecraft.world.level.ClipContext(start,end,
            net.minecraft.world.level.ClipContext.Block.COLLIDER,net.minecraft.world.level.ClipContext.Fluid.NONE,p));
        end=wall.getLocation();
        ServerPlayer victim=null;
        for(var q:players(p)){
            if(q==p||q.level()!=p.level()||!actor(q))continue;
            var hit=q.getBoundingBox().clip(start,end);
            if(hit.isPresent()){end=hit.get();victim=q;}
        }
        if(victim==null)return;
        if(has(victim,"dm")&&val(p,"witch")!=1){tell(p,"典狱长挡下了子弹。");return;}
        boolean head=end.y>=victim.getEyeY()-0.22*victim.getScale();
        victim.addTag("wi.shot");
        try{
            if(victim.hurtServer(p.level(),p.damageSources().playerAttack(p),head?critical:body))
                tell(p,head?"爆头 · 命中":"命中");
        }finally{victim.removeTag("wi.shot");}
    }
    public static boolean forbidRite(ServerPlayer p){
        if(val(p,"witch")==1||p.getMainHandItem().getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getIntOr("wi_proof",0)!=35)return false;
        p.displayClientMessage(net.minecraft.network.chat.Component.literal("你目前还没有使用这把剑的力量。"),true);
        return true;
    }
    public static void death(ServerPlayer p,Entity killer){
        release(p);
        // The new story pack owns the respawn decision. Keep older worlds on
        // their original contract, including the standalone magic trial.
        if(p.level().getServer().getScoreboard().getObjective("wi.revive")!=null){
            if(Island.global(p.level().getServer(),"hall")==1&&Island.global(p.level().getServer(),"started")!=1){set(p,"revive",0);return;}
            boolean collapse=has(p,"dm")&&Island.global(p.level().getServer(),"shatter")==1;
            if(collapse)story(p,"thorn/fallen");
            boolean hunted=collapse||p.removeTag("wi.expired")||npc(p)&&!has(p,"dm")&&Rules.managed(p)||killer instanceof ServerPlayer q && q!=p && Island.active(q)
                && (has(p,"shot") || val(q,"witch")==1 || q.hasEffect(Island.witch));
            if(val(p,"wanted")>0){set(p,"wanted",0);Court.all(p.level().getServer(),"通缉解除 · "+p.getGameProfile().name()+" 已死亡。");}
            if(hunted&&has(p,"dm")&&!collapse&&Rules.managed(p))Court.put(p.level().getServer(),"regicide",1);
            if(hunted&&has(p,"shot"))p.addTag("wi.gunfall");
            if(p.level().getServer().getScoreboard().getObjective("wi.depth")!=null&&(npc(p)||has(p,"dm")||hunted&&Island.active(p))&&!has(p,"out")){
                p.removeTag("wi.bodyMade");
                corpse(p);
                if(npc(p)&&killer instanceof ServerPlayer attacker&&Island.active(attacker)&&val(p,"seat")>=9&&val(p,"seat")<=11)story(attacker,"loot/n"+val(p,"seat"));
                if(hunted){
                    belongings(p);
                    Court.mark(p);
                    if(killer instanceof ServerPlayer attacker&&attacker.distanceToSqr(p)<=16&&Trace.enabled(attacker))Trace.stain(attacker);
                }
                if(has(p,"n8"))story(p,"hook/aj_dead");
            }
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
    public static UUID sightTarget(ServerPlayer p){return state(p).sight;}
    static void glow(ServerPlayer p,ServerPlayer q,int ticks){
        if(q==null||p==q||!actor(q)||!permitted(p,q))return;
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
    static ServerPlayer cameraTarget(ServerPlayer p){
        if(p.isShiftKeyDown())return p;
        var eye=p.getEyePosition();
        var end=eye.add(p.getLookAngle().scale(16+val(p,"sense")));
        var wall=p.level().clip(new net.minecraft.world.level.ClipContext(eye,end,net.minecraft.world.level.ClipContext.Block.COLLIDER,net.minecraft.world.level.ClipContext.Fluid.NONE,p));
        double best=eye.distanceToSqr(wall.getLocation());
        ServerPlayer subject=null;
        for(var q:players(p)){
            if(q==p||q.level()!=p.level()||!actor(q)||!permitted(p,q))continue;
            var box=q.getBoundingBox().inflate(.17);
            var hit=box.clip(eye,end);
            if(hit.isEmpty()&&!box.contains(eye))continue;
            double distance=box.contains(eye)?0:eye.distanceToSqr(hit.get());
            if(distance<best){best=distance;subject=q;}
        }
        return subject;
    }
    static void photo(ServerPlayer p,ServerPlayer q){
        if(p.level().getServer().getScoreboard().getObjective("wi.luck")!=null){
            q=cameraTarget(p);
            if(q==null){tell(p,"未拍到角色。对准无遮挡的同伴，潜行右键可自拍。");return;}
        }else if(q==null)q=p;
        if(!permitted(p,q))return;
        var item=new ItemStack(Items.CARROT_ON_A_STICK);
        var tag=new CompoundTag();tag.putBoolean("wi_photo",true);tag.putString("wi_subject",q.getUUID().toString());
        item.set(DataComponents.CUSTOM_DATA,CustomData.of(tag));
        item.set(DataComponents.ITEM_MODEL,Identifier.fromNamespaceAndPath("wi","photo"));
        item.set(DataComponents.CUSTOM_NAME,Component.literal("照片 · "+face(q).getString()));
        if(!p.getInventory().add(item))p.drop(item,false,false);
        tell(p,"照片 · "+face(q).getString());
        set(p,"hit",1);
    }
    static void view(ServerPlayer p){
        if(val(p,"cd12")>0||val(p,"hush")>0||has(p,"blocked")){tell(p,"定位冷却中或无法使用。");return;}
        var id=subject(p.getMainHandItem());
        for(var q:players(p))if(q.getUUID().toString().equals(id)&&actor(q)&&permitted(p,q)){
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
        for(var q:players(p))if(q!=p&&actor(q)&&permitted(p,q)&&p.level()==q.level()){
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
    static final String[] CARD={"hp","fit","agi","sense","mag","mind","luck"};
    // Only pre-game reservations lapse. A live character survives disconnects.
    // Physical shared items only. Private investigation copies stay with the owner.
    private static final int[][] FLOWERS={{-51,125,-105,13},{-54,128,12,2},{-23,125,-41,1},
        {-11,123,75,13},{4,124,-30,13},{4,142,-21,13},{69,125,77,13}};
    public static void disconnect(ServerPlayer p){
        var s=p.level().getServer();
        if(s.isStopped()||(!has(p,"player")&&!has(p,"staff"))||has(p,"bot")||s.getScoreboard().getObjective("wi.formula")==null
            ||Island.global(s,"started")!=1||val(p,"epoch")!=Island.global(s,"round"))return;
        if(Island.global(s,"phase")<1)return;
        p.closeContainer();
        story(p,"offline/leave");
        if(Island.global(s,"phase")>2)return;
        var inv=p.getInventory();
        for(int i=0;i<inv.getContainerSize();i++){
            var item=inv.getItem(i);
            boolean eye=item.is(Items.ENDER_EYE)&&item.getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getBooleanOr("wi_eye",false);
            if(!eye&&!(item.is(Items.OPEN_EYEBLOSSOM)&&item.getHoverName().getString().equals("任务道具——ajwl的记忆之花")))continue;
            for(int[] pos:eye?new int[][]{{-20,122,-15,13}}:FLOWERS){
                if(item.isEmpty())break;
                var at=new net.minecraft.core.BlockPos(pos[0],pos[1],pos[2]);
                var source=s.overworld().getChunkAt(at).getBlockEntity(at);
                if(source instanceof net.minecraft.world.Container c&&pos[3]<c.getContainerSize()&&c.getItem(pos[3]).isEmpty()){
                    c.setItem(pos[3],item.split(1));
                    c.setChanged();
                }
            }
            if(eye||item.isEmpty())continue;
            for(var pos:new net.minecraft.core.BlockPos[]{new net.minecraft.core.BlockPos(-31,126,-29),new net.minecraft.core.BlockPos(1,140,-62)}){
                if(item.isEmpty())break;
                s.overworld().getChunkAt(pos);
                var frames=s.overworld().getEntitiesOfClass(net.minecraft.world.entity.decoration.ItemFrame.class,
                    new net.minecraft.world.phys.AABB(pos),frame->frame.blockPosition().equals(pos)&&frame.getItem().isEmpty());
                if(!frames.isEmpty())frames.getFirst().setItem(item.split(1));
            }
            // A destroyed frame or a still-loading entity chunk must not strand the last two flowers.
            if(!item.isEmpty()&&s.overworld().getChunkAt(new net.minecraft.core.BlockPos(4,142,-21))
                .getBlockEntity(new net.minecraft.core.BlockPos(4,142,-21)) instanceof net.minecraft.world.Container barrel){
                for(int slot=0;slot<barrel.getContainerSize()&&!item.isEmpty();slot++)
                    if(barrel.getItem(slot).isEmpty()){barrel.setItem(slot,item.split(1));barrel.setChanged();}
            }
        }
        inv.setChanged();
    }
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
        if(Court.locked(p))return 0;
        boolean expanded=p.level().getServer().getScoreboard().getObjective("wi.luck")!=null;
        int count=expanded?7:6,base=expanded?21:11;
        if(!has(p,"draft")||has(p,"out")||has(p,"waiting")||has(p,"bot")||p.isSpectator()||
           !form.matches("[1-7]"+(expanded?"[0-9a-k]{7}":"[0-9a]{6}")+"(0[1-9]|1[0-3])")||form.charAt(0)-48!=val(p,"slot"))return 0;
        int total=0;
        for(int i=1;i<=count;i++)total+=Character.digit(form.charAt(i),base);
        if(total!=(expanded?40:25)){tell(p,expanded?"七项合计必须为 40。":"六项合计必须为 25。");return 0;}
        var server=p.level().getServer();
        var functions=server.getFunctions();
        var input=functions.get(Identifier.fromNamespaceAndPath("wi","input"));
        var b=server.getScoreboard();
        if(input.isEmpty()||b.getObjective("wi")==null||b.getObjective("wi.sys")==null)return 0;
        int spell=Integer.parseInt(form.substring(count+1));
        for(int i=0;i<count;i++)set(p,CARD[i],Character.digit(form.charAt(i+1),base));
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
    static int issued(CompoundTag root,int day){
        int count=0;
        var jobs=root.getCompoundOrEmpty("jobs");
        for(int i=1;i<=7;i++){
            var list=jobs.getListOrEmpty("s"+i);
            for(int j=0;j<list.size();j++)if(list.getCompoundOrEmpty(j).getIntOr("day",0)==day)count++;
        }
        return count;
    }
    static net.minecraft.network.chat.MutableComponent option(String text,String cmd,int color){
        return Component.literal(text).withStyle(s->s.withColor(color)
            .withClickEvent(new net.minecraft.network.chat.ClickEvent.RunCommand(cmd)));
    }
    static com.google.gson.JsonObject boardRow(String label,int code,String color){
        var button=new com.google.gson.JsonObject();
        var text=new com.google.gson.JsonObject();
        text.addProperty("text",label);text.addProperty("color",color);
        button.add("label",text);button.addProperty("width",280);
        var action=new com.google.gson.JsonObject();
        action.addProperty("type","minecraft:run_command");
        action.addProperty("command","/trigger wi set "+code);
        button.add("action",action);
        return button;
    }
    static void board(ServerPlayer p){
        if(!has(p,"dm")||!has(p,"staff")||has(p,"out")||val(p,"seat")!=12)return;
        var s=p.level().getServer();
        int phase=Island.global(s,"phase");
        if(phase<1||phase>3){tell(p,"当前没有开放评分。");return;}
        var data=s.getCommandStorage().get(Identifier.fromNamespaceAndPath("wi","review"));
        int day=Island.global(s,"day");
        var form=new com.google.gson.JsonObject();
        form.addProperty("type","minecraft:multi_action");
        form.addProperty("title","✦  评分总览  /  第 "+day+" 天  ·  已派 "+issued(data,day)+"/3");
        form.addProperty("pause",false);form.addProperty("columns",1);
        form.addProperty("after_action","close");
        var header=new com.google.gson.JsonObject();
        header.addProperty("type","minecraft:plain_message");header.addProperty("width",285);
        header.addProperty("contents","编号及姓名    平时分 / 今日变化 / 参考档"+(phase==3?" / 自由分":"")+"\n点选学生进入档案。平时分不含封存奖励。");
        form.add("body",header);
        var rows=new com.google.gson.JsonArray();
        for(int i=1;i<=7;i++){
            ServerPlayer q=null;
            for(var a:players(p))if(val(a,"seat")==i&&has(a,"player")&&!has(a,"bot")){q=a;break;}
            if(q==null||has(q,"out")||q.isSpectator()){
                rows.add(boardRow("0"+i+"  ·  "+(q==null?"不在线":q.getScoreboardName()+"  ·  已离场"),489+i,"gray"));
                continue;
            }
            int score=val(q,"grade"),change=score-val(q,"gday"),free=val(q,"gfree");
            String line="0"+i+"  "+q.getScoreboardName()+"   "+score+" / "+(change>=0?"+":"")+change+" / "+
                (score>=90?"优秀":score>=60?"及格":score>=40?"待评":"偏低");
            if(phase==3)line+=free==0?"  ·  待评":"  ·  "+(free-1)+" 分";
            rows.add(boardRow(line,300+i,phase==3&&free==0?"light_purple":score>=60?"green":"gold"));
        }
        rows.add(boardRow("评分记录",407,"aqua"));
        if(phase==3){
            rows.add(boardRow(data.contains("epilogue")?"修改点评":"填写点评",429,"light_purple"));
            rows.add(boardRow("结束评估",427,"gold"));
        }
        form.add("actions",rows);form.add("exit_action",boardRow("返回主持台",400,"white"));
        var dialog=net.minecraft.server.dialog.Dialog.DIRECT_CODEC.parse(com.mojang.serialization.JsonOps.INSTANCE,form).getOrThrow();
        p.openDialog(net.minecraft.core.Holder.direct(dialog));
    }
    // Store literal goals per seat. Monotonic IDs make old chat buttons harmless after a reset.
    public static int jobs(ServerPlayer p,int seat,String goal,int job,boolean done){
        if(Court.locked(p))return 0;
        var server=p.level().getServer();
        var b=server.getScoreboard();
        var sys=b.getObjective("wi.sys");
        if(sys==null||has(p,"out")||has(p,"exchange")||p.isSpectator()&&!(has(p,"dm")&&has(p,"watch")))return 0;
        var started=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#started"),sys);
        if(started==null||started.value()!=1)return 0;
        boolean chair=has(p,"dm")&&has(p,"staff")&&val(p,"seat")==12;
        if(!chair&&(seat!=0||!has(p,"player")))return 0;
        if(seat==0)seat=val(p,chair?"targetq":"seat");
        if(seat<1||seat>7)return 0;
        var storage=server.getCommandStorage();
        var key=Identifier.fromNamespaceAndPath("wi","review");
        var root=storage.get(key);
        var jobs=root.getCompoundOrEmpty("jobs");
        String slot="s"+seat;
        var list=jobs.getListOrEmpty(slot);
        if(goal==null&&job==0){
            tell(p,"0"+seat+" 号 · 典狱长的任务"+(list.isEmpty()?" · 尚未派发":""));
            for(int k=list.size()-1;k>=0;k--){
                var row=list.getCompoundOrEmpty(k);
                int id=row.getIntOr("id",0);
                boolean complete=row.getBooleanOr("done",false);
                var line=Component.literal("#"+id+(complete?" 已完成 · ":" 待完成 · ")+row.getStringOr("goal",""));
                if(row.contains("points"))line.append("  ·  已评分 "+row.getIntOr("points",0));
                else if(chair&&Island.global(server,"phase")<3){
                    String cmd="/wi_done "+seat+" "+id+" "+!complete;
                    line.append(Component.literal(complete?" [重新打开]":" [确认完成]").withStyle(s->s.withColor(0x55FFFF)
                        .withUnderlined(true).withClickEvent(new net.minecraft.network.chat.ClickEvent.RunCommand(cmd))));
                }
                p.sendSystemMessage(line);
                if(chair&&!row.contains("points")&&id>0&&Island.global(server,"phase")<3){
                    var marks=Component.literal("评分 #"+id+" ");
                    for(int v=-5;v<=5;v++)marks.append(option(" ["+(v>0?"+":"")+v+"]","/wi_mark "+seat+" "+id+" "+v,
                        v<0?0xff9999:v>0?0x99ffbb:0xcccccc));
                    p.sendSystemMessage(marks);
                }
            }
            return 1;
        }
        var phase=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#phase"),sys);
        if(!chair||phase==null||phase.value()<1||phase.value()>2){tell(p,"会议开始后只能查看任务。");return 0;}
        ServerPlayer target=null;
        for(var q:players(p))if(has(q,"player")&&!has(q,"bot")&&!has(q,"out")&&!has(q,"exchange")
            &&!q.isSpectator()&&val(q,"seat")==seat){target=q;break;}
        if(target==null){tell(p,"该编号离线、出局或互换中。");return 0;}
        String message;
        if(goal!=null){
            int day=Island.global(server,"day");
            if(day<1||day>3){tell(p,"会议开始后停止派发。");return 0;}
            if(issued(root,day)>=3){tell(p,"今天全岛已派满三项。");return 0;}
            goal=goal.strip();
            if(goal.isEmpty()||goal.length()>140){tell(p,"请填写 1 至 140 字任务。");return 0;}
            job=root.getIntOr("lastJob",0)+1;
            root.putInt("lastJob",job);
            var entry=new CompoundTag();
            entry.putInt("id",job);entry.putInt("day",day);
            entry.putString("goal",goal);
            entry.putBoolean("done",false);
            list.add(entry);
            message="派发 #"+job+" · "+goal;
        }else{
            CompoundTag entry=null;
            for(int k=0;k<list.size();k++)if(list.getCompoundOrEmpty(k).getIntOr("id",0)==job){entry=list.getCompoundOrEmpty(k);break;}
            if(entry==null||entry.contains("points")||entry.getBooleanOr("done",false)==done){tell(p,"任务已更新，请重新查看。");return 0;}
            entry.putBoolean("done",done);
            message=(done?"确认完成":"重新打开")+" #"+job+" · "+entry.getStringOr("goal","");
        }
        jobs.put(slot,list);
        root.put("jobs",jobs);
        storage.set(key,root);
        tell(target,"典狱长"+message+"（调查簿可回看）");
        tell(p,"0"+seat+" 号 · "+message+"。请在任务评分中选择 −5 至 +5。");
        return 1;
    }

    // Manual chair score changes carry a reason and stay in a searchable per-round log.
    public static int epilogue(ServerPlayer p,String input){
        if(Court.locked(p))return 0;
        var s=p.level().getServer();
        if(!has(p,"dm")||!has(p,"staff")||has(p,"out")||val(p,"seat")!=12)return 0;
        if(Island.global(s,"started")!=1||Island.global(s,"day")!=3||Island.global(s,"phase")!=3){
            tell(p,"仅第三天评估会议期间可以改写点评。");return 0;
        }
        String line=input.strip();
        if(line.isBlank()||line.length()>180||line.contains("§")||line.codePoints().anyMatch(Character::isISOControl)){
            tell(p,"请输入 1 到 180 字的单行点评，原稿未变。");return 0;
        }
        String check=java.text.Normalizer.normalize(line,java.text.Normalizer.Form.NFKC)
            .toLowerCase(java.util.Locale.ROOT).replaceAll("[^a-z0-9一-鿿]","");
        if(check.contains("阿基")||check.contains("aj")||check.contains("大魔女")||check.contains("秘书")
            ||check.matches(".*(时间|时光|时空|時間|時光|時空)(回溯|倒流|倒转|逆转|重置|逆流|倒退|倒轉|逆轉).*")
            ||check.matches(".*(回溯|倒转|逆转|重置|操控|控制|倒轉|逆轉)(时间|时光|时空|時間|時光|時空).*")){
            tell(p,"点评可能揭示人物或能力，请只写岛上的现象。原稿未变。");return 0;
        }
        var key=Identifier.fromNamespaceAndPath("wi","review");
        var store=s.getCommandStorage();
        var data=store.get(key);
        data.putString("epilogue",line);
        store.set(key,data);
        tell(p,"点评已保存，结束评估前可改写。仅你可见 · "+line);
        p.sendSystemMessage(Component.literal("【改写】").withStyle(st->st.withClickEvent(new net.minecraft.network.chat.ClickEvent.RunCommand("/trigger wi set 429")))
            .append(Component.literal("  【撤回点评】").withStyle(st->st.withClickEvent(new net.minecraft.network.chat.ClickEvent.RunCommand("/trigger wi set 444")))));
        return 1;
    }
    public static int review(ServerPlayer p,int seat,int delta,String reason){
        return mark(p,seat,0,delta);
    }
    public static int mark(ServerPlayer p,int seat,int job,int delta){
        if(Court.locked(p))return 0;
        var server=p.level().getServer();
        var b=server.getScoreboard();
        var sys=b.getObjective("wi.sys");
        if(sys==null||!has(p,"dm")||!has(p,"staff")||has(p,"out")||val(p,"seat")!=12)return 0;
        var started=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#started"),sys);
        if(started==null||started.value()!=1)return 0;
        var phase=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#phase"),sys);
        if(phase==null||phase.value()<1||phase.value()>3||has(p,"exchange")||seat<1||seat>7)return 0;
        if(job==0&&(phase.value()!=3||Island.global(server,"day")!=3||delta<0||delta>10)){
            tell(p,"第三晚会议期间填写 0 至 10 分，改填覆盖。");return 0;
        }
        if(job!=0&&phase.value()==3){tell(p,"会议已开始，任务分已封存。");return 0;}
        if(job!=0&&(delta< -5||delta>5))return 0;
        ServerPlayer target=null;
        for(var q:players(p))if(q!=p&&has(q,"player")&&!has(q,"bot")&&!has(q,"out")&&!has(q,"exchange")
            &&!q.isSpectator()&&val(q,"seat")==seat){target=q;break;}
        if(target==null){tell(p,"该编号离线、未入岛或互换中。");return 0;}
        var storage=server.getCommandStorage();
        var id=Identifier.fromNamespaceAndPath("wi","review");
        var root=storage.get(id);
        int before,after;
        String why;
        if(job==0){
            before=Math.max(0,val(target,"gfree")-1);
            after=delta;
            if(val(target,"gfree")==delta+1)return 0;
            set(target,"gfree",delta+1);
            why="终评自由分（改填覆盖）";
        }else{
            var list=root.getCompoundOrEmpty("jobs").getListOrEmpty("s"+seat);
            CompoundTag row=null;
            for(int j=0;j<list.size();j++)if(list.getCompoundOrEmpty(j).getIntOr("id",0)==job)row=list.getCompoundOrEmpty(j);
            if(row==null||row.contains("points")){tell(p,"任务不存在或已评分。");return 0;}
            before=val(target,"grade");
            after=Math.max(0,Math.min(100,before+delta));
            row.putInt("points",delta);
            if(delta>0)row.putBoolean("done",true);
            set(target,"grade",after);
            why="自定义任务 #"+job;
            tell(target,why+" · "+(delta>0?"+":"")+delta+" 分");
        }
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
        tell(p,"0"+seat+" 号 · "+why+"  "+before+" → "+after);
        if(job==0)board(p);
        return 1;
    }
    static void editor(ServerPlayer p){
        if(!has(p,"draft"))return;
        var data=new StringBuilder("wi:edit:").append(val(p,"slot"));
        boolean expanded=p.level().getServer().getScoreboard().getObjective("wi.luck")!=null;
        for(int i=0;i<(expanded?7:6);i++)data.append(Character.forDigit(val(p,CARD[i]),expanded?21:11));
        int m=val(p,"pick");data.append(m<10?"0":"").append(m);
        for(int i=1;i<=13;i++)data.append(taken(p,i)?'1':'0');
        p.connection.send(new ClientboundSetActionBarTextPacket(Component.literal("分配属性 · 选择魔法").withStyle(s->s.withInsertion(data.toString()))));
    }
    public static boolean op(ServerPlayer p,String op){
        switch(op){
            case "editor" -> editor(p);
            case "reset" -> {p.removeTag("wi.mirrored");set(p,"lease",0);set(p,"proxy",0);set(p,"aboard",0);p.removeTag("wi.looted");state(p).cancelLeap();state(p).tossed=0;p.removeTag("wi.bodyMade");if(mask(p)!=null)display(p,null);state(p).hits.clear();state(p).touching.clear();}
            case "gun" -> gun(p);
            case "fresh" -> Replay.fresh(p);
            case "board" -> board(p);
            case "snapshot" -> Finale.remember(p);
            case "outcome" -> Finale.select(p.level().getServer());
            case "secret" -> Masquerade.use(p);
            case "secretMenu" -> Masquerade.menu(p);
            case "corpse" -> {corpse(p);belongings(p);Court.mark(p);}
            case "reflect" -> reflect(p);
            case "duck" -> {state(p).duck=true;p.setShiftKeyDown(true);p.setPose(Pose.CROUCHING);}
            case "drop" -> drop(p);
            case "mirror" -> {
                var q=find(p,"target");if(q==null||!npc(q)||has(q,"dm")||!actor(q))return false;
                var before=face(p);display(p,face(q));display(q,before);
                boolean dark=val(p,"witch")==1;
                set(p,"proxy",dark?val(q,"seat"):0);set(q,"proxy",dark?-1:0);
                for(var who:List.of(p,q)){set(who,"lease",3600);who.addTag("wi.mirrored");}
                tell(q,"身份暂时互换，随身物品保留。");
                tell(p,dark?"已取得任务控制权。按 J 打开调查簿。":"外貌互换三分钟，物品与权限保持原样。");
            }
            case "pair" -> {var q=find(p,"target");if(q!=null)pair(p,q);}
            case "return" -> release(p);

            case "heal" -> p.heal(10);
            case "stun" -> {state(p).stun=20;
                p.addEffect(new MobEffectInstance(MobEffects.BLINDNESS,20));
                p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS,20,10));}
            case "throw" -> {var q=owner(p,"mark");if(q!=null){
                p.fallDistance=0;p.removeEffect(net.minecraft.world.effect.MobEffects.SLOW_FALLING);if(val(q,"witch")==1){p.hurtServer(p.level(),p.damageSources().indirectMagic(q,q),8);impulse(p,q,2.15,.92);}else {state(p).tossed=100;impulse(p,q,1.05,1.08);}}}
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
    public static boolean gust(ItemStack stack){
        return stack.is(Items.WIND_CHARGE)&&stack.getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getBooleanOr("wi_gust",false);
    }
    static boolean floating(ServerPlayer p){
        if(!free(p)||val(p,"pick")!=11||p.isCreative()||p.level().dimension()!=net.minecraft.world.level.Level.OVERWORLD)return false;
        var b=p.level().getServer().getScoreboard();
        var sys=b.getObjective("wi.sys");
        if(sys==null)return false;
        var phase=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#phase"),sys);
        return phase!=null&&phase.value()>=1&&phase.value()<=2;
    }
    public static boolean launch(ServerPlayer p){
        if(!floating(p)||!has(p,"gustClaimed")||has(p,"held"))return false;
        if(p.getXRot()>45)state(p).gustJump=12;
        return true;
    }
    static void summit(ServerPlayer p,State st){
        if(!floating(p)||val(p,"witch")!=0||p.isPassenger()||has(p,"held")||val(p,"fall")>0||p.hasEffect(MobEffects.LEVITATION)){
            st.cancelLeap();return;
        }
        var now=p.position();
        if(st.lastPosition!=null && st.lastPosition.distanceToSqr(now)>64)st.cancelLeap();
        st.lastPosition=now;
        if(st.gustJump>0)st.gustJump--;
        // The two-block-wide ledge ends at X34. Only a physical landing can finish a leap.
        if(p.onGround()){
            if(st.airborne>0 && now.y<=149 && !p.getAbilities().flying){
                st.cancelLeap();story(p,"hook/summit");return;
            }
            st.airborne=0;
            st.ledge=now.x>=29&&now.x<34.3&&now.z>=-42.3&&now.z< -39.7&&now.y>=160.45&&now.y<=161.1?12:0;
            return;
        }
        if(st.airborne>0){
            if(--st.airborne==0)st.cancelLeap();
        }else if(st.ledge>0){
            var input=p.getLastClientInput();
            if(input.jump()||input.forward()||input.backward()||input.left()||input.right()||st.gustJump>0){
                st.airborne=400;st.ledge=0;
            }else st.ledge--;
        }
    }
    public static void tick(ServerPlayer p){
        if(p.removeTag("wi.readJobs"))jobs(p,0,null,0,false);
        var s=p.level().getServer();
        Rules.tick(p);
        if(has(p,"mirrored")&&(val(p,"lease")<=0||!actor(p)||Island.global(s,"phase")>=3)){
            p.removeTag("wi.mirrored");display(p,null);set(p,"lease",0);set(p,"proxy",0);
        }
        boolean patrol=val(p,"broken")==0&&has(p,"dm")&&has(p,"staff")&&has(p,"patrol")&&!has(p,"out");
        var ability=p.getAbilities();
        if(patrol&&!p.isSpectator()&&!p.isCreative()&&!ability.mayfly){
            p.addTag("wi.patrolLoan");ability.mayfly=true;ability.flying=true;p.onUpdateAbilities();
        }else if(!patrol&&p.removeTag("wi.patrolLoan")&&!p.isSpectator()&&!p.isCreative()){
            ability.flying=false;ability.mayfly=false;p.onUpdateAbilities();
            p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,80,0,false,false,false));
        }
        if(npc(p)&&!has(p,"out")&&!has(p,"actor"))p.addTag("wi.actor");
        var st=state(p);
        if(has(p,"gustClaimed")||st.ledge>0||st.airborne>0||p.getX()>=29&&p.getX()<34.3&&p.getY()>160&&p.level().getServer().getScoreboard().getObjective("wi.depth")!=null)summit(p,st);
        if(actor(p)&&val(p,"dur")>0&&(val(p,"lead")==7||val(p,"lead")==6)&&!Court.locked(p)){
            if(st.gaze==null||p.position().distanceToSqr(st.gaze)>16)st.gaze=p.position();
            p.setDeltaMovement(Vec3.ZERO);
            if(p.position().distanceToSqr(st.gaze)>.0001)p.teleportTo(st.gaze.x,st.gaze.y,st.gaze.z);
        }else st.gaze=null;
        if(st.tossed>0){
            st.tossed--;
            if(!actor(p)||Court.locked(p)||has(p,"held")||p.isInWater()||p.getAbilities().flying)st.tossed=0;
            else if(st.tossed<96&&p.onGround()){
                st.tossed=0;p.hurtServer(p.level(),p.damageSources().fall(),2);
            }
        }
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
            if(q!=null&&actor(q)&&permitted(p,q))p.displayClientMessage(Component.literal(face(q).getString()+" · "+q.blockPosition().toShortString()),true);
        }
        // Private sight is independent of timed photo and spell outlines.
        ServerPlayer nearest=null;
        if(has(p,"magicSight")&&actor(p)&&val(p,"pick")==12&&val(p,"sense")==20){
            double best=100;
            for(var q:players(p)){
                if(q==p||q.level()!=p.level()||!actor(q)||!permitted(p,q))continue;
                double distance=p.distanceToSqr(q);
                if(distance<=best&&(nearest==null||distance<best)){nearest=q;best=distance;}
            }
        }
        UUID nextSight=nearest==null?null:nearest.getUUID();
        if(st.sight!=null&&!st.sight.equals(nextSight)&&!st.glow.containsKey(st.sight)){
            var old=s.getPlayerList().getPlayer(st.sight);
            if(old!=null)outline(p,old,false);
        }
        st.sight=nextSight;
        if(nearest!=null)outline(p,nearest,true);
        var iter=st.glow.entrySet().iterator();
        while(iter.hasNext()){
            var e=iter.next();var q=s.getPlayerList().getPlayer(e.getKey());
            int n=e.getValue()-1;
            boolean on=n>0&&actor(p)&&q!=null&&actor(q)&&permitted(p,q);
            if(q!=null&&!q.getUUID().equals(st.sight))outline(p,q,on);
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
