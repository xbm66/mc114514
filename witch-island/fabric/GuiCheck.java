package wi.guicheck;

import com.mojang.blaze3d.platform.Window;
import java.io.File;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.input.MouseButtonInfo;
import net.minecraft.client.gui.screens.dialog.DialogConnectionAccess;
import net.minecraft.client.gui.screens.dialog.DialogScreens;
import net.minecraft.core.Holder;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.ServerLinks;
import net.minecraft.server.dialog.ActionButton;
import net.minecraft.server.dialog.CommonButtonData;
import net.minecraft.server.dialog.CommonDialogData;
import net.minecraft.server.dialog.Dialog;
import net.minecraft.server.dialog.DialogAction;
import net.minecraft.server.dialog.MultiActionDialog;
import net.minecraft.server.dialog.action.StaticAction;
import org.lwjgl.glfw.GLFW;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import wi.CardScreen;
import wi.checkutil.WiDialogAccess;
import java.util.List;
import java.util.Optional;

@Mixin(Window.class)
abstract class HiddenWindow {
    @Inject(method="<init>",at=@At(value="INVOKE",target="Lorg/lwjgl/glfw/GLFW;glfwCreateWindow(IILjava/lang/CharSequence;JJ)J",remap=false))
    private void wi$hide(CallbackInfo ci){
        GLFW.glfwWindowHint(GLFW.GLFW_VISIBLE,GLFW.GLFW_FALSE);
    }
}

@Mixin(Minecraft.class)
abstract class GuiCheck {
    private int wi$frames;
    private static void wi$check(boolean ok,String label){
        if(!ok)throw new AssertionError(label);
    }
    private static void wi$click(Screen screen,Button button){
        var event=new MouseButtonEvent(button.getX()+button.getWidth()/2.0,
            button.getY()+button.getHeight()/2.0,new MouseButtonInfo(0,0));
        screen.mouseClicked(event,false);
        screen.mouseReleased(event);
    }
    private static void wi$exercise(Screen screen,int width,int height){
        screen.resize(width,height);
        var buttons=screen.children().stream().map(Button.class::cast).toList();
        wi$check(buttons.size()==31,"button count");
        for(var b:buttons){
            wi$check(b.getX()>=0&&b.getY()>=0&&b.getX()+b.getWidth()<=width&&b.getY()+b.getHeight()<=height,"clipped button");
            for(var other:buttons)if(other!=b)
                wi$check(b.getX()+b.getWidth()<=other.getX()||other.getX()+other.getWidth()<=b.getX()||
                    b.getY()+b.getHeight()<=other.getY()||other.getY()+other.getHeight()<=b.getY(),"overlap");
        }
        var submit=buttons.get(30);
        wi$click(screen,buttons.get(15)); // 重配
        for(int i=0;i<14;i+=2){
            var minus=buttons.get(i);
            var plus=buttons.get(i+1);
            wi$check(!minus.active&&plus.active,"zero");
            for(int j=0;j<22;j++)wi$click(screen,plus);
            wi$check(!plus.active&&minus.active,"twenty");
            for(int j=0;j<22;j++)wi$click(screen,minus);
            wi$check(!minus.active&&plus.active,"back to zero");
        }
        wi$click(screen,buttons.get(14)); // 均衡
        wi$click(screen,buttons.get(1));
        wi$check(!buttons.get(1).active&&!submit.active,"needs a spell");
        wi$click(screen,buttons.get(16));
        wi$check(!submit.active&&!buttons.get(16).active,"claimed spell disabled");
        wi$check(buttons.get(16).getMessage().getString().endsWith("已占"),"claimed label");
        for(int i=17;i<=28;i++){
            var spell=buttons.get(i);
            wi$check(spell.active,"free spell");
            wi$click(screen,spell);
            wi$check(!spell.active&&submit.active,"spell selected");
            wi$check(spell.getMessage().getString().endsWith("已选"),"selected label");
            wi$check(Minecraft.getInstance().font.width(spell.getMessage())<=spell.getWidth()-4,"label too wide");
        }
        wi$click(screen,buttons.get(0));
        wi$check(!submit.active,"39 points");
        wi$click(screen,buttons.get(11));
        wi$check(submit.active,"40 points");
        System.out.println("WI-GUI OK "+width+"x"+height);
    }
    private static void wi$allDialogs(Minecraft mc){
        int actions=0,exits=0;
        try{
            var pages=com.google.gson.JsonParser.parseString(java.nio.file.Files.readString(java.nio.file.Path.of("dialogs.json"))).getAsJsonObject();
            for(var entry:pages.entrySet()){
                String key=entry.getKey();
                var json=entry.getValue().getAsJsonObject();
                if(json.has("inputs"))for(var value:json.getAsJsonArray("inputs")){
                    var input=value.getAsJsonObject();
                    input.addProperty("initial",input.get("key").getAsString().equals("delta")?"10":"测试 文本");
                }
                var dialog=Dialog.DIRECT_CODEC.parse(com.mojang.serialization.JsonOps.INSTANCE,json).getOrThrow();
                var access=new WiDialogAccess();
                Screen screen=DialogScreens.createFromData(dialog,null,access);
                mc.setScreen(screen);
                var rows=json.getAsJsonArray("actions");
                for(int i=0;i<=rows.size();i++){
                    boolean exit=i==rows.size();
                    var row=exit?json.getAsJsonObject("exit_action"):rows.get(i).getAsJsonObject();
                    if(row==null||!row.has("action"))continue;
                    var l=row.get("label");
                    String label=l.isJsonObject()?l.getAsJsonObject().get("text").getAsString():l.getAsString();
                    var action=row.getAsJsonObject("action");
                    String cmd=action.get(action.has("template")?"template":"command").getAsString().substring(1)
                        .replace("$(delta)","10").replace("$(reason)","测试 文本").replace("$(line)","测试 文本").replace("$(goal)","测试 文本");
                    Button found=null;
                    var pending=new java.util.ArrayDeque<net.minecraft.client.gui.components.events.GuiEventListener>(screen.children());
                    while(!pending.isEmpty()){
                        var w=pending.removeFirst();
                        if(w instanceof Button b&&b.getMessage().getString().equals(label)){found=b;break;}
                        if(w instanceof net.minecraft.client.gui.components.events.ContainerEventHandler container)pending.addAll(container.children());
                    }
                    if(found==null)throw new AssertionError("missing button "+key+" / "+label);
                    access.commands.clear();
                    found.onPress(new MouseButtonInfo(0,0));
                    if(!access.commands.equals(List.of(cmd)))throw new AssertionError("bad action "+key+" / "+label+" "+access.commands+" expected "+cmd);
                    if(exit)exits++;else actions++;
                }
            }
            System.out.println("WI-GUI dialogs "+pages.size()+" actions "+actions+" exits "+exits);
        }catch(java.io.IOException e){throw new RuntimeException(e);}
    }
    private static void wi$dialogCheck(Minecraft mc){
        DialogScreens.bootstrap();
        wi$allDialogs(mc);
        var access=new WiDialogAccess();
        var common=new CommonDialogData(Component.literal("✦  调查簿  /  顺利毕业"),Optional.empty(),true,false,DialogAction.NONE,List.of(),List.of());
        ActionButton action=new ActionButton(new CommonButtonData(Component.literal("子页"),100),
            Optional.of(new StaticAction(new ClickEvent.RunCommand("/trigger wi set 401"))));
        ActionButton exit=new ActionButton(new CommonButtonData(Component.literal("返回上一页"),200),
            Optional.of(new StaticAction(new ClickEvent.RunCommand("/trigger wi set 400"))));
        var rows=java.util.stream.Stream.of("日常联系","进度与来信","随身物品","评审记录").map(s->new ActionButton(new CommonButtonData(Component.literal(s),143),Optional.of(new StaticAction(new ClickEvent.RunCommand("/trigger wi set 850"))))).toList();
        var dialog=new MultiActionDialog(common,rows,Optional.of(exit),2);
        var screen=DialogScreens.createFromData(dialog,null,access);
        wi$check(screen!=null&&wi.Desk.themed(screen),"dialog screen created");
        mc.setScreen(screen);
        screen.resize(mc.getWindow().getGuiScaledWidth(),mc.getWindow().getGuiScaledHeight());
        Button back=null;
        for(var w:screen.children())if(w instanceof Button b){
            if(b.getMessage().getString().equals("返回上一页"))back=b;
        }
        wi$check(back!=null,"dialog back button shown");
        wi$click(screen,back);
        wi$check(access.commands.contains("trigger wi set 400")&&access.after!=null,"dialog back button runs command without closing");
        System.out.println("WI-GUI DIALOG OK");
    }
    @Inject(method="method_1523",at=@At("TAIL"),remap=false)
    private void wi$frame(boolean tick,CallbackInfo ci){
        var mc=(Minecraft)(Object)this;
        if(mc.getOverlay()!=null||mc.screen==null)return;
        if(++wi$frames==1)mc.setScreen(new net.minecraft.client.gui.screens.TitleScreen(false));
        if(wi$frames==4){
            wi$check(mc.getSoundManager().getSoundEvent(net.minecraft.resources.Identifier.parse("wi:rice"))!=null,"rice record loaded");
            var library=new net.minecraft.client.sounds.SoundBufferLibrary(mc.getResourceManager());
            wi.RecordSound.seek=153500;
            try(var sample=library.getStream(net.minecraft.resources.Identifier.parse("wi:sounds/rice.ogg"),false).join()){
                wi$check(sample.getFormat().getChannels()==1,"mono spatial record");
                int left=sample.read(180000).remaining();
                wi$check(left>74000&&left<100000,"resume at 153.5s, remaining bytes "+left);
                System.out.println("WI-GUI RECORD SEEK "+left);
            }catch(java.io.IOException ex){throw new RuntimeException(ex);}
            finally{wi.RecordSound.seek=0;library.clear();}
            if(System.getenv("WI_LOCAL_BGM")!=null){
                for(String cue:"arrival day deep night last witch review graduate loop".split(" ")){
                    var id=net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","bgm."+cue);
                    wi$check(mc.getSoundManager().getSoundEvent(id)!=null,"scene "+cue);
                    wi.CardScreen.musicCue(mc,cue);
                    wi$check(mc.getMusicManager().isPlayingMusic(new net.minecraft.sounds.Music(net.minecraft.core.Holder.direct(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(id)),0,0,true)),"start "+cue);
                }
                System.out.println("WI-GUI 9 music events loaded");
            }
            wi$check(mc.screen.children().stream().anyMatch(b->b instanceof wi.Desk.Ink),"custom title");
            Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{try(img){img.writeToFile(new File("moon.png"));}catch(Exception ex){throw new RuntimeException(ex);}});
            mc.setScreen(new net.minecraft.client.gui.screens.worldselection.SelectWorldScreen(mc.screen));
        }
        if(wi$frames==12){
            Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{try(img){img.writeToFile(new File("worlds.png"));}catch(Exception ex){throw new RuntimeException(ex);}});
            mc.setScreen(new net.minecraft.client.gui.screens.options.OptionsScreen(mc.screen,mc.options));
        }
        if(wi$frames==19){
            wi$check(wi.Desk.themed(mc.screen),"options");
            Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{try(img){img.writeToFile(new File("options.png"));}catch(Exception ex){throw new RuntimeException(ex);}});
            mc.setScreen(new net.minecraft.client.gui.screens.multiplayer.JoinMultiplayerScreen(mc.screen));
        }
        if(wi$frames==28){
            wi$check(wi.Desk.themed(mc.screen),"multiplayer");
            Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{try(img){img.writeToFile(new File("online.png"));}catch(Exception ex){throw new RuntimeException(ex);}});
            wi$dialogCheck(mc);
        }
        if(wi$frames==32)Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{try(img){img.writeToFile(new File("book.png"));}catch(Exception ex){throw new RuntimeException(ex);}});
        if(wi$frames<=32)return;
        wi$frames-=31;
        if(wi$frames==2){
            for(int[] size:new int[][]{{320,240},{427,240},{640,360},{854,480}}){
                wi.Desk.update(mc,"wi:desk:1|1|4|1|0|1|2|3|0|"+"10 ♥|打扫|||".repeat(4)+"");
                for(int page=0;page<9;page++){
                    Screen desk=new wi.Desk(page);mc.setScreen(desk);desk.resize(size[0],size[1]);
                    if(page==0){
                        wi$click(desk,(Button)desk.children().get(3));wi$check(mc.screen==desk,"journal navigation");
                    }
                    for(var widget:desk.children())if(widget instanceof Button b)
                        wi$check(b.getX()>=0&&b.getY()>=0&&b.getRight()<=size[0]&&b.getBottom()<=size[1],"journal button inside screen");
                }
                for(int eligible=0;eligible<2;eligible++){
                    wi.Desk.update(mc,"wi:desk:1|1|4|1|0|1|2|3|0|"+"10 ♥|打扫|||".repeat(4)+"|5|"+eligible);
                    Screen trial=new wi.Desk(0);mc.setScreen(trial);trial.resize(size[0],size[1]);
                    wi$check(trial.children().size()==4+eligible,"ballot action only for jurors");
                }
                for(int seat=1;seat<=12;seat++)for(int phase=0;phase<=7;phase++){
                    String row=seat==1?"10 ♥||密室印章||":"10 ♥|打扫|||";
                    wi.Desk.update(mc,"wi:desk:"+seat+"|1|4|1|0|1|2|3|0|"+row.repeat(4)+"|"+phase+"|"+(phase==7&&seat==12||phase>=5&&phase<=6&&seat<12?1:0)+"|0|白昼 05:00|"+(seat==1?1:0));
                    Screen screen=new wi.Desk(0);mc.setScreen(screen);screen.resize(size[0],size[1]);
                    for(var w:screen.children())if(w instanceof Button b){
                        wi$check(b.getX()>=0&&b.getY()>=0&&b.getRight()<=size[0]&&b.getBottom()<=size[1],"role bounds");
                        for(var o:screen.children())if(o!=w&&o instanceof Button other)
                            wi$check(b.getRight()<=other.getX()||other.getRight()<=b.getX()||b.getBottom()<=other.getY()||other.getBottom()<=b.getY(),"role overlap "+seat+" / "+phase);
                    }
                }
                CardScreen.open("wi:edit:15555555011000000000000");
                wi$exercise((CardScreen)mc.screen,size[0],size[1]);
            }
            mc.screen.resize(mc.getWindow().getGuiScaledWidth(),mc.getWindow().getGuiScaledHeight());
            wi$check(((Button)mc.screen.children().get(30)).active,"resize keeps selection");
        }
        if(wi$frames==3||wi$frames==6||wi$frames==9||wi$frames==12||wi$frames==15||wi$frames==18){
            String role=wi$frames==9?"9":"1";
            wi.Desk.update(mc,"wi:desk:"+role+"|2|4|1|0|1|2|3|0|"+"60 ♥   今日 2/2|打扫 32%|||".repeat(4));
            mc.setScreen(new wi.Desk(wi$frames>=12?wi$frames/3+2:wi$frames==6?1:0));
        }
        if(wi$frames==5||wi$frames==8||wi$frames==11||wi$frames==14||wi$frames==17||wi$frames==20){
            String path=wi$frames>=14?"inside"+(wi$frames/3-3)+".png":wi$frames==5?"tasks.png":wi$frames==8?"map.png":"staff.png";
            Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{try(img){img.writeToFile(new File(path));}catch(Exception ex){throw new RuntimeException(ex);}});
        }
        if(wi$frames==21)CardScreen.open("wi:edit:15555555011000000000000");
        int frame=wi$frames;wi$frames+=31;
        if(frame==25){
            wi$check(mc.screen instanceof CardScreen,"screen still open");
            Screenshot.takeScreenshot(mc.getMainRenderTarget(),img->{
                try(img){
                    img.writeToFile(new File("card.png"));
                    System.out.println("WI-GUI DONE");
                }catch(Exception ex){throw new RuntimeException(ex);}
                mc.stop();
            });
        }
    }
}
