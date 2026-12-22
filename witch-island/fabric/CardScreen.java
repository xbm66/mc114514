package wi;

import java.util.Arrays;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.client.Minecraft;

/** Draft changes stay local until the player submits one complete card. */
public final class CardScreen extends Screen {
    private static final String[] LABELS={"生命","体能","敏捷","感知","魔力","精神"};
    private static final String[] HINTS={"最大生命","攻速游泳","移动跳跃","调查范围","蓝量回蓝","抵抗侵蚀"};
    private static final String[] POWERS={"未选择","魔女杀手","死亡回溯","洗脑","操控液体","视线诱导","灵魂互换","模仿","幻视","点火","怪力","漂浮","千里眼","治疗"};
    private static final String[] EFFECTS={"请选择右侧的固有魔法","常驻速度，减缓周围回蓝","普通死亡时尝试回溯 30 秒","短时命令一名角色","用颜料标记、减速或显影","让目标转头并减速","同意后互换身份、魔法和背包","制造声音或复述短句","读残影、魔法和侵蚀","推开并点燃目标","举起、抛出，常驻力量","低空飞行与缓降","夜视、感知和拍照","治疗、净化或修复机关"};
    private final int[] stats=new int[6];
    private final int seat;
    private final String taken;
    private int magic,x,y;
    private Button submit;
    private final Button[] minus=new Button[6],plus=new Button[6],spells=new Button[13];
    public static void open(String data){
        if(data!=null&&data.matches("wi:edit:[1-7][0-9a]{6}(0[0-9]|1[0-3])[01]{13}"))
            Minecraft.getInstance().setScreen(new CardScreen(data.substring(8)));
    }
    private CardScreen(String s){
        super(Component.literal("预备魔女 · 登记"));
        seat=s.charAt(0)-48;
        for(int i=0;i<6;i++)stats[i]=Character.digit(s.charAt(i+1),11);
        magic=Integer.parseInt(s.substring(7,9));taken=s.substring(9);
        if(magic>0&&taken.charAt(magic-1)=='1')magic=0;
    }
    private int left(){return 25-Arrays.stream(stats).sum();}
    private Button add(int dx,int dy,int w,String text,Runnable action){
        return addRenderableWidget(Button.builder(Component.literal(text),b->action.run()).bounds(x+dx,y+dy,w,18).build());
    }
    private void update(){
        for(int i=0;i<6;i++){
            minus[i].active=stats[i]>0;
            plus[i].active=stats[i]<10&&left()>0;
        }
        for(int i=0;i<13;i++){
            boolean selected=magic==i+1, occupied=taken.charAt(i)=='1';
            spells[i].active=!selected&&!occupied;
            var label=Component.literal(POWERS[i+1]+(selected?"·已选":occupied?"·已占":""));
            spells[i].setMessage(selected?label.withColor(0x80efbb):label);
        }
        submit.active=left()==0&&magic!=0;
    }
    private void send(){
        if(!submit.active)return;
        var msg=new StringBuilder("wi_form ").append(seat);
        for(int v:stats)msg.append(Character.forDigit(v,11));
        msg.append(magic<10?"0":"").append(magic);
        onClose();minecraft.getConnection().sendCommand(msg.toString());
    }
    @Override protected void init(){
        x=width/2-150;y=height/2-112;
        for(int i=0;i<6;i++){int j=i;
            minus[i]=add(77,34+i*21,21,"−",()->{stats[j]--;update();});
            plus[i]=add(123,34+i*21,21,"+",()->{stats[j]++;update();});
        }
        add(2,161,69,"均衡",()->{Arrays.fill(stats,4);update();});
        add(75,161,69,"重配",()->{Arrays.fill(stats,0);update();});
        for(int i=1;i<=13;i++){int j=i;
            spells[i-1]=add(155+((i-1)%2)*73,34+((i-1)/2)*21,71,POWERS[i],()->{magic=j;update();});
        }
        add(2,202,88,"重选身份",()->{onClose();minecraft.getConnection().sendCommand("trigger wi set 6");});
        submit=add(198,202,101,"确认准备",this::send);
        update();
    }
    @Override public boolean isPauseScreen(){return false;}
    @Override public void render(GuiGraphics g,int mx,int my,float partial){
        g.fill(x-5,y-4,x+305,y+225,0xf4141728);
        g.fill(x+149,y+19,x+150,y+179,0xff475571);
        g.drawString(font,"预备魔女  0"+seat,x+4,y+3,0xffebc4ff);
        g.drawString(font,"剩余 "+left()+" / 25",x+92,y+3,left()==0?0xff80efbb:0xffffd88c);
        g.drawString(font,"魔法 · "+POWERS[magic],x+178,y+3,0xff97ddff);
        g.drawString(font,"属性   /   每项 0–10",x+5,y+20,0xffa9c8ed);
        g.drawString(font,"固有魔法   /   十三选一",x+158,y+20,0xffa9c8ed);
        for(int i=0;i<6;i++){
            int dy=y+39+i*21;
            g.drawString(font,LABELS[i],x+4,dy,0xffffffff);
            g.drawString(font,HINTS[i],x+31,dy,0xffa7b4ce);
            g.drawCenteredString(font,""+stats[i],x+110,dy,0xff87efdf);
        }
        g.drawCenteredString(font,EFFECTS[magic],width/2,y+186,0xffa6e6fc);
        g.drawCenteredString(font,left()!=0?"请分完 25 点":magic==0?"请选魔法":"已填写完毕",x+144,y+207,0xffc3c9e0);
        super.render(g,mx,my,partial);
    }
}
