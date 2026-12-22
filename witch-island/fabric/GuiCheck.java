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
        wi$check(buttons.size()==29,"button count");
        for(var b:buttons){
            wi$check(b.getX()>=0&&b.getY()>=0&&b.getX()+b.getWidth()<=width&&b.getY()+b.getHeight()<=height,"clipped button");
            for(var other:buttons)if(other!=b)
                wi$check(b.getX()+b.getWidth()<=other.getX()||other.getX()+other.getWidth()<=b.getX()||
                    b.getY()+b.getHeight()<=other.getY()||other.getY()+other.getHeight()<=b.getY(),"overlap");
        }
        var submit=buttons.get(28);
        wi$click(screen,buttons.get(13)); // 重配
        for(int i=0;i<12;i+=2){
            var minus=buttons.get(i);
            var plus=buttons.get(i+1);
            wi$check(!minus.active&&plus.active,"zero");
            for(int j=0;j<12;j++)wi$click(screen,plus);
            wi$check(!plus.active&&minus.active,"ten");
            for(int j=0;j<12;j++)wi$click(screen,minus);
            wi$check(!minus.active&&plus.active,"back to zero");
        }
        wi$click(screen,buttons.get(12)); // 均衡
        wi$click(screen,buttons.get(1));
        wi$check(!buttons.get(1).active&&!submit.active,"needs a spell");
        wi$click(screen,buttons.get(14));
        wi$check(!submit.active&&!buttons.get(14).active,"claimed spell disabled");
        wi$check(buttons.get(14).getMessage().getString().endsWith("已占"),"claimed label");
        for(int i=15;i<=26;i++){
            var spell=buttons.get(i);
            wi$check(spell.active,"free spell");
            wi$click(screen,spell);
            wi$check(!spell.active&&submit.active,"spell selected");
            wi$check(spell.getMessage().getString().endsWith("已选"),"selected label");
            wi$check(Minecraft.getInstance().font.width(spell.getMessage())<=spell.getWidth()-4,"label too wide");
        }
        wi$click(screen,buttons.get(0));
        wi$check(!submit.active,"24 points");
        wi$click(screen,buttons.get(11));
        wi$check(submit.active,"25 points");
        System.out.println("WI-GUI OK "+width+"x"+height);
    }
    private static void wi$dialogCheck(Minecraft mc){
        DialogScreens.bootstrap();
        var access=new WiDialogAccess();
        var common=new CommonDialogData(Component.literal("检查"),Optional.empty(),true,false,DialogAction.NONE,List.of(),List.of());
        ActionButton action=new ActionButton(new CommonButtonData(Component.literal("子页"),100),
            Optional.of(new StaticAction(new ClickEvent.RunCommand("/trigger wi set 401"))));
        ActionButton exit=new ActionButton(new CommonButtonData(Component.literal("返回上一页"),200),
            Optional.of(new StaticAction(new ClickEvent.RunCommand("/trigger wi set 400"))));
        var dialog=new MultiActionDialog(common,List.of(action),Optional.of(exit),2);
        var screen=DialogScreens.createFromData(dialog,null,access);
        wi$check(screen!=null,"dialog screen created");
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
        if(++wi$frames==1)wi$dialogCheck(mc);
        if(wi$frames==2){
            for(int[] size:new int[][]{{320,240},{427,240},{640,360},{854,480}}){
                CardScreen.open("wi:edit:1444444011000000000000");
                wi$exercise((CardScreen)mc.screen,size[0],size[1]);
            }
            mc.screen.resize(mc.getWindow().getGuiScaledWidth(),mc.getWindow().getGuiScaledHeight());
            wi$check(((Button)mc.screen.children().get(28)).active,"resize keeps selection");
        }
        if(wi$frames==8){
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
