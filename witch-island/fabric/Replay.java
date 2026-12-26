package wi;

import java.util.*;
import java.io.IOException;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.scores.ScoreHolder;

/** Only the packaged adventure world opts in. Never replace open region files. */
public final class Replay {
    private static final Map<MinecraftServer,Replay> active=new WeakHashMap<>();
    private final ListTag chunks;
    private final LinkedHashMap<ChunkPos,CompoundTag> pending=new LinkedHashMap<>();
    private int cursor,wait,pass;
    public Replay(CompoundTag template) throws IOException {
        chunks=template.getListOrEmpty("chunks");
        if(template.getIntOr("format",0)!=1||chunks.size()!=676)throw new IOException("Invalid island template");
        Set<ChunkPos> seen=new HashSet<>();
        for(int i=0;i<chunks.size();i++){
            var c=chunks.getCompoundOrEmpty(i);
            int x=c.getIntOr("x",999),z=c.getIntOr("z",999);
            if(!(x>=-6&&x<=9&&z>=-11&&z<=10||x>=-47&&x<=-30&&z>=2&&z<=19)
                ||!seen.add(new ChunkPos(x,z)))throw new IOException("Invalid chunk");
            var sections=c.getListOrEmpty("sections");
            int mask=0;
            for(int j=0;j<sections.size();j++){
                var sec=sections.getCompoundOrEmpty(j);
                int y=sec.getIntOr("Y",-1);
                var states=sec.getCompoundOrEmpty("states");
                int count=states.getListOrEmpty("palette").size();
                int per=64/bits(count);
                if(y<5||y>12||count<1||count>4096||count>1&&states.getLongArray("data").orElseThrow().length!=(4095/per+1))
                    throw new IOException("Invalid section");
                mask|=1<<y;
            }
            if(mask!=8160)throw new IOException("Missing section");
        }
    }
    static int bits(int size){return Math.max(4,32-Integer.numberOfLeadingZeros(size-1));}
    static int flag(MinecraftServer s,String key){
        var b=s.getScoreboard();var o=b.getObjective("wi.sys");
        if(o==null)return 0;
        var v=b.getPlayerScoreInfo(ScoreHolder.forNameOnly("#"+key),o);
        return v==null?0:v.value();
    }
    static void run(MinecraftServer s,String name){
        var f=s.getFunctions();
        f.execute(f.get(Identifier.fromNamespaceAndPath("wi","replay/"+name)).orElseThrow(),f.getGameLoopSender());
    }
    static void message(MinecraftServer s,String text){
        s.getPlayerList().broadcastSystemMessage(Component.literal(text),false);
    }
    static void tick(MinecraftServer s){
        if(flag(s,"restarting")!=1)return;
        ServerLevel level=s.overworld();
        Replay job=active.get(s);
        try{
            if(job==null){
                var path=s.getWorldPath(LevelResource.ROOT).resolve("wi-start.nbt");
                job=new Replay(NbtIo.readCompressed(path,NbtAccounter.create(128L<<20)));
                active.put(s,job);
                for(var p:List.copyOf(s.getPlayerList().getPlayers())){
                    p.closeContainer();
                    if(p instanceof Island.Dummy)p.addTag("wi.remove");
                    else Powers.release(p);
                }
                run(s,"hold");
            }
            for(var p:s.getPlayerList().getPlayers())if(!p.isSpectator()&&!(p instanceof Island.Dummy))
                p.setGameMode(net.minecraft.world.level.GameType.SPECTATOR);
            if(job.step(level)){
                active.remove(s);
                run(s,"finish");
            }
        }catch(Exception ex){
            if(job!=null)for(var pos:job.pending.keySet())job.release(level,pos);
            active.remove(s);
            ex.printStackTrace();
            run(s,"failed");
        }
    }
    void release(ServerLevel level,ChunkPos pos){
        level.getChunkSource().removeTicketWithRadius(TicketType.PORTAL,pos,2);
    }
    // Restore terrain first. Hanging decorations need their backing blocks in adjacent chunks.
    public boolean step(ServerLevel level){
        while(pending.size()<18&&cursor<chunks.size()){
            var c=chunks.getCompoundOrEmpty(cursor++);
            if(pass==1&&c.getListOrEmpty("actors").isEmpty())continue;
            var pos=new ChunkPos(c.getIntOr("x",0),c.getIntOr("z",0));
            level.getChunkSource().addTicketWithRadius(TicketType.PORTAL,pos,2);
            pending.put(pos,c);
        }
        int processed=0;
        var it=pending.entrySet().iterator();
        while(it.hasNext()&&processed<4){
            var entry=it.next();var pos=entry.getKey();
            if(!level.isPositionTickingWithEntitiesLoaded(pos.toLong()))continue;
            restore(level,entry.getValue(),pass==1);
            release(level,pos);it.remove();processed++;
        }
        if(processed>0)wait=0;
        if(++wait%120==0)for(var pos:pending.keySet())level.getChunkSource().addTicketWithRadius(TicketType.PORTAL,pos,2);
        if(wait>900)throw new IllegalStateException("Island chunks unavailable");
        if(pending.isEmpty()&&cursor==chunks.size()){
            if(pass==1)return true;
            pass=1;cursor=0;
            message(level.getServer(),"地图已复原，正在放回展示物和动物。");
        }
        return false;
    }
    public static void restore(ServerLevel level,CompoundTag c,boolean actors){
        int x=c.getIntOr("x",0),z=c.getIntOr("z",0);
        if(actors){
            var rows=c.getListOrEmpty("actors");
            for(int i=0;i<rows.size();i++){
                var e=EntityType.loadEntityRecursive(rows.getCompoundOrEmpty(i).copy(),level,EntitySpawnReason.LOAD,EntityProcessor.NOP);
                if(e==null)throw new IllegalStateException("Invalid island entity");
                var old=level.getEntity(e.getUUID());
                if(old!=null&&!(old instanceof ServerPlayer))old.discard();
                if(!level.tryAddFreshEntityWithPassengers(e))throw new IllegalStateException("Duplicate island entity "+e);
            }
            return;
        }
        var chunk=level.getChunk(x,z);
        List<Entity> remove=new ArrayList<>();
        for(var e:level.getAllEntities())if(!(e instanceof ServerPlayer)&&e.chunkPosition().equals(chunk.getPos()))remove.add(e);
        remove.forEach(Entity::discard);
        int bx=x*16,bz=z*16;
        var box=new BoundingBox(bx,80,bz,bx+15,207,bz+15);
        level.clearBlockEvents(box);
        level.getBlockTicks().clearArea(box);
        level.getFluidTicks().clearArea(box);
        var lookup=level.registryAccess().lookupOrThrow(Registries.BLOCK);
        var pos=new BlockPos.MutableBlockPos();
        var sections=c.getListOrEmpty("sections");
        for(int i=0;i<sections.size();i++){
            var sec=sections.getCompoundOrEmpty(i);
            int y=16*sec.getIntOr("Y",0);
            var states=sec.getCompoundOrEmpty("states");
            var pal=states.getListOrEmpty("palette");
            BlockState[] blocks=new BlockState[pal.size()];
            for(int j=0;j<blocks.length;j++)blocks[j]=NbtUtils.readBlockState(lookup,pal.getCompoundOrEmpty(j));
            int bits=bits(blocks.length),per=64/bits;
            var data=states.getLongArray("data").orElse(null);
            var live=chunk.getSection(chunk.getSectionIndex(y));
            if(blocks.length==1&&blocks[0].isAir()&&live.hasOnlyAir())continue;
            for(int k=0;k<4096;k++){
                var state=blocks[blocks.length==1?0:(int)(data[k/per]>>>(bits*(k%per)))&((1<<bits)-1)];
                int dx=k&15,dy=k>>8,dz=k>>4&15;
                if(live.getBlockState(dx,dy,dz)==state)continue;
                pos.set(bx+dx,y+dy,bz+dz);
                level.setBlock(pos.immutable(),state,Block.UPDATE_CLIENTS|Block.UPDATE_SKIP_ALL_SIDEEFFECTS);
            }
        }
        var rows=c.getListOrEmpty("tiles");
        for(int i=0;i<rows.size();i++){
            var t=rows.getCompoundOrEmpty(i);
            var p=new BlockPos(t.getIntOr("x",0),t.getIntOr("y",0),t.getIntOr("z",0));
            if(!box.isInside(p))throw new IllegalStateException("Invalid tile position");
            var state=level.getBlockState(p);
            var tile=BlockEntity.loadStatic(p,state,t.copy(),level.registryAccess());
            if(tile==null)throw new IllegalStateException("Invalid tile at "+p);
            level.removeBlockEntity(p);
            level.setBlockEntity(tile);
            tile.setChanged();
            level.sendBlockUpdated(p,state,state,Block.UPDATE_CLIENTS);
        }
        var ticks=c.getListOrEmpty("ticks");
        for(int i=0;i<ticks.size();i++){
            var t=ticks.getCompoundOrEmpty(i);
            var p=new BlockPos(t.getIntOr("x",0),t.getIntOr("y",0),t.getIntOr("z",0));
            if(box.isInside(p))level.scheduleTick(p,level.getBlockState(p).getBlock(),Math.max(1,t.getIntOr("t",1)));
        }
    }
    static void fresh(ServerPlayer p){
        p.closeContainer();
        p.getEnderChestInventory().clearContent();
        var meal=new CompoundTag();
        meal.putInt("foodLevel",20);meal.putInt("foodTickTimer",0);
        meal.putFloat("foodSaturationLevel",5);meal.putFloat("foodExhaustionLevel",0);
        p.getFoodData().readAdditionalSaveData(net.minecraft.world.level.storage.TagValueInput.create(
            net.minecraft.util.ProblemReporter.DISCARDING,p.level().registryAccess(),meal));
        p.setHealth(p.getMaxHealth());
        p.setAirSupply(p.getMaxAirSupply());p.clearFire();p.setTicksFrozen(0);p.fallDistance=0;
        p.setExperienceLevels(0);p.setExperiencePoints(0);p.totalExperience=0;
        Powers.states.remove(p);
        if(Powers.mask(p)!=null)Powers.display(p,null);
        for(var tag:List.copyOf(p.getTags()))if(tag.startsWith("wi.")&&!Set.of("wi.arrived","wi.cardgiven","wi.loan","wi.patrolLoan").contains(tag))p.removeTag(tag);
    }
}
