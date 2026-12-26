package wi.mixins;
import wi.Island;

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
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(MobEffects.class)
abstract class EffectsMixin {
    @Inject(method="<clinit>",at=@At("TAIL"))
    private static void wi$register(CallbackInfo ci) {Island.register();}
}
@Mixin(MinecraftServer.class)
abstract class TickMixin {
    @Inject(method="method_3782",at=@At("HEAD"),remap=false)
    private void wi$shutdown(CallbackInfo ci){
        var list=((MinecraftServer)(Object)this).getPlayerList();
        if(list!=null)for(var player:list.getPlayers()){wi.Powers.release(player);wi.Powers.leaveLobby(player);}
    }
    @Inject(method="method_3748",at=@At("TAIL"),remap=false)
    private void wi$tick(java.util.function.BooleanSupplier progress,CallbackInfo ci) {Island.tick((MinecraftServer)(Object)this);}
}
@Mixin(Player.class)
abstract class InventoryMixin {
    @Inject(method="method_7287",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$keepInHand(net.minecraft.world.entity.Entity entity,net.minecraft.world.InteractionHand hand,
        org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.world.InteractionResult> ci){
        if((Object)this instanceof ServerPlayer p&&wi.Rules.island(p)&&entity instanceof net.minecraft.world.entity.decoration.ItemFrame&&
                (!wi.Rules.egg(entity)||wi.Powers.bound(p.getItemInHand(hand)))){
            ci.setReturnValue(net.minecraft.world.InteractionResult.FAIL);return;
        }
        if((Object)this instanceof ServerPlayer p && hand==net.minecraft.world.InteractionHand.MAIN_HAND && wi.Court.inspect(p,entity)){ci.setReturnValue(net.minecraft.world.InteractionResult.SUCCESS);return;}
        if((Object)this instanceof ServerPlayer p && entity instanceof ServerPlayer q && ((hand==net.minecraft.world.InteractionHand.MAIN_HAND && wi.Rules.talk(p,q)) || wi.Powers.smear(p,q,p.getItemInHand(hand)))){
            ci.setReturnValue(net.minecraft.world.InteractionResult.SUCCESS);
            return;
        }
        if(wi.Powers.bound(((Player)(Object)this).getItemInHand(hand)))
            ci.setReturnValue(net.minecraft.world.InteractionResult.PASS);
    }
    @Inject(method="method_16078",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$keep(ServerLevel level,CallbackInfo ci) {
        var player=(Player)(Object)this;
        if(Island.active(player)||player.getTags().contains("wi.staff"))ci.cancel();
    }
}
@Mixin(Inventory.class)
abstract class BoundSelectionMixin {
    @Inject(method="method_37417",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$keepSelected(boolean all,org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<ItemStack> ci){
        var inv=(Inventory)(Object)this;
        if(wi.Powers.bound(inv.getSelectedItem()))ci.setReturnValue(ItemStack.EMPTY);
    }
}
@Mixin(AbstractContainerMenu.class)
abstract class BoundMenuMixin {
    @Inject(method="method_7593",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$keepTools(int index,int button,ClickType click,Player player,CallbackInfo ci){
        var menu=(AbstractContainerMenu)(Object)this;
        var inv=player.getInventory();
        var slot=index>=0&&index<menu.slots.size()?menu.slots.get(index):null;
        var stack=slot==null?ItemStack.EMPTY:slot.getItem();
        var cursor=menu.getCarried();
        boolean owned=slot!=null&&slot.container==inv;
        boolean held=wi.Powers.bound(cursor);
        boolean tool=wi.Powers.bound(stack);
        boolean swap=click==ClickType.SWAP&&(button==40||button>=0&&button<9)&&wi.Powers.bound(inv.getItem(button));
        if(!(held||tool||swap))return;
        boolean deny=click==ClickType.THROW||click==ClickType.CLONE||click==ClickType.QUICK_CRAFT
            ||!owned||click==ClickType.QUICK_MOVE&&menu!=player.inventoryMenu
            ||stack.has(net.minecraft.core.component.DataComponents.BUNDLE_CONTENTS)
            ||cursor.has(net.minecraft.core.component.DataComponents.BUNDLE_CONTENTS);
        if(deny){
            ci.cancel();
            if(player instanceof ServerPlayer)menu.broadcastFullState();
        }
    }
}
@Mixin(ServerPlayer.class)
abstract class RespawnMixin {
    @Inject(method="method_14203",at=@At("RETURN"),remap=false)
    private void wi$return(ServerPlayer old,boolean alive,CallbackInfo ci) {
        if(alive)return;
        var current=(ServerPlayer)(Object)this;
        if(old.getTags().contains("wi.staff")){
            current.getInventory().replaceWith(old.getInventory());
            for(String tag:old.getTags())if(tag.startsWith("wi."))current.addTag(tag);
        }
        if(old.level().getServer().getScoreboard().getObjective("wi.revive")==null&&wi.Powers.npc(old)&&old.getTags().contains("wi.perma")){
            for(String t:old.getTags())if(t.startsWith("wi."))current.addTag(t);
            current.addTag("wi.out");current.removeTag("wi.actor");current.setGameMode(GameType.SPECTATOR);
            return;
        }
        if(!Island.active(old))return;
        if(wi.Rules.managed(old)){
            current.setInvulnerable(false);
            current.getAbilities().invulnerable=false;
            current.invulnerableTime=0;
            current.addTag("wi.recheckHP");
        }
        current.getInventory().replaceWith(old.getInventory());
        for(String tag:old.getTags())if(tag.startsWith("wi."))current.addTag(tag);
    }
}


@Mixin(net.minecraft.world.entity.Entity.class)
abstract class SignalMixin {
    @Inject(method="method_5762",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$noPush(double x,double y,double z,CallbackInfo ci){
        if((Object)this instanceof net.minecraft.world.entity.decoration.Mannequin m && m.getTags().contains("wi.corpse"))ci.cancel();
    }
    @Inject(method="method_5780",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$signal(String tag,org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<Boolean> ci){
        if(tag.startsWith("wi.op_")&&(Object)this instanceof ServerPlayer p&&wi.Powers.op(p,tag.substring(6)))ci.setReturnValue(true);
    }
}
@Mixin(net.minecraft.world.entity.LivingEntity.class)
abstract class SpeedMixin {
    @Inject(method="method_5810",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$fixed(org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<Boolean> ci){
        if((Object)this instanceof net.minecraft.world.entity.decoration.Mannequin m && m.getTags().contains("wi.corpse"))ci.setReturnValue(false);
    }
    @Inject(method="method_5728",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$sprint(boolean sprint,CallbackInfo ci){
        if(sprint&&(Object)this instanceof Player p&&p.getAbilities().flying&&p.getAbilities().getFlyingSpeed()==.023f)ci.cancel();
    }
}
@Mixin(net.minecraft.world.food.FoodData.class)
abstract class MealsMixin {
    @Inject(method="method_7588",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$food(ServerPlayer p,CallbackInfo ci){if(wi.Rules.managed(p))ci.cancel();}
}
@Mixin(Player.class)
abstract class DamageMixin {
    @Inject(method="method_7324",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$rite(net.minecraft.world.entity.Entity target,CallbackInfo ci){
        if((Object)this instanceof ServerPlayer p&&wi.Powers.forbidRite(p))ci.cancel();
    }
    @org.spongepowered.asm.mixin.Unique private float wi$hp;
    @Inject(method="method_6074",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$before(ServerLevel l,net.minecraft.world.damagesource.DamageSource src,float amount,CallbackInfo ci){
        wi$hp=((Player)(Object)this).getHealth();
        if((Object)this instanceof ServerPlayer p&&(wi.Court.locked(p)||wi.Rules.shield(p,src.getEntity())))ci.cancel();
    }
    @Inject(method="method_6074",at=@At("RETURN"),remap=false)
    private void wi$after(ServerLevel l,net.minecraft.world.damagesource.DamageSource src,float amount,CallbackInfo ci){
        if((Object)this instanceof ServerPlayer p){
            wi.Masquerade.survive(p,src,wi$hp);
            wi.Trace.hit(p,src,wi$hp-p.getHealth());
            wi.Powers.damage(p,src.getEntity(),wi$hp-p.getHealth());
        }
    }
    @Inject(method="method_5476",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$name(org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.network.chat.Component> ci){
        var name=wi.Powers.mask((Player)(Object)this);
        if(name!=null)ci.setReturnValue(name);
    }
}
@Mixin(ServerPlayer.class)
abstract class DeathMixin {
    @Inject(method="method_75004",at=@At("RETURN"),cancellable=true,remap=false)
    private void wi$permissions(org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.server.permissions.PermissionSet> ci){
        var p=(ServerPlayer)(Object)this;
        if(p.level()!=null&&wi.Rules.operator(p)&&!net.minecraft.commands.Commands.LEVEL_GAMEMASTERS.check(ci.getReturnValue()))
            ci.setReturnValue(net.minecraft.server.permissions.LevelBasedPermissionSet.GAMEMASTER);
    }
    @Inject(method="method_64397",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$safe(ServerLevel level,net.minecraft.world.damagesource.DamageSource src,float damage,org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<Boolean> ci){
        var p=(ServerPlayer)(Object)this;
        if(wi.Court.locked(p)||wi.Rules.island(p)&&Island.global(level.getServer(),"started")==0)ci.setReturnValue(false);
    }
    @Inject(method="method_64400",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$peace(CallbackInfo ci){if(wi.Rules.managed((ServerPlayer)(Object)this))ci.cancel();}
    @Inject(method="method_6078",at=@At("HEAD"),remap=false)
    private void wi$death(net.minecraft.world.damagesource.DamageSource src,CallbackInfo ci){
        var p=(ServerPlayer)(Object)this;
        wi.Masquerade.fall(p,src);
        wi.Trace.last(p,src);
        wi.Powers.death(p,src.getEntity());
        wi.Trace.clear(p);
    }
    @Inject(method="method_14206",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$tab(org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.network.chat.Component> ci){
        var name=wi.Powers.mask((ServerPlayer)(Object)this);
        if(name!=null)ci.setReturnValue(name);
    }
}
@Mixin(net.minecraft.server.players.PlayerList.class)
abstract class LogoutMixin {
    @Inject(method="method_14611",at=@At("HEAD"),remap=false)
    private void wi$logout(ServerPlayer p,CallbackInfo ci){wi.Powers.release(p);wi.Powers.disconnect(p);wi.Powers.leaveLobby(p);}
}

@Mixin({net.minecraft.world.item.WritableBookItem.class,net.minecraft.world.item.WrittenBookItem.class})
abstract class CardMixin {
    @Inject(method="method_7836",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$book(net.minecraft.world.level.Level level,Player player,net.minecraft.world.InteractionHand hand,
        org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.world.InteractionResult> ci){
        if(!player.isShiftKeyDown())return;
        var data=player.getItemInHand(hand).get(net.minecraft.core.component.DataComponents.CUSTOM_DATA);
        if(data==null||!data.copyTag().getBooleanOr("wi_card",false))return;
        if(player instanceof ServerPlayer p){
            var board=p.level().getServer().getScoreboard();
            var trigger=board.getObjective("wi");
            if(trigger!=null)board.getOrCreatePlayerScore(p,trigger).set(56);
        }
        ci.setReturnValue(net.minecraft.world.InteractionResult.SUCCESS);
    }
}

@Mixin(net.minecraft.commands.Commands.class)
abstract class FormCommandMixin {
    @Inject(method="<init>",at=@At("RETURN"))
    private void wi$registerForm(CallbackInfo ci){
        var commands=(net.minecraft.commands.Commands)(Object)this;
        wi.Rules.commands(commands);
        wi.Court.commands(commands);
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_form")
            .then(net.minecraft.commands.Commands.argument("form",com.mojang.brigadier.arguments.StringArgumentType.word())
            .executes(ctx->wi.Powers.submit(ctx.getSource().getPlayerOrException(),ctx.getArgument("form",String.class)))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_jobs")
            .executes(ctx->wi.Powers.jobs(ctx.getSource().getPlayerOrException(),0,null,0,false)));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_task")
            .then(net.minecraft.commands.Commands.argument("seat",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1,7))
            .then(net.minecraft.commands.Commands.argument("goal",com.mojang.brigadier.arguments.StringArgumentType.greedyString())
            .executes(ctx->wi.Powers.jobs(ctx.getSource().getPlayerOrException(),ctx.getArgument("seat",Integer.class),ctx.getArgument("goal",String.class),0,false)))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_mark")
            .then(net.minecraft.commands.Commands.argument("seat",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1,7))
            .then(net.minecraft.commands.Commands.argument("job",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1))
            .then(net.minecraft.commands.Commands.argument("points",com.mojang.brigadier.arguments.IntegerArgumentType.integer(-5,5))
            .executes(ctx->wi.Powers.mark(ctx.getSource().getPlayerOrException(),ctx.getArgument("seat",Integer.class),ctx.getArgument("job",Integer.class),ctx.getArgument("points",Integer.class)))))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_done")
            .then(net.minecraft.commands.Commands.argument("seat",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1,7))
            .then(net.minecraft.commands.Commands.argument("job",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1))
            .then(net.minecraft.commands.Commands.argument("done",com.mojang.brigadier.arguments.BoolArgumentType.bool())
            .executes(ctx->wi.Powers.jobs(ctx.getSource().getPlayerOrException(),ctx.getArgument("seat",Integer.class),null,ctx.getArgument("job",Integer.class),ctx.getArgument("done",Boolean.class)))))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_epilogue")
            .executes(ctx->wi.Powers.epilogue(ctx.getSource().getPlayerOrException(),""))
            .then(net.minecraft.commands.Commands.argument("line",com.mojang.brigadier.arguments.StringArgumentType.greedyString())
            .executes(ctx->wi.Powers.epilogue(ctx.getSource().getPlayerOrException(),ctx.getArgument("line",String.class)))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_shout")
            .then(net.minecraft.commands.Commands.argument("line",com.mojang.brigadier.arguments.StringArgumentType.greedyString())
            .executes(ctx->wi.Powers.shout(ctx.getSource().getPlayerOrException(),ctx.getArgument("line",String.class)))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_voice")
            .then(net.minecraft.commands.Commands.argument("seat",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1,12))
            .then(net.minecraft.commands.Commands.argument("line",com.mojang.brigadier.arguments.StringArgumentType.greedyString())
            .executes(ctx->wi.Powers.voice(ctx.getSource().getPlayerOrException(),ctx.getArgument("seat",Integer.class),ctx.getArgument("line",String.class))))));
        commands.getDispatcher().register(net.minecraft.commands.Commands.literal("wi_reason")
            .then(net.minecraft.commands.Commands.argument("seat",com.mojang.brigadier.arguments.IntegerArgumentType.integer(1,7))
            .then(net.minecraft.commands.Commands.argument("delta",com.mojang.brigadier.arguments.IntegerArgumentType.integer(-100,100))
            .executes(ctx->wi.Powers.review(ctx.getSource().getPlayerOrException(),ctx.getArgument("seat",Integer.class),ctx.getArgument("delta",Integer.class),""))
            .then(net.minecraft.commands.Commands.argument("reason",com.mojang.brigadier.arguments.StringArgumentType.greedyString())
            .executes(ctx->wi.Powers.review(ctx.getSource().getPlayerOrException(),ctx.getArgument("seat",Integer.class),ctx.getArgument("delta",Integer.class),ctx.getArgument("reason",String.class)))))));
    }
}

@Mixin(net.minecraft.world.entity.item.ItemEntity.class)
abstract class FurnaceMixin {
    @Inject(method="method_64397",at=@At("RETURN"),remap=false)
    private void wi$burn(ServerLevel level,net.minecraft.world.damagesource.DamageSource source,float amount,
            org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<Boolean> ci){
        var item=(net.minecraft.world.entity.item.ItemEntity)(Object)this;
        if(item.isRemoved() && source.is(net.minecraft.tags.DamageTypeTags.IS_FIRE))wi.Powers.burn(item);
    }
}

@Mixin(net.minecraft.world.item.WindChargeItem.class)
abstract class GustMixin {
    @Inject(method="method_7836",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$checkGust(net.minecraft.world.level.Level level,Player player,net.minecraft.world.InteractionHand hand,
        org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.world.InteractionResult> ci){
        var stack=player.getItemInHand(hand);
        if(wi.Powers.gust(stack)&&(player.getCooldowns().isOnCooldown(stack)||player instanceof ServerPlayer p&&!wi.Powers.launch(p)))
            ci.setReturnValue(net.minecraft.world.InteractionResult.FAIL);
    }
    // Keep the vanilla projectile, sound and stat. Skip only consumption for the signed barrel item.
    @Inject(method="method_7836",at=@At(value="INVOKE",target="Lnet/minecraft/class_1799;method_57008(ILnet/minecraft/class_1309;)V",remap=false),cancellable=true,remap=false)
    private void wi$keepGust(net.minecraft.world.level.Level level,Player player,net.minecraft.world.InteractionHand hand,
        org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.world.InteractionResult> ci){
        var stack=player.getItemInHand(hand);
        if(!wi.Powers.gust(stack))return;
        player.getCooldowns().addCooldown(stack,100);
        ci.setReturnValue(net.minecraft.world.InteractionResult.SUCCESS);
    }
}

@Mixin(net.minecraft.server.network.ServerGamePacketListenerImpl.class)
abstract class HearingMixin {
    @org.spongepowered.asm.mixin.Shadow(remap=false) private boolean field_64601;
    // Direct respawns can bypass the client-command path that clears waitingForRespawn.
    @Inject(method="method_65306",at=@At("TAIL"),remap=false)
    private void wi$loaded(CallbackInfo ci){
        var p=((net.minecraft.server.network.ServerGamePacketListenerImpl)(Object)this).player;
        if(p.isAlive()&&wi.Rules.managed(p)&&p.getTags().contains("wi.recheckHP"))field_64601=false;
    }
    @Inject(method="method_44155",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$chat(CallbackInfo ci){
        if(wi.Court.mute(((net.minecraft.server.network.ServerGamePacketListenerImpl)(Object)this).player))ci.cancel();
    }
    @Inject(method={"method_12062","method_12066","method_12046","method_12065","method_12076"},at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$lock(CallbackInfo ci){
        var p=((net.minecraft.server.network.ServerGamePacketListenerImpl)(Object)this).player;
        if(p.getTags().contains("wi.hearing")&&p.level().getServer().isSameThread())ci.cancel();
    }
}
@Mixin(net.minecraft.world.entity.LivingEntity.class)
abstract class PauseEffectsMixin {
    @Inject(method="method_6050",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$pause(CallbackInfo ci){if((Object)this instanceof ServerPlayer p&&wi.Court.locked(p))ci.cancel();}
}

@Mixin({net.minecraft.world.entity.decoration.BlockAttachedEntity.class,net.minecraft.world.entity.decoration.ItemFrame.class})
abstract class WallMixin {
    @Inject(method="method_64397",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$wall(ServerLevel level,net.minecraft.world.damagesource.DamageSource src,float amount,org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<Boolean> ci){
        if(wi.Rules.protect((net.minecraft.world.entity.Entity)(Object)this))ci.setReturnValue(false);
    }
}
@Mixin(net.minecraft.server.level.ServerPlayerGameMode.class)
abstract class ShelfMixin {
    @Inject(method="method_14256",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$record(ServerPlayer p,net.minecraft.world.level.Level level,ItemStack item,net.minecraft.world.InteractionHand hand,CallbackInfoReturnable<net.minecraft.world.InteractionResult> ci){
        if(wi.Rice.use(p,item,null))ci.setReturnValue(net.minecraft.world.InteractionResult.SUCCESS);
    }
    @Inject(method="method_14262",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$shelf(ServerPlayer p,net.minecraft.world.level.Level l,ItemStack item,net.minecraft.world.InteractionHand hand,net.minecraft.world.phys.BlockHitResult hit,org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable<net.minecraft.world.InteractionResult> ci){
        if(wi.Rice.use(p,item,hit.getBlockPos())){
            ci.setReturnValue(net.minecraft.world.InteractionResult.SUCCESS);return;
        }
        if(wi.Rules.island(p)&&wi.Powers.bound(item)&&l.getBlockState(hit.getBlockPos()).getBlock() instanceof net.minecraft.world.level.block.ShelfBlock)
            ci.setReturnValue(net.minecraft.world.InteractionResult.FAIL);
    }
}
