package wi.qa;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.world.level.GameType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Items;
import net.minecraft.world.effect.MobEffects;
import java.util.*;
import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import wi.Island;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.ItemStack;

@Mixin(net.minecraft.server.Main.class)
abstract class Entry {
    @Inject(method="main",at=@At("HEAD"),cancellable=true,remap=false)
    private static void test(String[] args,CallbackInfo ci) throws Exception {
        if(System.getProperty("wi.replay")==null)net.minecraft.gametest.Main.main(args);
        else {
            net.minecraft.SharedConstants.tryDetectVersion();
            net.minecraft.gametest.framework.GameTestMainUtil.runGameTestServer(args,dir->{
                var src=java.nio.file.Path.of(System.getProperty("wi.replay"));
                var dest=java.nio.file.Path.of(dir,"gametestworld");
                try {
                    java.nio.file.Files.createDirectories(dest);
                    java.nio.file.Files.copy(src.resolve("wi-start.nbt"),dest.resolve("wi-start.nbt"));
                    for(String folder:List.of("region","entities")){
                        java.nio.file.Files.createDirectories(dest.resolve(folder));
                        try(var files=java.nio.file.Files.list(src.resolve(folder))){
                            for(var file:files.toList())java.nio.file.Files.copy(file,dest.resolve(folder).resolve(file.getFileName()));
                        }
                    }
                }catch(java.io.IOException ex){throw new RuntimeException(ex);}
            });
        }
        ci.cancel();
    }
}
@Mixin(MinecraftServer.class)
abstract class QA {
    private boolean wi$ran;
    private ServerPlayer wi$host;
    private int wi$start,wi$dockTick;
    private List<ServerPlayer> wi$crew;
    private void wi$replay(MinecraftServer s){
        var p=wi$host;
        var source=s.createCommandSourceStack().withEntity(p).withPosition(p.position());
        java.util.function.Consumer<String> run=cmd->s.getCommands().performPrefixedCommand(source,cmd);
        java.util.function.IntConsumer button=code->{run.accept("scoreboard players set @s wi "+code);run.accept("function wi:input");};
        var barrel=new net.minecraft.core.BlockPos(-33,108,-54);
        if(wi$crew!=null){
            int elapsed=s.getTickCount()-wi$dockTick;
            if(elapsed==1||elapsed==599)wi$assert(!p.isSpectator()&&Island.score(s,p,"aboard")==elapsed,"live cabin tick "+elapsed+" actual "+Island.score(s,p,"aboard")+" pos "+p.position());
            if(elapsed<600)return;
            wi$assert(p.isSpectator()&&Island.score(s,p,"route")==3&&p.getTags().contains("wi.out"),"live cabin spectator after 600 ticks");
            if(elapsed==600){p.setGameMode(GameType.ADVENTURE);return;}
            wi$assert(p.isSpectator(),"live escape cannot reenter");
            wi$endings(s);wi$secret(s);
            for(var q:wi$crew)s.getPlayerList().remove(q);
            System.out.println("WI-QA DONE replay ticks "+(s.getTickCount()-wi$start));
            wi$host=null;
            s.getPlayerList().remove(p);
            return;
        }
        if(wi$start==0){
            wi$start=s.getTickCount();
            run.accept("tag @s add wi.staff");run.accept("tag @s add wi.dm");
            run.accept("scoreboard players set @s wi.seat 12");
            for(String op:List.of("hall 1","started 1","day 3","phase 4","ending 9","reveal 0","credits 0","loopwait 2","restarting 0"))
                run.accept("scoreboard players set #"+op.replace(" "," wi.sys "));
            run.accept("data modify storage wi:review jobs.s1 set value [{goal:'test'}]");
            run.accept("give @s diamond");
            run.accept("forceload add -33 -54");
            var peak=new net.minecraft.core.BlockPos(28,162,-41);
            s.overworld().getChunkAt(peak);
            var stash=(net.minecraft.world.Container)s.overworld().getBlockEntity(peak);
            wi$assert(stash!=null&&wi.Powers.gust(stash.getItem(0)),"author wind charge intact");
            stash.clearContent();
            s.overworld().getChunkAt(barrel);
            wi$assert(s.overworld().getBlockEntity(barrel) instanceof net.minecraft.world.Container,"clean barrel present");
            ((net.minecraft.world.Container)s.overworld().getBlockEntity(barrel)).clearContent();
            button.accept(409);button.accept(459);
            wi$assert(Island.score(s,p,"dmconfirm")==0,"cannot restart during epilogue");
            run.accept("function wi:final/echo");run.accept("function wi:final/echo");
            button.accept(409);
            wi$assert(Island.score(s,p,"dmconfirm")==0,"cannot restart before title fades");
            run.accept("scoreboard players set #credits wi.sys 1");run.accept("function wi:replay/count");
            button.accept(409);
            wi$assert(Island.score(s,p,"dmconfirm")==409,"chair gets restart prompt");
            button.accept(400);button.accept(459);
            wi$assert(Island.score(s,p,"seat")==12,"cancel keeps current seat");
            button.accept(409);button.accept(459);
            return;
        }
        if(s.getTickCount()-wi$start<4||Island.score(s,p,"seat")!=0)return;
        var summitBox=new net.minecraft.core.BlockPos(28,162,-41);
        s.overworld().getChunkAt(summitBox);
        wi$assert(wi.Powers.gust(((net.minecraft.world.Container)s.overworld().getBlockEntity(summitBox)).getItem(0)),"replay restores wind charge");
        wi$assert(p.getX()==131.5&&p.getZ()==-41.5&&!p.isSpectator(),"returned to balloon");
        wi$assert(p.getInventory().countItem(Items.DIAMOND)==0&&p.getTags().contains("wi.cardgiven")&&!p.getTags().contains("wi.dm"),"clean inventory and new card");
        wi$assert(((net.minecraft.world.Container)s.overworld().getBlockEntity(barrel)).getItem(13).is(Items.BUCKET),"real island trophy restored");
        wi$assert(!s.getCommandStorage().get(net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","review")).contains("jobs"),"jobs cleared");
        button.accept(11);
        wi$assert(Island.score(s,p,"slot")==1&&p.getTags().contains("wi.draft"),"former chair registers as student");
        run.accept("wi_form 1a55555501");
        List<ServerPlayer> next=new ArrayList<>();
        for(int seat=2;seat<=12;seat++){
            var q=Island.spawn(s,p);next.add(q);
            q.removeTag("wi.bot");q.removeTag("wi.actor");q.removeTag("wi.test");
            var who=source.withEntity(q);
            java.util.function.Consumer<String> as=cmd->s.getCommands().performPrefixedCommand(who,cmd);
            as.accept("scoreboard players set @s wi.epoch 1");
            as.accept("tag @s add wi.out");as.accept("give @s diamond");
            as.accept("function wi:welcome");
            wi$assert(!q.getTags().contains("wi.out")&&q.getInventory().countItem(Items.DIAMOND)==0,"stale login cleared "+seat);
            if(seat<=7){
                as.accept("function wi:join/"+seat);
                as.accept("wi_form "+seat+"a5555550"+seat);
            }else{
                as.accept("scoreboard players set @s wi "+(252+seat));as.accept("function wi:input");
            }
        }
        run.accept("function wi:hall/start");
        wi$assert(p.getTags().contains("wi.player")&&p.getX()==-33.5&&Island.score(s,p,"room")>0,"second game enters assigned room");
        wi$assert(next.get(10).getTags().contains("wi.dm")&&Island.score(s,next.get(10),"seat")==12,"second game has a new chair");
        run.accept("function wi:hall/plates");
        for(int room=1;room<=7;room++){
            var pos=new net.minecraft.core.BlockPos(-30,110,-8*room-5);
            wi$assert(s.overworld().getBlockEntity(pos) instanceof net.minecraft.world.level.block.entity.SignBlockEntity sign
                &&sign.getFrontText().getMessage(1,false).getString().equals("0"+room+" 号牢房"),"door plate "+room);
        }
        if(next.stream().noneMatch(q->q.getTags().contains("wi.veiled"))&&!p.getTags().contains("wi.veiled"))run.accept("function wi:omen/select");
        var selected=s.getPlayerList().getPlayers().stream().filter(q->q.getTags().contains("wi.veiled")).toList();
        wi$assert(selected.size()==1&&Island.active(selected.getFirst())&&Island.score(s,selected.getFirst(),"witch")==1&&selected.getFirst().getInventory().countItem(Items.STONE_SWORD)==1,"one hidden student with blade");
        s.overworld().getChunkAt(new net.minecraft.core.BlockPos(-74,125,76));
        run.accept("execute as @a[tag=wi.n11] run function wi:duo/install");
        wi$assert(s.overworld().getBlockState(new net.minecraft.core.BlockPos(-74,125,76)).is(net.minecraft.world.level.block.Blocks.STONE_BUTTON),"real map installed cabin button");
        p.teleportTo(-78.5,124,77.5);
        wi$crew=next;wi$dockTick=s.getTickCount();
    }
    private void wi$endings(MinecraftServer s){
        var p=wi$host;
        java.util.function.Consumer<String> run=c->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(p).withPosition(p.position()),c);
        java.util.function.ToIntFunction<String> g=k->Island.global(s,k);
        java.util.function.Consumer<String> set=c->run.accept("scoreboard players set "+c);
        for(int n:new int[]{1,2,3,5,6,7,8,9,10,13,14,15,16,17,18,19,20,0}){
            for(String k:"ending credits aj loop loopwait reveal regicide watchBroken votedWitch savior heroVote peace feast court collapse shatter pause ajDead lostNpc8 autoplay".split(" "))set.accept("#"+k+" wi.sys 0");
            set.accept("#phase wi.sys 1");
            set.accept("#baked wi.sys "+(n==3?0:1));
            for(String tag:List.of("out","fallen","departed","sea"))run.accept("tag @a[tag=wi.player] remove wi."+tag);
            run.accept("gamemode adventure @a[tag=wi.player]");
            for(String k:"dead witch changed rot route escaped revive jailed ruling personal informed".split(" "))set.accept("@a[tag=wi.player] wi."+k+" 0");
            set.accept("@a[tag=wi.player] wi.grade 90");
            run.accept("clear @a open_eyeblossom");run.accept("clear @a ender_eye");
            if(n==0){run.accept("function wi:aj/reset");break;}
            if(n==6||n==7){
                String students="@a[tag=wi.player]";
                for(String k:"ordinary gnight1 gnight2 gfinal gkill death groom gplace0 gplace1".split(" "))set.accept(students+" wi."+k+" 0");
                set.accept(students+" wi.gfree 1"); // explicit zero
                set.accept(students+" wi.grade 45");
                String award="execute as "+students+" run function wi:grade/";
                run.accept(award+"night1");run.accept(award+"night2");
                if(n==7){
                    for(int j=0;j<6;j++)run.accept(award+"daily");
                    run.accept(award+"room0");run.accept(award+"room1");
                    for(int j=0;j<4;j++)run.accept(award+"clue");
                }
                set.accept("#phase wi.sys 3");run.accept(award+"settle");
                for(int j=0;j<7;j++){
                    var student=j==0?p:wi$crew.get(j-1);
                    wi$assert(Island.score(s,student,"grade")== (n==6?66:92),"no chair points seat "+(j+1)+" grade "+Island.score(s,student,"grade"));
                }
                set.accept("#phase wi.sys 1");
            }
            if(n==1||n==2||n==14||n==20){
                set.accept("@a[tag=wi.player] wi.route "+(n==2?1:3));
                if(n!=1)set.accept("@s wi.route "+(n==20?0:2));
                run.accept("tag @a[tag=wi.player,scores={wi.route=1..3}] add wi.out");
            }
            if(n==5||n==13){
                run.accept("tag @a[tag=wi.player] add wi.out");
                if(n==5){p.removeTag("wi.out");set.accept("@s wi.witch 1");}
            }
            if(n==7||n==18){
                for(int i=0;i<4;i++){
                    set.accept("#line"+i+" wi.sys 1");set.accept("#dailyline"+i+" wi.sys 1");
                    set.accept("#quest"+i+" wi.sys "+g.applyAsInt("round"));
                }
                set.accept("#feast wi.sys 1");
                if(n==18)set.accept("#peace wi.sys 1");
            }
            if(n==8)run.accept("give @s ender_eye[custom_data={wi_eye:1b}]");
            if(n==15){set.accept("#regicide wi.sys 1");run.accept("tag @a[tag=wi.player] add wi.out");}
            if(n==16||n==17){
                if(n==17){
                    set.accept("@s wi.pick 8");p.addTag("wi.watchFound");run.accept("function wi:event/victim_8");p.removeTag("wi.watchFound");
                    wi$assert(g.applyAsInt("savior")==1,"seer recognized");
                }
                set.accept("@s wi.witch 1");wi.Finale.sentence(s,1);p.addTag("wi.out");
            }
            if(n==19){
                set.accept("#ajDead wi.sys 1");set.accept("#aj wi.sys 2");set.accept("@s wi.pick 2");run.accept("function wi:event/victim_8");
                wi$assert(g.applyAsInt("watchBroken")==1,"broken watch via kill event");
            }
            if(n==13){
                set.accept("#shatter wi.sys 1");run.accept("function wi:final/resolve");
                wi$assert(g.applyAsInt("ending")==0,"shatter holds normal results");
                set.accept("#shatter wi.sys 0");
                set.accept("#court wi.sys 4");run.accept("function wi:final/resolve");
                wi$assert(g.applyAsInt("ending")==0,"no ending mid court");set.accept("#court wi.sys 0");
            }
            if(n==20){
                set.accept("#joined1 wi.sys 1");run.accept("function wi:offline/leave");p.removeTag("wi.player");
                run.accept("function wi:final/resolve");p.addTag("wi.player");run.accept("function wi:offline/back");
                wi$assert(g.applyAsInt("ending")==0&&g.applyAsInt("lastState1")==1,"disconnect is not escape");
            }
            if(n==14){set.accept("#tick wi.sys 19");run.accept("function wi:tick");}
            else run.accept("function wi:final/resolve");
            if(List.of(3,6,7,8,9,10,17,18,19,20).contains(n)){
                wi$assert(g.applyAsInt("ending")==0,"wait for final "+n);
                set.accept("#phase wi.sys 4");
                if(n==9||n==10){
                    run.accept("give @s open_eyeblossom[custom_name=\"任务道具——ajwl的记忆之花\"] "+(n==9?9:1));
                    run.accept("function wi:aj/scan");
                }
                run.accept("function wi:final/autoplay");
                if(n==9){
                    set.accept("#regicide wi.sys 1");run.accept("function wi:final/autoplay");
                    for(int t=0;t<65;t++)run.accept("function wi:aj/countdown");
                }
            }
            wi$assert(g.applyAsInt("ending")==n,"auto END "+n+" actual "+g.applyAsInt("ending")+" eligible "+g.applyAsInt("eligible")+" complete "+g.applyAsInt("complete")+" "+p.getTags());
            set.accept("#regicide wi.sys "+(n==15?0:1));run.accept("function wi:final/resolve");
            wi$assert(g.applyAsInt("ending")==n,"lock END "+n);
        }
    }
    private void wi$secret(MinecraftServer s){
        var aj=wi$crew.get(6);var agent=wi$crew.get(0);var dm=wi$crew.get(10);var victim=wi$crew.get(1);
        java.util.function.BiConsumer<ServerPlayer,String> run=(q,c)->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(q).withPosition(q.position()),c);
        java.util.function.ToIntFunction<String> g=k->Island.global(s,k);
        var seer=wi$crew.get(3);
        run.accept(seer,"scoreboard players set @s wi.pick 8");
        run.accept(seer,"scoreboard players set @s wi.witch 0");
        run.accept(seer,"function wi:event/victim_8");
        wi$assert(Island.score(s,seer,"witch")==1&&!seer.getTags().contains("wi.watchFound"),"vision kill awakens without watch");
        run.accept(aj,"clear @s");
        run.accept(agent,"scoreboard players set #thorn wi.sys 2");
        run.accept(agent,"give @s open_eyeblossom[custom_name=\"任务道具——ajwl的记忆之花\"] 9");
        run.accept(aj,"function wi:aj/status");
        wi$assert(g.applyAsInt("lateFlowers")==1&&g.applyAsInt("mag")==6&&g.applyAsInt("kitSeed")==1,"late disguise kit "+aj.getTags()+" "+agent.getTags()+" "+java.util.List.of("aj","thorn","lateFlowers","mag","kitSeed","phase","ajDead","lostNpc8","petals").stream().map(k->k+g.applyAsInt(k)).toList());
        run.accept(aj,"wi_secret flowers");
        run.accept(aj,"scoreboard players set @s wi.stains 5");
        wi.Trace.capture(s);
        wi$assert(g.applyAsInt("lastExam8")==1&&g.applyAsInt("alibi")==1,"alibi masks first abnormal exam");
        wi.Trace.capture(s);
        wi$assert((g.applyAsInt("lastExam8")&8)!=0,"alibi cannot repeat");
        run.accept(aj,"wi_secret read 2");run.accept(aj,"wi_secret lie 2");
        wi$assert(g.applyAsInt("readCd")==1200&&g.applyAsInt("lieCd")==1200,"private abilities");
        aj.teleportTo(-5.5,126,-108.5);aj.setYRot(0);aj.setXRot(0);
        victim.teleportTo(-5.5,126,-105.5);
        run.accept(victim,"scoreboard players set @s wi.witch 0");
        aj.getInventory().setSelectedSlot(1);
        run.accept(aj,"function wi:quest/use");
        wi$assert(g.applyAsInt("seedUsed")==1&&Island.score(s,victim,"witch")==1,"seed awakens target");
        aj.getInventory().setSelectedSlot(0);
        run.accept(aj,"function wi:quest/use");run.accept(aj,"function wi:quest/use");
        wi$assert(g.applyAsInt("mag")==5,"pistol single shot cooldown");
        for(int i=0;i<6;i++){
            run.accept(aj,"scoreboard players set #pistolCd wi.sys 0");
            run.accept(aj,"function wi:quest/use");
        }
        run.accept(aj,"function wi:aj/status");
        wi$assert(g.applyAsInt("mag")==0&&aj.getInventory().countItem(Items.CARROT_ON_A_STICK)==1,"no reload or second seed");
        aj.invulnerableTime=0;aj.hurtServer(aj.level(),aj.damageSources().generic(),1000);
        wi$assert(aj.getHealth()==1&&g.applyAsInt("insured")==1,"insurance once "+aj.getHealth()+" "+g.applyAsInt("insured")+" "+aj.getTags());
        for(String op:List.of("#shatter wi.sys 1","#collapse wi.sys 1","@s wi.risk 2","@s wi.thorn 4","@s wi.witch 1"))
            run.accept(agent,"scoreboard players set "+op);
        var beforeFall=agent.position();
        run.accept(agent,"function wi:event/fall_of_warden");
        wi$assert(g.applyAsInt("betrayed")==1&&agent.position().equals(beforeFall),"no forced arena");
        run.accept(agent,"function wi:tick");
        wi$assert(g.applyAsInt("ending")==11&&aj.isSpectator()&&!agent.isSpectator(),"last assistant");
        for(String op:List.of("#phase wi.sys 1","#ending wi.sys 0","#shatter wi.sys 1","#insured wi.sys 0","@s wi.risk 2"))
            run.accept(agent,"scoreboard players set "+op);
        aj.setGameMode(GameType.ADVENTURE);aj.setHealth(20);
        for(String t:List.of("wi.out","wi.fallen","wi.departed"))aj.removeTag(t);
        dm.invulnerableTime=0;dm.setGameMode(GameType.ADVENTURE);dm.removeAllEffects();run.accept(dm,"scoreboard players set @s wi.broken 1");run.accept(dm,"scoreboard players set @s wi.guard 0");
        run.accept(agent,"item replace entity @s weapon.mainhand with iron_sword[custom_data={wi_proof:35}]");
        aj.invulnerableTime=0;aj.removeAllEffects();run.accept(aj,"scoreboard players set @s wi.guard 0");
        aj.hurtServer(aj.level(),aj.damageSources().playerAttack(agent),1000);
        wi$assert(g.applyAsInt("reverse")==1&&g.applyAsInt("ending")==0,"rite before warden death");
        dm.hurtServer(dm.level(),dm.damageSources().playerAttack(agent),10000);
        run.accept(agent,"function wi:tick");
        wi$assert(g.applyAsInt("ending")==12&&g.applyAsInt("insured")==0&&agent.isSpectator(),"rite counter ending "+g.applyAsInt("ending")+" "+g.applyAsInt("reverse")+" "+aj.getHealth());
    }
    private void wi$assert(boolean ok,String what) {
        if(!ok) throw new AssertionError("FAILED: "+what);
        System.out.println("WI-QA OK "+what);
    }
    @Inject(method="method_3748",at=@At("TAIL"),remap=false)
    private void wi$test(java.util.function.BooleanSupplier progress,CallbackInfo ci) {
        if(wi$host!=null){wi$replay((MinecraftServer)(Object)this);return;}
        if(wi$ran)return;
        var s=(MinecraftServer)(Object)this;
        if(s.getScoreboard().getObjective("wi.fly")==null)return;
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add 0 0");
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add -32 -59 -32 -11");
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add 3 -91 9 -67");
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add -74 76");
        if(!s.overworld().isPositionEntityTicking(new net.minecraft.core.BlockPos(-74,125,76)))return;
        for(int room=1;room<=7;room++)if(!s.overworld().isPositionEntityTicking(new net.minecraft.core.BlockPos(-32,108,-8*room-3)))return;
        if(s.getTickCount()<5||!s.overworld().isPositionEntityTicking(new net.minecraft.core.BlockPos(-32,108,-19))
            ||!s.overworld().isPositionEntityTicking(new net.minecraft.core.BlockPos(3,108,-67))
            ||!s.overworld().isPositionEntityTicking(new net.minecraft.core.BlockPos(3,108,-91)))return;
        wi$ran=true;
        var cookie=CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(),"TestGuest"),false);
        var p=new ServerPlayer(s,s.overworld(),cookie.gameProfile(),cookie.clientInformation());
        var c=new Connection(PacketFlow.SERVERBOUND);
        var channel=new EmbeddedChannel(c);
        s.getPlayerList().placeNewPlayer(c,p,cookie);
        p.setGameMode(GameType.SURVIVAL);
        p.teleportTo(s.overworld(),4.5,90,4.5,Set.of(),0,0,false);
        p.connection.resetPosition();p.connection.handleAcceptPlayerLoad(new net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket());
        var src=s.createCommandSourceStack().withEntity(p).withPosition(p.position());
        java.util.function.Consumer<String> run=cmd->s.getCommands().performPrefixedCommand(src,cmd);
        run.accept("function wi:init");
        if(System.getProperty("wi.replay")!=null){wi$host=p;wi$replay(s);return;}
        java.util.function.BiConsumer<ServerPlayer,Integer> openCache=(who,j)->{
            var box=new net.minecraft.core.BlockPos(j==1?-15:-20,j==1?125:126,j==1?-11:-17);
            who.teleportTo(box.getX()+1.5,125,box.getZ()+.5);
            who.level().getChunkAt(box);
            if(j!=1 || !(who.level().getBlockEntity(box) instanceof net.minecraft.world.level.block.entity.BarrelBlockEntity))
                s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),j==1?"setblock -15 125 -11 barrel{lock:{items:\"minecraft:barrier\"},Items:[{Slot:13b,id:\"minecraft:paper\",count:1,components:{\"minecraft:custom_name\":\"档案残片4\"}}]}":"setblock -20 126 -17 barrel");
            who.gameMode.useItemOn(who,who.level(),ItemStack.EMPTY,net.minecraft.world.InteractionHand.MAIN_HAND,
                new net.minecraft.world.phys.BlockHitResult(box.getCenter(),net.minecraft.core.Direction.EAST,box,false));
            if(j==1)wi$assert(who.containerMenu==who.inventoryMenu,"archive sealed");
            who.closeContainer();
        };
        java.util.function.Consumer<ServerPlayer> bake=who->{
            int[][] points={{-7,126,-81,-12,124,-93,1},{11,125,-43,11,124,-41,2},{13,126,9,13,125,9,3},{1,138,-3,0,144,-3,1},{-6,137,-48,-6,138,-50,1},{-16,139,-42,-17,140,-42,1}};
            String[] items={"milk_bucket","sugar","wheat","egg","milk_bucket","milk_bucket"};
            for(int i=0;i<6;i++){
                var pt=points[i];
                who.teleportTo(pt[0]+.5,pt[1],pt[2]+.5);
                who.level().getChunkAt(who.blockPosition());
                var pos=new net.minecraft.core.BlockPos(pt[3],pt[4],pt[5]);
                who.level().getChunkAt(pos);
                var cmd=s.createCommandSourceStack().withEntity(who).withPosition(who.position());
                if(i==0){
                    s.getCommands().performPrefixedCommand(cmd,"function wi:click");
                    wi$assert(Island.score(s,who,"portions")==0,"cake requires map original");
                }
                s.getCommands().performPrefixedCommand(cmd,"setblock "+pt[3]+" "+pt[4]+" "+pt[5]+" barrel{Items:[{Slot:13b,id:\"minecraft:"+items[i]+"\",count:"+pt[6]+",components:{\"minecraft:custom_name\":\"任务道具——好像可以合成某些物品\"}}]}");
                s.getCommands().performPrefixedCommand(cmd,"function wi:click");
                s.getCommands().performPrefixedCommand(cmd,"function wi:click");
                wi$assert(Island.score(s,who,"portions")==i+1&&Island.score(s,who,"find3")==((i==5)?1:0),"cake supply once "+i);
            }
        };
        java.util.function.BiConsumer<ServerPlayer,Integer> sweep=(who,pass)->{
            int x=pass==1?-3:-2,z=pass==1?-59:-2;
            var cmd=s.createCommandSourceStack().withEntity(who).withPosition(who.position());
            s.getCommands().performPrefixedCommand(cmd,"scoreboard players set @s wi.clean 50");
            s.getCommands().performPrefixedCommand(cmd,"function wi:aj/clean");
            wi$assert(Island.score(s,who,"clean")==50,"leaving room preserves "+pass);
            who.teleportTo(x+.5,137,z+.5);
            cmd=cmd.withPosition(who.position());
            s.getCommands().performPrefixedCommand(cmd,"scoreboard players set @s wi.clean 1199");
            s.getCommands().performPrefixedCommand(cmd,"function wi:aj/clean");
            wi$assert(Island.score(s,who,"clean")==1200,"cleaning complete "+pass);
            who.teleportTo(-15.5,125,-45.5);
        };
        java.util.function.Consumer<ServerPlayer> rabbit=who->{
            who.teleportTo(-23.5,108,-61.5);
            s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(who).withPosition(who.position()),"function wi:field/use");
            wi$assert(who.getInventory().countItem(Items.RABBIT_HIDE)==1,"rabbit found");
            who.teleportTo(-15.5,125,-45.5);
        };
        java.util.function.BiConsumer<ServerPlayer,String> duoRun=(who,cmd)->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(who).withPosition(who.position()),cmd);
        java.util.function.BiConsumer<ServerPlayer,Integer> fieldTrip=(who,j)->{
            double x=who.getX(),y=who.getY(),z=who.getZ();
            if(j==1&&Island.score(s,who,"today1")==0){
                int[] point=new int[][]{{0,0},{-9,-20},{-31,-6},{-15,-36}}[Island.score(s,who,"lost")];
                who.teleportTo(point[0]+.5,125,point[1]+.5);
                duoRun.accept(who,"function wi:field/use");
                wi$assert(Island.score(s,who,"lost")==4,"assigned book");
            }else if(j==1){
                who.teleportTo(-3.5,126,-70.5);duoRun.accept(who,"function wi:aj/meal");
            }else if(Island.score(s,who,"today2")==0){
                duoRun.accept(who,"scoreboard players set @s wi.outside 1100");
                duoRun.accept(who,"function wi:duo/outside");
                wi$assert(Island.score(s,who,"outside")==1100,"indoor pause");
                who.teleportTo(61,215,12);who.level().getChunkAt(who.blockPosition());
                duoRun.accept(who,"scoreboard players set @s wi.outside 1199");
                duoRun.accept(who,"function wi:duo/outside");
                wi$assert(Island.score(s,who,"outside")==1200,"outdoors");
            }else{
                who.teleportTo(-1.5,137,-64.5);duoRun.accept(who,"function wi:field/use");
                wi$assert(Island.score(s,who,"artbook")==4,"library");
            }
            who.teleportTo(x,y,z);
        };
        java.util.function.BiConsumer<ServerPlayer,Integer> collect=(who,j)->{
            double x=who.getX(),y=who.getY(),z=who.getZ();
            int[][] at=j==1?new int[][]{{9,126,-72},{-20,126,-49},{-17,126,-21},{-15,125,-11},{-10,139,-30}}:
                new int[][]{{5,128,-34},{5,127,15},{-20,125,-15},{1,127,-21},{11,140,-15}};
            for(int[] pt:at){
                who.teleportTo(pt[0]+.5,pt[1],pt[2]+.5);
                duoRun.accept(who,"function wi:field/use");
            }
            who.teleportTo(j==1?-2.5:-1.5,137,j==1?-58.5:-1.5);
            int before=who.getInventory().countItem(Items.WRITTEN_BOOK);
            for(int k=0;k<5;k++){
                if(Boolean.getBoolean("wi.solo"))duoRun.accept(who,"witest trade @s "+j);
                else{
                    duoRun.accept(who,"scoreboard players set @a[tag=wi.n"+(8+j)+",tag=wi.staff] wi 700");
                    duoRun.accept(who,"execute as @a[tag=wi.n"+(8+j)+",tag=wi.staff] at @s run function wi:input");
                }
            }
            wi$assert(who.getInventory().countItem(Items.WRITTEN_BOOK)==before+5,"five books "+j);
            duoRun.accept(who,"clear @s written_book");
            who.teleportTo(x,y,z);
        };
        java.util.function.Consumer<ServerPlayer> deliverFood=who->{
            who.teleportTo(-3.5,126,-70.5);
            duoRun.accept(who,"function wi:aj/meal");
            var bag=who.getInventory();
            int selected=bag.getSelectedSlot(), originalSlot=selected;
            for(int k=0;k<36;k++)if(bag.getItem(k).getHoverName().getString().contains("专用餐")){
                originalSlot=k;var food=bag.getItem(k);
                bag.setItem(k,bag.getItem(selected));bag.setItem(selected,food);
                break;
            }
            wi$assert(bag.getSelectedItem().getHoverName().getString().contains("专用餐"),"special food collected");
            who.teleportTo(-2.5,137,-60.5);
            duoRun.accept(who,"execute rotated 0 0 run function wi:click");
            duoRun.accept(who,"scoreboard players set @s wi 704");
            duoRun.accept(who,"function wi:input");
            wi$assert(Island.score(s,who,"foodask")>0,"food delivered");
            var held=bag.getItem(selected);
            bag.setItem(selected,bag.getItem(originalSlot));bag.setItem(originalSlot,held);
            for(int k=0;k<9;k++)if("wi:lens".equals(String.valueOf(bag.getItem(k).get(net.minecraft.core.component.DataComponents.ITEM_MODEL))))bag.setSelectedSlot(k);
        };
        java.util.function.Consumer<ServerPlayer> taste=who->{
            int prev=Island.score(s,who,"today3");
            wi$assert(Island.score(s,who,"taste")>0&&who.getInventory().countItem(Items.COOKIE)==1,"one mystery dish");
            who.getFoodData().setFoodLevel(20);
            for(int k=0;k<36;k++){
                var dish=who.getInventory().getItem(k);
                if(dish.is(Items.COOKIE)){
                    wi$assert(wi.Powers.bound(dish),"meal is personal");
                    who.getInventory().setItem(k,dish.finishUsingItem(who.level(),who));
                    break;
                }
            }
            wi$assert(Island.score(s,who,"today3")==prev+1,"consume auto credit");
        };
        java.util.function.Consumer<ServerPlayer> forage=who->{
            boolean ice=Island.score(s,who,"hearts3")==1;
            duoRun.accept(who,"function wi:field/bond3");
            wi$assert(Island.score(s,who,"bond3")==1,"missing ingredient rejected");
            if(ice){
                who.teleportTo(-23.5,109,-127.5);
                who.level().getChunkAt(who.blockPosition());
                duoRun.accept(who,"setblock -24 108 -128 air");
                duoRun.accept(who,"function wi:field/use");
                wi$assert(Island.score(s,who,"pantry")==0,"real blue ice required");
                duoRun.accept(who,"setblock -24 108 -128 blue_ice");
            }else who.teleportTo(87.5,126,102.5);
            duoRun.accept(who,"function wi:field/use");
            duoRun.accept(who,"function wi:field/use");
            wi$assert(Island.score(s,who,"pantry")== (ice?2:1)&&who.getInventory().countItem(Items.AMETHYST_SHARD)==1,"one ingredient");
            who.teleportTo(-11.5,125,-66.5);
        };
        if(Boolean.getBoolean("wi.solo")){
            var n=p;
            java.util.function.BiConsumer<ServerPlayer,String> execute=(who,cmd)->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(who).withPosition(who.position()),cmd);
            run.accept("scoreboard players set #hall wi.sys 1");
            run.accept("function wi:hall/arrive");run.accept("function wi:join/1");run.accept("wi_form 1a55555501");
            for(int r=1;r<=7;r++)run.accept("scoreboard players set #beds"+r+" wi.sys "+(r==4?2:3));
            run.accept("function wi:hall/draw");
            wi$assert(Island.score(s,n,"room")==4,"draw skips every full room");
            run.accept("function wi:hall/start");
            wi$assert(n.getTags().contains("wi.player")&&!n.getTags().contains("wi.waiting"),"solo start");
            var bag=n.getInventory();
            for(int k=0;k<9;k++)if("wi:lens".equals(String.valueOf(bag.getItem(k).get(net.minecraft.core.component.DataComponents.ITEM_MODEL))))bag.setSelectedSlot(k);
            int[][] spots={{-15,-36},{15,-45},{16,-25},{-7,-71},{-12,-20}};
            for(int j=0;j<4;j++){
                n.teleportTo(spots[j][0]+.5,125,spots[j][1]+.5);
                n.level().getChunkAt(n.blockPosition());
                execute.accept(n,"function wi:field/pulse");
                execute.accept(n,"scoreboard players set @s wi.use 1");
                execute.accept(n,"function wi:tick");
                wi$assert(bag.countItem(Items.AMETHYST_SHARD)==0&&Island.score(s,n,"hint"+j)==1,"solo public lead only "+j);
                int[][] stations={{-16,-46},{-3,-59},{-2,-2},{-12,-67},{-14,-46}};
                n.teleportTo(stations[j][0]+.5,j>0&&j<3?137:125,stations[j][1]+.5);
                execute.accept(n,"function wi:field/talk"+j);
                execute.accept(n,"function wi:missions/daily"+j);
                wi$assert(Island.score(s,n,"daily"+j)==0,"solo post cannot assign "+j);
                for(int op:(j==4?new int[]{300,340+j,350+j,370+j}:new int[]{300,346,340+j,350+j,370+j,355+j,350+j,370+j,355+j,350+j,380+j,350+j,380+j,350+j})){
                    if(op==350+j&&Island.score(s,n,"hearts"+j)==1)execute.accept(n,"scoreboard players set @s wi.twice"+j+" 1");
                    if(op==373)taste.accept(n);
                    if(op==383)forage.accept(n);
                    if(op==371||op==372)fieldTrip.accept(n,j);
                    if(op==381||op==382){
                        if(Island.score(s,n,"hearts"+j)==0){
                            if(j==1)execute.accept(n,"function wi:duo/contact1");else {deliverFood.accept(n);n.teleportTo(-1.5,137,-1.5);}
                        }else collect.accept(n,j);
                    }
                    if(op==370)sweep.accept(n,Island.score(s,n,"today0")+1);
                    if(op==380&&Island.score(s,n,"hearts0")==1)rabbit.accept(n);
                    if(op==350+j){
                        if(j==2&&Island.score(s,n,"hearts2")==2){
                            wi$assert(Island.score(s,n,"scarf")==2,"solo automatic scarf");
                            // Separate test fixture for an unreconciled counterattack.
                            execute.accept(n,"scoreboard players set #peace wi.sys 0");
                            execute.accept(n,"scoreboard players set #war wi.sys 1");
                        }
                        execute.accept(n,"witest visit @s "+j);
                        wi$assert(Island.score(s,n,"daily"+j)>0,"visit "+j+" "+n.getTags());
                        continue;
                    }
                    if(op==370+j||op==380+j||op==360+j){execute.accept(n,"witest hand @s "+j);continue;}
                    execute.accept(n,"scoreboard players set @s wi "+op);
                    execute.accept(n,"function wi:input");
                }
                wi$assert(Island.score(s,n,"task"+j)==1&&Island.score(s,n,"daily"+j)==3,"solo NPC issued "+j);
                n.teleportTo(spots[j][0]+.5,125,spots[j][1]+.5);
                if(j==3)bake.accept(n);else if(j==1||j==2){
                    final String rehearsal="wi.dummy"+j;
                    var target=n.level().getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class,n.getBoundingBox().inflate(90),e->e.getTags().contains(rehearsal)).getFirst();
                    target.hurtServer(n.level(),n.damageSources().playerAttack(n),10000);
                    wi$assert(Island.score(s,n,"hunt"+j)==2,"duel actual kill "+j);
                    target.discard();
                }else execute.accept(n,"function wi:click");
                n.teleportTo(stations[j][0]+.5,j>0&&j<3?137:125,stations[j][1]+.5);
                for(int op:(j==4?new int[]{360+j,360+j,350+j,380+j}:new int[]{360+j,360+j,365+j,365+j})){
                    if(op==370)sweep.accept(n,Island.score(s,n,"today0")+1);
                    if(op==380&&Island.score(s,n,"hearts0")==1)rabbit.accept(n);
                    if(op==350+j){
                        if(j==2&&Island.score(s,n,"hearts2")==2){
                            wi$assert(Island.score(s,n,"scarf")==2,"solo automatic scarf");
                            // Separate test fixture for an unreconciled counterattack.
                            execute.accept(n,"scoreboard players set #peace wi.sys 0");
                            execute.accept(n,"scoreboard players set #war wi.sys 1");
                        }
                        execute.accept(n,"witest visit @s "+j);
                        wi$assert(Island.score(s,n,"daily"+j)>0,"visit "+j+" "+n.getTags());
                        continue;
                    }
                    if(op==370+j||op==380+j||op==360+j){execute.accept(n,"witest hand @s "+j);continue;}
                    execute.accept(n,"scoreboard players set @s wi "+op);
                    execute.accept(n,"function wi:input");
                }
                wi$assert(Island.score(s,n,"bond"+j)==3,"solo bond "+j);
                wi$assert(Island.score(s,n,"task"+j)==3&&bag.countItem(Items.PAPER)==j+1+(j>=3?2:0)&&bag.countItem(Items.AMETHYST_SHARD)==0,"solo single reward "+j);
            }
            int beforePreview=Island.score(s,n,"grade");
            execute.accept(n,"scoreboard players set @s wi 388");execute.accept(n,"function wi:input");
            wi$assert(Island.score(s,n,"personal")==0&&Island.score(s,n,"story")==0&&Island.score(s,n,"grade")==beforePreview&&beforePreview==100,"solo preview leaves play intact");
            var objectives=s.getScoreboard();
            java.util.function.ToIntFunction<String> kitchenFlag=key->objectives.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#"+key),objectives.getObjective("wi.sys")).value();
            wi$assert(kitchenFlag.applyAsInt("baked")==1&&kitchenFlag.applyAsInt("feast")==1,"automatic twelve person cake");
            n.teleportTo(-11.5,125,-66.5);
            execute.accept(n,"function wi:kitchen/status");
            wi$assert(kitchenFlag.applyAsInt("feast")==1&&bag.countItem(Items.PAPER)==6&&bag.contains(it->it.getHoverName().getString().equals("01 · 12人毕业蛋糕")),"bound cake and materials retained");
            execute.accept(n,"scoreboard players set @s wi.pantry 3");
            execute.accept(n,"give @s stone 2304");
            execute.accept(n,"function wi:kitchen/claim");
            wi$assert(Island.score(s,n,"pantry")==0,"duplicate claim cleared even when full");
            execute.accept(n,"clear @s stone");
            execute.accept(n,"function wi:kitchen/claim");
            execute.accept(n,"function wi:kitchen/claim");
            wi$assert(Island.score(s,n,"pantry")==0&&bag.countItem(Items.PAPER)==6,"unique pair not duplicated");
            for(int dish=1;dish<=21;dish++){
                execute.accept(n,"scoreboard players set @s wi.today3 0");
                execute.accept(n,"scoreboard players set @s wi.daily3 1");
                execute.accept(n,"scoreboard players set @s wi.taste "+dish);
                execute.accept(n,"function wi:kitchen/serve"+dish);
                taste.accept(n);
                wi$assert(Island.score(s,n,"daily3")==0&&bag.countItem(Items.COOKIE)==0,"daily served "+dish);
            }
            execute.accept(n,"function wi:kitchen/reset");
            wi$assert(kitchenFlag.applyAsInt("baked")==0&&kitchenFlag.applyAsInt("feast")==0&&kitchenFlag.applyAsInt("batch")==0,"kitchen resets for next game");
            execute.accept(n,"clear @s potion"); // Make room after testing all 21 kitchen rewards.
            execute.accept(n,"give @s open_eyeblossom[custom_name=\"任务道具——ajwl的记忆之花\"]");
            execute.accept(n,"scoreboard players set #quest0 wi.sys 0");
            execute.accept(n,"scoreboard players set @s wi.task0 0");
            execute.accept(n,"scoreboard players set @s wi.find0 0");
            n.teleportTo(-15.5,125,-45.5);
            n.level().getChunkAt(new net.minecraft.core.BlockPos(-9,125,-20));
        execute.accept(n,"scoreboard players set #day wi.sys 3");
        for(int part=1;part<=3;part++){
            execute.accept(n,"witest visit @s 0");
            wi$assert(Island.score(s,n,"thorn")==part&&Island.score(s,n,"deadline")== (part==3?6000:0),"forced stage "+part);
            if(part==3){
                for(int slot=0;slot<36;slot++)if("wi:passkey".equals(String.valueOf(n.getInventory().getItem(slot).get(net.minecraft.core.component.DataComponents.ITEM_MODEL)))){
                    var inv=n.getInventory();var temp=inv.getItem(slot);inv.setItem(slot,inv.getItem(0));inv.setItem(0,temp);inv.setSelectedSlot(0);break;
                }
                execute.accept(n,"function wi:aj/key");
                wi$assert(n.getY()==157,"enter secret room");
            }
            if(part==1)n.teleportTo(-31.8,125.8,-5.5);
            if(part==2)n.teleportTo(55.5,126.6,98.5);
            if(part==3)n.teleportTo(25.5,157,-41.5);
            execute.accept(n,"function wi:field/use");
            wi$assert(Island.score(s,n,"stolen")==1,"search "+part);
            if(part==3)execute.accept(n,"function wi:aj/key");
            n.teleportTo(-15.5,125,-45.5);
            execute.accept(n,"function wi:aj/accept");
            wi$assert(Island.score(s,n,"deadline")==0,"deliver "+part);
            if(part==1){
                for(int slot=0;slot<36;slot++){
                    var dose=n.getInventory().getItem(slot);
                    if(dose.is(Items.HONEY_BOTTLE))dose.finishUsingItem(n.level(),n);
                }
                wi$assert(n.getTags().contains("wi.eclipseDrank"),"solo early drink");
                execute.accept(n,"give @s honey_bottle");
            }
            if(part==2)wi$assert(n.getInventory().countItem(Items.HONEY_BOTTLE)==1,"no repeat drink");
        }
        wi$assert(Island.score(s,n,"risk")==0,"await separate commission");
        execute.accept(n,"witest visit @s 0");

            wi$assert(Island.score(s,n,"risk")==2,"solo contract accepted, space "+Island.score(s,n,"space")+" quest "+Island.score(s,n,"task0")+" flowers "+kitchenFlag.applyAsInt("aj")+" holder "+kitchenFlag.applyAsInt("task0"));
            var chair=n.level().getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class,n.getBoundingBox().inflate(50),e->e.getTags().contains("wi.rehearsal")).getFirst();
            n.teleportTo(-8.5,125,-19.5);
            execute.accept(n,"function wi:aj/seal");
            wi$assert(Island.global(s,"shatter")==1,"solo seal");
            chair.hurtServer(n.level(),n.damageSources().playerAttack(n),10000);
            wi$assert(Island.score(s,n,"escaped")==1,"solo warden substitute");
            execute.accept(n,"function wi:tick");
            wi$assert(Island.global(s,"ending")==4,"solo ending");
            chair.discard(); // The test exits before the death animation finishes.
            s.getPlayerList().remove(n);channel.finishAndReleaseAll();
            System.out.println("WI-QA DONE");
            return;
        }
        run.accept("scoreboard players set @s wi.seat 1");
        net.minecraft.world.item.CreativeModeTabs.tryRebuildTabContents(s.overworld().enabledFeatures(),true,s.registryAccess());
        var tabs=net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB;
        var islandTab=tabs.getValue(net.minecraft.resources.Identifier.parse("wi:island"));
        var toolsTab=tabs.getValue(net.minecraft.resources.Identifier.parse("minecraft:tools_and_utilities"));
        wi$assert(islandTab!=null && islandTab.shouldDisplay() && islandTab.getDisplayItems().size()==111
            && islandTab.column()==-1 && islandTab.getDisplayName().getString().equals("魔女岛")
            && String.valueOf(islandTab.getIconItem().get(net.minecraft.core.component.DataComponents.ITEM_MODEL)).equals("wi:lens"),"independent island tab");
        wi$assert(toolsTab.getDisplayItems().stream().noneMatch(it->islandTab.getDisplayItems().contains(it)),"island items absent from tools");
        var samples=islandTab.getDisplayItems().stream().filter(it->it.getOrDefault(net.minecraft.core.component.DataComponents.CUSTOM_DATA,net.minecraft.world.item.component.CustomData.EMPTY).copyTag().contains("wi_reward")).toList();
        wi$assert(samples.size()==4&&samples.stream().noneMatch(it->it.get(net.minecraft.core.component.DataComponents.CUSTOM_DATA).copyTag().contains("wi_owner")),"four unbound creative rewards");
        var search=net.minecraft.world.item.CreativeModeTabs.searchTab().getDisplayItems();
        wi$assert(search.containsAll(islandTab.getDisplayItems()),"full island tab remains searchable");
        long rods=search.stream().filter(it->String.valueOf(it.get(net.minecraft.core.component.DataComponents.ITEM_MODEL)).startsWith("wi:spell")).count();
        wi$assert(rods==13 && search.stream().anyMatch(it->it.getHoverName().getString().equals("无限风弹")),"creative search includes 13 wands and gust "+rods);
        for(int spell=1;spell<=13;spell++){
            run.accept("scoreboard players set @s wi.pick "+spell);
            run.accept("function wi:wand");run.accept("function wi:wand");
            wi$assert(p.getInventory().countItem(Items.CARROT_ON_A_STICK)==1&&("wi:spell"+spell).equals(String.valueOf(p.getInventory().getItem(0).get(net.minecraft.core.component.DataComponents.ITEM_MODEL))),"unique wand by spell "+spell);
            run.accept("execute store result score @s wi.tmp run function wi:wand/matched");
            wi$assert(Island.score(s,p,"tmp")==1,"matched wand "+spell);
            run.accept("scoreboard players set @s wi.pick "+(spell%13+1));
            run.accept("execute store result score @s wi.tmp run function wi:wand/matched");
            wi$assert(Island.score(s,p,"tmp")==0,"reject different wand "+spell);
            run.accept("function wi:wand");
            wi$assert(p.getInventory().countItem(Items.CARROT_ON_A_STICK)==2,"wrong wand allows replacement "+spell);
            run.accept("clear @s carrot_on_a_stick");
        }
        run.accept("function wi:init");
        run.accept("scoreboard players set @s wi 260");run.accept("function wi:input");
        wi$assert(p.getTags().contains("wi.waiting")&&!p.getTags().contains("wi.actor")&&p.getInventory().countItem(Items.WRITTEN_BOOK)==0,"free staff slot without early role book");
        run.accept("scoreboard players set @s wi 270");run.accept("function wi:input");
        wi$assert(!p.getTags().contains("wi.waiting"),"withdraw before kickoff");
        run.accept("function wi:reset");run.accept("function wi:init");run.accept("function wi:sheet/book");
        var sheet=p.getMainHandItem();
        wi$assert(sheet.is(Items.WRITABLE_BOOK)&&sheet.get(net.minecraft.core.component.DataComponents.WRITABLE_BOOK_CONTENT).pages().size()==8,"editable sheet");
        p.setShiftKeyDown(true);sheet.use(p.level(),p,net.minecraft.world.InteractionHand.MAIN_HAND);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,s.getScoreboard().getObjective("wi")).value()==56,"sneak with sheet");
        p.setShiftKeyDown(false);run.accept("function wi:input");run.accept("function wi:join/1");run.accept("function wi:alloc");
        run.accept("wi_form 1l93331011");
        wi$assert(p.getTags().contains("wi.draft"),"reject 21 points in one stat");
        run.accept("wi_form 1955555511");
        wi$assert(p.getTags().contains("wi.draft")&&!p.getTags().contains("wi.player"),"reject 39 point form");
        run.accept("wi_form 1k00000k11");
        wi$assert(Island.score(s,p,"hp")==20&&Island.score(s,p,"luck")==20&&p.hasEffect(MobEffects.LUCK)&&p.hasEffect(MobEffects.RESISTANCE),"two capped stats and buffs");
        var bookKey=net.minecraft.core.component.DataComponents.WRITTEN_BOOK_CONTENT;
        wi$assert(p.getInventory().countItem(Items.WRITTEN_BOOK)==1 && p.getInventory().countItem(Items.WRITABLE_BOOK)==1,"guide and identity book only at signing");
        for(int slot=1;slot<=7;slot++){
            for(int skill=1;skill<=13;skill++){
                run.accept("function wi:guide/s"+slot+"_"+skill);
                var book=p.getInventory().getNonEquipmentItems().stream().filter(stack->stack.is(Items.WRITTEN_BOOK)).findFirst().orElseThrow().get(bookKey);
                if(book==null||!book.title().raw().contains("0"+slot+"号")||book.getPages(false).size()!=16||book.getPages(false).get(0).getSiblings().stream().noneMatch(cmp->cmp.getStyle().getClickEvent()!=null))throw new AssertionError("bad guide "+slot+"/"+skill);
            }
            run.accept("clear @s written_book");
        }
        wi$assert(true,"all 91 guides parse with 16 pages and active links");
        run.accept("scoreboard players reset @s wi.guide");run.accept("function wi:tick");
        wi$assert(p.getInventory().countItem(Items.WRITTEN_BOOK)==1,"existing character gets guide");
        run.accept("scoreboard players set @s wi 55");run.accept("function wi:input");
        wi$assert(p.getInventory().countItem(Items.WRITTEN_BOOK)==1 && p.getInventory().countItem(Items.WRITABLE_BOOK)==1,"replace only signed guide");
        run.accept("function wi:cast"); Island.tick(s);
        wi$assert(p.getAbilities().flying && p.getAbilities().mayfly && !p.isCreative(),"flight without creative");
        var fly=s.getScoreboard().getObjective("wi.fly");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,fly).value()==100,"5 s hover");
        p.teleportTo(4.5,91.9,4.5);Island.tick(s);
        wi$assert(p.getAbilities().flying,"normal below two blocks");
        p.teleportTo(4.5,92.2,4.5);Island.tick(s);
        wi$assert(!p.getAbilities().mayfly && p.hasEffect(MobEffects.SLOW_FALLING),"normal height cutoff");
        p.teleportTo(4.5,90,4.5);
        run.accept("function wi:test/refresh");run.accept("function wi:awaken");run.accept("function wi:cast");Island.tick(s);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,fly).value()==300,"15 s flight");
        p.teleportTo(4.5,93.9,4.5);Island.tick(s);
        wi$assert(p.getAbilities().flying && !p.isCreative(),"witch below four blocks");
        p.teleportTo(4.5,94.2,4.5);Island.tick(s);
        wi$assert(!p.getAbilities().mayfly,"witch height cutoff");
        p.teleportTo(4.5,90,4.5);
        run.accept("function wi:test/refresh");run.accept("function wi:cast");Island.tick(s);
        run.accept("function wi:test/12");Island.tick(s);
        wi$assert(!p.getAbilities().mayfly && !p.getAbilities().flying,"flight revoked");
        wi$assert(p.hasEffect(MobEffects.NIGHT_VISION),"night vision");
        p.setShiftKeyDown(true);run.accept("function wi:camera/shoot");p.setShiftKeyDown(false);
        int sticks=0;for(int i=0;i<36;i++)if(p.getInventory().getItem(i).is(Items.CARROT_ON_A_STICK))sticks++;
        wi$assert(sticks==4,"wand lens camera photo");
        int boundTools=0;
        for(int slot=0;slot<36;slot++)if(wi.Powers.bound(p.getInventory().getItem(slot)))boundTools++;
        wi$assert(boundTools==3,"wand lens and camera bound");
        run.accept("function wi:test/1");Island.tick(s);
        wi$assert(p.hasEffect(Island.slayer)&&p.hasEffect(MobEffects.SPEED),"slayer buffs");
        run.accept("function wi:awaken");Island.tick(s);
        wi$assert(p.hasEffect(Island.witch),"witch buff");
        run.accept("function wi:test/6");
        run.accept("summon villager 4.5 90 8.5 {Tags:[\"wi.test\",\"wi.actor\"],NoAI:1b}");
        run.accept("function wi:tick");Island.tick(s);run.accept("function wi:tick");
        var bot=s.getPlayerList().getPlayers().stream().filter(q->q.getTags().contains("wi.bot")).findFirst().orElseThrow();
        wi$assert(Math.abs(bot.getZ()-8.5)<0.01,"old dummy migrated");
        wi$assert(bot!=p && bot.isAlive(),"real player bot");
        run.accept("item replace entity @s armor.head with iron_helmet");
        run.accept("item replace entity @s weapon.offhand with emerald");
        run.accept("execute at @s run function wi:cast");
        run.accept("scoreboard players get @a[tag=wi.bot,limit=1] wi.wait");
        run.accept("function wi:tick");
        System.out.println("WI-QA swap "+bot.getTags()+" owner "+p.getTags());
        wi$assert(bot.getTags().contains("wi.exchange")&&p.getTags().contains("wi.exchange"),"swap with bot");
        var pick=s.getScoreboard().getObjective("wi.pick");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,pick).value()==9 && s.getScoreboard().getPlayerScoreInfo(bot,pick).value()==6,"actual magic exchange");
        wi$assert(p.getDisplayName().getString().equals(bot.getGameProfile().name())&&bot.getDisplayName().getString().equals("TestGuest"),"swapped display names");
        wi$assert(bot.getOffhandItem().is(Items.EMERALD)&&p.getInventory().getItem(0).is(Items.IRON_SWORD),"swapped inventory");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,s.getScoreboard().getObjective("wi.timer")).value()>=3598,"three minute duration");
        run.accept("scoreboard players set @s wi.timer 1");run.accept("function wi:tick");
        wi$assert(p.getOffhandItem().is(Items.EMERALD)&&p.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD).is(Items.IRON_HELMET)&&wi.Powers.mask(p)==null,"automatic identity and equipment return");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,pick).value()==6,"returned to swap magic");
        run.accept("function wi:test/13");
        bot.setHealth(7);bot.addTag("wi.weak");
        run.accept("execute at @s run function wi:cast");
        bot.doTick();wi$assert(bot.getHealth()==17 && !bot.getTags().contains("wi.weak"),"one click heal & cleanse");
        run.accept("function wi:test/3");run.accept("scoreboard players set @s wi.mode 3");
        bot.addTag("wi.dm");
        run.accept("scoreboard players set #phase wi.sys 1");
        run.accept("scoreboard players set @a[tag=wi.bot] wi.dur 0");
        int commandMana=Island.score(s,p,"mp");
        wi$assert(wi.Powers.shout(p,"请集合！")==1&&wi.Powers.shout(p," ")==0,"custom order plain text");
        wi$assert(Island.score(s,p,"mp")==commandMana&&Island.score(s,p,"cd3")==0&&Island.score(s,bot,"dur")==0,"shout has no effect");
        run.accept("execute at @s run function wi:cast");
        wi$assert(Island.score(s,bot,"dur")==0&&Island.score(s,p,"mp")==commandMana,"chair untargetable");
        run.accept("function wi:awaken");run.accept("execute at @s run function wi:cast");
        wi$assert(Island.score(s,bot,"dur")==60,"witch controls chair");
        bot.removeTag("wi.dm");run.accept("function wi:test/3");run.accept("scoreboard players set @s wi.mode 3");
        run.accept("execute at @s run function wi:cast");Island.tick(s);
        wi$assert(bot.getPose()==net.minecraft.world.entity.Pose.CROUCHING,"real crouch");
        bot.teleportTo(4.5,90,15.5);run.accept("function wi:test/refresh");run.accept("scoreboard players set @s wi.mode 2");
        run.accept("execute at @s run function wi:cast");run.accept("function wi:tick");
        wi$assert(bot.getZ()<15.45,"follow beyond eight blocks");
        bot.teleportTo(4.5,90,8.5);
        run.accept("function wi:test/refresh");run.accept("scoreboard players set @s wi.mode 4");
        run.accept("execute at @s run function wi:cast");
        wi$assert(bot.getMainHandItem().isEmpty(),"drop sword");
        run.accept("item replace entity @a[tag=wi.bot] weapon.mainhand with diamond_sword");
        run.accept("function wi:test/refresh");run.accept("function wi:awaken");run.accept("scoreboard players set @s wi.mode 5");
        run.accept("execute at @s run function wi:cast");
        wi$assert(bot.hasEffect(MobEffects.WITHER)&&bot.hasEffect(MobEffects.NAUSEA),"new group command");
        bot.removeAllEffects();
        run.accept("function wi:test/4");
        wi$assert(p.getInventory().countItem(Items.CYAN_DYE)==6,"six paints");
        for(int slot=0;slot<36;slot++)if(p.getInventory().getItem(slot).is(Items.CYAN_DYE))
            wi$assert(wi.Powers.bound(p.getInventory().getItem(slot)),"paint bound");
        run.accept("execute at @s run function wi:cast");
        wi$assert(bot.getEffect(MobEffects.GLOWING).getDuration()==240 && p.getInventory().countItem(Items.CYAN_DYE)==5,"paint duration and cost");
        bot.removeAllEffects();
        run.accept("function wi:test/7");run.accept("function wi:awaken");
        bot.teleportTo(4.5,90,5.0);Island.tick(s);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,s.getScoreboard().getObjective("wi.echo")).value()==9,"touch copies fire");
        bot.teleportTo(4.5,90,8.5);
        run.accept("function wi:test/12");
        p.teleportTo(4.5,90,4.5);p.setXRot(0);p.setYRot(0);p.setShiftKeyDown(false);
        bot.teleportTo(4.5,90,16.5);
        int photoMana=Island.score(s,p,"mp");
        run.accept("setblock 4 91 7 stone");
        run.accept("execute at @s run function wi:camera/shoot");
        wi$assert(Island.score(s,p,"mp")==photoMana&&Island.score(s,p,"cd12")==0,"blocked camera no selfie");
        run.accept("setblock 4 91 7 air");
        bot.addTag("wi.dm");
        run.accept("execute at @s run function wi:camera/shoot");
        wi$assert(Island.score(s,p,"mp")==photoMana&&Island.score(s,p,"cd12")==0,"no chair photo");
        bot.removeTag("wi.dm");
        p.setXRot(3);
        run.accept("execute at @s run function wi:camera/shoot");
        wi$assert(Island.score(s,p,"mp")==photoMana-15,"camera chest at twelve blocks");
        p.setXRot(0);run.accept("scoreboard players set @s wi.cd12 0");
        run.accept("execute at @s run function wi:camera/shoot");
        wi$assert(Island.score(s,p,"mp")==photoMana-30,"camera eye height at twelve blocks");
        p.setXRot(0);bot.teleportTo(4.5,90,8.5);
        boolean found=false;for(int j=0;j<36;j++)if(p.getInventory().getItem(j).getHoverName().getString().contains("WI_Test_"))found=true;
        wi$assert(found,"named photo");
        for(int i=0;i<36;i++){
            var it=p.getInventory().getItem(i);
            if(it.getHoverName().getString().contains("WI_Test_"))wi$assert(!wi.Powers.bound(it),"photo remains transferable");
        }
        run.accept("function wi:test/refresh");
        for(int j=0;j<9;j++)if(p.getInventory().getItem(j).getHoverName().getString().contains("WI_Test_"))p.getInventory().setSelectedSlot(j);
        run.accept("function wi:click");Island.tick(s);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(p,s.getScoreboard().getObjective("wi.cd12")).value()==20,"photo right click cooldown");
        p.getInventory().setSelectedSlot(0);
        run.accept("execute at @s run function wi:test/refresh");run.accept("execute at @s run function wi:cast");
        wi$assert(!bot.isCurrentlyGlowing(),"glow is not global");
        run.accept("function wi:awaken");run.accept("function wi:test/refresh");run.accept("execute at @s run function wi:cast");
        wi$assert(Math.abs(p.getZ()-8.5)<.1 && Math.abs(bot.getZ()-4.5)<.1,"teleport exchange");
        p.teleportTo(4.5,90,4.5);bot.teleportTo(4.5,90,8.5);
        run.accept("function wi:test/2");run.accept("function wi:awaken");
        for(int j=0;j<12;j++)run.accept("function wi:record");
        bot.setHealth(20);p.invulnerableTime=0;float before=p.getHealth();
        p.hurtServer(p.level(),p.damageSources().playerAttack(bot),4);
        float loss=before-p.getHealth();run.accept("execute at @s run function wi:cast");
        wi$assert(loss>0&&Math.abs(bot.getHealth()-(20-loss))<.01,"return actual damage");
        Island.tick(s);bot.invulnerableTime=0;
        run.accept("function wi:test/1");run.accept("execute as @a[tag=wi.bot] at @s run function wi:pulse");
        run.accept("function wi:test/6");run.accept("execute at @s run function wi:cast");run.accept("function wi:tick");
        wi$assert(p.getTags().contains("wi.exchange"),"second swap");
        run.accept("function wi:test/remove");Island.tick(s);
        wi$assert(!p.getTags().contains("wi.exchange") && wi.Powers.mask(p)==null && p.getOffhandItem().is(Items.EMERALD),"logout restores inventory");
        bot=Island.spawn(s,p);bot.teleportTo(4.5,90,8.5);
        run.accept("function wi:test/9");
        run.accept("execute at @s rotated 0 0 run function wi:cast");
        wi$assert(bot.isOnFire(),"direct flame ignites player");
        bot.clearFire();bot.teleportTo(4.5,90,8.5);
        run.accept("item replace entity @a[tag=wi.bot] weapon.mainhand with diamond_sword");
        run.accept("scoreboard players get @a[tag=wi.bot,limit=1] wi.aura");
        run.accept("function wi:test/6");run.accept("function wi:awaken");run.accept("execute at @s run function wi:cast");
        wi$assert(!bot.isAlive(),"possession lethal to bot");
        wi$assert(bot.level().getEntities(bot,bot.getBoundingBox().inflate(2),e->e.getTags().contains("wi.corpse")&&e.getPose()==net.minecraft.world.entity.Pose.SLEEPING).isEmpty(),"possession no permanent corpse");
        wi$assert(wi.Powers.mask(p)!=null&&p.getInventory().countItem(Items.DIAMOND_SWORD)==0&&Island.score(s,bot,"revive")==1,"possession copies identity and records witch kill only");
        run.accept("function wi:test/remove");Island.tick(s);
        wi$assert(!s.getPlayerList().getPlayers().contains(bot),"bot removed");
        run.accept("function wi:test/2");
        run.accept("item replace entity @s armor.head with diamond_helmet");
        run.accept("item replace entity @s weapon.offhand with diamond");
        run.accept("item replace entity @s hotbar.8 with emerald");
        p.setHealth(9);
        for(int i=0;i<30;i++)run.accept("function wi:record");
        p.teleportTo(12.5,90,12.5);
        p.kill(p.level());
        wi$assert(!p.isAlive(),"lethal damage accepted");
        run.accept("scoreboard players get @s wi.death");
        wi$assert(p.getInventory().getItem(8).is(Items.EMERALD),"death does not empty bag");
        ServerPlayer n=s.getPlayerList().respawn(p,false,Entity.RemovalReason.KILLED);
        wi$assert(n.getInventory().getItem(8).is(Items.EMERALD)&&n.getOffhandItem().is(Items.DIAMOND)&&n.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.HEAD).is(Items.DIAMOND_HELMET),"respawn armor and offhand");
        n.connection.player=n; n.connection.resetPosition(); n.connection.handleAcceptPlayerLoad(new net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket());
        var src2=s.createCommandSourceStack().withEntity(n).withPosition(n.position());
        s.getCommands().performPrefixedCommand(src2,"function wi:tick");
        for(String cmd:List.of("scoreboard players get @s wi.death","scoreboard players get @s wi.dead","scoreboard players get @s wi.ack","data get storage wi:mem snap"))s.getCommands().performPrefixedCommand(src2,cmd);
        Island.tick(s);n.doTick(); System.out.println("WI-QA after respawn "+n.position()+" hp "+n.getHealth()+" tags "+n.getTags());
        wi$assert(Math.abs(n.getX()-4.5)<0.1 && Math.abs(n.getY()-90)<0.1,"actual death rewind");
        wi$assert(Math.abs(n.getHealth()-9)<0.1,"health rewind");
        n.getInventory().add(new ItemStack(Items.BEETROOT,2));
        s.getCommands().performPrefixedCommand(src2,"function wi:out");
        wi$assert(n.getInventory().countItem(Items.BEETROOT)==0&&n.level().getEntities(n,n.getBoundingBox().inflate(2),e->e instanceof net.minecraft.world.entity.item.ItemEntity item&&item.getItem().is(Items.BEETROOT)&&item.getItem().getCount()==2).size()==1,"ordinary items drop once by body");
        wi$assert(n.level().getEntities(n,n.getBoundingBox().inflate(2),e->e.getTags().contains("wi.corpse")).size()==1,"one permanent body");
        wi$assert(n.level().getEntities(n,n.getBoundingBox().inflate(2),e->e.getTags().contains("wi.reportable")).size()==1,"permanent body can be reported");
        // Discard the fixtures before reset can leave dying mannequins in the test save.
        for(var body:n.level().getEntities(n,n.getBoundingBox().inflate(32),e->e.getTags().contains("wi.corpse")))body.discard();
        n.removeTag("wi.out");n.setGameMode(GameType.ADVENTURE);
        java.util.function.BiConsumer<ServerPlayer,String> execute=(who,cmd)->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(who).withPosition(who.position()),cmd);
        execute.accept(n,"function wi:reset");execute.accept(n,"function wi:init");
        execute.accept(n,"scoreboard players set #hall wi.sys 1");
        execute.accept(n,"clear @s");execute.accept(n,"function wi:hall/arrive");
        execute.accept(n,"function wi:join/1");execute.accept(n,"wi_form 1a55555501");
        wi$assert(n.getTags().contains("wi.waiting")&&n.getInventory().countItem(Items.WRITTEN_BOOK)==0,"ten point stat and no pregame guide");
        execute.accept(n,"function wi:hall/start");
        wi$assert(n.getTags().contains("wi.player")&&Island.score(s,n,"room")>0,"one ready student starts");
        n.getFoodData().setFoodLevel(20);
        execute.accept(n,"scoreboard players set @s wi.mealclock 1799");
        execute.accept(n,"scoreboard players set @s wi.spellmeal 5");
        wi.Rules.tick(n);
        wi$assert(n.getFoodData().getFoodLevel()==18,"hunger from time and successful spells");
        execute.accept(n,"scoreboard players set @s wi.mealclock 1799");
        execute.accept(n,"scoreboard players set #pause wi.sys 1");wi.Rules.tick(n);
        wi$assert(n.getFoodData().getFoodLevel()==18,"no hunger during pause");
        execute.accept(n,"scoreboard players set #pause wi.sys 0");
        var gone=Island.spawn(s,n);gone.removeTag("wi.bot");
        execute.accept(gone,"function wi:init");
        java.util.function.BiConsumer<ServerPlayer,Integer> choose=(who,choice)->{
            execute.accept(who,"scoreboard players set @s wi "+choice);
            execute.accept(who,"function wi:input");
        };
        n.teleportTo(-15.5,125,-45.5);execute.accept(n,"function wi:field/talk0");
        wi$assert(Island.score(s,n,"daily0")==0,"vacant post cannot issue daily");
        execute.accept(n,"function wi:quest/offerday0");
        wi$assert(Island.score(s,n,"daily0")==1,"remote clerk can assign");
        execute.accept(gone,"function wi:hall/arrive");
        execute.accept(n,"scoreboard players set #day wi.sys 2");
        execute.accept(n,"scoreboard players set #remain wi.sys 456");
        execute.accept(n,"scoreboard players set @s wi.grade 79");
        choose.accept(gone,12);execute.accept(gone,"wi_form 2a55555502");execute.accept(gone,"function wi:hall/press");
        wi$assert(gone.getTags().contains("wi.player")&&Island.score(s,gone,"sun")==2&&Island.score(s,n,"grade")==79&&
          s.getScoreboard().getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#remain"),s.getScoreboard().getObjective("wi.sys")).value()==456,"late student keeps day timer and grades");
        java.util.function.ToIntFunction<String> sysVal=key->s.getScoreboard().getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#"+key),s.getScoreboard().getObjective("wi.sys")).value();
        gone.teleportTo(-15.5,137,-45.5);choose.accept(gone,800);
        wi$assert(Island.score(s,gone,"daily0")==0,"wrong floor excluded");
        gone.teleportTo(-6.5,125,-45.5);choose.accept(gone,800);
        wi$assert(Island.score(s,gone,"daily0")==0,"no remote daily from panel");
        var clerk=Island.spawn(s,n);
        clerk.addTag("wi.staff");clerk.addTag("wi.n8");
        clerk.teleportTo(-10.5,125,-45.5);choose.accept(gone,800);
        wi$assert(Island.score(s,gone,"daily0")==0,"four blocks too far");
        clerk.teleportTo(-9.5,125,-45.5);
        execute.accept(n,"scoreboard players set #busy8 wi.sys 1");choose.accept(gone,800);
        wi$assert(Island.score(s,gone,"daily0")==0,"busy clerk rejects self service");
        execute.accept(n,"scoreboard players set #busy8 wi.sys 0");choose.accept(gone,800);
        clerk.removeTag("wi.n8");clerk.removeTag("wi.staff");clerk.addTag("wi.remove");
        wi$assert(Island.score(s,gone,"daily0")==1&&Island.score(s,n,"daily0")==1,"panel accepts within three blocks");
        for(var tester:new ServerPlayer[]{n,gone}){
            execute.accept(tester,"witest daily @s 0");
            wi$assert(Island.score(s,tester,"today0")==2&&Island.score(s,tester,"twice0")==0,"one day does not unlock bond two");
            execute.accept(tester,"witest bond @s 0");
        }
        wi$assert(Island.score(s,n,"bond0")==1&&Island.score(s,gone,"bond0")==0,"bond is exclusive");
        choose.accept(n,820);execute.accept(gone,"witest bond @s 0");
        wi$assert(Island.score(s,gone,"bond0")==1,"withdraw opens slot");
        gone.removeTag("wi.player");
        execute.accept(n,"scoreboard players set #offbond0 wi.sys 299");execute.accept(n,"function wi:missions/watch");
        if(sysVal.applyAsInt("joined8")!=1)wi$assert(sysVal.applyAsInt("bond0")==0,"vacant post releases offline holder");
        n.addTag("wi.staff");n.addTag("wi.n8");execute.accept(n,"scoreboard players set @s wi.targetq 2");
        choose.accept(n,840);n.removeTag("wi.staff");n.removeTag("wi.n8");gone.addTag("wi.player");
        execute.accept(gone,"function wi:missions/reconcile");
        wi$assert(sysVal.applyAsInt("bond0")==0&&Island.score(s,gone,"bond0")==0,"five minute offline reassignment");
        execute.accept(n,"witest bond @s 0");execute.accept(n,"scoreboard players set @s wi.bond0 2");execute.accept(n,"function wi:quest/endbond0");
        execute.accept(n,"witest favor @s 0 100");execute.accept(n,"witest bond @s 0");execute.accept(n,"witest quest @s 0");
        wi$assert(Island.score(s,n,"bond0")==0&&Island.score(s,n,"task0")==0,"favor cannot bypass second day");
        execute.accept(n,"witest dawn");execute.accept(n,"witest daily @s 0");execute.accept(n,"witest bond @s 0");
        wi$assert(Island.score(s,n,"twice0")==1&&Island.score(s,n,"bond0")==1,"late join day two and three unlock");
        n.addTag("wi.out");execute.accept(n,"function wi:missions/reconcile");n.removeTag("wi.out");
        wi$assert(sysVal.applyAsInt("bond0")==0&&Island.score(s,n,"bond0")==0,"permanent death releases active bond");
        execute.accept(gone,"scoreboard players set @s wi.grade 79");
        for(String step:new String[]{"day 3","phase 2","baked 1","announced 0"})execute.accept(n,"scoreboard players set #"+step.replace(" "," wi.sys "));
        execute.accept(n,"function wi:second");
        wi$assert(sysVal.applyAsInt("notice")==120,"absent warden announces");
        execute.accept(n,"scoreboard players set #notice wi.sys 1");execute.accept(n,"function wi:second");
        wi$assert(sysVal.applyAsInt("phase")==3,"absent warden assembles");
        execute.accept(n,"scoreboard players set #autoMeet wi.sys 119");execute.accept(n,"function wi:second");execute.accept(n,"function wi:second");
        wi$assert(sysVal.applyAsInt("ending")==6,"two students graduate with vacant seats");
        execute.accept(n,"scoreboard players set #phase wi.sys 1");
        execute.accept(n,"scoreboard players set #remain wi.sys 210");
        for(var test:new ServerPlayer[]{n,gone}){
            test.setGameMode(GameType.ADVENTURE);test.removeTag("wi.out");test.addTag("wi.player");test.teleportTo(22.5,137,-1.5);
        }
        gone.removeTag("wi.player");gone.addTag("wi.staff");gone.addTag("wi.n9");execute.accept(gone,"scoreboard players set @s wi.seat 9");
        execute.accept(gone,"wi_status 1");wi$assert(sysVal.applyAsInt("busy9")==1,"staff busy");
        var fixture=new net.minecraft.world.entity.decoration.Mannequin(net.minecraft.world.entity.EntityType.MANNEQUIN,n.level());
        fixture.setPos(n.position());fixture.addTag("wi.corpse");fixture.addTag("wi.reportable");n.level().addFreshEntity(fixture);
        execute.accept(n,"function wi:isle/reset");
        int[] previousSites=new int[128];
        for(int dawn=0;dawn<5;dawn++){
            if(dawn>0)execute.accept(n,"function wi:isle/refill");
            int[] bins=new int[10];
            boolean valid=true;
            for(int j=0;j<128;j++){
                int v=sysVal.applyAsInt("cache"+j);bins[v]++;
                if(dawn>0 && (previousSites[j]==0?v!=0:previousSites[j]<8?v!=8:v==0))valid=false;
                previousSites[j]=v;
            }
            for(int t=0;t<=7;t++)valid &= bins[t]==8;
            wi$assert(valid,"56 rotated supplies and 8 fixed curios day "+dawn);
        }
        n.teleportTo(-61.5,124,-115.5);
        int oldSense=Island.score(s,n,"sense");
        execute.accept(n,"scoreboard players set #cache0 wi.sys 7");
        execute.accept(n,"scoreboard players set @s wi.sense 0");
        execute.accept(n,"function wi:isle/find");
        wi$assert(Island.score(s,n,"dig")==0,"hidden cache cannot be searched");
        execute.accept(n,"scoreboard players set @s wi.sense 20");
        execute.accept(n,"function wi:isle/find");
        wi$assert(Island.score(s,n,"dig")==1,"full sense can search cache");
        execute.accept(n,"scoreboard players set @s wi.dig 0");
        execute.accept(n,"scoreboard players set @s wi.sense "+oldSense);
        execute.accept(n,"scoreboard players set #cache0 wi.sys 0");
        execute.accept(n,"function wi:field/use");
        wi$assert(Island.score(s,n,"dig")==1,"lens starts a timed search");
        execute.accept(n,"function wi:isle/check");
        wi$assert(sysVal.applyAsInt("cache0")==0,"no early loot");
        n.teleportTo(22.5,137,-1.5);
        execute.accept(n,"function wi:isle/check");
        wi$assert(Island.score(s,n,"dig")==0&&sysVal.applyAsInt("cache0")==0,"distance cancels without spending");
        n.teleportTo(-61.5,124,-115.5);
        execute.accept(n,"function wi:field/use");
        for(int t=0;t<40;t++)execute.accept(n,"function wi:isle/check");
        wi$assert(sysVal.applyAsInt("cache0")==9&&Island.score(s,n,"gems")==1,"curio delivered exactly once");
        n.teleportTo(22.5,137,-1.5);
        execute.accept(n,"function wi:suggest");
        wi$assert(n.hasEffect(MobEffects.STRENGTH)&&n.hasEffect(MobEffects.RESISTANCE)&&n.hasEffect(MobEffects.REGENERATION),"suggestion buffs");
        execute.accept(gone,"scoreboard players set @s wi 911");execute.accept(gone,"function wi:gift/menu");
        wi$assert(Island.score(s,gone,"giftcd")==1200,"exchange by NPC");
        n.teleportTo(-62,117,-94);gone.teleportTo(-61,117,-94);
        execute.accept(n,"function wi:lift/push0");execute.accept(n,"function wi:lift/step0");
        wi$assert(n.getY()==108&&gone.getY()==117,"lift transports only button user");
        execute.accept(n,"function wi:lift/step1");
        wi$assert(Island.score(s,n,"liftpass")==0&&n.getX()<-35&&gone.getY()==117,"lift pass consumed");
        n.teleportTo(22.5,137,-1.5);gone.teleportTo(22.5,137,-1.5);
        gone.addTag("wi.target");execute.accept(n,"scoreboard players set @s wi.witch 1");
        execute.accept(n,"function wi:swap/staff");
        wi$assert(Island.score(s,n,"proxy")==9&&Island.score(s,gone,"proxy")==-1,"witch takes task panel");
        execute.accept(n,"scoreboard players set @s wi 301");execute.accept(n,"function wi:route");
        wi$assert(Island.score(s,n,"desk")==2&&!n.getTags().contains("wi.n9")&&!n.getTags().contains("wi.staff"),"task proxy grants no NPC role");
        gone.removeTag("wi.target");execute.accept(n,"scoreboard players set @s wi.witch 0");
        for(var test:new ServerPlayer[]{n,gone}){execute.accept(test,"scoreboard players set @s wi.lease 0");wi.Powers.tick(test);}
        wi$assert(Island.score(s,n,"proxy")==0&&Island.score(s,gone,"proxy")==0,"panel ownership restored");
        execute.accept(n,"scoreboard players set #festival wi.sys 2");
        execute.accept(n,"function wi:isle/event");
        execute.accept(n,"scoreboard players set #pause wi.sys 1");
        execute.accept(n,"function wi:isle/second");
        wi$assert(sysVal.applyAsInt("news")==60,"event respects pause");
        execute.accept(n,"scoreboard players set #pause wi.sys 0");
        for(int t=0;t<60;t++)execute.accept(n,"function wi:isle/second");
        wi$assert(sysVal.applyAsInt("festival")==0,"event expires");
        execute.accept(n,"scoreboard players set @s wi.nose 0");
        execute.accept(n,"scoreboard players set @e[type=mannequin,tag=wi.reportable] wi.digTime 90");
        execute.accept(n,"function wi:isle/traces");
        wi$assert(Island.score(s,n,"nose")==30,"old body has local smell");
        fixture.addTag("wi.trace.5.1.12");
        execute.accept(n,"scoreboard players set @s wi.stains 12");
        execute.accept(gone,"scoreboard players set @s wi.wounds 16");
        String uid=fixture.getUUID().toString();
        wi$assert(wi.Court.act(n,"report "+uid)==0&&wi.Court.act(n,"ask "+uid)==1&&wi.Court.act(n,"report "+uid)==1,"double confirmation for report");
        wi$assert(sysVal.applyAsInt("court")==2&&wi.Court.act(n,"report "+uid)==0,"one case only");
        var secondBody=new net.minecraft.world.entity.decoration.Mannequin(net.minecraft.world.entity.EntityType.MANNEQUIN,n.level());
        secondBody.setPos(n.position());secondBody.addTag("wi.reportable");secondBody.addTag("wi.trace.6.2.0");n.level().addFreshEntity(secondBody);
        String secondId=secondBody.getUUID().toString();
        wi$assert(wi.Court.act(n,"ask "+secondId)==1&&wi.Court.act(n,"report "+secondId)==1&&sysVal.applyAsInt("ctLeft")==1800&&sysVal.applyAsInt("caseCount")==2&&sysVal.applyAsInt("caseId1")==5&&sysVal.applyAsInt("caseId2")==6,"extra report extends and retains both");
        wi$assert(wi.Court.act(n,"ask "+secondId)==0&&sysVal.applyAsInt("ctLeft")==1800,"duplicate report ignored");
        secondBody.discard();
        wi$assert(wi.Court.act(n,"record")==0,"case is sealed before court");
        execute.accept(n,"scoreboard players set @s wi.stains 0");
        execute.accept(gone,"scoreboard players set @s wi.wounds 24");
        execute.accept(gone,"scoreboard players set @s wi.stains 5");
        Runnable advance=()->{execute.accept(gone,"scoreboard players set #ctLeft wi.sys 1");wi.Court.tick(s);};
        advance.run();
        wi$assert(sysVal.applyAsInt("cases")==1&&sysVal.applyAsInt("caseCause1")==1&&sysVal.applyAsInt("caseMarks1")==12,"court reads wound record");
        wi$assert((sysVal.applyAsInt("lastExam1")&8)==0,"cleared stains omitted at court opening");
        wi$assert((sysVal.applyAsInt("lastExam9")>>3)==1,"NPC shows current stain without injury history");
        wi$assert(sysVal.applyAsInt("lastExam5")==0&&wi.Court.act(n,"record")==1,"exclude absent seat and allow replay");
        execute.accept(n,"function wi:isle/album");
        wi$assert(wi.Court.locked(n)&&wi.Court.mute(gone)&&!wi.Court.mute(n)&&sysVal.applyAsInt("jury")==514,"student and NPC in court");
        n.teleportTo(31,125,22);wi.Court.tick(s);
        wi$assert(n.getZ()<-95&&sysVal.applyAsInt("remain")==210,"court boundary and clock");
        advance.run();advance.run();advance.run();
        String ballot="vote "+sysVal.applyAsInt("poll")+" ";
        wi$assert(wi.Court.act(gone,ballot+"1")==1&&wi.Court.act(gone,ballot+"9")==0&&wi.Court.act(n,ballot+"9")==1,"NPC votes once and is eligible");
        advance.run();wi$assert(sysVal.applyAsInt("court")==6&&wi.Court.act(n,ballot+"9")==0,"revote ignores stale ballot");
        wi.Court.act(n,"vote "+sysVal.applyAsInt("poll")+" 9");advance.run();
        wi$assert(gone.isSpectator()&&gone.getTags().contains("wi.out")&&n.getX()==22.5&&n.getY()==137&&!wi.Court.locked(n),"execution and return");
        execute.accept(n,"scoreboard players set @s wi.task2 1");
        execute.accept(n,"scoreboard players set @s wi.hunt2 1");
        execute.accept(n,"scoreboard players set #task2 wi.sys 1");
        n.teleportTo(-2.5,137,-58.5);
        execute.accept(n,"function wi:field/use");
        wi$assert(Island.score(s,n,"task2")==2&&Island.score(s,n,"hunt2")==0,"farewell after execution without kill clue");
        execute.accept(n,"scoreboard players set #jury wi.sys 514");
        execute.accept(n,"scoreboard players set #choices wi.sys 514");
        execute.accept(n,"scoreboard players set #court wi.sys 6");
        execute.accept(n,"scoreboard players set #vote1 wi.sys 12");
        execute.accept(n,"scoreboard players set #vote9 wi.sys 12");
        advance.run();wi$assert(sysVal.applyAsInt("court")==0&&!n.isSpectator(),"all abstain");
        execute.accept(n,"scoreboard players set #court wi.sys 6");
        execute.accept(n,"scoreboard players set #vote1 wi.sys 9");
        execute.accept(n,"scoreboard players set #vote9 wi.sys 1");
        execute.accept(gone,"scoreboard players set @s wi.seat 12");gone.removeTag("wi.fallen");gone.removeTag("wi.out");gone.addTag("wi.dm");gone.setGameMode(GameType.ADVENTURE);
        advance.run();
        wi$assert(sysVal.applyAsInt("court")==7&&wi.Court.act(n,"vote "+sysVal.applyAsInt("poll")+" 1")==0,"tie reserved for warden");
        wi$assert(wi.Court.act(gone,"vote "+sysVal.applyAsInt("poll")+" 9")==1&&sysVal.applyAsInt("sentence9")==1,"offline suspect receives sentence");
        gone.removeTag("wi.dm");execute.accept(gone,"scoreboard players set @s wi.seat 9");wi.Court.tick(s);
        wi$assert(gone.isSpectator()&&sysVal.applyAsInt("sentence9")==0,"rejoin applies pending verdict once");
        fixture.discard();gone.removeTag("wi.staff");gone.removeTag("wi.n9");gone.removeTag("wi.fallen");gone.removeTag("wi.out");gone.addTag("wi.player");gone.setGameMode(GameType.ADVENTURE);
        execute.accept(gone,"scoreboard players set @s wi.seat 2");
        execute.accept(n,"function wi:reset");execute.accept(n,"function wi:init");execute.accept(n,"scoreboard players set #hall wi.sys 1");
        execute.accept(n,"clear @s");execute.accept(n,"function wi:hall/arrive");execute.accept(n,"function wi:join/1");execute.accept(n,"wi_form 1a55555501");
        execute.accept(gone,"function wi:init");execute.accept(gone,"clear @s");
        choose.accept(gone,11);
        wi$assert(!gone.getTags().contains("wi.draft"),"reserved witch number stays with owner");
        choose.accept(n,270);
        choose.accept(n,260);choose.accept(gone,260);
        wi$assert(n.getTags().contains("wi.waiting")&&!gone.getTags().contains("wi.waiting"),"staff reservation is exclusive");
        choose.accept(n,270);choose.accept(gone,260);
        wi$assert(gone.getTags().contains("wi.waiting"),"staff reservation can be reclaimed after withdrawal");
        choose.accept(gone,270);
        choose.accept(n,11);choose.accept(gone,11);
        wi$assert(n.getTags().contains("wi.draft")&&!gone.getTags().contains("wi.draft"),"draft holds witch number");
        choose.accept(gone,12);
        // The second player in the server list submits first, before the next input tick.
        execute.accept(gone,"wi_form 2a55555501");execute.accept(n,"wi_form 1a55555501");
        wi$assert(gone.getTags().contains("wi.waiting")&&n.getTags().contains("wi.draft"),"first submitted spell wins even in reverse player order");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi.hp")).value()==10,"conflict preserves points");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi.pick")).value()==0,"conflict clears rejected spell");
        choose.accept(gone,270);
        execute.accept(n,"wi_form 1a55555501");
        wi$assert(n.getTags().contains("wi.waiting"),"withdrawal frees spell for retry");
        choose.accept(gone,12);
        execute.accept(gone,"wi_form 2a55555502");
        wi$assert(gone.getTags().contains("wi.waiting"),"player ready before disconnect");
        s.getPlayerList().remove(gone);
        wi$assert(!gone.getTags().contains("wi.waiting"),"offline reservation released");
        List<ServerPlayer> group=new ArrayList<>();group.add(n);
        for(int seat=2;seat<=12;seat++){
            var q=Island.spawn(s,n);group.add(q);
            q.removeTag("wi.bot");q.removeTag("wi.actor");q.removeTag("wi.test");
            execute.accept(q,"function wi:init");
            if(seat==2){
                execute.accept(n,"function wi:hall/start");
                wi$assert(n.getTags().contains("wi.waiting"),"unregistered online player blocks initial start");
            }
            if(seat<=7){
                execute.accept(q,"function wi:join/"+seat);
                execute.accept(q,"wi_form "+seat+"a5555550"+seat);
            }else{
                execute.accept(q,"scoreboard players set @s wi "+(252+seat));execute.accept(q,"function wi:input");
            }
            wi$assert(q.getTags().contains("wi.waiting")&&q.getInventory().countItem(Items.WRITTEN_BOOK)==0,"waiting seat "+seat);
        }
        execute.accept(group.get(11),"scoreboard players set @s wi.seat 11");
        execute.accept(n,"function wi:hall/start");
        wi$assert(n.getTags().contains("wi.waiting"),"duplicate blocked");
        execute.accept(group.get(11),"scoreboard players set @s wi.seat 12");
        group.get(11).addTag("wi.bot");execute.accept(group.get(11),"function wi:hall/start");
        wi$assert(n.getTags().contains("wi.waiting"),"practice dummy blocked");
        wi$assert(n.getX()==131.5 && n.getY()==125 && n.getZ()==-41.5,"lobby start");
        var at=new net.minecraft.core.BlockPos(110,124,-42);
        n.level().getChunkAt(at);
        s.getCommands().performPrefixedCommand(src2,"setblock 109 124 -42 black_concrete");
        s.getCommands().performPrefixedCommand(src2,"setblock 110 124 -42 oak_button[face=wall,facing=east]");
        n.teleportTo(112.5,124,-41.5);
        n.gameMode.useItemOn(n,n.level(),net.minecraft.world.item.ItemStack.EMPTY,net.minecraft.world.InteractionHand.MAIN_HAND,
            new net.minecraft.world.phys.BlockHitResult(at.getCenter(),net.minecraft.core.Direction.NORTH,at,false));
        wi$assert(n.getX()==-33.5 && n.getZ()==-8*Island.score(s,n,"room")-2.5,"real lobby button selects actor");
        group.get(11).removeTag("wi.bot");execute.accept(group.get(11),"function wi:hall/late");
        wi$assert(group.get(11).getTags().contains("wi.dm"),"late warden takes control");
        var chief=group.get(11);wi.Rules.tick(chief);
        wi$assert(chief.getMaxHealth()==40&&chief.getEffect(MobEffects.RESISTANCE).getAmplifier()==4&&chief.hasEffect(MobEffects.REGENERATION),"warden enhanced hp resistance and regen");
        var clerk16=group.get(7);wi.Rules.tick(clerk16);
        wi$assert(clerk16.getMaxHealth()==30&&clerk16.hasEffect(MobEffects.REGENERATION)&&wi.Rules.shield(clerk16,n),"staff spawn shield");
        wi.Rules.shield(n,clerk16);
        wi$assert(!wi.Rules.shield(clerk16,n),"active attack ends protection");
        wi$assert(s.getCommands().getDispatcher().getRoot().getChild("witest")!=null,"alpha test command installed");
        execute.accept(n,"witest hunger @s 0");execute.accept(n,"scoreboard players set @s wi.starving 199");
        n.setHealth(1);wi.Rules.tick(n);
        wi$assert(n.getFoodData().getFoodLevel()==0&&n.getHealth()==1,"hunger leaves half a heart");
        n.getFoodData().setFoodLevel(14);n.getFoodData().setSaturation(0);
        n.getFoodData().addExhaustion(5);n.getFoodData().tick(n);
        wi$assert(n.getFoodData().getFoodLevel()==14,"vanilla exhaustion cannot double charge");
        execute.accept(n,"scoreboard players set @s wi.runclock 899");n.setSprinting(true);
        wi.Rules.tick(n);n.setSprinting(false);
        wi$assert(n.getFoodData().getFoodLevel()==13,"sprinting hunger");
        execute.accept(n,"witest heal @s");
        wi$assert(n.getFoodData().getFoodLevel()==20&&n.getHealth()==n.getMaxHealth(),"test restore");
        int[] beds=new int[8];
        for(int seat=1;seat<=12;seat++){
            var q=group.get(seat-1);
            wi$assert(q.getInventory().countItem(Items.WRITTEN_BOOK)==1&&!q.getTags().contains("wi.waiting"),"one guide per seat "+seat);
            if(seat<=7){
                int room=Island.score(s,q,"room");
                wi$assert(room>=1&&room<=7&&++beds[room]<=3&&q.getX()==-33.5&&q.getY()==108&&q.getZ()==-8*room-2.5,"bunk "+seat);
            }
            else wi$assert(q.getTags().contains(seat==12?"wi.dm":"wi.n"+seat),"actor "+seat);
        }
        execute.accept(n,"function wi:hall/start");
        wi$assert(n.getInventory().countItem(Items.WRITTEN_BOOK)==1,"no repeated kickoff");
        var discCook=group.get(10);
        execute.accept(discCook,"function wi:quest/tool");
        wi$assert(discCook.getInventory().countItem(Items.MUSIC_DISC_CAT)==1&&discCook.getInventory().contains(wi.Rice::disc),"discCook receives one reusable record");
        wi$assert(!n.getInventory().contains(wi.Rice::disc),"no player record");
        Set<String> models=new HashSet<>();
        for(var q:group)for(int i=0;i<36;i++){
            var item=q.getInventory().getItem(i);
            if(item.is(Items.CARROT_ON_A_STICK))models.add(String.valueOf(item.get(net.minecraft.core.component.DataComponents.ITEM_MODEL)));
        }
        wi$assert(models.size()==13,"twelve role models plus lens");
        for(var who:List.of(n,group.get(7),group.get(11))){
            var inv=who.getInventory();
            int slot=-1;
            for(int i=0;i<9;i++)if(wi.Powers.bound(inv.getItem(i))){slot=i;break;}
            wi$assert(slot>=0,"bound tool in hotbar");
            inv.setSelectedSlot(slot);
            who.drop(false);who.drop(true);
            wi$assert(wi.Powers.bound(inv.getSelectedItem()),"Q and Ctrl-Q blocked");
            var menu=who.inventoryMenu;
            menu.clicked(36+slot,1,ClickType.THROW,who);
            wi$assert(wi.Powers.bound(inv.getSelectedItem()),"inventory throw blocked");
            menu.clicked(36+slot,0,ClickType.PICKUP,who);
            menu.clicked(-999,0,ClickType.PICKUP,who);
            wi$assert(wi.Powers.bound(menu.getCarried()),"cursor drop blocked");
            menu.clicked(36+slot,0,ClickType.PICKUP,who);
            var chest=net.minecraft.world.inventory.ChestMenu.threeRows(2,inv);
            chest.clicked(54+slot,0,ClickType.QUICK_MOVE,who);
            chest.clicked(0,slot,ClickType.SWAP,who);
            wi$assert(wi.Powers.bound(inv.getSelectedItem())&&!chest.getSlot(0).hasItem(),"chest transfer blocked");
        }
        wi$assert(!wi.Powers.bound(new ItemStack(Items.CARROT_ON_A_STICK)),"vanilla items unaffected");
        int[][] places={{-16,-46},{-3,-59},{-2,-2},{-12,-67},{-14,-46}};
        for(int j=0;j<4;j++){
            var staff=group.get(7+j);
            wi$assert(staff.getX()==places[j][0]+.5&&staff.getZ()==places[j][1]+.5,"staff room "+j);
            choose.accept(staff,301);
            if(j==4)choose.accept(staff,314);
            choose.accept(staff,323);
            wi$assert(n.getInventory().countItem(Items.PAPER)==j+(j==4?2:0),"no premature prize "+j);
            if(j!=3)choose.accept(n,350+j);choose.accept(staff,321);choose.accept(staff,334);
            wi$assert(Island.score(s,n,"task"+j)==0&&Island.score(s,n,"bond"+j)==0,"locked before lead and early bond denied "+j);
            if(j==1){
                var holder=group.get(1);
                openCache.accept(holder,j);
                wi$assert(sysVal.applyAsInt("held54")==2,"first collector reserves archive");
                execute.accept(n,"function wi:duo/pick54");
                wi$assert(sysVal.applyAsInt("held54")==2,"no duplicate pickup");
                execute.accept(holder,"function wi:offline/leave");
                wi$assert(sysVal.applyAsInt("held54")==0,"lost archive returns to its location");
            }
            wi$assert(Island.score(s,n,"find"+j)==0,"no cache before issue "+j);
            int[][] clues={{-15,-36},{15,-45},{16,-25},{-7,-71},{-12,-20}};
            int x=clues[j][0],z=clues[j][1];
            var pack=n.getInventory();
            for(int slot=0;slot<9;slot++)if("wi:lens".equals(String.valueOf(pack.getItem(slot).get(net.minecraft.core.component.DataComponents.ITEM_MODEL))))pack.setSelectedSlot(slot);
            wi$assert(wi.Powers.bound(pack.getSelectedItem()),"bound lens "+j);
            n.teleportTo(x+.5,125,z+2.5);
            n.level().getChunkAt(n.blockPosition());
            execute.accept(n,"fill "+x+" 125 "+z+" "+x+" 127 "+(z+2)+" air");
            execute.accept(n,"setblock "+x+" 126 "+(z+1)+" stone");
            execute.accept(n,"function wi:click");
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==0,"wall blocks inspection "+j);
            execute.accept(n,"setblock "+x+" 126 "+(z+1)+" air");
            if(j==0){
                execute.accept(n,"give @s stone 2304");
                execute.accept(n,"function wi:click");
                wi$assert(Island.score(s,n,"find0")==0,"full inventory retains sparkle");
                execute.accept(n,"clear @s stone");
            }
            execute.accept(n,"function wi:click");execute.accept(n,"function wi:click");
            wi$assert(Island.score(s,n,"hint"+j)==1&&pack.countItem(Items.AMETHYST_SHARD)==0,"public sparkle no evidence "+j);
            if(j<4){
                n.teleportTo(staff.getX(),staff.getY(),staff.getZ());
                choose.accept(staff,324);choose.accept(staff,321);
                wi$assert(Island.score(s,n,"favor"+j)==0&&Island.score(s,n,"task"+j)==0,"no manual favor or lead bypass "+j);
                for(int pass=1;pass<=2;pass++){
                    choose.accept(staff,326);choose.accept(staff,327);
                    wi$assert(Island.score(s,n,"daily"+j)==1,"daily needs report "+j);
                    if(j==0){
                        choose.accept(n,370);
                        wi$assert(Island.score(s,n,"daily0")==1,"no early cleaning");
                        sweep.accept(n,pass);
                    }
                    if(j==1||j==2)fieldTrip.accept(n,j);
                    if(j==3)taste.accept(n);
                    choose.accept(n,370+j);choose.accept(staff,327);choose.accept(staff,327);
                    wi$assert(Island.score(s,n,"favor"+j)==10*pass&&Island.score(s,n,"owed"+j)==0,"daily once "+j);
                    if(pass==1){
                        choose.accept(staff,334);
                        wi$assert(Island.score(s,n,"bond"+j)==0,"one daily insufficient "+j);
                    }
                }
                choose.accept(staff,326);
                wi$assert(Island.score(s,n,"daily"+j)==3,"two daily cap "+j);
                if(j==0){
                    execute.accept(n,"scoreboard players set @s wi.owed0 2");execute.accept(n,"give @s stone 2304");choose.accept(n,355);
                    wi$assert(Island.score(s,n,"owed0")==2,"retain full bag rewards");
                    execute.accept(n,"clear @s stone");
                }
                var food=Items.POTION;
                int foodBefore=pack.countItem(food);
                int savedLuck=Island.score(s,n,"luck");
                execute.accept(n,"scoreboard players set @s wi.luck 0");
                choose.accept(n,346);for(int retry=0;retry<3;retry++)execute.accept(n,"function wi:field/remind");
                wi$assert(pack.countItem(food)==foodBefore+(j==0?2:0)&&Island.score(s,n,"owed"+j)==0,"two ordinary items "+j);
                execute.accept(n,"scoreboard players set @s wi.luck "+savedLuck);
                for(int pass=1;pass<=2;pass++){
                    if(pass==2){
                        choose.accept(staff,334);
                        wi$assert(Island.score(s,n,"bond"+j)==0,"first day second bond blocked "+j);
                        execute.accept(n,"scoreboard players set @s wi.twice"+j+" 1");
                    }
                    choose.accept(staff,334);
                    if(j==0&&pass==2)rabbit.accept(n);
                    if(j==3)forage.accept(n);
                    if((j==1||j==2)&&pass==2)collect.accept(n,j);
                    if(j==1&&pass==1){
                        int selected=pack.getSelectedSlot(),original=selected;
                        for(int k=0;k<36;k++)if(pack.getItem(k).getHoverName().getString().contains("墨水瓶")){
                            original=k;
                            var bottle=pack.getItem(k);pack.setItem(k,pack.getItem(selected));pack.setItem(selected,bottle);break;
                        }
                        n.teleportTo(-1.5,137,-4.5);
                        execute.accept(n,"fill 17 125 -25 17 127 -22 air");
                        execute.accept(n,"setblock -2 138 -4 stone");
                        execute.accept(n,"execute rotated 0 0 run function wi:click");
                        wi$assert(Island.score(s,n,"ink")==0,"ink wall blocks");
                        execute.accept(n,"setblock -2 138 -4 air");
                        execute.accept(n,"execute rotated 0 0 run function wi:click");
                        wi$assert(Island.score(s,n,"ink")==2,"ink reaches photographer");
                        var held=pack.getItem(selected);
                        pack.setItem(selected,pack.getItem(original));pack.setItem(original,held);
                        n.teleportTo(staff.getX(),staff.getY(),staff.getZ());
                    }
                    if(j==2&&pass==1){
                        choose.accept(group.get(8),721);
                        wi$assert(Island.score(s,n,"hearts2")==0,"no reply before food");
                        deliverFood.accept(n);
                        choose.accept(group.get(8),721);
                        wi$assert(Island.score(s,n,"hearts2")==1,"refusal counts");
                        n.teleportTo(staff.getX(),staff.getY(),staff.getZ());
                    }
                    if(j==3){
                        int index=pack.getSelectedSlot(),saved=index;
                        for(int a=0;a<36;a++)if(pack.getItem(a).is(Items.AMETHYST_SHARD)){
                            saved=a;var ingredient=pack.getItem(a);pack.setItem(a,pack.getItem(index));pack.setItem(index,ingredient);break;
                        }
                        wi$assert(wi.Rules.talk(n,staff)&&Island.score(s,n,"pantry")==0,"hand ingredient directly to chef "+pass);
                        if(saved!=index){var reward=pack.getItem(index);pack.setItem(index,pack.getItem(saved));pack.setItem(saved,reward);}
                    }else choose.accept(n,380+j);
                    choose.accept(staff,335);choose.accept(staff,335);
                    wi$assert(Island.score(s,n,"favor"+j)==20+40*pass,"bond credit once "+j);
                    if(pass==1){
                        choose.accept(staff,321);
                        wi$assert(Island.score(s,n,"task"+j)==0,"60 cannot issue "+j);
                    }
                }
                choose.accept(staff,334);
                wi$assert(Island.score(s,n,"bond"+j)==3&&Island.score(s,n,"alert"+j)==2,"two bonds and NPC alert "+j);
                n.teleportTo(x+.5,125,z+2.5);
            }
            choose.accept(n,350+j);choose.accept(n,360+j);
            if(j==2){
                wi$assert(Island.score(s,n,"scarf")==2&&sysVal.applyAsInt("peace")==1,"automatic scarf and truce");
                execute.accept(n,"scoreboard players set #peace wi.sys 0");
                execute.accept(n,"scoreboard players set #war wi.sys 1");
            }
            wi$assert(Island.score(s,n,"task"+j)==0,"player cannot self-issue "+j);
            choose.accept(staff,321);choose.accept(staff,322);
            wi$assert(Island.score(s,n,"task"+j)==1,"reject missing evidence "+j);
            if(j==1||j==2){
                wi$assert(Island.score(s,n,"hunt"+j)==1,"duel offered "+j);
                execute.accept(n,"function wi:duo/win"+j);
                execute.accept(n,"function wi:duo/win"+j);
                wi$assert(Island.score(s,n,"task"+j)==2&&Island.score(s,n,"hunt"+j)==2,"duel paid "+j);
                n.teleportTo(staff.getX(),staff.getY(),staff.getZ());
                choose.accept(n,365+j);choose.accept(n,365+j);
                wi$assert(n.getInventory().countItem(Items.PAPER)==j+1+(j>=3?2:0),"duel reward once "+j);
                continue;
            }
            if(j==3){bake.accept(n);}else{execute.accept(n,"function wi:click");execute.accept(n,"function wi:click");}
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==(j==1||j==3?0:1)&&Island.score(s,n,"find"+j)==1,"single discovery "+j);
            n.teleportTo(40.5,108,-12.5);choose.accept(n,360+j);
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==(j==1||j==3?0:1)&&Island.score(s,n,"find"+j)==1,"remote handover denied "+j);
            n.teleportTo(staff.getX(),staff.getY(),staff.getZ());choose.accept(n,360+j);choose.accept(n,360+j);
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==0&&Island.score(s,n,"find"+j)==2,"handover "+j);
            if(j==0||j==3)wi$assert(Island.score(s,n,"task"+j)==2,"physical handoff auto verified "+j);
            choose.accept(staff,322);choose.accept(staff,323);choose.accept(staff,323);
            if(j<4){
                wi$assert(Island.score(s,n,"task"+j)==2,"student must collect "+j);
                choose.accept(n,365+j);choose.accept(n,365+j);
                wi$assert(n.getInventory().countItem(Items.PAPER)==j+1+(j>=3?2:0)&&Island.score(s,n,"favor"+j)==100,"single prize capped favor "+j);
                continue;
            }
            wi$assert(n.getInventory().countItem(Items.PAPER)==j+1+(j>=3?2:0),"single prize "+j);
            choose.accept(staff,326);choose.accept(staff,327);
            wi$assert(Island.score(s,n,"daily"+j)==1,"need actual daily report "+j);
            choose.accept(n,370+j);choose.accept(staff,327);choose.accept(staff,327);
            choose.accept(staff,334);choose.accept(n,380+j);choose.accept(staff,335);choose.accept(staff,335);
            wi$assert(Island.score(s,n,"daily"+j)==3&&Island.score(s,n,"bond"+j)==3,"daily and relationship "+j);
            choose.accept(staff,324);
            wi$assert(s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi.favor"+j)).value()==4,"private favor "+j);
        }
        wi$assert(Island.score(s,n,"grade")==100,"daily relationship and commission points capped");
        execute.accept(n,"scoreboard players set @s wi.grade 50");
        execute.accept(n,"scoreboard players set #day wi.sys 2");
        var secretary=group.get(7);
        choose.accept(secretary,302);choose.accept(secretary,311);choose.accept(secretary,321);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(group.get(1),s.getScoreboard().getObjective("wi.task1")).value()==0,"staff cannot edit another branch");
        choose.accept(group.get(11),302);choose.accept(group.get(11),311);choose.accept(group.get(11),321);
        wi$assert(Island.score(s,group.get(1),"task1")==0,"day two cannot bypass favor");
        var student2=group.get(1);
        var archivist=group.get(8);
        choose.accept(archivist,302);
        student2.teleportTo(archivist.getX(),archivist.getY(),archivist.getZ());
        int heldSlot=student2.getInventory().getSelectedSlot();
        student2.getInventory().setSelectedSlot(8);
        wi$assert(wi.Rules.talk(student2,archivist),"empty hand opens NPC page");
        student2.getInventory().setSelectedSlot(heldSlot);
        choose.accept(archivist,700);
        wi$assert(Island.score(s,student2,"read14")==0,"second student cannot duplicate story book");
        choose.accept(archivist,700);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#count1"),s.getScoreboard().getObjective("wi.sys")).value()==5,"no duplicate archive credit");
        choose.accept(archivist,326);fieldTrip.accept(student2,1);choose.accept(student2,371);choose.accept(archivist,327);
        execute.accept(student2,"function wi:day");
        wi$assert(Island.score(s,student2,"total1")==1&&Island.score(s,student2,"today1")==0&&Island.score(s,student2,"owed1")==0,"auto gift stays settled after dawn");
        choose.accept(archivist,326);fieldTrip.accept(student2,1);choose.accept(student2,371);choose.accept(archivist,327);
        choose.accept(archivist,334);
        wi$assert(Island.score(s,student2,"bond1")==1&&Island.score(s,student2,"favor1")==20&&Island.score(s,n,"favor1")==100,"cross day bond per player");
        student2.teleportTo(40.5,108,-12.5);choose.accept(student2,356);
        wi$assert(Island.score(s,student2,"owed1")==0,"no duplicate remote gift");
        student2.teleportTo(archivist.getX(),archivist.getY(),archivist.getZ());
        execute.accept(student2,"function wi:duo/contact1");choose.accept(student2,381);choose.accept(archivist,335);
        choose.accept(archivist,334);choose.accept(student2,381);choose.accept(archivist,335);
        wi$assert(Island.score(s,student2,"favor1")==60,"early collection cannot skip second daily pair");
        choose.accept(group.get(11),321);
        wi$assert(Island.score(s,student2,"task1")==0,"chair cannot issue staff commission");
        choose.accept(archivist,321);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(group.get(1),s.getScoreboard().getObjective("wi.task1")).value()==0,"commission not issued twice");
        execute.accept(n,"scoreboard players set #day wi.sys 1");
        for(int[] point:new int[][]{{-32,108,-19},{3,108,-91}}){
            var gate=new net.minecraft.core.BlockPos(point[0],point[1],point[2]);
            n.level().getChunkAt(gate);
            String xyz=gate.getX()+" 108 "+gate.getZ();
            execute.accept(n,"execute positioned "+xyz+" run setblock ~ ~-1 ~ stone");
            execute.accept(n,"setblock "+xyz+" "+(gate.getX()==3?"waxed_oxidized_copper_door":"waxed_exposed_copper_bars"));
            wi$assert(!n.level().getBlockState(gate).isAir(),"closed passage "+xyz);
            execute.accept(n,"scoreboard players reset #bars2 wi.sys");
            execute.accept(n,"function wi:hall/open_rooms");
            if(gate.getX()==3)wi$assert(n.level().getBlockState(gate).is(net.minecraft.world.level.block.Blocks.WAXED_OXIDIZED_COPPER_DOOR),"detention door preserved");
            else wi$assert(n.level().getBlockState(gate).isAir()&&n.level().getBlockState(gate.above()).isAir(),"open passage "+xyz);
        }
        for(int i=0;i<7;i++){
            int x=i%2==0?3:9,z=-67-8*(i/2);
            for(int d=-1;d<=1;d++){
                String loc=x+" 108 "+(z+d);
                execute.accept(n,"execute positioned "+loc+" run setblock ~ ~-1 ~ stone");
                execute.accept(n,"setblock "+loc+" waxed_oxidized_copper_door[half=lower,open=true]");
                execute.accept(n,"setblock "+x+" 109 "+(z+d)+" waxed_oxidized_copper_door[half=upper,open=true]");
            }
        }
        var open=net.minecraft.world.level.block.DoorBlock.OPEN;
        var first=new net.minecraft.core.BlockPos(3,108,-67);
        execute.accept(n,"scoreboard players set @s wi.dead 2");
        execute.accept(n,"function wi:death");
        wi$assert(n.getTags().contains("wi.blocked")&&n.getX()==1.5&&n.getZ()==-66.5,"third death sends to detention");
        wi$assert(!n.level().getBlockState(first).getValue(open),"closed on detention");
        wi$assert(n.level().getEntities(n,n.getBoundingBox().inflate(5),e->e.getTags().contains("wi.lock1")).size()==3,"three click blockers");
        choose.accept(secretary,301);choose.accept(secretary,332);
        wi$assert(n.getTags().contains("wi.blocked"),"secretary cannot release");
        choose.accept(group.get(11),301);choose.accept(group.get(11),332);
        wi$assert(!n.getTags().contains("wi.blocked")&&n.getX()==1.5&&n.level().getBlockState(first).getValue(open),"warden opens door in place");
        wi$assert(n.level().getEntities(n,n.getBoundingBox().inflate(5),e->e.getTags().contains("wi.lock1")).isEmpty(),"click blockers removed");
        for(int i=0;i<7;i++){
            var who=group.get(i);
            execute.accept(who,"function wi:jail");
            wi$assert(who.getX()==(i%2==0?1.5:10.5)&&who.getZ()==-66.5-8*(i/2),"assigned detention "+i);
            var gate=new net.minecraft.core.BlockPos(i%2==0?3:9,108,-67-8*(i/2));
            for(int d=-1;d<=1;d++)wi$assert(!n.level().getBlockState(gate.offset(0,0,d)).getValue(open),"lock panel "+i+" "+d);
            execute.accept(who,"function wi:day");
            wi$assert(!who.getTags().contains("wi.blocked")&&who.getX()==(i%2==0?1.5:10.5)&&n.level().getBlockState(gate).getValue(open)&&n.level().getBlockState(gate.above()).getValue(open),"day release "+i);
        }
        var dm=group.get(11);
        java.util.function.IntConsumer control=op->choose.accept(dm,op);
        java.util.function.ToIntFunction<String> global=name->s.getScoreboard().getPlayerScoreInfo(
            net.minecraft.world.scores.ScoreHolder.forNameOnly("#"+name),s.getScoreboard().getObjective("wi.sys")).value();
        java.util.function.ToIntFunction<String> personal=name->s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi."+name)).value();
        wi$assert(global.applyAsInt("remain")==1800&&personal.applyAsInt("grade")==50,"chair defaults");
        choose.accept(secretary,418);choose.accept(n,418);
        wi$assert(personal.applyAsInt("grade")==50,"only chair can grade");
        control.accept(301);control.accept(410);control.accept(418);
        wi$assert(personal.applyAsInt("grade")==50,"reason dialog defers scoring");
        execute.accept(dm,"wi_reason 1 5 ~协助同伴");
        execute.accept(dm,"wi_reason 1 -1 误判修正");
        control.accept(408);
        wi$assert(personal.applyAsInt("grade")==50&&personal.applyAsInt("gfree")==0,"no manual points before final");
        var review=s.getCommandStorage().get(net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","review"));
        control.accept(310);control.accept(311);control.accept(313);
        execute.accept(secretary,"wi_task 1 禁止");
        execute.accept(n,"wi_task 1 越权");
        execute.accept(dm,"wi_task 1 观察中庭 /trigger wi");
        execute.accept(dm,"wi_task 1 汇报结果");
        control.accept(312);choose.accept(n,344);
        wi$assert(dm.removeTag("wi.readJobs")&&n.removeTag("wi.readJobs"),"journal and chair job lookup");
        wi$assert(wi.Powers.jobs(dm,0,null,0,false)==1&&wi.Powers.jobs(n,0,null,0,false)==1,"both can read assigned jobs");
        review=s.getCommandStorage().get(net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","review"));
        var jobs=review.getCompoundOrEmpty("jobs").getListOrEmpty("s1");
        wi$assert(jobs.size()==2&&jobs.getCompoundOrEmpty(0).getStringOr("goal","").equals("观察中庭 /trigger wi"),"private literal jobs");
        int jobId=jobs.getCompoundOrEmpty(0).getIntOr("id",0);
        execute.accept(n,"wi_done 1 "+jobId+" true");
        execute.accept(dm,"wi_done 2 "+jobId+" true");
        wi$assert(!jobs.getCompoundOrEmpty(0).getBooleanOr("done",true),"only chair and matching seat");
        execute.accept(dm,"wi_done 1 "+jobId+" true");
        wi$assert(jobs.getCompoundOrEmpty(0).getBooleanOr("done",false)&&!jobs.getCompoundOrEmpty(1).getBooleanOr("done",true)&&personal.applyAsInt("grade")==50,"manual completion alone");
        execute.accept(dm,"wi_done 1 "+jobId+" false");
        wi$assert(!jobs.getCompoundOrEmpty(0).getBooleanOr("done",true),"chair reopens");
        execute.accept(dm,"wi_task 2 第三项");
        execute.accept(dm,"wi_task 3 第四项");
        wi$assert(review.getIntOr("lastJob",0)==jobId+2,"three tasks shared across seats");
        execute.accept(n,"wi_mark 1 "+jobId+" 5");
        execute.accept(dm,"wi_mark 2 "+jobId+" 5");
        wi$assert(personal.applyAsInt("grade")==50&&wi.Powers.mark(dm,1,jobId,6)==0,"job target and limits");
        execute.accept(dm,"wi_mark 1 "+jobId+" 5");execute.accept(dm,"wi_mark 1 "+jobId+" 5");
        execute.accept(dm,"wi_done 1 "+jobId+" false");
        wi$assert(personal.applyAsInt("grade")==55&&jobs.getCompoundOrEmpty(0).getBooleanOr("done",false),"exactly once, no reopen");
        execute.accept(dm,"wi_mark 1 "+(jobId+1)+" -5");
        wi$assert(personal.applyAsInt("grade")==50&&review.getListOrEmpty("history").size()==2&&review.getListOrEmpty("seat1").size()==2&&review.getListOrEmpty("day1").size()==2,"task log and minus five");
        for(int j=0;j<4;j++){
            execute.accept(n,"scoreboard players set @s wi.daily"+j+" 1");
            choose.accept(n,804+j);choose.accept(n,816+j);choose.accept(n,816+j);
            wi$assert(personal.applyAsInt("daily"+j)==0&&personal.applyAsInt("grade")==49-j,"confirmed cancellation once "+j);
        }
        execute.accept(n,"scoreboard players set @s wi.grade 50");
        control.accept(414);control.accept(414);
        wi$assert(personal.applyAsInt("wanted")==1&&personal.applyAsInt("grade")==40,"wanted once per day");
        execute.accept(dm,"function wi:round/refresh");
        wi$assert(n.getTeam()!=null&&n.getTeam().getName().equals("wi_red")&&n.hasEffect(MobEffects.GLOWING),"wanted red outline");
        execute.accept(n,"wi_dot 16711680");
        control.accept(415);wi$assert(personal.applyAsInt("wanted")==0,"clear wanted");
        execute.accept(dm,"function wi:round/refresh");
        wi$assert(n.getTeam()==null,"unwanted team cleared");
        control.accept(414);
        execute.accept(dm,"function wi:warden/night");
        execute.accept(dm,"function wi:hall/open_rooms");
        wi$assert(global.applyAsInt("huntNight")==1&&global.applyAsInt("phase")==2,"wanted suspends curfew");
        execute.accept(dm,"function wi:warden/dawn");
        wi$assert(global.applyAsInt("phase")==2,"cannot bypass hunt");
        control.accept(415);execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("huntNight")==0&&global.applyAsInt("remain")==120,"cancel resumes curfew");
        execute.accept(dm,"scoreboard players set #phase wi.sys 1");
        execute.accept(dm,"scoreboard players set #remain wi.sys 1800");
        control.accept(430);wi.Powers.tick(dm);wi$assert(dm.getAbilities().mayfly,"chair flight");
        control.accept(431);wi.Powers.tick(dm);wi$assert(!dm.getAbilities().mayfly,"chair lands");
        control.accept(434);wi$assert(dm.isSpectator(),"chair watches");
        control.accept(401);
        for(int seat=1;seat<=7;seat++){
            control.accept(300+seat);
            wi$assert(s.getScoreboard().getPlayerScoreInfo(dm,s.getScoreboard().getObjective("wi.targetq")).value()==seat,"spectator desk "+seat);
            control.accept(328);
        }
        control.accept(301);control.accept(312);wi$assert(dm.removeTag("wi.readJobs"),"spectator jobs");
        control.accept(435);wi$assert(!dm.isSpectator()&&dm.getX()==-8.5,"chair returns");
        control.accept(421);execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("remain")==1800,"pause clock");
        control.accept(423);execute.accept(dm,"function wi:warden/tick");control.accept(424);
        wi$assert(global.applyAsInt("remain")==2098,"double clock and extend");
        control.accept(907);
        wi$assert(global.applyAsInt("festival")==4&&global.applyAsInt("news")==60,"manual clock distortion");
        execute.accept(dm,"function wi:warden/tick");
        int elapsed=2098-global.applyAsInt("remain");
        wi$assert(elapsed>=0&&elapsed<=4&&elapsed%2==0&&global.applyAsInt("rate")==2,"distortion honors chair rate");
        control.accept(906);
        wi$assert(global.applyAsInt("festival")==0,"clock restored");
        // Roll call on days one and two, then a single mandatory final meeting.
        // dawn only from the rest timer, ending room after the final review.
        control.accept(426);control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==1&&global.applyAsInt("announced")==0,"meetings need night");
        int bunk=personal.applyAsInt("room");
        double bedZ=-8*bunk-2.5;
        n.teleportTo(-29.5,108,bedZ);
        student2.teleportTo(-29.5,108,bedZ);
        var barsPos=new net.minecraft.core.BlockPos(-32,108,-8*bunk-3);
        n.level().getChunkAt(barsPos);
        control.accept(425);control.accept(455);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("remain")==120&&n.getX()==-29.5,"120 seconds to walk home");
        control.accept(403);control.accept(426);control.accept(428);control.accept(458);control.accept(420);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("announced")==0,"no first night meeting");
        n.teleportTo(-33.5,108,bedZ+(bunk==1?-8:8));
        execute.accept(dm,"function wi:warden/tick");
        wi$assert(personal.applyAsInt("checked")!=1,"wrong room rejected");
        n.teleportTo(-33.5,108,bedZ);
        execute.accept(dm,"function wi:warden/scan");
        wi$assert(personal.applyAsInt("checked")!=1,"early visit does not check in");
        n.teleportTo(-29.5,108,bedZ);
        for(int j=0;j<118;j++)execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("remain")==1&&global.applyAsInt("sealed")==0&&personal.applyAsInt("checked")!=1&&n.getX()==-29.5,"leaving before lights out invalidates attendance");
        execute.accept(dm,"function wi:warden/tick");
        execute.accept(dm,"function wi:hall/open_rooms");
        wi$assert(global.applyAsInt("sealed")==1&&global.applyAsInt("remain")==60&&n.getX()==-33.5&&!n.level().getBlockState(barsPos).isAir(),"door remains locked "+bunk+" "+global.applyAsInt("sealed")+" "+global.applyAsInt("remain")+" "+n.getX()+" "+n.level().getBlockState(barsPos));
        for(int i=1;i<=7;i++)wi$assert(!n.level().getBlockState(new net.minecraft.core.BlockPos(-32,108,-8*i-3)).isAir(),"closed room "+i);
        wi$assert(student2.getX()==-33.5&&Island.score(s,student2,"checked")!=1,"late student returned separately");
        control.accept(421);control.accept(423);control.accept(424);
        n.teleportTo(-29.5,108,bedZ);
        for(int j=0;j<59;j++)execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("remain")==1&&global.applyAsInt("day")==1&&n.getX()==-33.5,"locked for full minute");
        execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("sealed")==0&&n.level().getBlockState(barsPos).isAir(),"doors open at dawn");
        for(int i=1;i<=7;i++)wi$assert(n.level().getBlockState(new net.minecraft.core.BlockPos(-32,108,-8*i-3)).isAir(),"reopened room "+i);
        wi$assert(global.applyAsInt("day")==2&&global.applyAsInt("phase")==1&&global.applyAsInt("remain")==1500,"dawn after rest");
        execute.accept(dm,"wi_task 1 第二天任务");
        wi$assert(review.getIntOr("lastJob",0)==jobId+3&&personal.applyAsInt("grade")==personal.applyAsInt("gday"),"daily job quota and baseline reset");
        int baseDay2=personal.applyAsInt("grade");
        for(String kind:List.of("jail","late")){
            execute.accept(n,"function wi:grade/"+kind);execute.accept(n,"function wi:grade/"+kind);
        }
        wi$assert(personal.applyAsInt("grade")==baseDay2-10,"discipline once per type per day");
        wi$assert(personal.applyAsInt("today0")==0&&personal.applyAsInt("total0")==2&&personal.applyAsInt("hearts0")==2&&personal.applyAsInt("favor0")==100,"day counters persist");
        wi$assert(personal.applyAsInt("daily0")==0&&personal.applyAsInt("bond0")==3&&personal.applyAsInt("task0")==3,"only daily refreshes");
        n.teleportTo(-29.5,108,bedZ);
        control.accept(439);control.accept(438);control.accept(426);control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("remain")==120&&global.applyAsInt("announced")==0&&personal.applyAsInt("checked")!=2,"second night needs new attendance and blocks meetings");
        for(int j=0;j<119;j++)execute.accept(dm,"function wi:warden/tick");
        n.teleportTo(-33.5,108,bedZ);
        execute.accept(dm,"function wi:warden/tick");
        wi$assert(personal.applyAsInt("checked")==2&&global.applyAsInt("sealed")==1,"last second check in");
        for(int j=0;j<60;j++)execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("day")==3&&global.applyAsInt("phase")==1&&global.applyAsInt("remain")==1200,"third day");
        control.accept(425);control.accept(455);
        control.accept(426);
        wi$assert(global.applyAsInt("announced")==1&&global.applyAsInt("notice")==120&&global.applyAsInt("pause")==1,"announcement starts two minutes");
        for(int j=0;j<119;j++)execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("notice")==1&&global.applyAsInt("announced")==1&&global.applyAsInt("remain")==300,"notice still counting without spending phase time");
        control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==2,"cannot start before two minutes");
        execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("notice")==0&&global.applyAsInt("announced")==2,"notice fulfilled");
        control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==3&&global.applyAsInt("pause")==1,"meeting starts after notice");
        wi$assert(Math.hypot(n.getX()-dm.getX(),n.getZ()-dm.getZ())<8,"all players teleported to chair");
        control.accept(451);
        wi$assert(personal.applyAsInt("ruling")==0,"retired control leaves ruling unchanged");
        control.accept(452);
        wi$assert(personal.applyAsInt("ruling")==0,"direct fail disabled");
        control.accept(450);
        wi$assert(personal.applyAsInt("ruling")==0,"direct pass disabled");
        wi$assert(global.applyAsInt("phase")==3,"final meeting starts");
        wi$assert(wi.Powers.mark(dm,1,jobId+3,5)==0,"meeting locks daily awards");
        execute.accept(dm,"wi_reason 1 11 越权");
        execute.accept(dm,"wi_reason 1 -1 越权");
        execute.accept(secretary,"wi_reason 1 5 越权");
        wi$assert(personal.applyAsInt("gfree")==0,"only final zero to ten");
        execute.accept(dm,"wi_reason 1 6 ~魔女化杀人");
        execute.accept(dm,"wi_reason 1 10");
        wi$assert(personal.applyAsInt("gfree")==11&&!review.getListOrEmpty("history").toString().contains("魔女化"),"overwrite private reason");
        control.accept(427);control.accept(457);
        wi$assert(global.applyAsInt("phase")==3,"cannot seal without comment");
        var verdictKey=net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","review");
        execute.accept(n,"wi_epilogue 越权");
        wi$assert(!s.getCommandStorage().get(verdictKey).contains("epilogue"),"chair only epilogue");
        control.accept(429);
        execute.accept(dm,"wi_epilogue 阿 基");
        execute.accept(dm,"wi_epilogue ＡＪ");
        execute.accept(dm,"wi_epilogue 时间回溯");
        wi$assert(!s.getCommandStorage().get(verdictKey).contains("epilogue"),"spoiler names and power rejected");
        execute.accept(dm,"wi_epilogue 初稿");
        wi$assert(s.getCommandStorage().get(verdictKey).contains("epilogue"),"chair drafts");
        control.accept(444);
        wi$assert(!s.getCommandStorage().get(verdictKey).contains("epilogue"),"withdraw epilogue");
        execute.accept(dm,"wi_epilogue 再写");
        execute.accept(dm,"wi_epilogue 岛上 第四天 @a");
        execute.accept(dm,"wi_epilogue "+"a".repeat(181));
        control.accept(427);control.accept(457);
        wi$assert(global.applyAsInt("phase")==3,"cannot seal without marks");
        for(int i=2;i<=7;i++)execute.accept(dm,"wi_reason "+i+" 0");
        control.accept(427);control.accept(457);
        execute.accept(dm,"wi_epilogue 逾期");
        wi$assert(s.getCommandStorage().get(verdictKey).getStringOr("epilogue","").equals("岛上 第四天 @a"),"revision and sealed text");
        wi$assert(global.applyAsInt("phase")==4&&global.applyAsInt("day")==3,"final review ends in ending room");
        wi$assert(Math.abs(n.getX()+594.5)<.1&&Math.abs(n.getZ()-175.5)<.1&&Math.abs(dm.getX()+588.5)<.1,"ending gathers everyone");
        wi$assert(global.applyAsInt("ending")==0,"ending not yet announced");
        wi$assert(personal.applyAsInt("story")==0&&Island.score(s,group.get(1),"story")==0,"no NPC epilogues");
        wi$assert(personal.applyAsInt("personal")==6,"release does not clear jail record");
        control.accept(475);wi$assert(global.applyAsInt("ending")==0,"cannot bypass graduation checks");
        control.accept(600);control.accept(607);control.accept(608);execute.accept(dm,"function wi:final/autoplay");
        wi$assert(global.applyAsInt("ending")==3,"automatic fallback signed");
        control.accept(470);

        wi$assert(global.applyAsInt("ending")==3&&personal.applyAsInt("informed")==1,"ending locked and delivered");
        execute.accept(dm,"scoreboard players set #credits wi.sys 1");execute.accept(dm,"function wi:replay/count");
        wi$assert(!s.getCommandStorage().get(verdictKey).contains("published"),"no premature verdict");
        execute.accept(dm,"scoreboard players set #loopwait wi.sys 1");execute.accept(dm,"function wi:final/echo");
        execute.accept(dm,"scoreboard players set #credits wi.sys 1");execute.accept(dm,"function wi:replay/count");
        wi$assert(global.applyAsInt("credits")==140&&s.getCommandStorage().get(verdictKey).getStringOr("published","").equals("岛上 第四天 @a"),"separate verdict after loop");
        execute.accept(n,"function wi:final/read");
        execute.accept(dm,"scoreboard players set #credits wi.sys 1");execute.accept(dm,"function wi:replay/count");
        wi$assert(global.applyAsInt("credits")==0,"verdict only once");
        execute.accept(dm,"function wi:final/reset");
        wi$assert(!s.getCommandStorage().get(verdictKey).contains("epilogue")&&!s.getCommandStorage().get(verdictKey).contains("published"),"clean slate");
        execute.accept(dm,"scoreboard players set #credits wi.sys 1");execute.accept(dm,"function wi:replay/count");
        wi$assert(global.applyAsInt("credits")==0&&!s.getCommandStorage().get(verdictKey).contains("published"),"optional verdict skipped");
        int frozenGrade=personal.applyAsInt("grade");
        execute.accept(dm,"wi_reason 1 -12 封存后改分");
        execute.accept(dm,"wi_done 1 "+jobId+" true");
        wi$assert(personal.applyAsInt("grade")==frozenGrade&&jobs.getCompoundOrEmpty(0).getBooleanOr("done",false),"frozen review protects jobs and grades");
        // Fresh final-review fixtures within the isolated QA world.
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        for(int i=0;i<7;i++){
            var student=group.get(i);
            student.removeTag("wi.out");student.setGameMode(GameType.ADVENTURE);
            for(String key:List.of("changed","jailed","dead","witch","ruling"))execute.accept(student,"scoreboard players set @s wi."+key+" 0");
            execute.accept(student,"scoreboard players set @s wi.grade 60");
            execute.accept(student,"scoreboard players set @s wi.rot 799");
            execute.accept(student,"function wi:final/assess");
            wi$assert(Island.score(s,student,"personal")==1,"79.9 passes "+i);
        }
        execute.accept(dm,"scoreboard players set #phase wi.sys 3");
        for(int x:new int[]{59,60,79,80,89,90}){
            for(String k:List.of("gfinal","dead","changed","jailed","witch","rot"))execute.accept(n,"scoreboard players set @s wi."+k+" 0");
            execute.accept(n,"scoreboard players set @s wi.gfree 11");
            execute.accept(n,"scoreboard players set @s wi.death 0");execute.accept(n,"scoreboard players set @s wi.gkill 0");
            execute.accept(n,"scoreboard players set @s wi.grade "+(x-15));
            execute.accept(n,"function wi:grade/settle");execute.accept(n,"function wi:grade/settle");
            wi$assert(personal.applyAsInt("grade")==x+(x>=60&&x<90?10:0),"final boundary "+x+" actual "+personal.applyAsInt("grade"));
        }
        execute.accept(dm,"scoreboard players set #phase wi.sys 4");
        execute.accept(n,"scoreboard players set @s wi.grade 59");execute.accept(n,"function wi:final/assess");
        wi$assert(personal.applyAsInt("personal")==2,"59 without ruling");
        execute.accept(n,"scoreboard players set @s wi.ruling 1");execute.accept(n,"function wi:final/assess");
        wi$assert(personal.applyAsInt("personal")==2,"chair cannot pass 59");
        execute.accept(n,"scoreboard players set @s wi.grade 90");execute.accept(n,"scoreboard players set @s wi.ruling 3");execute.accept(n,"function wi:final/assess");
        wi$assert(personal.applyAsInt("personal")==9,"chair cannot fail 90");
        execute.accept(n,"scoreboard players set @s wi.ruling 0");execute.accept(n,"function wi:final/assess");
        wi$assert(personal.applyAsInt("personal")==9,"90 without ruling");
        execute.accept(n,"scoreboard players set @s wi.grade 60");
        execute.accept(n,"scoreboard players set @s wi.rot 800");execute.accept(n,"function wi:final/assess");
        wi$assert(personal.applyAsInt("personal")==7,"80 percent excluded");
        execute.accept(n,"scoreboard players set @s wi.rot 799");execute.accept(n,"function wi:final/assess");
        wi$assert(global.applyAsInt("baked")==1,"formal cake claimed");
        execute.accept(n,"scoreboard players set @s wi.personal 2");
        for(int id:new int[]{0,1,3,4,7}){
            control.accept(460+id);control.accept(470+id);
            wi$assert(global.applyAsInt("ending")==0,"obsolete button disabled "+id);
        }
        execute.accept(n,"function wi:final/assess");
        execute.accept(dm,"scoreboard players set #baked wi.sys 0");
        execute.accept(dm,"function wi:final/audit");
        wi$assert(global.applyAsInt("ending")==0&&global.applyAsInt("eligible")==0,"souvenir and DM cannot bypass cake");
        execute.accept(dm,"function wi:final/autoplay");
        wi$assert(global.applyAsInt("ending")==3&&global.applyAsInt("loop")==1,"no cake loops");
        execute.accept(dm,"scoreboard players set #loopwait wi.sys 1");execute.accept(dm,"function wi:final/echo");
        wi$assert(global.applyAsInt("phase")==4&&global.applyAsInt("loopwait")==0,"loop preserves review");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        execute.accept(dm,"scoreboard players set #loop wi.sys 0");
        execute.accept(dm,"clear @a paper[custom_data~{wi_honey:1b}]");
        execute.accept(dm,"function wi:kitchen/bake");
        wi$assert(global.applyAsInt("feast")==0,"missing honey yields ordinary cake");
        control.accept(476);
        wi$assert(global.applyAsInt("ending")==0,"old perfect ending button disabled");
        execute.accept(dm,"function wi:final/autoplay");
        wi$assert(global.applyAsInt("ending")==6,"graduation after seven passes and signed facts");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        execute.accept(dm,"scoreboard players set #phase wi.sys 1");
        group.get(10).teleportTo(-6.5,125,-66.5);n.teleportTo(-11.5,125,-66.5);
        for(int id:new int[]{1,2,3})execute.accept(group.get(id-1),"item replace entity @s weapon.offhand with paper[custom_data={wi_reward:"+id+"}]");
        execute.accept(group.get(3),"item replace entity @s weapon.offhand with paper[custom_data={wi_honey:1b}]");
        choose.accept(n,780);
        wi$assert(global.applyAsInt("feast")==0,"no retroactive deposit");
        execute.accept(dm,"scoreboard players set #baked wi.sys 0");
        execute.accept(dm,"function wi:kitchen/bake");
        for(int id=0;id<4;id++)wi$assert(group.get(id).getOffhandItem().is(Items.PAPER),"retained ingredient "+id);
        wi$assert(global.applyAsInt("batch")==4&&global.applyAsInt("feast")==1,"four ingredients once upgrade");
        execute.accept(dm,"scoreboard players set #phase wi.sys 4");
        for(int idx=0;idx<4;idx++){
            execute.accept(dm,"scoreboard players set #dailyline"+idx+" wi.sys 1");
            execute.accept(dm,"scoreboard players set #line"+idx+" wi.sys 1");
            execute.accept(dm,"scoreboard players operation #quest"+idx+" wi.sys = #round wi.sys");
        }
        for(int i=0;i<7;i++){
            for(String k:List.of("changed","witch","dead"))execute.accept(group.get(i),"scoreboard players set @s wi."+k+" 0");
            execute.accept(group.get(i),"scoreboard players set @s wi.grade "+(i==6?89:90));
            execute.accept(group.get(i),"scoreboard players set @s wi.ruling 1");
            execute.accept(group.get(i),"function wi:final/assess");
        }
        execute.accept(group.get(6),"function wi:offline/leave");
        group.get(6).removeTag("wi.player");
        execute.accept(dm,"function wi:final/audit");
        group.get(6).addTag("wi.player");
        execute.accept(group.get(6),"function wi:offline/back");
        wi$assert(global.applyAsInt("ending")==0&&global.applyAsInt("recommended")==6,"89 with chair pass still ordinary");
        execute.accept(group.get(6),"scoreboard players set @s wi.grade 90");
        execute.accept(group.get(6),"function wi:final/assess");
        execute.accept(group.get(6),"function wi:offline/leave");
        group.get(6).removeTag("wi.player");
        execute.accept(dm,"function wi:final/autoplay");
        group.get(6).addTag("wi.player");
        execute.accept(group.get(6),"function wi:offline/back");
        wi$assert(global.applyAsInt("ending")==7,"perfect ending");
        for(String stat:List.of("changed","witch","dead")){
            execute.accept(n,"scoreboard players set @s wi."+stat+" 1");
            execute.accept(dm,"function wi:final/audit");
            wi$assert(global.applyAsInt("eligible")==0,"graduation barred by "+stat);
            execute.accept(n,"scoreboard players set @s wi."+stat+" 0");
        }
        String flowers="open_eyeblossom[custom_name=\"任务道具——ajwl的记忆之花\"]";
        execute.accept(n,"give @s "+flowers+" 5");
        execute.accept(student2,"give @s "+flowers+" 3");
        execute.accept(n,"function wi:aj/scan");
        wi$assert(global.applyAsInt("aj")==1&&global.applyAsInt("petals")==8,"eight split flowers awaken only");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        execute.accept(dm,"function wi:final/autoplay");
        wi$assert(global.applyAsInt("ending")==10&&global.applyAsInt("loop")==0,"partial memory leaves with class");
        execute.accept(student2,"give @s "+flowers);
        execute.accept(dm,"function wi:aj/scan");
        wi$assert(global.applyAsInt("aj")==2&&global.applyAsInt("petals")==9,"split nine restore memory");
        execute.accept(dm,"function wi:aj/reset");
        execute.accept(student2,"clear @s open_eyeblossom");
        execute.accept(n,"clear @s open_eyeblossom");
        execute.accept(n,"function wi:aj/scan");
        wi$assert(global.applyAsInt("aj")==0,"returned flowers");
        execute.accept(n,"give @s "+flowers+" 9");
        execute.accept(dm,"scoreboard players set #phase wi.sys 1");
        execute.accept(n,"function wi:aj/scan");
        wi$assert(global.applyAsInt("aj")==2,"memory restored by single holder");
        execute.accept(n,"clear @s open_eyeblossom");
        execute.accept(n,"function wi:aj/scan");
        wi$assert(global.applyAsInt("aj")==2&&global.applyAsInt("petals")==0,"disguise persists after putting flowers back");
        // Independent alternate-ending fixture after the completed AJ commission.
        execute.accept(n,"scoreboard players set #quest0 wi.sys 0");execute.accept(n,"function wi:missions/free_task0");
        execute.accept(n,"scoreboard players set #pause wi.sys 0");
        wi$assert(global.applyAsInt("bloom")==1,"disguise cannot unlock ordinary route");
        execute.accept(dm,"function wi:aj/reset");
        wi$assert(global.applyAsInt("bloom")==0,"new round resets flower route");
        var unsuspecting=group.get(2);
        group.get(7).teleportTo(-15.5,125,-45.5);
        unsuspecting.teleportTo(-15.5,125,-45.5);
        choose.accept(group.get(7),303);
        for(int pass=1;pass<=2;pass++){
            choose.accept(group.get(7),326);
            sweep.accept(unsuspecting,pass);
            choose.accept(unsuspecting,370);choose.accept(group.get(7),327);
        }
        for(int pass=1;pass<=2;pass++){
            if(pass==2)execute.accept(unsuspecting,"scoreboard players set @s wi.twice0 1");
            choose.accept(group.get(7),334);
            wi$assert(Island.score(s,unsuspecting,"raid")==0,"ordinary AJ offers ordinary bond "+pass);
            if(pass==2)rabbit.accept(unsuspecting);
            choose.accept(unsuspecting,380);choose.accept(group.get(7),335);
        }
        choose.accept(group.get(7),321);
        wi$assert(Island.score(s,unsuspecting,"task0")==1&&Island.score(s,unsuspecting,"risk")==0,"ordinary AJ offers old pact");
        unsuspecting.teleportTo(-14.5,125,-35.5);
        execute.accept(unsuspecting,"function wi:field/use");
        unsuspecting.teleportTo(-15.5,125,-45.5);
        choose.accept(unsuspecting,360);choose.accept(group.get(7),322);choose.accept(unsuspecting,365);
        wi$assert(Island.score(s,unsuspecting,"task0")==3,"ordinary AJ grants ordinary prize");
        execute.accept(n,"scoreboard players set @s wi.task0 0");execute.accept(n,"function wi:quest/issue0");
        wi$assert(Island.score(s,n,"task0")==0&&global.applyAsInt("quest0")==global.applyAsInt("round"),"same NPC commission once per round");
        execute.accept(n,"scoreboard players set @s wi.task0 3");
        execute.accept(n,"give @s "+flowers+" 9");
        execute.accept(dm,"function wi:aj/scan");
        execute.accept(dm,"scoreboard players set #phase wi.sys 4");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        for(String flag:List.of("ajDead","lostNpc8")){
            execute.accept(dm,"scoreboard players set #"+flag+" wi.sys 1");
            execute.accept(dm,"function wi:final/autoplay");
            wi$assert(global.applyAsInt("reveal")==0&&(global.applyAsInt("ending")==6||global.applyAsInt("ending")==7),"disguise blocked by "+flag);
            execute.accept(dm,"scoreboard players set #"+flag+" wi.sys 0");
            execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        }
        execute.accept(dm,"function wi:final/autoplay");
        wi$assert(global.applyAsInt("aj")==2&&global.applyAsInt("reveal")==65&&global.applyAsInt("ending")==0,"graduation fakeout");
        execute.accept(n,"clear @s open_eyeblossom");
        for(int t=0;t<65;t++)execute.accept(dm,"function wi:aj/countdown");
        wi$assert(global.applyAsInt("ending")==9,"worst ending committed");
        control.accept(472);choose.accept(n,389);
        wi$assert(global.applyAsInt("ending")==9,"replay does not replace twist");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        execute.accept(dm,"function wi:final/autoplay");
        wi$assert(global.applyAsInt("reveal")==65,"standard graduation also flips");
        execute.accept(dm,"function wi:aj/reset");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        // Use real deaths and player replacements, not just a simulated deathCount.
        execute.accept(dm,"scoreboard players set #phase wi.sys 1");
        execute.accept(dm,"scoreboard players set #closed wi.sys 0");
        execute.accept(dm,"scoreboard players set @a wi.arrivedEnd 0");
        java.util.function.IntFunction<ServerPlayer> reviveAt=index->{
            var old=group.get(index);
            wi$assert(!old.isAlive(),"death accepted "+index);
            var fresh=s.getPlayerList().respawn(old,false,Entity.RemovalReason.KILLED);
            fresh.connection.player=fresh;fresh.connection.resetPosition();
            fresh.connection.handleAcceptPlayerLoad(new net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket());
            group.set(index,fresh);
            execute.accept(fresh,"function wi:tick");
            return fresh;
        };
        // Independent alternate-ending fixture after the completed AJ commission.
        execute.accept(n,"scoreboard players set #quest0 wi.sys 0");execute.accept(n,"function wi:missions/free_task0");
        var agent=group.get(5);
        agent.teleportTo(-3.5,125,-69);
        agent.level().getChunkAt(agent.blockPosition());
        execute.accept(agent,"clear @s iron_sword");
        execute.accept(agent,"function wi:aj/table");
        var table=agent.level().getEntitiesOfClass(net.minecraft.world.entity.Interaction.class,agent.getBoundingBox().inflate(5)).getFirst();
        for(int use=0;use<2;use++)net.minecraft.advancements.CriteriaTriggers.PLAYER_INTERACTED_WITH_ENTITY.trigger(agent,ItemStack.EMPTY,table);
        wi$assert(agent.getInventory().countItem(Items.MUSHROOM_STEW)==1,"one bowl limit");
        agent.getFoodData().setFoodLevel(8);
        for(int k=0;k<36;k++){
            var bowl=agent.getInventory().getItem(k);
            if(bowl.is(Items.MUSHROOM_STEW))bowl.finishUsingItem(agent.level(),agent);
        }
        wi$assert(agent.getFoodData().getFoodLevel()==12,"porridge restores exactly four");
        net.minecraft.advancements.CriteriaTriggers.PLAYER_INTERACTED_WITH_ENTITY.trigger(agent,ItemStack.EMPTY,table);
        wi$assert(agent.getInventory().countItem(Items.MUSHROOM_STEW)==1,"second bowl after eating");
        execute.accept(agent,"clear @s open_eyeblossom");
        var aj=group.get(7);
        aj.teleportTo(-15.5,125,-45.5);
        agent.teleportTo(-15.5,125,-45.5);
        choose.accept(aj,306);
        for(int pass=1;pass<=2;pass++){
            choose.accept(aj,326);
            agent.teleportTo(pass==1?-2.5:-1.5,137,pass==1?-58.5:-1.5);
            for(int tick=0;tick<1200;tick++)execute.accept(agent,"function wi:aj/clean");
            agent.teleportTo(-15.5,125,-45.5);
            choose.accept(agent,370);choose.accept(aj,327);
        }
        wi$assert(Island.score(s,agent,"favor0")==20,"full 2400 cleaning ticks");
        execute.accept(agent,"scoreboard players set #day wi.sys 1");
        choose.accept(aj,337);
        wi$assert(Island.score(s,agent,"thorn")==0,"no special route before pickup");
        choose.accept(aj,334);
        wi$assert(Island.score(s,agent,"bond0")==1,"ordinary before pickup");
        execute.accept(agent,"give @s "+flowers);
        agent.inventoryMenu.broadcastChanges();
        wi$assert(global.applyAsInt("bloom")==1,"pickup before periodic scan");
        execute.accept(agent,"function wi:aj/scan");
        execute.accept(agent,"scoreboard players set #tick wi.sys 0");
        execute.accept(agent,"function wi:aj/tick");
        wi$assert(Island.score(s,agent,"bond0")==1,"pickup retains active ordinary bond");
        execute.accept(agent,"clear @s open_eyeblossom");
        execute.accept(agent,"function wi:aj/scan");
        choose.accept(agent,380);choose.accept(aj,335);
        wi$assert(Island.score(s,agent,"hearts0")==1&&global.applyAsInt("bloom")==1,"finish previous then branch");
        for(int part=1;part<=3;part++){
            if(part==2){
                execute.accept(agent,"scoreboard players set @s wi.twice0 0");
                choose.accept(aj,321);
                choose.accept(aj,337);
                wi$assert(Island.score(s,agent,"thorn")==1&&Island.score(s,agent,"risk")==0,"cannot skip bond");
                execute.accept(agent,"scoreboard players set #day wi.sys 2");
                execute.accept(agent,"scoreboard players set @s wi.twice0 1");
            }
            if(part==3){
                execute.accept(agent,"scoreboard players set @s wi.total0 0");
                execute.accept(agent,"scoreboard players set @s wi.twice0 0");
                execute.accept(agent,"give @s cobblestone 2304");
                wi$assert(agent.getInventory().getFreeSlot()==-1,"third stage full inventory fixture");
            }
            choose.accept(aj,part==3?337:334);
            if(part==2){
                wi$assert(wi.Journal.objective(agent,0,1).equals("喝下无声月蚀"),"drink first in journal");
                wi$assert(!agent.getTags().contains("wi.eclipseDrank")&&Island.score(s,agent,"deadline")==2400,"manual drinking timer");
                agent.teleportTo(55.5,126.6,98.5);
                execute.accept(agent,"function wi:field/use");
                execute.accept(agent,"function wi:thorn/find2");
                wi$assert(Island.score(s,agent,"stolen")==0,"no tomb before drinking");
                for(int slot=0;slot<36;slot++){
                    var dose=agent.getInventory().getItem(slot);
                    if(dose.is(Items.HONEY_BOTTLE))dose.finishUsingItem(agent.level(),agent);
                }
                wi$assert(agent.getTags().contains("wi.veiled")&&Island.score(s,agent,"witch")==1&&agent.getTags().contains("wi.eclipseDrank"),"stage two personal drink");
                wi$assert(agent.getInventory().countItem(Items.HONEY_BOTTLE)==0,"eclipse consumed");
            }
            choose.accept(agent,348);
            wi$assert(agent.getTags().contains("wi.oathActive")&&Island.score(s,agent,"thorn")==part,"cannot decline stage "+part);
            if(part<3){
                execute.accept(agent,"function wi:aj/tick");
                wi$assert(Island.global(s,"ttl")==0&&agent.getTags().contains("wi.oathActive"),"untimed active bond");
            }
            wi$assert(Island.score(s,agent,"thorn")==part&&Island.score(s,agent,"deadline")== (part==3?6000:0),"forced stage "+part);
            if(part==3){
                choose.accept(agent,349);
                execute.accept(agent,"clear @s cobblestone");
                wi$assert(agent.getY()==157,"enter secret room");
            }
            if(part==1)agent.teleportTo(-31.8,125.8,-5.5);
            if(part==2)agent.teleportTo(55.5,126.6,98.5);
            if(part==3)agent.teleportTo(25.5,157,-41.5);
            execute.accept(agent,"function wi:field/use");
            if(part==2){
                execute.accept(agent,"function wi:missions/quit_bond0");
                execute.accept(aj,"function wi:missions/revoke_bond0");
                execute.accept(agent,"function wi:missions/drop_bond0");
                execute.accept(agent,"function wi:aj/cancel");
                wi$assert(agent.getTags().contains("wi.oathActive")&&Island.score(s,agent,"stolen")==1,"second stage cannot be revoked or dropped");
            }
            wi$assert(Island.score(s,agent,"stolen")==1,"search "+part);
            if(part==3)choose.accept(agent,349);
            agent.teleportTo(-15.5,125,-45.5);
            if(part==2){
                for(int slot=0;slot<36;slot++)if("wi:sheath".equals(String.valueOf(agent.getInventory().getItem(slot).get(net.minecraft.core.component.DataComponents.ITEM_MODEL)))){
                    var inv=agent.getInventory();
                    var proof=inv.getItem(slot);inv.setItem(slot,agent.getOffhandItem());
                    agent.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,proof);break;
                }
                wi$assert("wi:sheath".equals(String.valueOf(agent.getOffhandItem().get(net.minecraft.core.component.DataComponents.ITEM_MODEL))),"offhand evidence fixture");
                execute.accept(agent,"function wi:handoff/0");
                wi$assert(agent.getOffhandItem().isEmpty(),"AJ right-click consumes offhand evidence");
            }else choose.accept(agent,347);
            choose.accept(agent,347);
            wi$assert(Island.score(s,agent,"deadline")==0,"deliver "+part);
        }
        wi$assert(Island.score(s,agent,"risk")==0,"await separate commission");
        dm.teleportTo(agent.getX()+1,agent.getY(),agent.getZ());
        execute.accept(agent,"function wi:aj/seal");
        wi$assert(Island.global(s,"shatter")==0&&Island.score(s,dm,"broken")==0,"seal dormant before commission");
        choose.accept(aj,321);
        wi$assert(Island.score(s,agent,"risk")==2&&agent.getInventory().countItem(Items.IRON_SWORD)==1,"contract kit");
        choose.accept(agent,810);choose.accept(agent,824);choose.accept(agent,348);
        wi$assert(Island.score(s,agent,"risk")==2&&Island.global(s,"ttl")==0&&Island.score(s,agent,"deadline")==0&&!agent.getTags().contains("wi.oathActive"),"forced untimed commission");
        wi$assert(agent.getTags().contains("wi.veiled")&&Island.score(s,agent,"witch")==1,"hidden witch");
        var visitor=group.get(8);
        visitor.teleportTo(-2.5,137,-58.5);
        execute.accept(visitor,"scoreboard players set @s wi.cold 3600");
        visitor.teleportTo(-25,109,-131);
        float startCold=visitor.getHealth();
        visitor.invulnerableTime=0;wi.Rules.tick(visitor);
        wi$assert(visitor.getHealth()<startCold,"cold after three minutes");
        visitor.teleportTo(-2.5,137,-58.5);wi.Rules.tick(visitor);
        wi$assert(Island.score(s,visitor,"cold")==0,"leaving ice resets timer");
        var victimId=visitor.getUUID();
        var deathArea=visitor.getBoundingBox().inflate(3);
        visitor.kill(visitor.level());
        visitor=reviveAt.apply(8);
        wi$assert(visitor.isSpectator()&&visitor.getTags().contains("wi.out")&&Island.score(s,visitor,"dead")==1,"NPC permanent on ordinary death");
        wi$assert(!visitor.level().getEntities(visitor,deathArea,e->e.getTags().contains("wi.reportable")&&e.getTags().contains("wi.body."+victimId)).isEmpty(),"ordinary NPC corpse reportable");
        var ordinary=group.get(3);
        execute.accept(ordinary,"scoreboard players set @s wi.dead 0");
        execute.accept(ordinary,"scoreboard players set @s wi.hp 12");execute.accept(ordinary,"function wi:apply");
        float initialHealth=ordinary.getMaxHealth();wi$assert(initialHealth==29,"card max before death");
        ordinary.kill(ordinary.level());
        ordinary=reviveAt.apply(3);
        Island.tick(s);
        wi$assert(ordinary.getMaxHealth()==initialHealth,"respawn keeps max hp");
        float afterRevive=ordinary.getHealth();
        wi$assert(ordinary.connection.hasClientLoaded(),"respawn load acknowledged");
        ordinary.hurtServer(ordinary.level(),ordinary.damageSources().playerAttack(n),2);
        wi$assert(ordinary.getHealth()<afterRevive,"respawn remains attackable");
        wi$assert(ordinary.getX()==-22.5&&ordinary.getZ()==3.5&&ordinary.hasEffect(net.minecraft.world.effect.MobEffects.SLOWNESS),"ordinary death to infirmary");
        wi$assert(ordinary.hasEffect(net.minecraft.world.effect.MobEffects.WEAKNESS),"death penalty visible");
        execute.accept(ordinary,"function wi:day");
        wi$assert(!ordinary.hasEffect(net.minecraft.world.effect.MobEffects.SLOWNESS)&&!ordinary.getTags().contains("wi.weak"),"morning clears respawn penalty");
        var targetPlayer=group.get(1);
        // Fresh active commission fixture for death, distinct from the rejected duplicate above.
        execute.accept(targetPlayer,"scoreboard players set @s wi.task1 1");
        execute.accept(targetPlayer,"scoreboard players operation #task1 wi.sys = @s wi.seat");
        execute.accept(targetPlayer,"scoreboard players set @s wi.witch 1");
        targetPlayer.addTag("wi.witch");
        targetPlayer.kill(targetPlayer.level());
        targetPlayer=reviveAt.apply(1);
        wi$assert(!targetPlayer.isSpectator()&&Island.score(s,targetPlayer,"dead")==1&&Island.score(s,targetPlayer,"task1")==1,"witch environmental death keeps task");
        wi$assert(targetPlayer.getX()==-22.5&&targetPlayer.getY()==125&&targetPlayer.getZ()==3.5&&targetPlayer.hasEffect(net.minecraft.world.effect.MobEffects.SLOWNESS),"ward and slowness");
        execute.accept(targetPlayer,"scoreboard players set @s wi.dead 2");
        execute.accept(targetPlayer,"scoreboard players set @s wi.witch 0");
        targetPlayer.removeTag("wi.witch");
        var attacker=group.get(2);
        execute.accept(attacker,"scoreboard players set @s wi.witch 1");attacker.addTag("wi.witch");
        Island.tick(s);
        var freshVictim=group.get(4);
        freshVictim.invulnerableTime=0;
        freshVictim.hurtServer(freshVictim.level(),freshVictim.damageSources().playerAttack(attacker),10000);
        freshVictim=reviveAt.apply(4);
        wi$assert(freshVictim.isSpectator()&&freshVictim.getTags().contains("wi.out"),"live PVP hit from witch enters spectator");
        targetPlayer.invulnerableTime=0;
        targetPlayer.setHealth(0);targetPlayer.die(targetPlayer.damageSources().playerAttack(attacker));
        targetPlayer=reviveAt.apply(1);
        wi$assert(targetPlayer.isSpectator()&&targetPlayer.getTags().contains("wi.out")&&!targetPlayer.getTags().contains("wi.blocked")&&targetPlayer.getX()>-400,"witch kill beats third death, no early end island");
        visitor=group.get(9);
        visitor.invulnerableTime=0;
        visitor.setHealth(0);visitor.die(visitor.damageSources().playerAttack(attacker));
        visitor=reviveAt.apply(9);
        wi$assert(visitor.isSpectator()&&visitor.getTags().contains("wi.out"),"witch kill puts NPC in spectator");
        execute.accept(dm,"scoreboard players set #phase wi.sys 4");
        execute.accept(dm,"function wi:warden/endgather");
        wi$assert(visitor.getY()==137&&targetPlayer.getY()==137&&targetPlayer.getX()<-580&&visitor.getX()<-580&&!visitor.isSpectator()&&!targetPlayer.isSpectator(),"observers reunite indoors at final gathering");
        execute.accept(dm,"scoreboard players set #phase wi.sys 1");
        dm.setGameMode(GameType.ADVENTURE);
        dm.teleportTo(agent.getX()+1,agent.getY(),agent.getZ());
        execute.accept(dm,"function wi:warden/fly");wi.Powers.tick(dm);
        wi$assert(dm.getAbilities().mayfly,"warden can fly before seal");
        execute.accept(agent,"function wi:aj/seal");
        wi$assert(dm.hasEffect(MobEffects.WEAKNESS)&&dm.hasEffect(MobEffects.GLOWING),"seal weakens and reveals DM");
        int frozen=Island.global(s,"remain");
        execute.accept(dm,"function wi:warden/night");
        execute.accept(dm,"function wi:warden/tick");
        wi$assert(Island.global(s,"phase")==1&&Island.global(s,"remain")==frozen,"frozen schedule");
        dm.addTag("wi.patrol");wi.Rules.tick(dm);
        wi$assert(Island.score(s,dm,"broken")==1&&!dm.getAbilities().mayfly&&!dm.hasEffect(MobEffects.REGENERATION)&&dm.getEffect(MobEffects.RESISTANCE).getAmplifier()==1,"permanent break removes patrol");
        execute.accept(dm,"function wi:warden/watch");
        wi$assert(!dm.isSpectator(),"broken warden cannot watch");
        dm.removeAllEffects();wi.Rules.tick(dm);
        wi$assert(dm.getEffect(MobEffects.RESISTANCE).getAmplifier()==1&&dm.hasEffect(MobEffects.SLOWNESS)&&dm.getEffect(MobEffects.WEAKNESS).getAmplifier()==1,"seal survives cleansing");
        var doomed=group.get(6);
        doomed.teleportTo(agent.getX()+1,agent.getY(),agent.getZ());
        doomed.addTag("wi.witch");doomed.invulnerableTime=0;
        for(int slot=0;slot<36;slot++)if(agent.getInventory().getItem(slot).is(Items.IRON_SWORD)){
            var inv=agent.getInventory();
            var sword=inv.getItem(slot);inv.setItem(slot,inv.getItem(0));inv.setItem(0,sword);inv.setSelectedSlot(0);break;
        }
        wi$assert(agent.getMainHandItem().is(Items.IRON_SWORD),"rite equipped from inventory");
        execute.accept(agent,"scoreboard players set @s wi.witch 0");
        agent.attack(doomed);wi$assert(doomed.isAlive(),"rite inactive");
        execute.accept(agent,"scoreboard players set @s wi.witch 1");
        agent.attack(doomed);
        wi$assert(!doomed.isAlive(),"rite kills witch");
        dm.invulnerableTime=0;
        dm.hurtServer(dm.level(),dm.damageSources().playerAttack(agent),10000);
        wi$assert(Island.score(s,agent,"escaped")==1&&agent.isSpectator()&&group.get(7).isSpectator(),"contract paid after DM kill");
        wi$assert(Island.global(s,"collapse")==1,"warden fall");
        execute.accept(agent,"function wi:tick");
        wi$assert(Island.global(s,"ending")==4,"instant freedom");
        for(String flag:new String[]{"shatter","ending","pause","credits"})execute.accept(agent,"scoreboard players set #"+flag+" wi.sys 0");
        execute.accept(agent,"scoreboard players set #phase wi.sys 1");
        for(int i=0;i<7;i++){
            var guest=group.get(i);
            guest.removeTag("wi.out");guest.removeTag("wi.exchange");guest.removeTag("wi.blocked");
            guest.setGameMode(net.minecraft.world.level.GameType.ADVENTURE);
            guest.teleportTo(110.5,124,-41.5);
            if(i<6){
                guest.addTag("wi.player");
                guest.removeTag("wi.bot");
            }
        }
        var late=group.get(4);
        execute.accept(late,"scoreboard players set #count1 wi.sys 5");
        execute.accept(late,"scoreboard players set @s wi.hearts1 0");
        execute.accept(late,"scoreboard players set @s wi.favor1 60");
        execute.accept(late,"function wi:duo/auto1");
        int gradeAfter=Island.score(s,late,"grade");
        execute.accept(late,"function wi:duo/auto1");
        wi$assert(Island.score(s,late,"favor1")==60&&Island.score(s,late,"early1")==0&&Island.score(s,late,"grade")==gradeAfter,"late sixty no double payout");
        execute.accept(n,"scoreboard players set #pause wi.sys 0");
        execute.accept(n,"scoreboard players set #remain wi.sys 901");
        var portal=new net.minecraft.core.BlockPos(106,124,-42);
        var padDoor=new net.minecraft.core.BlockPos(131,124,-146);
        n.level().getChunkAt(padDoor);
        n.level().getChunkAt(new net.minecraft.core.BlockPos(138,124,-146));
        execute.accept(n,"setblock 138 124 -146 white_concrete");
        execute.accept(n,"setblock 132 124 -146 black_concrete");
        execute.accept(n,"setblock 132 124 -152 polished_andesite");
        n.level().getChunkAt(portal);
        execute.accept(n,"fill 106 124 -44 108 128 -40 barrier");
        execute.accept(n,"function wi:duo/reset");
        execute.accept(n,"scoreboard players set @s wi.task2 1");
        execute.accept(n,"scoreboard players set @s wi.hunt2 0");
        execute.accept(n,"scoreboard players operation #task1 wi.sys = @s wi.seat");
        execute.accept(n,"function wi:duo/issue1");
        wi$assert(Island.score(s,n,"hunt2")==1,"war replaces photo");
        var shooter=group.get(9);
        shooter.teleportTo(110.5,124,-41.5);
        shooter.setGameMode(net.minecraft.world.level.GameType.ADVENTURE);shooter.removeTag("wi.out");
        execute.accept(n,"clear @s stone");
        execute.accept(n,"scoreboard players set #scarfGiven wi.sys 0");
        execute.accept(n,"scoreboard players set @s wi.scarf 1");
        choose.accept(n,703);
        wi$assert(Island.score(s,n,"scarf")==2,"scarf triggers global truce");
        wi$assert(global.applyAsInt("fact0")==1&&Island.score(s,n,"hunt2")==0&&Island.score(s,n,"task1")==2,"truce cancels hits");
        execute.accept(n,"scoreboard players set @s wi.task2 0");
        execute.accept(n,"scoreboard players set @s wi.find2 0");
        execute.accept(n,"scoreboard players set @s wi.favor2 100");
        execute.accept(n,"scoreboard players set #quest2 wi.sys 0");execute.accept(n,"scoreboard players set @s wi.hearts2 2");
        execute.accept(n,"function wi:quest/issue2");
        n.teleportTo(16.5,125,-24.5);shooter.teleportTo(17.5,125,-21.5);
        execute.accept(n,"function wi:field/use");
        n.teleportTo(17.5,125,-21.5);
        execute.accept(n,"function wi:field/submit2");
        execute.accept(n,"function wi:quest/verify2");
        wi$assert(Island.score(s,n,"task2")==2,"photo delivery after truce");
        n.teleportTo(110.5,124,-41.5);
        execute.accept(n,"function wi:duo/clock");
        wi$assert(global.applyAsInt("open")==0&&n.level().getBlockState(padDoor).isAir(),"no early exit");
        execute.accept(n,"scoreboard players set #remain wi.sys 900");
        execute.accept(n,"function wi:duo/clock");
        wi$assert(global.applyAsInt("used1")==2&&global.applyAsInt("left")==1199&&n.level().getBlockState(portal).isAir(),"balloon gate and two seats "+global.applyAsInt("used1")+" left "+global.applyAsInt("left")+" open "+global.applyAsInt("open")+" armed "+global.applyAsInt("armed")+" phase "+global.applyAsInt("phase"));
        for(int i=0;i<6;i++)group.get(i).teleportTo(98,126,122);
        wi$assert(n.level().getBlockState(padDoor).isAir(),"pad remains open at noon");
        execute.accept(n,"function wi:duo/board");
        wi$assert(global.applyAsInt("used2")==0,"old helicopter site inactive");
        for(int i=0;i<7;i++)group.get(i).teleportTo(132.5,125,-151.5);
        execute.accept(n,"function wi:duo/board");
        wi$assert(global.applyAsInt("used2")==0,"no boarding on pad apron");
        for(var q:group.subList(0,7))if(!q.isSpectator()){q.teleportTo(132.5,125,-145.5);break;}
        execute.accept(n,"function wi:duo/board");
        wi$assert(global.applyAsInt("used2")==1,"outer circle counts beyond old radius");
        for(int i=0;i<7;i++)group.get(i).teleportTo(138.5,125,-145.5);
        execute.accept(n,"function wi:duo/board");
        wi$assert(global.applyAsInt("used2")==4,"four seats separate");
        execute.accept(n,"scoreboard players set #left wi.sys 1");
        execute.accept(n,"function wi:duo/clock");
        wi$assert(global.applyAsInt("open")==2&&n.level().getBlockState(portal).is(net.minecraft.world.level.block.Blocks.BARRIER),"gate restored");
        wi$assert(n.level().getBlockState(padDoor).isAir(),"no glass after closing");
        for(int i=0;i<7;i++)if(!group.get(i).isSpectator())wi$assert(group.get(i).getX()==138.5,"unboarded player not moved");
        var dock=new net.minecraft.core.BlockPos(-74,125,76);
        var hatch=new net.minecraft.core.BlockPos(-75,124,77);
        execute.accept(dm,"setblock -75 123 77 stone");
        execute.accept(dm,"setblock -75 124 77 iron_door[half=lower,facing=east]");
        execute.accept(dm,"setblock -75 125 77 iron_door[half=upper,facing=east]");
        execute.accept(dm,"setblock -75 125 76 chiseled_tuff_bricks");
        choose.accept(dm,783);choose.accept(group.get(7),783);
        wi$assert(n.level().getBlockState(dock).isAir(),"chair and other staff cannot install");
        var cook=group.get(10);
        choose.accept(cook,783);
        wi$assert(global.applyAsInt("ship")==2&&n.level().getBlockState(dock).is(net.minecraft.world.level.block.Blocks.STONE_BUTTON),"chef remote install");
        for(int i=0;i<7;i++){
            var q=group.get(i);
            // The seventh fixture was killed in the rite test and kept as a bot for the aircraft tests.
            q.setHealth(q.getMaxHealth());q.removeTag("wi.bot");q.addTag("wi.player");
            q.setGameMode(GameType.ADVENTURE);q.removeTag("wi.out");q.removeTag("wi.fallen");
            execute.accept(q,"scoreboard players set @s wi.route 0");
            q.teleportTo(-73.5,124,77.5);
        }
        execute.accept(n,"clear @s");
        n.gameMode.useItemOn(n,n.level(),ItemStack.EMPTY,net.minecraft.world.InteractionHand.MAIN_HAND,
          new net.minecraft.world.phys.BlockHitResult(dock.getCenter(),net.minecraft.core.Direction.EAST,dock,false));
        wi$assert(n.level().getBlockState(hatch).getValue(open),"real button opens cabin");
        execute.accept(dm,"function wi:duo/ship");
        wi$assert(!n.isSpectator()&&Island.score(s,n,"aboard")==0,"outside door not aboard");
        execute.accept(dm,"setblock -74 125 76 stone_button[face=wall,facing=east,powered=false]");
        n.teleportTo(-75.5,124,77.5);
        execute.accept(dm,"function wi:duo/ship");
        wi$assert(Island.score(s,n,"aboard")==1,"inside without button pulse");
        n.teleportTo(-74.99,124,77.5);
        execute.accept(dm,"function wi:duo/ship");
        wi$assert(Island.score(s,n,"aboard")==0,"feet outside resets even with partial overlap");
        for(int i=0;i<7;i++)group.get(i).teleportTo(-78.5,124,69.5+i*2.25);
        execute.accept(dm,"function wi:duo/ship");
        execute.accept(n,"scoreboard players set @s wi.leftDock 1");
        group.get(6).teleportTo(-77.5,124,83.5);
        for(int i=0;i<598;i++)execute.accept(dm,"function wi:duo/ship");
        wi$assert(Island.score(s,n,"aboard")==598&&!n.isSpectator(),"rejoin restarts timer");
        wi$assert(Island.score(s,group.get(6),"aboard")==599&&!group.get(6).isSpectator(),"599 ticks still aboard");
        execute.accept(dm,"function wi:duo/ship");
        wi$assert(!n.isSpectator()&&group.get(6).isSpectator(),"individual 600 tick deadline");
        execute.accept(dm,"function wi:duo/ship");
        for(int i=0;i<7;i++)wi$assert(group.get(i).isSpectator()&&Island.score(s,group.get(i),"route")==3&&group.get(i).getTags().contains("wi.departed"),"unlimited boat "+i);
        execute.accept(n,"function wi:warden/endseat");
        wi$assert(n.isSpectator(),"escape stays spectator at finale");
        // Construction update: run against fresh eligible seats after the boarding checks.
        n.removeTag("wi.departed");
        n.setGameMode(GameType.ADVENTURE);n.removeTag("wi.out");n.addTag("wi.actor");
        for(String k:new String[]{"witch","hush","hold","cd7","cd13","rot","depth"})execute.accept(n,"scoreboard players set @s wi."+k+" 0");
        n.removeTag("wi.witch");n.removeTag("wi.vision");n.removeTag("wi.zero");
        execute.accept(n,"scoreboard players set @s wi.mp 100");
        execute.accept(n,"scoreboard players set @s wi.pick 7");
        wi$assert(wi.Powers.voice(n,12,"test")==0,"ordinary mimic cannot select chair");
        execute.accept(n,"scoreboard players set #ajDead wi.sys 0");
        execute.accept(n,"wi_voice 8 test");
        wi$assert(Island.score(s,n,"witch")==0&&Island.score(s,n,"mp")==90,"voice before death");
        execute.accept(n,"scoreboard players set @s wi.mp 100");
        execute.accept(n,"scoreboard players set @s wi.cd7 0");
        execute.accept(n,"function wi:hook/aj_dead");
        wi$assert(wi.Powers.voice(n,8,"  ")==0&&Island.score(s,n,"mp")==100,"blank voice free");
        execute.accept(n,"wi_voice 8 hello world");
        wi$assert(Island.score(s,n,"witch")==1&&Island.score(s,n,"mp")==90,"custom dead voice");
        execute.accept(n,"scoreboard players set @s wi.pick 8");
        execute.accept(n,"scoreboard players set @s wi.witch 0");
        n.teleportTo(-3.5,125,-20.5);execute.accept(n,"function wi:field/use");
        wi$assert(!n.getTags().contains("wi.watchFound"),"lens cannot find watch");
        n.getInventory().setSelectedSlot(0);
        execute.accept(n,"function wi:wand");
        execute.accept(n,"scoreboard players set @s wi.mp 100");
        execute.accept(n,"scoreboard players set @s wi.vision 0");
        execute.accept(n,"function wi:vision/use");
        wi$assert(n.getTags().contains("wi.vision")&&n.getTags().contains("wi.watchFound"),"vision finds watch");
        int relicIndex=5;
        for(double[] spot:new double[][]{{-3.5,137,-64.5},{12.5,141,-8.5},{84.5,126,101.5},{26.5,125,85.5}}){
            n.teleportTo(spot[0],spot[1],spot[2]);
            execute.accept(n,"function wi:vision/scan");
            wi$assert(Island.score(s,n,"nearby")==relicIndex++,"vision relic hint "+relicIndex);
            execute.accept(n,"function wi:vision/use");
            execute.accept(n,"function wi:vision/detect");
            wi$assert(Island.score(s,n,"nearby")<4,"vision relic taken once");
        }
        execute.accept(n,"function wi:event/zero");
        wi$assert(Island.score(s,n,"witch")==1,"watch then AJ");
        execute.accept(n,"scoreboard players set @s wi.pick 4");
        execute.accept(n,"scoreboard players set @s wi.witch 0");
        execute.accept(n,"clear @s");n.teleportTo(12.5,141,-8.5);
        execute.accept(n,"function wi:paint");execute.accept(n,"function wi:field/use");
        wi$assert(n.getInventory().countItem(Items.CYAN_DYE)==6,"partial paint retained");
        execute.accept(n,"function wi:paint");execute.accept(n,"function wi:field/use");
        wi$assert(Island.score(s,n,"witch")==1&&n.getInventory().countItem(Items.CYAN_DYE)==0,"finish mural "+Island.score(s,n,"witch")+" paint "+n.getInventory().countItem(Items.CYAN_DYE));
        execute.accept(n,"scoreboard players set @s wi.pick 12");
        execute.accept(n,"scoreboard players set @s wi.witch 0");
        n.teleportTo(-18.5,125,-14.5);
        execute.accept(n,"setblock -20 122 -15 chest");
        execute.accept(n,"item replace block -20 122 -15 container.13 with ender_eye[custom_data={wi_eye:1b}]");
        execute.accept(n,"scoreboard players set @s wi.read23 1");
        for(int k=0;k<4;k++)execute.accept(n,"function wi:field/use");
        wi$assert(n.getInventory().countItem(Items.ENDER_EYE)==1,"four nested chests");
        execute.accept(n,"setblock -4 108 -29 lava");
        var eyeStack=ItemStack.EMPTY;
        for(int k=0;k<36;k++)if(n.getInventory().getItem(k).is(Items.ENDER_EYE))eyeStack=n.getInventory().removeItem(k,1);
        var dropped=new net.minecraft.world.entity.item.ItemEntity(n.level(),-3.5,108.3,-28.5,eyeStack);
        dropped.setThrower(n);n.level().addFreshEntity(dropped);
        dropped.hurtServer(n.level(),n.damageSources().lava(),10);
        wi$assert(dropped.isRemoved()&&Island.score(s,n,"witch")==1,"real furnace destruction");
        execute.accept(n,"scoreboard players set @s wi.pick 13");
        execute.accept(n,"scoreboard players set @s wi.witch 0");
        var paintRecipient=group.get(1);
        paintRecipient.setGameMode(GameType.ADVENTURE);paintRecipient.removeTag("wi.out");paintRecipient.addTag("wi.actor");paintRecipient.removeEffect(MobEffects.SLOWNESS);
        n.teleportTo(4.5,160,4.5);paintRecipient.teleportTo(5.5,160,4.5);
        execute.accept(n,"function wi:paint");
        var pigment=ItemStack.EMPTY;
        for(int k=0;k<36;k++)if(n.getInventory().getItem(k).is(Items.CYAN_DYE))pigment=n.getInventory().getItem(k);
        wi$assert(wi.Powers.smear(n,paintRecipient,pigment)&&pigment.getCount()==5&&paintRecipient.getEffect(MobEffects.SLOWNESS).getDuration()==20,"non liquid smear 20 ticks");
        paintRecipient.teleportTo(12,160,12);
        n.removeTag("wi.bodyMade");execute.accept(n,"tag @s add wi.op_corpse");
        var body=n.level().getEntities(n,n.getBoundingBox().inflate(1),e->e.getTags().contains("wi.corpse")).getFirst();
        body.push(1,0,0);
        wi$assert(!body.isPushable()&&body.getDeltaMovement().lengthSqr()==0,"fixed corpse");
        n.teleportTo(4.5,160,2.5);n.setYRot(0);n.setXRot(35);
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(n).withPosition(n.position()).withRotation(n.getRotationVector()),"function wi:cast");
        wi$assert(Island.score(s,n,"witch")==1,"treat aimed corpse");
        execute.accept(n,"clear @s");execute.accept(n,"scoreboard players set @s wi.witch 0");n.removeTag("wi.witch");
        n.level().getChunkAt(new net.minecraft.core.BlockPos(28,162,-41));
        n.teleportTo(27.5,162,-40.5);
        execute.accept(n,"setblock 28 162 -41 barrel");
        execute.accept(n,"item replace block 28 162 -41 container.0 with wind_charge[custom_data={wi_gust:1b},use_cooldown={seconds:5,cooldown_group:'wi:gust'}]");
        execute.accept(n,"function wi:field/use");
        wi$assert(n.getInventory().countItem(Items.WIND_CHARGE)==0,"wind restricted");
        execute.accept(n,"scoreboard players set @s wi.pick 11");
        execute.accept(n,"function wi:field/use");execute.accept(n,"function wi:field/use");
        wi$assert(n.getInventory().countItem(Items.WIND_CHARGE)==1&&n.getTags().contains("wi.gustClaimed"),"wind single claim");
        n.getInventory().setSelectedSlot(0);
        var gust=n.getMainHandItem();
        wi$assert(wi.Powers.gust(gust)&&wi.Powers.bound(gust),"bound charge");
        var main=net.minecraft.world.InteractionHand.MAIN_HAND;
        gust.use(n.level(),n,main);
        wi$assert(gust.getCount()==1&&n.getCooldowns().isOnCooldown(gust),"unlimited wind");
        for(int t=0;t<99;t++)n.getCooldowns().tick();
        wi$assert(n.getCooldowns().isOnCooldown(gust)&&gust.use(n.level(),n,main)==net.minecraft.world.InteractionResult.FAIL,"no rapid wind");
        n.getCooldowns().tick();
        wi$assert(!n.getCooldowns().isOnCooldown(gust)&&gust.use(n.level(),n,main).consumesAction()&&gust.getCount()==1,"wind ready after 100 ticks");
        n.setLastClientInput(new net.minecraft.world.entity.player.Input(true,false,false,false,true,false,false));
        for(int trial=0;trial<4;trial++){
            n.setPos(33.5,160.5,-40.5);n.setOnGround(true);wi.Powers.tick(n);
            n.setPos(34.4,161,-40.5);n.setOnGround(false);
            if(trial==1)n.addTag("wi.held");
            wi.Powers.tick(n);n.removeTag("wi.held");
            if(trial==0)n.setPos(33.5,160.5,-40.5);
            else if(trial==2)n.setPos(36.5,124,-40.5);
            else for(int y=160;y>123;y--){n.setPos(36.5,y,-40.5);wi.Powers.tick(n);}
            wi$assert(Island.score(s,n,"witch")==0,"no airborne awakening "+trial);
            n.setOnGround(true);wi.Powers.tick(n);
            wi$assert(Island.score(s,n,"witch")== (trial==3?1:0),"summit landing "+trial);
        }
        execute.accept(n,"scoreboard players set @s wi.witch 0");n.removeTag("wi.witch");
        execute.accept(n,"scoreboard players set @s wi.pick 4");
        execute.accept(n,"scoreboard players set @s wi.fit 20");
        execute.accept(n,"scoreboard players set @s wi.clean 0");
        execute.accept(n,"function wi:aj/work");
        wi$assert(Island.score(s,n,"clean")==401,"fitness and liquid cleaning credit");
        execute.accept(n,"scoreboard players set @s wi.pick 12");
        execute.accept(n,"scoreboard players set @s wi.agi 10");
        execute.accept(n,"scoreboard players set @s wi.outside 0");
        execute.accept(n,"function wi:duo/walk");
        wi$assert(Island.score(s,n,"outside")==301,"agility and scout outdoor credit");
        for(String key:new String[]{"hp","fit","agi","sense","mag","mind","luck"})execute.accept(n,"scoreboard players set @s wi."+key+" 20");
        execute.accept(n,"function wi:apply");execute.accept(n,"function wi:buff/sync");
        for(var buff:List.of(MobEffects.RESISTANCE,MobEffects.HASTE,MobEffects.SPEED,MobEffects.NIGHT_VISION,MobEffects.CONDUIT_POWER,MobEffects.LUCK))
            wi$assert(n.hasEffect(buff),"cap lease "+buff);
        wi$assert(n.getTags().contains("wi.justice")&&n.getTags().contains("wi.magicSight"),"stacked traits");
        execute.accept(n,"scoreboard players set @s wi.rot 0");
        execute.accept(n,"function wi:pay/12");
        wi$assert(Island.score(s,n,"rot")==2,"justice halves skill after mind");
        execute.accept(n,"scoreboard players set @s wi.inc 30");execute.accept(n,"function wi:corrupt");
        wi$assert(Island.score(s,n,"rot")==26,"non spell unchanged");
        n.teleportTo(100.5,190,100.5);
        paintRecipient.teleportTo(110.5,190,100.5);
        var nearer=group.get(2);
        nearer.setGameMode(GameType.ADVENTURE);nearer.removeTag("wi.out");nearer.addTag("wi.actor");nearer.addTag("wi.dm");
        nearer.teleportTo(102.5,190,100.5);
        execute.accept(n,"setblock 101 191 100 stone");
        wi.Powers.tick(n);
        wi$assert(paintRecipient.getUUID().equals(wi.Powers.sightTarget(n)),"sight through wall at ten ignores chair");
        nearer.removeTag("wi.dm");wi.Powers.tick(n);
        wi$assert(nearer.getUUID().equals(wi.Powers.sightTarget(n))&&!nearer.isCurrentlyGlowing(),"nearest private sight");
        nearer.teleportTo(111,190,100.5);paintRecipient.teleportTo(111,190,100.5);wi.Powers.tick(n);
        wi$assert(wi.Powers.sightTarget(n)==null,"sight out of range");
        execute.accept(n,"scoreboard players set @s wi.pick 8");execute.accept(n,"function wi:buff/sync");
        wi$assert(n.getEffect(MobEffects.LUCK).getAmplifier()==1&&!n.getTags().contains("wi.magicSight"),"luck II");
        execute.accept(n,"scoreboard players set @s wi.pick 1");execute.accept(n,"function wi:buff/sync");
        wi$assert(n.getEffect(MobEffects.SPEED).getAmplifier()==1,"speed II");
        execute.accept(n,"scoreboard players set @s wi.pick 10");execute.accept(n,"scoreboard players set @s wi.witch 1");execute.accept(n,"function wi:buff/sync");
        wi$assert(n.getEffect(MobEffects.RESISTANCE).getAmplifier()==1,"resistance II");
        execute.accept(n,"scoreboard players set @s wi.witch 0");
        wi$assert(Island.score(s,n,"max")==180&&n.getMaxHealth()==35,"stat scaling");
        execute.accept(n,"scoreboard players set @s wi.mp 175");execute.accept(n,"function wi:field/mana");
        wi$assert(Island.score(s,n,"mp")==180,"reward respects max");
        execute.accept(n,"clear @s");
        execute.accept(n,"scoreboard players set @s wi.tmp 20");
        execute.accept(n,"function wi:field/roll_check");
        execute.accept(n,"scoreboard players set @s wi.tmp 21");
        execute.accept(n,"function wi:field/roll_check");
        wi$assert(n.getInventory().countItem(Items.POTION)==1,"luck roll boundary");
        execute.accept(n,"scoreboard players set #phase wi.sys 3");execute.accept(n,"scoreboard players set #ending wi.sys 0");
        wi$assert(Island.scene(s,n).equals("review"),"music review");
        execute.accept(n,"scoreboard players set #ending wi.sys 7");
        wi$assert(Island.scene(s,n).equals("graduate"),"music graduate");
        execute.accept(n,"scoreboard players set #ending wi.sys 9");
        wi$assert(Island.scene(s,n).equals("loop"),"music loop");
        execute.accept(dm,"scoreboard players set #phase wi.sys 1");
        for(String key:"grade ordinary gquest0 gfrag1 gfrag2 gbase gmix gpeace gheal groom gplace0 gplace1 gplace2 gnight1 gnight2 gfinal hint0 witch".split(" "))
            execute.accept(n,"scoreboard players set @s wi."+key+" 0");
        for(int i=0;i<7;i++)execute.accept(n,"function wi:quest/credit");
        for(int i=0;i<2;i++)execute.accept(n,"function wi:grade/quest0");
        wi$assert(personal.applyAsInt("grade")==26,"daily commission independent caps");
        for(String action:List.of("frag1","frag2","base","mix","peace","night1","night2"))
            for(int i=0;i<4;i++)execute.accept(n,"function wi:grade/"+action);
        wi$assert(personal.applyAsInt("grade")==58,"fragment kitchen peace and curfew limits");
        execute.accept(n,"clear @s");
        execute.accept(n,"function wi:field/curio0");execute.accept(n,"function wi:field/curio0");
        wi$assert(personal.applyAsInt("grade")==59,"one discovery per light");
        for(double[] xyz:new double[][]{{-23.5,108.8,-61.5},{-23.5,108.8,-61.5},{-23.5,109.15,-127.5},{28.5,157,-41.5}}){
            n.teleportTo(xyz[0],xyz[1],xyz[2]);execute.accept(n,"function wi:grade/rooms");
        }
        wi$assert(personal.applyAsInt("grade")==63,"two different hidden rooms");
        execute.accept(n,"tag @e[tag=wi.target] remove wi.target");
        paintRecipient.addTag("wi.target");paintRecipient.addTag("wi.player");paintRecipient.removeTag("wi.out");
        paintRecipient.setHealth(paintRecipient.getMaxHealth());
        execute.accept(n,"function wi:treat/target");
        wi$assert(personal.applyAsInt("gheal")==0,"healthy recipient no credit");
        for(int i=0;i<7;i++){paintRecipient.setHealth(1);execute.accept(n,"function wi:treat/target");}
        wi$assert(personal.applyAsInt("grade")==68&&paintRecipient.getHealth()>1,"effective heals credit capped");
        paintRecipient.removeTag("wi.target");
        execute.accept(n,"scoreboard players set @s wi.rot 300");
        execute.accept(n,"scoreboard players set @s wi.dead 1");
        execute.accept(n,"function wi:event/victim_2");
        execute.accept(n,"function wi:day");
        execute.accept(dm,"scoreboard players set #phase wi.sys 3");
        execute.accept(n,"function wi:grade/final");
        wi$assert(personal.applyAsInt("grade")==68&&personal.applyAsInt("gkill")==1,"kill persists death and 30 percent no bonus");
        for(String key:List.of("gfinal","gkill","dead","death"))execute.accept(n,"scoreboard players set @s wi."+key+" 0");
        execute.accept(n,"scoreboard players set @s wi.rot 299");
        execute.accept(n,"function wi:grade/final");execute.accept(n,"function wi:grade/final");
        wi$assert(personal.applyAsInt("grade")==83,"clean record and 29.9 percent bonuses only once");
        var ash=Items.ECHO_SHARD.getDefaultInstance();
        var formula=Items.OMINOUS_TRIAL_KEY.getDefaultInstance();
        var crafting=net.minecraft.world.item.crafting.RecipeType.CRAFTING;
        var input=net.minecraft.world.item.crafting.CraftingInput.of(2,2,List.of(ash,formula,ash,ash));
        var missing=net.minecraft.world.item.crafting.CraftingInput.of(2,2,List.of(ash,ash,ash,ash));
        wi$assert(s.getRecipeManager().getRecipeFor(crafting,missing,n.level()).isEmpty(),"no brew without formula");
        var potion=s.getRecipeManager().getRecipeFor(crafting,input,n.level()).orElseThrow().value().assemble(input,s.registryAccess());
        wi$assert(potion.is(Items.CARROT_ON_A_STICK),"2x2 brew");
        for(String cmd:List.of("#phase wi.sys 1","@s wi.pick 10","@s wi.witch 0","@s wi.mp 8","@s wi.paid 8","@s wi.rot 699","@s wi.mind 0","@s wi.recover 0","@s wi.fatigue 0"))
            execute.accept(n,"scoreboard players set "+cmd);
        execute.accept(n,"function wi:pay/10");
        wi$assert(personal.applyAsInt("rot")==700&&n.hasEffect(MobEffects.NAUSEA),"ordinary cap and exhaustion");
        for(int i=0;i<12;i++)execute.accept(n,"function wi:pulse");
        wi$assert(personal.applyAsInt("mp")>0&&personal.applyAsInt("mp")<=4&&personal.applyAsInt("cd10")==0,"no free mana");
        execute.accept(n,"function wi:pulse");
        wi$assert(personal.applyAsInt("mp")>=2&&personal.applyAsInt("mp")<=5,"slowed recovery");
        n.setGameMode(GameType.ADVENTURE);n.addTag("wi.player");n.removeTag("wi.out");n.removeTag("wi.exchange");n.removeTag("wi.blocked");
        n.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,potion);

        execute.accept(n,"function wi:click");
        wi$assert(personal.applyAsInt("witch")==1&&n.getMainHandItem().isEmpty(),"elixir consumed and awakened");
        execute.accept(n,"scoreboard players set #started wi.sys 1");
        execute.accept(n,"scoreboard players operation @s wi.epoch = #round wi.sys");
        n.addTag("wi.actor");
        execute.accept(n,"setblock -20 122 -15 chest");
        execute.accept(n,"item replace block -20 122 -15 container.13 with air");
        execute.accept(n,"item replace entity @s weapon.offhand with ender_eye[custom_data={wi_eye:1b}]");
        s.overworld().getChunkAt(new net.minecraft.core.BlockPos(-51,125,-105));
        execute.accept(n,"setblock -51 125 -105 barrel");
        execute.accept(n,"item replace entity @s weapon.mainhand with "+flowers);
        execute.accept(n,"scoreboard players set #honey wi.sys 1");
        execute.accept(n,"scoreboard players set #mix6 wi.sys 0");
        execute.accept(n,"give @s paper[custom_data={wi_honey:1b}]");
        wi.Powers.disconnect(n);
        wi$assert(n.getMainHandItem().isEmpty()&&global.applyAsInt("mix6")==0&&personal.applyAsInt("grade")==83,"return flower without depositing ingredients "+n.getMainHandItem()+" mix="+global.applyAsInt("mix6")+" grade="+personal.applyAsInt("grade")+" seat="+personal.applyAsInt("seat")+" tags="+n.getTags());
        wi$assert(n.getOffhandItem().isEmpty()&&n.getTags().contains("wi.offline"),"disconnect snapshot and eye returned");
        execute.accept(n,"clear @s");
        execute.accept(n,"function wi:offline/back");
        n.removeTag("wi.witch");n.removeAllEffects();
        for(String cmd:List.of("#day wi.sys 1","@s wi.sun 1","@s wi.witch 0","@s wi.pick 7","@s wi.mode 1","@s wi.hold 0","@s wi.hush 0","@s wi.mp 100","@s wi.cd8 0","@s wi.rot 0"))
            execute.accept(n,"scoreboard players set "+cmd);
        n.teleportTo(-26.5,109,-132.5);
        execute.accept(n,"function wi:spell/8");
        wi$assert(personal.applyAsInt("firearm")==0,"copied skill cannot see rifle");
        execute.accept(n,"scoreboard players set @s wi.pick 8");
        execute.accept(n,"function wi:cast");
        wi$assert(personal.applyAsInt("firearm")==0,"no free vision without wand");
        n.getInventory().setSelectedSlot(0);
        execute.accept(n,"function wi:wand");
        for(String key:List.of("recover","fatigue","vision","whisper"))execute.accept(n,"scoreboard players set @s wi."+key+" 0");
        execute.accept(n,"scoreboard players set @s wi.max 180");
        execute.accept(n,"scoreboard players set @s wi.mag 20");
        execute.accept(n,"function wi:pulse");execute.accept(n,"function wi:pulse");
        wi$assert(personal.applyAsInt("mp")==96&&personal.applyAsInt("scene")==1&&personal.applyAsInt("nearby")==3&&personal.applyAsInt("firearm")==0,"paid scan sees ice secret without collecting");
        n.getInventory().setSelectedSlot(1);execute.accept(n,"function wi:pulse");
        wi$assert(personal.applyAsInt("vision")==0&&personal.applyAsInt("mp")>96,"stow to recover");
        n.getInventory().setSelectedSlot(0);execute.accept(n,"scoreboard players set @s wi.mp 1");
        execute.accept(n,"function wi:pulse");execute.accept(n,"function wi:click");
        wi$assert(personal.applyAsInt("vision")==2&&personal.applyAsInt("firearm")==0&&personal.applyAsInt("mp")==1,"low mana blocks vision");
        execute.accept(n,"scoreboard players set @s wi.mp 100");
        n.teleportTo(-25.5,109,-132.5);
        s.overworld().getChunkAt(n.blockPosition());
        execute.accept(n,"fill -27 109 -133 -27 111 -133 stone");
        execute.accept(n,"function wi:pulse");execute.accept(n,"function wi:click");
        wi$assert(personal.applyAsInt("firearm")==0,"ice wall blocks gun");
        execute.accept(n,"fill -27 109 -133 -27 111 -133 air");
        execute.accept(n,"function wi:click");
        wi$assert(personal.applyAsInt("firearm")==1&&personal.applyAsInt("mp")==98&&personal.applyAsInt("bullets")==1,"ice corner requires illusion cast");
        n.teleportTo(4.5,180,4.5);
        for(int cell=1;cell<=7;cell++){
            n.teleportTo(-33.5,108,-8*cell-2.5);
            execute.accept(n,"function wi:vision/locate");
            wi$assert(personal.applyAsInt("scene")==19+cell,"vision underground cell "+cell);
        }
        n.teleportTo(4.5,180,4.5);
        for(int seat=8;seat<=11;seat++){
            var role=group.get(seat-1);
            role.setGameMode(GameType.ADVENTURE);role.addTag("wi.staff");role.addTag("wi.actor");
            role.removeTag("wi.dm");role.removeTag("wi.out");role.addTag("wi.n"+seat);
            role.setHealth(20);role.teleportTo(4.5,180,8.5);
            execute.accept(n,"scoreboard players set @s wi.whisper 0");
            execute.accept(n,"execute at @s rotated 0 0 run function wi:click");
            wi$assert(personal.applyAsInt("whisper")==3&&!role.getTags().contains("wi.target"),"personal NPC memory "+seat);
            int memories=0;
            for(int read=0;read<6;read++){
                execute.accept(n,"function wi:vision/npc"+seat);
                memories|=1<<personal.applyAsInt("mem"+seat);
            }
            wi$assert(memories==126,"six distinct memories "+seat);
            role.teleportTo(20,180,20);
        }
        n.getInventory().setSelectedSlot(1);
        wi$assert(wi.Powers.bound(n.getMainHandItem()),"gun bound");
        execute.accept(n,"function wi:click");
        wi$assert(personal.applyAsInt("bullets")==0,"initial round spent");execute.accept(n,"function wi:gun/use");wi$assert(personal.applyAsInt("bullets")==0,"empty gun");
        execute.accept(n,"scoreboard players set #day wi.sys 2");
        execute.accept(n,"function wi:day");execute.accept(n,"function wi:day");
        wi$assert(personal.applyAsInt("bullets")==1,"one bullet each new morning");
        execute.accept(n,"scoreboard players set #day wi.sys 3");execute.accept(n,"function wi:day");
        wi$assert(personal.applyAsInt("bullets")==2,"bullets carry");
        n.teleportTo(4.5,180,4.5);n.setYRot(0);n.setXRot(0);
        paintRecipient=group.get(5);
        paintRecipient.addTag("wi.actor");paintRecipient.addTag("wi.player");paintRecipient.removeTag("wi.out");
        paintRecipient.setGameMode(GameType.ADVENTURE);
        paintRecipient.hasChangedDimension();paintRecipient.getAbilities().invulnerable=false;
        paintRecipient.teleportTo(4.5,180,12.5);paintRecipient.removeAllEffects();paintRecipient.removeTag("wi.dm");
        paintRecipient.removeTag("wi.fallen");paintRecipient.setInvulnerable(false);
        paintRecipient.connection.resetPosition();
        paintRecipient.connection.handleAcceptPlayerLoad(new net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket());
        paintRecipient.setAbsorptionAmount(0);
        execute.accept(paintRecipient,"clear @s");paintRecipient.setHealth(20);paintRecipient.invulnerableTime=0;
        execute.accept(n,"setblock 4 181 8 stone");execute.accept(n,"function wi:click");
        wi$assert(paintRecipient.getHealth()==20&&personal.applyAsInt("bullets")==1,"wall blocks shot but spends bullet");
        execute.accept(n,"setblock 4 181 8 air");n.setXRot(5);execute.accept(n,"function wi:click");
        wi$assert(paintRecipient.getHealth()==8&&!paintRecipient.getTags().contains("wi.shot"),"body 12 and no death flag "+paintRecipient.getHealth()+" pvp="+paintRecipient.canHarmPlayer(n)+" immune="+paintRecipient.isInvulnerableTo(n.level(),n.damageSources().playerAttack(n))+" box "+paintRecipient.getBoundingBox()+" tags "+paintRecipient.getTags()+" ammo "+personal.applyAsInt("bullets"));
        execute.accept(n,"scoreboard players set @s wi.bullets 2");
        paintRecipient.addTag("wi.dm");paintRecipient.invulnerableTime=0;n.setXRot(0);
        execute.accept(n,"function wi:click");
        wi$assert(paintRecipient.getHealth()==8,"ordinary cannot shoot chair");
        paintRecipient.removeTag("wi.dm");paintRecipient.setHealth(20);
        execute.accept(n,"scoreboard players set #started wi.sys 1");
        execute.accept(n,"scoreboard players set #hall wi.sys 1");
        execute.accept(n,"scoreboard players set #phase wi.sys 1");
        paintRecipient.addTag("wi.player");
        var sources=paintRecipient.damageSources();
        wi$assert(wi.Trace.echoCause(paintRecipient,sources.drown())==6&&wi.Trace.echoCause(paintRecipient,sources.magic())==5
            &&wi.Trace.echoCause(paintRecipient,sources.wither())==10&&wi.Trace.echoCause(paintRecipient,sources.fall())==2
            &&wi.Trace.echoCause(paintRecipient,sources.freeze())==12&&wi.Trace.echoCause(paintRecipient,sources.starve())==11,"vision fatal categories");
        wi.Trace.hit(paintRecipient,paintRecipient.damageSources().fall(),2);
        execute.accept(n,"function wi:click");
        wi$assert(!paintRecipient.isAlive()&&Island.score(s,paintRecipient,"revive")==1&&paintRecipient.getTags().contains("wi.gunfall"),"headshot eliminates victim");
        wi$assert(!n.level().getEntities(paintRecipient,paintRecipient.getBoundingBox().inflate(2),
            remains->remains.getTags().contains("wi.reportable")&&remains.getTags().stream().anyMatch(t->t.startsWith("wi.trace.")&&t.contains(".1.")&&(Integer.parseInt(t.substring(t.lastIndexOf('.')+1))&16)!=0)).isEmpty(),"gun death records prior fall");
        wi$assert(!n.level().getEntities(paintRecipient,paintRecipient.getBoundingBox().inflate(2),
            e->e.getTags().equals(java.util.Set.of("wi.memory","wi.why4"))&&!e.hasCustomName()).isEmpty(),"anonymous gun echo");
        execute.accept(paintRecipient,"function wi:memory/write");
        wi$assert(Island.score(s,paintRecipient,"memDone")==0,"no duplicate on respawn");
        execute.accept(n,"function wi:brew/roll");
        execute.accept(n,"clear @s");
        for(int j=0;j<3;j++)execute.accept(n,"function wi:brew/bottle"+j);
        wi$assert(n.getInventory().countItem(Items.CARROT_ON_A_STICK)==3,"three hut elixirs");
        execute.accept(n,"tag @s remove wi.sea");
        execute.accept(n,"scoreboard players set @s wi.escaped 0");
        execute.accept(n,"execute positioned 0 108 0 run function wi:sea/check");
        wi$assert(!n.getTags().contains("wi.sea"),"ice level safe");
        execute.accept(n,"setblock 0 105 0 water");
        execute.accept(n,"execute positioned 0 105.5 0 run function wi:sea/check");
        execute.accept(n,"setblock 0 105 0 air");
        wi$assert(n.isSpectator()&&n.getTags().containsAll(java.util.List.of("wi.out","wi.sea","wi.fallen"))&&personal.applyAsInt("revive")==0,"sea permanent death");
        var lateDose=group.get(4);
        lateDose.setGameMode(GameType.ADVENTURE);lateDose.setHealth(20);
        lateDose.removeTag("wi.out");lateDose.addTag("wi.player");lateDose.addTag("wi.oathActive");
        for(String op:List.of("#phase wi.sys 1","#started wi.sys 1","#ttl wi.sys 2400","@s wi.thorn 2","@s wi.deadline 2400"))execute.accept(lateDose,"scoreboard players set "+op);
        for(int t=0;t<2399;t++)execute.accept(lateDose,"function wi:aj/tick");
        wi$assert(Island.score(s,lateDose,"deadline")==1&&lateDose.isAlive(),"drink allowed until last tick");
        execute.accept(lateDose,"function wi:aj/tick");
        lateDose=reviveAt.apply(4);
        wi$assert(lateDose.isSpectator()&&lateDose.getTags().contains("wi.out"),"missed drink permanent death");
        var overdue=group.get(3);
        overdue.setGameMode(GameType.ADVENTURE);
        overdue.removeTag("wi.out");overdue.addTag("wi.player");
        execute.accept(overdue,"scoreboard players set #phase wi.sys 1");
        execute.accept(overdue,"scoreboard players set #started wi.sys 1");
        execute.accept(overdue,"scoreboard players set #ttl wi.sys 1");
        execute.accept(overdue,"scoreboard players set @s wi.thorn 3");
        execute.accept(overdue,"scoreboard players set @s wi.deadline 1");
        execute.accept(overdue,"function wi:aj/tick");
        overdue=reviveAt.apply(3);
        wi$assert(overdue.isSpectator()&&overdue.getTags().contains("wi.out"),"expired oath permanent death");
        for(int i=1;i<12;i++)s.getPlayerList().remove(group.get(i));
        s.getPlayerList().remove(n); channel.finishAndReleaseAll();
        System.out.println("WI-QA DONE");
    }
}
