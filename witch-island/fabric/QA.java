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
        net.minecraft.gametest.Main.main(args);ci.cancel();
    }
}
@Mixin(MinecraftServer.class)
abstract class QA {
    private boolean wi$ran;
    private void wi$assert(boolean ok,String what) {
        if(!ok) throw new AssertionError("FAILED: "+what);
        System.out.println("WI-QA OK "+what);
    }
    @Inject(method="method_3748",at=@At("TAIL"),remap=false)
    private void wi$test(java.util.function.BooleanSupplier progress,CallbackInfo ci) {
        if(wi$ran)return;
        var s=(MinecraftServer)(Object)this;
        if(s.getScoreboard().getObjective("wi.fly")==null)return;
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add 0 0");
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add -32 -19");
        s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"forceload add 3 -91 9 -67");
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
        java.util.function.BiConsumer<ServerPlayer,Integer> openCache=(who,j)->{
            var box=new net.minecraft.core.BlockPos(-20,j==1?125:126,j==1?-15:-17);
            who.teleportTo(-18.5,125,box.getZ()+.5);
            who.level().getChunkAt(box);
            s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),"setblock -20 "+box.getY()+" "+box.getZ()+(j==1?" chest":" barrel"));
            who.gameMode.useItemOn(who,who.level(),ItemStack.EMPTY,net.minecraft.world.InteractionHand.MAIN_HAND,
                new net.minecraft.world.phys.BlockHitResult(box.getCenter(),net.minecraft.core.Direction.EAST,box,false));
            who.closeContainer();
        };
        if(Boolean.getBoolean("wi.solo")){
            var n=p;
            java.util.function.BiConsumer<ServerPlayer,String> execute=(who,cmd)->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(who).withPosition(who.position()),cmd);
            run.accept("scoreboard players set #hall wi.sys 1");
            run.accept("function wi:hall/arrive");run.accept("function wi:join/1");run.accept("wi_form 1a3333301");
            run.accept("function wi:hall/start");
            wi$assert(n.getTags().contains("wi.player")&&!n.getTags().contains("wi.waiting"),"solo start");
            var bag=n.getInventory();
            for(int k=0;k<9;k++)if("wi:lens".equals(String.valueOf(bag.getItem(k).get(net.minecraft.core.component.DataComponents.ITEM_MODEL))))bag.setSelectedSlot(k);
            int[][] spots={{-15,-36},{15,-45},{16,-25},{-26,5},{-12,-20}};
            for(int j=0;j<5;j++){
                n.teleportTo(spots[j][0]+.5,125,spots[j][1]+.5);
                n.level().getChunkAt(n.blockPosition());
                execute.accept(n,"function wi:field/pulse");
                execute.accept(n,"scoreboard players set @s wi.use 1");
                execute.accept(n,"function wi:tick");
                wi$assert(bag.countItem(Items.AMETHYST_SHARD)==0&&Island.score(s,n,"hint"+j)==1,"solo public lead only "+j);
                int[][] stations={{-15,-40},{12,-45},{17,-22},{-30,5},{-9,-20}};
                n.teleportTo(stations[j][0]+.5,125,stations[j][1]+.5);
                for(int op:new int[]{300,340+j,350+j,370+j}){
                    execute.accept(n,"scoreboard players set @s wi "+op);
                    execute.accept(n,"function wi:input");
                }
                wi$assert(Island.score(s,n,"task"+j)==1&&Island.score(s,n,"daily"+j)==3,"solo NPC issued "+j);
                n.teleportTo(spots[j][0]+.5,125,spots[j][1]+.5);
                if(j==1||j==3)openCache.accept(n,j);else execute.accept(n,"function wi:click");
                n.teleportTo(stations[j][0]+.5,125,stations[j][1]+.5);
                for(int op:new int[]{360+j,360+j,350+j,380+j}){
                    execute.accept(n,"scoreboard players set @s wi "+op);
                    execute.accept(n,"function wi:input");
                }
                wi$assert(Island.score(s,n,"bond"+j)==3,"solo bond "+j);
                wi$assert(Island.score(s,n,"task"+j)==3&&bag.countItem(Items.PAPER)==j+1&&bag.countItem(Items.AMETHYST_SHARD)==0,"solo single reward "+j);
            }
            execute.accept(n,"scoreboard players set @s wi 388");execute.accept(n,"function wi:input");
            wi$assert(Island.score(s,n,"personal")==0&&Island.score(s,n,"story")==0&&Island.score(s,n,"grade")==85,"solo preview leaves play intact");
            s.getPlayerList().remove(n);channel.finishAndReleaseAll();
            System.out.println("WI-QA DONE");
            return;
        }
        run.accept("scoreboard players set @s wi.seat 1");
        for(int spell=1;spell<=13;spell++){
            run.accept("scoreboard players set @s wi.pick "+spell);
            run.accept("function wi:wand");run.accept("function wi:wand");
            wi$assert(p.getInventory().countItem(Items.CARROT_ON_A_STICK)==1&&("wi:spell"+spell).equals(String.valueOf(p.getInventory().getItem(0).get(net.minecraft.core.component.DataComponents.ITEM_MODEL))),"unique wand by spell "+spell);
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
        run.accept("wi_form 144444411");
        wi$assert(p.getTags().contains("wi.draft")&&!p.getTags().contains("wi.player"),"reject 24 point form");
        run.accept("wi_form 154444411");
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
        run.accept("function wi:camera/shoot");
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
        run.accept("function wi:test/12");run.accept("execute at @s run function wi:camera/shoot");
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
        s.getCommands().performPrefixedCommand(src2,"function wi:out");
        wi$assert(n.level().getEntities(n,n.getBoundingBox().inflate(2),e->e.getTags().contains("wi.corpse")).size()==1,"one permanent body");
        // Discard the fixtures before reset can leave dying mannequins in the test save.
        for(var body:n.level().getEntities(n,n.getBoundingBox().inflate(32),e->e.getTags().contains("wi.corpse")))body.discard();
        n.removeTag("wi.out");n.setGameMode(GameType.ADVENTURE);
        java.util.function.BiConsumer<ServerPlayer,String> execute=(who,cmd)->s.getCommands().performPrefixedCommand(s.createCommandSourceStack().withEntity(who).withPosition(who.position()),cmd);
        execute.accept(n,"function wi:reset");execute.accept(n,"function wi:init");
        execute.accept(n,"scoreboard players set #hall wi.sys 1");
        execute.accept(n,"clear @s");execute.accept(n,"function wi:hall/arrive");
        execute.accept(n,"function wi:join/1");execute.accept(n,"wi_form 1a3333301");
        wi$assert(n.getTags().contains("wi.waiting")&&n.getInventory().countItem(Items.WRITTEN_BOOK)==0,"ten point stat and no pregame guide");
        execute.accept(n,"function wi:hall/start");
        wi$assert(!n.getTags().contains("wi.player"),"incomplete lobby blocked");
        var gone=Island.spawn(s,n);gone.removeTag("wi.bot");
        execute.accept(gone,"function wi:init");
        java.util.function.BiConsumer<ServerPlayer,Integer> choose=(who,choice)->{
            execute.accept(who,"scoreboard players set @s wi "+choice);
            execute.accept(who,"function wi:input");
        };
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
        execute.accept(gone,"wi_form 254444401");execute.accept(n,"wi_form 1a3333301");
        wi$assert(gone.getTags().contains("wi.waiting")&&n.getTags().contains("wi.draft"),"first submitted spell wins even in reverse player order");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi.hp")).value()==10,"conflict preserves points");
        wi$assert(s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi.pick")).value()==0,"conflict clears rejected spell");
        choose.accept(gone,270);
        execute.accept(n,"wi_form 1a3333301");
        wi$assert(n.getTags().contains("wi.waiting"),"withdrawal frees spell for retry");
        choose.accept(gone,12);
        execute.accept(gone,"wi_form 254444402");
        wi$assert(gone.getTags().contains("wi.waiting"),"player ready before disconnect");
        s.getPlayerList().remove(gone);
        wi$assert(!gone.getTags().contains("wi.waiting"),"offline reservation released");
        List<ServerPlayer> group=new ArrayList<>();group.add(n);
        for(int seat=2;seat<=12;seat++){
            var q=Island.spawn(s,n);group.add(q);
            q.removeTag("wi.bot");q.removeTag("wi.actor");q.removeTag("wi.test");
            execute.accept(q,"function wi:init");
            if(seat<=7){
                execute.accept(q,"function wi:join/"+seat);
                execute.accept(q,"wi_form "+seat+"5444440"+seat);
            }else{
                execute.accept(q,"scoreboard players set @s wi "+(252+seat));execute.accept(q,"function wi:input");
            }
            wi$assert(q.getTags().contains("wi.waiting")&&q.getInventory().countItem(Items.WRITTEN_BOOK)==0,"waiting seat "+seat);
        }
        execute.accept(group.get(11),"scoreboard players set @s wi.seat 11");
        execute.accept(n,"function wi:hall/start");
        wi$assert(n.getTags().contains("wi.waiting"),"duplicate blocked");
        execute.accept(group.get(11),"scoreboard players set @s wi.seat 12");
        group.get(11).addTag("wi.bot");execute.accept(n,"function wi:hall/start");
        wi$assert(n.getTags().contains("wi.waiting"),"practice dummy blocked");group.get(11).removeTag("wi.bot");
        wi$assert(n.getX()==40.5 && n.getY()==108 && n.getZ()==-16.5,"lobby start");
        var at=new net.minecraft.core.BlockPos(40,109,-10);
        n.level().getChunkAt(at);
        s.getCommands().performPrefixedCommand(src2,"setblock 40 109 -9 black_concrete");
        s.getCommands().performPrefixedCommand(src2,"setblock 40 109 -10 stone_button[face=wall,facing=north]");
        n.teleportTo(40.5,108,-12.5);
        n.gameMode.useItemOn(n,n.level(),net.minecraft.world.item.ItemStack.EMPTY,net.minecraft.world.InteractionHand.MAIN_HAND,
            new net.minecraft.world.phys.BlockHitResult(at.getCenter(),net.minecraft.core.Direction.NORTH,at,false));
        wi$assert(n.getX()==-33.5 && n.getZ()==-10.5,"real lobby button selects actor");
        for(int seat=1;seat<=12;seat++){
            var q=group.get(seat-1);
            wi$assert(q.getInventory().countItem(Items.WRITTEN_BOOK)==1&&!q.getTags().contains("wi.waiting"),"one guide per seat "+seat);
            if(seat<=7)wi$assert(q.getX()==-33.5&&q.getY()==108&&q.getZ()==-8*seat-2.5,"bunk "+seat);
            else wi$assert(q.getTags().contains(seat==12?"wi.dm":"wi.n"+seat),"actor "+seat);
        }
        execute.accept(n,"function wi:hall/start");
        wi$assert(n.getInventory().countItem(Items.WRITTEN_BOOK)==1,"no repeated kickoff");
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
        int[][] places={{-15,-40},{12,-45},{17,-22},{-30,5},{-9,-20}};
        for(int j=0;j<5;j++){
            var staff=group.get(7+j);
            wi$assert(staff.getX()==places[j][0]+.5&&staff.getZ()==places[j][1]+.5,"staff room "+j);
            choose.accept(staff,301);
            if(j==4)choose.accept(staff,314);
            choose.accept(staff,323);
            wi$assert(n.getInventory().countItem(Items.PAPER)==j,"no premature prize "+j);
            choose.accept(n,350+j);choose.accept(staff,321);choose.accept(staff,334);
            wi$assert(Island.score(s,n,"task"+j)==0&&Island.score(s,n,"bond"+j)==0,"locked before lead and early bond denied "+j);
            if(j==1||j==3)openCache.accept(n,j);
            wi$assert(Island.score(s,n,"find"+j)==0,"no cache before issue "+j);
            int[][] clues={{-15,-36},{15,-45},{16,-25},{-26,5},{-12,-20}};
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
            choose.accept(n,350+j);choose.accept(n,360+j);
            wi$assert(Island.score(s,n,"task"+j)==0,"player cannot self-issue "+j);
            choose.accept(staff,321);choose.accept(staff,322);
            wi$assert(Island.score(s,n,"task"+j)==1,"reject missing evidence "+j);
            if(j==1||j==3){
                openCache.accept(group.get(1),j);
                wi$assert(Island.score(s,group.get(1),"find"+j)==0,"other player cannot loot "+j);
                openCache.accept(n,j);openCache.accept(n,j);
            }else{execute.accept(n,"function wi:click");execute.accept(n,"function wi:click");}
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==1,"single discovery "+j);
            n.teleportTo(40.5,108,-12.5);choose.accept(n,360+j);
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==1,"remote handover denied "+j);
            n.teleportTo(staff.getX(),125,staff.getZ());choose.accept(n,360+j);choose.accept(n,360+j);
            wi$assert(pack.countItem(Items.AMETHYST_SHARD)==0&&Island.score(s,n,"find"+j)==2,"handover "+j);
            choose.accept(staff,322);choose.accept(staff,323);choose.accept(staff,323);
            wi$assert(n.getInventory().countItem(Items.PAPER)==j+1,"single prize "+j);
            choose.accept(staff,326);choose.accept(staff,327);
            wi$assert(Island.score(s,n,"daily"+j)==1,"need actual daily report "+j);
            choose.accept(n,370+j);choose.accept(staff,327);choose.accept(staff,327);
            choose.accept(staff,334);choose.accept(n,380+j);choose.accept(staff,335);choose.accept(staff,335);
            wi$assert(Island.score(s,n,"daily"+j)==3&&Island.score(s,n,"bond"+j)==3,"daily and relationship "+j);
            choose.accept(staff,324);
            wi$assert(s.getScoreboard().getPlayerScoreInfo(n,s.getScoreboard().getObjective("wi.favor"+j)).value()==4,"private favor "+j);
        }
        wi$assert(Island.score(s,n,"grade")==85,"ordinary points capped and five personal story credits");
        execute.accept(n,"scoreboard players set @s wi.grade 50");
        execute.accept(n,"scoreboard players set #day wi.sys 2");
        var secretary=group.get(7);
        choose.accept(secretary,302);choose.accept(secretary,311);choose.accept(secretary,321);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(group.get(1),s.getScoreboard().getObjective("wi.task1")).value()==0,"staff cannot edit another branch");
        choose.accept(group.get(11),302);choose.accept(group.get(11),311);choose.accept(group.get(11),321);
        wi$assert(s.getScoreboard().getPlayerScoreInfo(group.get(1),s.getScoreboard().getObjective("wi.task1")).value()==1,"warden cross-check");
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
        execute.accept(dm,"wi_reason 1 5 协助同伴");
        execute.accept(dm,"wi_reason 1 -1 误判修正");
        wi$assert(personal.applyAsInt("grade")==54,"reason command adjusts score");
        execute.accept(secretary,"wi_reason 1 5 越权");
        execute.accept(n,"wi_reason 1 5 越权");
        wi$assert(personal.applyAsInt("grade")==54,"only chair reason command");
        execute.accept(dm,"wi_reason 1 3 非法幅度");
        wi$assert(personal.applyAsInt("grade")==54,"invalid delta rejected");
        var review=s.getCommandStorage().get(net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","review"));
        var history=review.getListOrEmpty("history");
        wi$assert(history.size()==2&&history.getCompoundOrEmpty(0).getStringOr("reason","").equals("误判修正")
            &&history.getCompoundOrEmpty(0).getIntOr("after",0)==54&&history.getCompoundOrEmpty(1).getIntOr("before",0)==50,
            "reason history newest first");
        wi$assert(review.getListOrEmpty("seat1").size()==2&&review.getListOrEmpty("day1").size()==2
            &&review.getListOrEmpty("day2").isEmpty(),"review filters by seat and day");
        control.accept(414);wi$assert(personal.applyAsInt("wanted")==1,"wanted");
        control.accept(415);wi$assert(personal.applyAsInt("wanted")==0,"clear wanted");
        control.accept(430);wi.Powers.tick(dm);wi$assert(dm.getAbilities().mayfly,"chair flight");
        control.accept(431);wi.Powers.tick(dm);wi$assert(!dm.getAbilities().mayfly,"chair lands");
        control.accept(434);wi$assert(dm.isSpectator(),"chair watches");
        control.accept(435);wi$assert(!dm.isSpectator()&&dm.getX()==-8.5,"chair returns");
        control.accept(421);execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("remain")==1800,"pause clock");
        control.accept(423);execute.accept(dm,"function wi:warden/tick");control.accept(424);
        wi$assert(global.applyAsInt("remain")==2098,"double clock and extend");
        // 0.8 schedule: day ends into night rest, two-minute notice, night-only meeting,
        // dawn only from the rest timer, ending room after the final review.
        control.accept(426);control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==1&&global.applyAsInt("announced")==0,"meetings need night");
        control.accept(425);control.accept(455);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("remain")==300&&global.applyAsInt("announced")==0,"end day starts night");
        wi$assert(Math.abs(n.getX()+33.5)<.1&&Math.abs(n.getZ()+10.5)<.1,"rest returns player to cell");
        control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==2,"start needs notice");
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
        control.accept(451);control.accept(450);
        wi$assert(personal.applyAsInt("ruling")==1,"appeal and grade carry");
        control.accept(427);control.accept(457);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("remain")==300&&global.applyAsInt("announced")==0&&global.applyAsInt("pause")==0,"meeting ends into the same night");
        control.accept(426);
        wi$assert(global.applyAsInt("announced")==1,"announce again in the same night");
        for(int j=0;j<120;j++)execute.accept(dm,"function wi:warden/tick");
        control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==3,"second meeting same night");
        control.accept(427);control.accept(457);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("remain")==300,"meeting time not counted");
        for(int j=0;j<300;j++)execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("day")==2&&global.applyAsInt("phase")==1&&global.applyAsInt("remain")==1500,"dawn after rest");
        wi$assert(personal.applyAsInt("daily0")==0&&personal.applyAsInt("bond0")==3&&personal.applyAsInt("task0")==3,"only daily refreshes");
        control.accept(439);
        wi$assert(global.applyAsInt("phase")==2&&global.applyAsInt("remain")==300,"patrol night enters night phase");
        control.accept(438);
        wi$assert(global.applyAsInt("phase")==2,"night blocks manual daylight");
        control.accept(426);
        for(int j=0;j<120;j++)execute.accept(dm,"function wi:warden/tick");
        control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==3,"second night meeting");
        control.accept(427);control.accept(457);
        for(int j=0;j<300;j++)execute.accept(dm,"function wi:warden/tick");
        wi$assert(global.applyAsInt("day")==3&&global.applyAsInt("phase")==1&&global.applyAsInt("remain")==1200,"third day");
        control.accept(425);control.accept(455);
        control.accept(426);
        for(int j=0;j<120;j++)execute.accept(dm,"function wi:warden/tick");
        control.accept(428);control.accept(458);
        wi$assert(global.applyAsInt("phase")==3,"final meeting starts");
        control.accept(427);control.accept(457);
        wi$assert(global.applyAsInt("phase")==4&&global.applyAsInt("day")==3,"final review ends in ending room");
        wi$assert(Math.abs(n.getX()+594.5)<.1&&Math.abs(n.getZ()-175.5)<.1&&Math.abs(dm.getX()+588.5)<.1,"ending gathers everyone");
        wi$assert(global.applyAsInt("ending")==0,"ending not yet announced");
        wi$assert(personal.applyAsInt("story")==1&&Island.score(s,group.get(1),"story")==0,"independent story epilogues");
        wi$assert(personal.applyAsInt("personal")==6,"release does not clear jail record");
        control.accept(475);wi$assert(global.applyAsInt("ending")==0,"cannot bypass graduation checks");
        control.accept(600);control.accept(607);control.accept(608);control.accept(472);
        wi$assert(global.applyAsInt("ending")==3,"automatic fallback signed");
        control.accept(470);

        wi$assert(global.applyAsInt("ending")==3&&personal.applyAsInt("informed")==1,"ending locked and delivered");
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
        execute.accept(n,"scoreboard players set @s wi.rot 800");execute.accept(n,"function wi:final/assess");
        wi$assert(personal.applyAsInt("personal")==7,"80 percent excluded");
        execute.accept(n,"scoreboard players set @s wi.rot 799");execute.accept(n,"function wi:final/assess");
        for(int k=601;k<=605;k++)control.accept(k);
        control.accept(476);
        wi$assert(global.applyAsInt("ending")==0,"companion ending requires its own confirmation");
        control.accept(608);control.accept(475);
        wi$assert(global.applyAsInt("ending")==6,"graduation after seven passes and signed facts");
        execute.accept(dm,"scoreboard players set #ending wi.sys 0");
        control.accept(606);control.accept(608);control.accept(476);
        wi$assert(global.applyAsInt("ending")==7,"eighth graduate");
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
        var visitor=group.get(8);
        visitor.kill(visitor.level());
        visitor=reviveAt.apply(8);
        wi$assert(!visitor.isSpectator()&&visitor.getTags().contains("wi.n9")&&visitor.getX()==12.5&&visitor.getInventory().countItem(Items.CARROT_ON_A_STICK)==1,"NPC returns to desk with tool");
        var targetPlayer=group.get(1);
        execute.accept(targetPlayer,"scoreboard players set @s wi.witch 1");
        targetPlayer.addTag("wi.witch");
        targetPlayer.kill(targetPlayer.level());
        targetPlayer=reviveAt.apply(1);
        wi$assert(!targetPlayer.isSpectator()&&Island.score(s,targetPlayer,"dead")==1&&Island.score(s,targetPlayer,"task1")==1,"witch environmental death keeps task");
        execute.accept(targetPlayer,"scoreboard players set @s wi.dead 2");
        execute.accept(targetPlayer,"scoreboard players set @s wi.witch 0");
        targetPlayer.removeTag("wi.witch");
        var attacker=group.get(2);
        execute.accept(attacker,"scoreboard players set @s wi.witch 1");attacker.addTag("wi.witch");
        Island.tick(s);
        targetPlayer.invulnerableTime=0;
        targetPlayer.setHealth(0);targetPlayer.die(targetPlayer.damageSources().playerAttack(attacker));
        targetPlayer=reviveAt.apply(1);
        wi$assert(targetPlayer.isSpectator()&&targetPlayer.getTags().contains("wi.out")&&!targetPlayer.getTags().contains("wi.blocked")&&targetPlayer.getX()>-400,"witch kill beats third death, no early end island");
        visitor.invulnerableTime=0;
        visitor.setHealth(0);visitor.die(visitor.damageSources().playerAttack(attacker));
        visitor=reviveAt.apply(8);
        wi$assert(visitor.isSpectator()&&visitor.getTags().contains("wi.out"),"witch kill puts NPC in spectator");
        execute.accept(dm,"scoreboard players set #phase wi.sys 4");
        execute.accept(dm,"function wi:warden/endgather");
        wi$assert(visitor.getY()==137&&targetPlayer.getY()==137&&targetPlayer.getX()<-580&&visitor.getX()<-580&&!visitor.isSpectator()&&!targetPlayer.isSpectator(),"observers reunite indoors at final gathering");
        for(int i=1;i<12;i++)s.getPlayerList().remove(group.get(i));
        s.getPlayerList().remove(n); channel.finishAndReleaseAll();
        System.out.println("WI-QA DONE");
    }
}
