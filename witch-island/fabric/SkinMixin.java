package wi.mixins;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.player.PlayerSkin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import java.util.UUID;

@Mixin(AbstractClientPlayer.class)
abstract class SkinMixin {
    @Unique private UUID wi$id;
    @Unique private PlayerSkin wi$skin;
    @Inject(method="method_52814",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$skinOf(CallbackInfoReturnable<PlayerSkin> ci){
        var name=wi.Powers.mask((AbstractClientPlayer)(Object)this);
        if(name==null){wi$id=null;wi$skin=null;return;}
        UUID id;
        try{id=UUID.fromString(name.getStyle().getInsertion().substring(3));}catch(IllegalArgumentException ex){return;}
        var network=Minecraft.getInstance().getConnection();
        if(network==null)return;
        var info=network.getPlayerInfo(id);
        if(!id.equals(wi$id)){wi$id=id;wi$skin=null;}
        if(info!=null)wi$skin=info.getSkin();
        if(wi$skin!=null)ci.setReturnValue(wi$skin);
    }
}

@Mixin(net.minecraft.client.multiplayer.ClientPacketListener.class)
abstract class SheetScreenMixin {
    @Inject(method="method_34076",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$music(net.minecraft.network.protocol.game.ClientboundSetActionBarTextPacket packet,org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci){
        String cue=packet.text().getStyle().getInsertion();
        if(cue!=null&&cue.startsWith("wi:disc:")){
            ci.cancel();var client=Minecraft.getInstance();
            client.execute(()->{if(client.getConnection()==(Object)this)wi.RecordSound.sync(client,cue);});return;
        }
        if(cue!=null&&cue.startsWith("wi:desk:")){
            ci.cancel();var client=Minecraft.getInstance();client.execute(()->{if(client.getConnection()==(Object)this)wi.Desk.update(client,cue);});return;
        }
        if(cue==null||!cue.startsWith("wi:music:"))return;
        ci.cancel();
        var mc=Minecraft.getInstance();
        mc.execute(()->{
            if(mc.getConnection()==(Object)this)wi.CardScreen.musicCue(mc,cue.substring(9));
        });
    }
    @Inject(method="method_34076",at=@At("TAIL"),remap=false)
    private void wi$editor(net.minecraft.network.protocol.game.ClientboundSetActionBarTextPacket packet,org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci){
        wi.CardScreen.open(packet.text().getStyle().getInsertion());
    }
}

@Mixin(Minecraft.class)
abstract class ScoreMusicMixin {
    @Inject(method="method_1544",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$score(CallbackInfoReturnable<net.minecraft.sounds.Music> ci){
        var music=wi.CardScreen.islandMusic((Minecraft)(Object)this);
        if(music!=null)ci.setReturnValue(music);
    }
}

@Mixin(Minecraft.class)
abstract class DeskKeys {
    @Inject(method="method_1574",at=@At("TAIL"),remap=false)
    private void wi$desk(org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci){wi.Desk.keys((Minecraft)(Object)this);}
}
@Mixin(net.minecraft.client.gui.Gui.class)
abstract class DeskHud {
    @Inject(method="method_1753",at=@At("TAIL"),remap=false)
    private void wi$draw(net.minecraft.client.gui.GuiGraphics g,net.minecraft.client.DeltaTracker delta,org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci){wi.Desk.hud(g);}
}

@Mixin(net.minecraft.client.sounds.SoundBufferLibrary.class)
abstract class RecordSeek {
    @Inject(method="method_19744",at=@At("RETURN"),cancellable=true,remap=false)
    private void wi$seek(net.minecraft.resources.Identifier id,boolean loop,CallbackInfoReturnable<java.util.concurrent.CompletableFuture<net.minecraft.client.sounds.AudioStream>> ci){
        if(id.toString().equals("wi:sounds/rice.ogg")){
            long ms=wi.RecordSound.seek;
            if(ms>0)ci.setReturnValue(ci.getReturnValue().thenApplyAsync(stream->wi.RecordSound.skip(stream,ms)));
        }
    }
}
