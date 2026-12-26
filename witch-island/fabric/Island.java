package wi;

import com.mojang.authlib.GameProfile;
import io.netty.channel.ChannelFutureListener;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.*;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.GameType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

public final class Island {
    public static Holder<MobEffect> witch, suppress, slayer, justice, sight;
    static final class Mark extends MobEffect {
        Mark(MobEffectCategory category, int color) { super(category,color); }
    }
    static Holder<MobEffect> put(String name, MobEffectCategory category, int color) {
        return Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT,Identifier.fromNamespaceAndPath("wi",name),new Mark(category,color));
    }
    public static void register() {
        witch=put("witch",MobEffectCategory.BENEFICIAL,0xbd244c);
        justice=put("justice",MobEffectCategory.BENEFICIAL,0xf4c956);
        sight=put("sight",MobEffectCategory.BENEFICIAL,0x83d9f7);
        slayer=put("slayer",MobEffectCategory.BENEFICIAL,0xeead45);
        suppress=put("suppress",MobEffectCategory.HARMFUL,0x926aa8);
    }
    static void mark(ServerPlayer p, Holder<MobEffect> e, boolean enabled) {
        var old=p.getEffect(e);
        if(!enabled) { if(old!=null)p.removeEffect(e); }
        else if(old==null || old.getDuration()<25) p.addEffect(new MobEffectInstance(e,60,0,false,false,true));
    }
    public static int score(MinecraftServer s,ServerPlayer p,String key) {
        var b=s.getScoreboard();
        var o=b.getObjective("wi."+key);
        var v=o==null?null:b.getPlayerScoreInfo(p,o);
        return v==null ? 0 : v.value();
    }
    public static boolean active(Player p) {return p.getTags().contains("wi.player") && !p.getTags().contains("wi.out");}
    static void abilities(MinecraftServer s, ServerPlayer p) {
        boolean live=active(p) && p.isAlive() && !p.isSpectator();
        if(live&&p.getTags().contains("wi.recheckHP")&&score(s,p,"death")==0&&p.connection.hasClientLoaded()){
            p.removeTag("wi.recheckHP");
            var hp=p.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
            var id=net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","max_health");
            double boost=.75*Math.clamp(score(s,p,"hp"),0,20);
            if(hp!=null&&boost>0&&hp.getModifier(id)==null){
                hp.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id,boost,net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_VALUE));
            }
            if(!p.getTags().contains("wi.restorehp")&&p.hasEffect(net.minecraft.world.effect.MobEffects.INSTANT_HEALTH))
                p.setHealth(p.getMaxHealth());
            if(p.gameMode.getGameModeForPlayer()==net.minecraft.world.level.GameType.ADVENTURE){
                p.setInvulnerable(false);p.getAbilities().invulnerable=false;p.onUpdateAbilities();
            }
        }
        mark(p,witch,live && !p.getTags().contains("wi.veiled") && score(s,p,"witch")==1);
        mark(p,justice,live && p.getTags().contains("wi.justice") && score(s,p,"mind")==20);
        mark(p,sight,live && p.getTags().contains("wi.magicSight") && score(s,p,"pick")==12 && score(s,p,"sense")==20);
        mark(p,slayer,live && score(s,p,"pick")==1);
        mark(p,suppress,live && score(s,p,"aura")==1);
        if(p.removeTag("wi.restorehp") && live) p.setHealth(Math.max(1,score(s,p,"prev") / 100f));
        var a=p.getAbilities();
        boolean loan=p.getTags().contains("wi.loan");
        if(p.isCreative() || p.isSpectator()) {if(p.removeTag("wi.loan")){a.setFlyingSpeed(.05f);p.onUpdateAbilities();}return;}
        if(live && score(s,p,"fly")>0 && p.getTags().contains("wi.float")) {
            p.setSprinting(false);
            if(!loan && !a.mayfly) {
                a.setFlyingSpeed(.023f);
                p.addTag("wi.loan");
                a.mayfly=true; a.flying=true;
                p.onUpdateAbilities();
            }
            if(loan && !a.mayfly) {a.mayfly=true; a.flying=true; p.onUpdateAbilities();}
            double limit=score(s,p,"abyss")/10.0+(score(s,p,"witch")==1?4:2);
            if(p.getY()>limit && p.getTags().contains("wi.loan")) {
                p.teleportTo(p.getX(),limit,p.getZ());
                p.removeTag("wi.float");
                var obj=s.getScoreboard().getObjective("wi.fly");
                s.getScoreboard().getOrCreatePlayerScore(p,obj).set(0);
                if(p.removeTag("wi.loan")){a.setFlyingSpeed(.05f);a.flying=false;a.mayfly=false;p.onUpdateAbilities();}
                p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING,70,0,false,false,false));
            }
        } else if(p.removeTag("wi.loan")) {
            a.setFlyingSpeed(.05f);a.flying=false;a.mayfly=false;p.onUpdateAbilities();
        }
    }

    // A real ServerPlayer with a local, non-networked GameTest-style connection.
    static final class Loop extends Connection {
        Loop(){super(PacketFlow.SERVERBOUND);}
        @Override public void send(Packet<?> packet) {}
        @Override public void send(Packet<?> packet,ChannelFutureListener listener) {}
        @Override public void send(Packet<?> packet,ChannelFutureListener listener,boolean flush) {}
    }
    static final class Dummy extends ServerPlayer {
        EmbeddedChannel local;
        Dummy(MinecraftServer s,ServerLevel level,CommonListenerCookie cookie) {
            super(s,level,cookie.gameProfile(),cookie.clientInformation());
        }
    }
    public static ServerPlayer spawn(MinecraftServer s,ServerPlayer owner) {
        UUID id=UUID.randomUUID();
        var cookie=CommonListenerCookie.createInitial(new GameProfile(id,"WI_Test_"+id.toString().substring(0,6)),false);
        var bot=new Dummy(s,owner.level(),cookie);
        var con=new Loop();
        bot.local=new EmbeddedChannel(con);
        s.getPlayerList().placeNewPlayer(con,bot,cookie);
        bot.setGameMode(GameType.SURVIVAL);
        var v=owner.position().add(owner.getLookAngle().multiply(1,0,1).normalize().scale(3));
        bot.teleportTo(owner.level(),v.x,v.y,v.z,Set.of(),owner.getYRot()+180,0,false);
        bot.connection.resetPosition();bot.connection.handleAcceptPlayerLoad(new net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket());
        bot.getInventory().setItem(0,new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.IRON_SWORD));
        bot.addTag("wi.bot");bot.addTag("wi.actor");bot.addTag("wi.test");
        var board=s.getScoreboard();
        for(String k:List.of("pick","last","slot","witch","wait","timer","mp")) {
            var o=board.getObjective("wi."+k);
            if(o!=null) board.getOrCreatePlayerScore(bot,o).set(switch(k){case "pick","last"->9;case "slot"->8;case "mp"->100;default->0;});
        }
        return bot;
    }
    static void remove(MinecraftServer s,Dummy d) {
        s.getPlayerList().remove(d);
        d.local.finishAndReleaseAll();
    }
    public static int global(MinecraftServer s,String name){
        var b=s.getScoreboard();var obj=b.getObjective("wi.sys");
        if(obj==null)return 0;
        var score=b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#"+name),obj);
        return score==null?0:score.value();
    }
    public static String scene(MinecraftServer s,ServerPlayer p){
        int end=global(s,"ending"), phase=global(s,"phase");
        if(end>0)return end==6||end==7?"graduate":"loop";
        if(phase>=3)return "review";
        if(phase==0)return "arrival";
        if(phase==2)return "night";
        if(active(p)&&score(s,p,"witch")==1)return "witch";
        if(p.getY()<118)return "deep";
        if(global(s,"day")==3)return "last";
        return "day";
    }
    public static void tick(MinecraftServer s) {
        Replay.tick(s);
        Rice.tick(s);
        if(s.getPlayerList()!=null&&s.getScoreboard().getObjective("wi.sys")!=null){
            if(s.getTickCount()%10==0)Court.clock(s);
            for(var p:s.getPlayerList().getPlayers()){
                Court.expire(p,s.getTickCount());
                Rules.role(p);
            }
        }
        if(Court.tick(s))return;
        TrialAuto.tick(s);
        var list=s.getPlayerList();
        if(list==null)return;
        boolean ready=s.getScoreboard().getObjective("wi.fly")!=null;
        var players=List.copyOf(list.getPlayers());
        boolean alone=players.stream().allMatch(p->p instanceof Dummy);
        for(ServerPlayer p:players) {
            if(ready&&p.removeTag("wi.fresh"))Replay.fresh(p);
            if(ready)Powers.tick(p);
            if(ready&&s.getTickCount()%10==0&&Rules.managed(p))Journal.sync(p);
            if(ready&&!(p instanceof Dummy)&&s.getTickCount()%20==0&&s.getScoreboard().getObjective("wi.luck")!=null&&global(s,"hall")==1){
                var cue="wi:music:"+scene(s,p);
                p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetActionBarTextPacket(
                    net.minecraft.network.chat.Component.empty().withStyle(style->style.withInsertion(cue))));
            }
            if(p instanceof Dummy d) {
                if(alone || !d.isAlive() || d.getTags().contains("wi.remove")) remove(s,d);
                else d.doTick();
                continue;
            }
            if(!ready || (!active(p) && !p.getTags().contains("wi.loan") && !p.getTags().contains("wi.spawn") && !p.getTags().contains("wi.bridge")))continue;
            p.addTag("wi.bridge");
            abilities(s,p);
            if(p.removeTag("wi.spawn") && players.stream().filter(q->q instanceof Dummy).count()<7) spawn(s,p);
        }
    }
}
