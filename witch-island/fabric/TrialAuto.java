package wi;

import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.world.level.storage.LevelResource;

/**
 * The trial jar embeds wi_trial_pack.zip. On the first server tick of any world,
 * copy it into the world's datapacks folder and enable it. The full mod jar has
 * no such resource, so this does nothing there.
 */
public final class TrialAuto {
    private static final String PACK_FILE="WitchIsland-Trial-1.21.11.zip";
    private static byte[] embedded;
    private static boolean read;
    private static final Set<MinecraftServer> handled=Collections.newSetFromMap(new WeakHashMap<>());
    private static final Map<MinecraftServer,Integer> attempts=new WeakHashMap<>();

    private static byte[] pack(){
        if(!read){
            read=true;
            try(InputStream in=TrialAuto.class.getResourceAsStream("/wi_trial_pack.zip")){
                if(in!=null)embedded=in.readAllBytes();
            }catch(Exception ignored){}
        }
        return embedded;
    }

    public static void tick(MinecraftServer server){
        byte[] pack=pack();
        if(pack==null||handled.contains(server))return;
        int n=attempts.getOrDefault(server,0);
        if(n>100){handled.add(server);return;}
        attempts.put(server,n+1);
        try{
            Path dir=server.getWorldPath(LevelResource.DATAPACK_DIR);
            Files.createDirectories(dir);
            Path file=dir.resolve(PACK_FILE);
            boolean changed=!Files.exists(file)||!Arrays.equals(Files.readAllBytes(file),pack);
            if(changed)Files.write(file,pack);
            PackRepository repo=server.getPackRepository();
            repo.reload();
            String id=null;
            for(String s:repo.getAvailableIds()){
                if(s.equals(PACK_FILE)||s.endsWith("/"+PACK_FILE)||s.endsWith(":"+PACK_FILE)){id=s;break;}
            }
            if(id==null)return;
            boolean selected=repo.getSelectedIds().contains(id);
            if(!selected)repo.addPack(id);
            if(changed||!selected){
                handled.add(server);
                server.reloadResources(new ArrayList<>(repo.getSelectedIds())).whenComplete((v,e)->server.execute(()->{
                    if(e==null&&server.getScoreboard().getObjective("wi.fly")==null){
                        server.getCommands().performPrefixedCommand(server.createCommandSourceStack(),"function wi:load");
                    }
                }));
            }else{
                handled.add(server);
            }
        }catch(Exception ignored){
            // Retry on the next tick; attempts are capped.
        }
    }
}
