package wi;

import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetActionBarTextPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;

public final class Rice {
    public static final BlockPos BOX=new BlockPos(17,125,-20);
    private static final Map<MinecraftServer,Rice> sessions=new WeakHashMap<>();
    private UUID owner;
    private boolean fixed,playing;
    private int last=-100,revision;
    private long offset,start;
    private final Set<UUID> listeners=new HashSet<>();
    public static boolean disc(ItemStack stack){
        var data=stack.get(DataComponents.CUSTOM_DATA);
        return data!=null&&data.copyTag().getBooleanOr("wi_record",false);
    }
    private static boolean allowed(ServerPlayer p){
        return p!=null&&Rules.island(p)&&Powers.has(p,"n11")&&Powers.has(p,"staff")&&Powers.val(p,"seat")==11
            &&!Powers.has(p,"out")&&!Powers.has(p,"exchange")&&!p.isSpectator()&&p.isAlive()
            &&p.level()==p.level().getServer().overworld()&&p.getInventory().contains(Rice::disc);
    }
    public static boolean use(ServerPlayer p,ItemStack stack,BlockPos pos){
        boolean box=BOX.equals(pos)&&p.level().getBlockState(BOX).is(Blocks.JUKEBOX);
        if(!Rules.island(p)||(!box&&!disc(stack)))return false;
        if(!allowed(p)){
            p.displayClientMessage(Component.literal("只有小白米能操作这张唱片。"),true);return true;
        }
        var s=p.level().getServer();
        var r=sessions.computeIfAbsent(s,k->new Rice());
        if(s.getTickCount()-r.last<4)return true;
        r.last=s.getTickCount();
        r.owner=p.getUUID();
        r.toggle(box,System.nanoTime()/1000000);
        r.update(s);
        p.displayClientMessage(Component.literal((box?"中庭唱片机":"随身唱片")+" · "+(r.playing?"播放中":"已暂停")),true);
        return true;
    }
    private long position(long now){return offset+(playing?now-start:0);}
    private void toggle(boolean box,long now){
        offset=position(now);
        if(offset>=154500){offset=0;playing=false;}
        playing=!playing||fixed!=box;
        fixed=box;start=now;revision++;
    }
    private static void send(ServerPlayer p,String cue){
        p.connection.send(new ClientboundSetActionBarTextPacket(Component.empty().withStyle(st->st.withInsertion(cue))));
    }
    private void update(MinecraftServer s){
        var p=s.getPlayerList().getPlayer(owner);
        long ms=position(System.nanoTime()/1000000);
        boolean valid=allowed(p);
        if(!valid||ms>=154500||(fixed&&s.overworld().hasChunkAt(BOX)&&!s.overworld().getBlockState(BOX).is(Blocks.JUKEBOX))){
            playing=false;offset=0;
        }
        var source=playing?(fixed?BOX.getCenter():p.position().add(0,1.4,0)):null;
        for(var q:s.getPlayerList().getPlayers()){
            if(q instanceof Island.Dummy)continue;
            if(source!=null&&q.level()==s.overworld()&&q.distanceToSqr(source)<40*40){
                listeners.add(q.getUUID());
                send(q,"wi:disc:"+revision+":"+ms+":"+source.x+":"+source.y+":"+source.z);
            }else if(listeners.remove(q.getUUID()))send(q,"wi:disc:stop");
        }
        if(!valid)sessions.remove(s);
    }
    public static void tick(MinecraftServer s){
        var r=sessions.get(s);
        if(r!=null&&s.getTickCount()%4==0)r.update(s);
    }
}
