
package wi.mixins;
import net.minecraft.client.gui.screens.*;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import java.util.*;

@Mixin(TitleScreen.class)
abstract class Moon extends Screen {
    protected Moon(Component c){super(c);}
    @Unique private boolean wi$ready;
    @Inject(method="method_25426",at=@At("TAIL"),remap=false)
    private void wi$menu(CallbackInfo ci){
        wi$ready=false;
        var base=new HashMap<String,Button>();
        for(var child:children())if(child instanceof Button b && b.getMessage().getContents() instanceof net.minecraft.network.chat.contents.TranslatableContents t)base.put(t.getKey(),b);
        String[] keys={"singleplayer","multiplayer","online","options","quit"};
        for(String key:keys)if(!base.containsKey("menu."+key))return;
        int mid=Math.max(75,width/5),start=height/2-21;
        clearWidgets();
        String[] names={"独自登岛   /   单人游戏","结伴登岛   /   多人游戏","Minecraft Realms","偏好设置","离开游戏"};
        for(int i=0;i<5;i++){
            Button b=base.get("menu."+keys[i]);
            var w=addRenderableWidget(new wi.Desk.Ink(mid-65,start+22*i,130,names[i],()->b.onPress(null)));
            w.active=b.active;
        }
        wi$ready=true;
    }
    @Inject(method="method_25394",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$cover(GuiGraphics g,int mx,int my,float dt,CallbackInfo ci){
        if(!wi$ready)return;
        ci.cancel();
        int mid=Math.max(75,width/5),cy=height/2;
        g.blit(net.minecraft.client.renderer.RenderPipelines.GUI_TEXTURED,net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","textures/moon.png"),0,0,0f,0f,width,height,width,height);
        g.fill(mid-72,cy-82,mid+72,cy+94,0x6013071b);
        g.pose().pushMatrix();g.pose().translate((float)mid,(float)(cy-72));g.pose().scale(2.45f,2.45f);
        g.drawCenteredString(font,"魔 女 岛",0,0,0xffffebd4);g.pose().popMatrix();
        g.drawCenteredString(font,"✦   无 人 毕 业   ✦",mid,cy-44,0xffff9eac);
        g.drawCenteredString(font,"W I T C H   I S L A N D",mid,cy+97,0xffdbb091);
        g.drawString(font,"Minecraft 1.21.11   /   α5",width-138,height-14,0xffffece0);
        for(var child:children())if(child instanceof Button b)b.render(g,mx,my,dt);
    }
}

@Mixin({net.minecraft.client.gui.contextualbar.LocatorBarRenderer.class,net.minecraft.client.gui.contextualbar.ExperienceBarRenderer.class})
abstract class IslandBars {
    @Inject(method={"method_70865","method_70868"},at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$hide(GuiGraphics g,net.minecraft.client.DeltaTracker dt,CallbackInfo ci){
        if(wi.Desk.inIsland())ci.cancel();
    }
}

@Mixin(Screen.class)
abstract class ArchiveBackdrop {
    @Inject(method="method_25420",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$paper(GuiGraphics g,int mx,int my,float dt,CallbackInfo ci){
        Screen s=(Screen)(Object)this;
        if(!wi.Desk.themed(s))return;
        int w=s.width,h=s.height;
        g.blit(net.minecraft.client.renderer.RenderPipelines.GUI_TEXTURED,net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","textures/moon.png"),0,0,0f,0f,w,h,w,h);
        g.fill(0,0,w,h,0x86160620);
        int l=Math.max(3,w/2-166),r=w-l;
        g.fill(l,4,r,h-4,0xcb190f21);
        for(int y:new int[]{5,h-7}){
            g.fill(l+4,y,r-4,y+1,0xffc99180);
            for(int x:new int[]{l+6,w/2,r-7})g.fill(x-1,y-1,x+2,y+2,0xffffd494);
        }
        ci.cancel();
    }
}

@Mixin(net.minecraft.client.gui.components.AbstractButton.class)
abstract class ArchiveButtons {
    @Inject(method="method_48579",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$ink(GuiGraphics g,int mx,int my,float dt,CallbackInfo ci){
        if((Object)this instanceof net.minecraft.client.gui.components.AbstractButton b && b.getWidth()>=40 && wi.Desk.themed(net.minecraft.client.Minecraft.getInstance().screen)){
            wi.Desk.Ink.paint(g,b);
            ci.cancel();
        }
    }
}

@Mixin(net.minecraft.client.gui.components.AbstractSliderButton.class)
abstract class ArchiveSlider {
    @Shadow(remap=false) protected double field_22753;
    @Inject(method="method_48579",at=@At("HEAD"),cancellable=true,remap=false)
    private void wi$slider(GuiGraphics g,int mx,int my,float dt,CallbackInfo ci){
        if(!wi.Desk.themed(net.minecraft.client.Minecraft.getInstance().screen))return;
        var w=(net.minecraft.client.gui.components.AbstractSliderButton)(Object)this;
        wi.Desk.Ink.paint(g,w);
        int x=w.getX()+4,y=w.getBottom()-4, pos=x+(int)((w.getWidth()-8)*field_22753);
        g.fill(x,y,pos,y+1,0xffdd99ae);
        g.fill(pos-2,y-1,pos+2,y+2,0xffffd591);
        ci.cancel();
    }
}
