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
    @Inject(method="method_34076",at=@At("TAIL"),remap=false)
    private void wi$editor(net.minecraft.network.protocol.game.ClientboundSetActionBarTextPacket packet,org.spongepowered.asm.mixin.injection.callback.CallbackInfo ci){
        wi.CardScreen.open(packet.text().getStyle().getInsertion());
    }
}
