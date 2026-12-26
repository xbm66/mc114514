
package wi;

import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import static com.mojang.blaze3d.platform.InputConstants.*;

public final class Desk extends Screen {
    static String[] data;
    static Object owner;
    static int age;
    static boolean jDown,mDown;
    static final List<Integer> pins=new ArrayList<>();
    static final String[] names={"阿基","雪莉","溯源","小白米","典狱长"};
    static final String[] posts={"秘书","档案员","摄影师","厨娘","典狱长"};
    static final String[] status={"§a● 可交谈","§e● 忙碌中","§7● 暂离","§b◇ 空岗","§d◇ 遗愿"};
    static final int gold=0xffffd494,light=0xffecefff,dim=0xffa6b6ce,mint=0xffffa4b9;
    int x,y,tab;
    static int court;
    static boolean canVote,practice;
    static final String[] levels={"全岛","地下","一楼","二楼"};
    static final String[] stages={"","","","轮流发言","自由讨论","匿名投票","同票复投","主持裁决"};
    public static final class Ink extends Button {
        public Ink(int x,int y,int w,String name,Runnable action){
            super(x,y,w,18,Component.literal(name),b->action.run(),DEFAULT_NARRATION);
        }
        @Override protected void renderContents(GuiGraphics g,int mx,int my,float dt){
            paint(g,this);
        }
        public static void paint(GuiGraphics g,net.minecraft.client.gui.components.AbstractWidget w){
            int x=w.getX(),y=w.getY(),r=w.getRight(),b=w.getBottom();
            boolean active=w.active;
            boolean hi=active&&w.isHoveredOrFocused();
            int edge=hi?0xffffd591:active?0xffaa7584:0xff45374c;
            g.fill(x+3,y,r-3,b,edge);g.fill(x+1,y+2,r-1,b-2,edge);
            g.fill(x,y+4,r,b-4,edge);
            int bg=hi?0xff8c294b:active?0xed281426:0xff201825;
            g.fill(x+3,y+1,r-3,b-1,bg);g.fill(x+1,y+4,x+3,b-4,bg);g.fill(r-3,y+4,r-1,b-4,bg);
            if(w.getWidth()>=100&&Minecraft.getInstance().font.width(w.getMessage())<w.getWidth()-24)for(int a:new int[]{x+8,r-9}){
                g.fill(a,y+5,a+1,y+13,edge);g.fill(a-2,y+8,a+3,y+10,edge);
            }
            g.drawCenteredString(Minecraft.getInstance().font,w.getMessage(),(x+r)/2,(y+b)/2-4,hi?0xffffffff:active?light:0xff8192a7);
        }
    }
    int level(){return tab==1?0:tab>=6?tab-5:-1;}
    int here(){var p=minecraft.player;return p==null?0:p.getBlockY()<118?1:p.getBlockY()<135?2:3;}
    void showLevel(int n){page(n==0?1:n+5);}

    public Desk(int page){super(Component.literal("岛上手札"));tab=page;}
    public static void update(Minecraft mc,String cue){
        String[] a=cue.substring(8).split("[|]",-1);
        if((a.length<26||a.length>31)||!a[0].matches("[1-9]|1[012]"))return;
        if(owner!=mc.getConnection()||data==null||!data[3].equals(a[3])||!data[0].equals(a[0]))pins.clear();
        boolean refresh=data==null||!data[0].equals(a[0])||!data[1].equals(a[1]);
        if(!refresh)for(int i=4;i<=7;i++)if(!data[i].equals(a[i]))refresh=true;
        if(!refresh)for(int i=9;i<=25;i++)if(data[i].isBlank()!=a[i].isBlank()||data[i].endsWith("2/2")!=a[i].endsWith("2/2"))refresh=true;
        if(!refresh&&(data.length!=a.length||a.length==31&&!a[30].equals(data[30])))refresh=true;
        int prev=court;
        boolean oldVote=canVote;
        practice=a.length>=29&&a[28].equals("1");
        canVote=a.length>=28&&a[27].equals("1");
        court=a.length>=27&&a[26].matches("[0-7]")?Integer.parseInt(a[26]):0;
        pins.removeIf(i->a[i].isBlank());
        for(int i=10;i<=25;i++)if((i==25||i%4!=1)&&!a[i].isBlank()&&(data==null||data[i].isBlank()||!data[3].equals(a[3]))&&!pins.contains(i)&&pins.size()<3)pins.add(i);
        owner=mc.getConnection();data=a;age=0;
        if(mc.screen instanceof Desk d){
            if(prev!=court)d.page(0);
            else if(refresh||oldVote!=canVote)d.rebuildWidgets();
        }
    }
    public static boolean inIsland(){return active(Minecraft.getInstance());}
    static void frame(GuiGraphics g,int l,int t,int r,int b){
        g.fill(l,t,r,b,0xf5190f21);
        g.fill(l,t+3,l+1,b-3,0xffaa7584);g.fill(r-1,t+3,r,b-3,0xffaa7584);
        for(int y:new int[]{t+1,b-2}){
            g.fill(l+3,y,r-3,y+1,0xffc99180);
            for(int x:new int[]{l+6,(l+r)/2,r-7})g.fill(x-1,y-1,x+2,y+2,gold);
        }
    }
    public static boolean themed(Screen s){
        return s!=null&&Minecraft.getInstance().level==null&&!(s instanceof net.minecraft.client.gui.screens.TitleScreen)&&!(s instanceof Desk)
            ||s instanceof net.minecraft.client.gui.screens.options.OptionsScreen
            ||s instanceof net.minecraft.client.gui.screens.options.OptionsSubScreen
            ||s instanceof net.minecraft.client.gui.screens.PauseScreen
            ||s instanceof net.minecraft.client.gui.screens.worldselection.SelectWorldScreen
            ||s instanceof net.minecraft.client.gui.screens.dialog.DialogScreen<?>;
    }
    static boolean active(Minecraft mc){return mc.player!=null&&data!=null&&owner==mc.getConnection()&&age<50;}
    // Iris is optional. Keep the host pack usable without its API.
    private static boolean irisMissing;
    static void limitShaders(){
        if(irisMissing||Integer.parseInt(data[0])>=8)return;
        try{
            var api=Class.forName("net.irisshaders.iris.api.v0.IrisApi");
            var settings=Class.forName("net.irisshaders.iris.api.v0.IrisApiConfig");
            Object config=api.getMethod("getConfig").invoke(api.getMethod("getInstance").invoke(null));
            if(Boolean.TRUE.equals(settings.getMethod("areShadersEnabled").invoke(config)))
                settings.getMethod("setShadersEnabledAndApply",boolean.class).invoke(config,false);
        }catch(ReflectiveOperationException|LinkageError ignored){irisMissing=true;}
    }
    public static void keys(Minecraft mc){
        if(mc.player==null){if(!(mc.screen instanceof Desk)){data=null;owner=null;}return;}
        age++;
        if(!active(mc))return;
        if(mc.player.tickCount%20==0)limitShaders();
        var h=mc.getWindow();
        boolean j=isKeyDown(h,KEY_J),m=isKeyDown(h,KEY_M);
        if(mc.screen==null||mc.screen instanceof Desk){
            int page=j&&!jDown?0:m&&!mDown?1:-1;
            if(page>=0)mc.setScreen(mc.screen instanceof Desk d&&(d.tab==page||page==1&&d.level()>=0)?null:new Desk(page));
        }
        jDown=j;mDown=m;
    }
    public static void hud(GuiGraphics g){
        var mc=Minecraft.getInstance();if(!active(mc)||mc.screen!=null||mc.options.hideGui||court>=3)return;
        String label="第 "+data[1]+" 天"+(data.length>=30&&!data[29].isEmpty()?"   "+data[29]:"");
        if(data[0].matches("[1-7]"))label+="   "+data[0]+" 号"+(data[2].matches("[1-7]")?" · 0"+data[2]+" 牢房":"");
        int c=g.guiWidth()/2,h=mc.font.width(label)/2+9;
        g.fill(c-h,3,c+h,19,0xde190f21);
        g.fill(c-h,18,c+h,19,0xffaa7584);
        g.drawCenteredString(mc.font,label,c,7,gold);
        if(pins.isEmpty())return;
        int x=g.guiWidth()-150,y=26;
        g.fill(x,y,x+146,y+15+pins.size()*13,0xde190f21);g.fill(x,y,x+2,y+15+pins.size()*13,mint);
        g.drawString(mc.font,"J   追踪中",x+6,y+3,mint);
        for(int i:pins){y+=13;String text=(i==25?"典狱长":names[(i-10)/4])+" · "+data[i];g.drawString(mc.font,mc.font.plainSubstrByWidth(text,137),x+6,y+3,light);}
    }
    boolean staff(){return Integer.parseInt(data[0])>=8;}
    void send(String cmd){onClose();minecraft.getConnection().sendCommand(cmd);}
    void button(int dx,int dy,int w,String name,Runnable action){
        addRenderableWidget(new Ink(x+dx,y+dy,w,name,action));
    }
    void daily(int dx,int dy,int w,int j){
        if(!data[10+4*j].isBlank())button(dx,dy,w,"看进度",()->send("trigger wi set "+(315+j)));
        else if(j==0&&data.length==31&&data[30].equals("1"))trigger(dx,dy,w,"看约定",810);
        else if(practice)button(dx,dy,w,"演练指令",()->send("witest"));
        else if(data[9+4*j].endsWith("2/2"))addRenderableWidget(new Ink(x+dx,y+dy,w,"已做完",()->{})).active=false;
        else if(!data[4+j].equals("0"))addRenderableWidget(new Ink(x+dx,y+dy,w,"暂不可接",()->{})).active=false;
        else trigger(dx,dy,w,"接取·3格",800+j);
    }
    void track(int dx,int dy,int w,int idx){
        boolean empty=data[idx].isBlank();
        addRenderableWidget(new Ink(x+dx,y+dy,w,empty?"无目标":pins.contains(idx)?"取消追踪":idx==25?"追踪留言":"追踪",()->pin(idx))).active=!empty;
    }
    void trigger(int dx,int dy,int w,String name,int id){button(dx,dy,w,name,()->send("trigger wi set "+id));}
    void page(int p){tab=p;rebuildWidgets();}
    void pin(int i){
        if(data[i].isEmpty())return;
        if(!pins.remove(Integer.valueOf(i))){if(pins.size()==3)pins.remove(0);pins.add(i);}
        rebuildWidgets();
    }
    @Override public boolean isPauseScreen(){return false;}
    @Override protected void init(){
        x=width/2-152;y=height/2-111;
        if(data==null)return;
        button(148,5,47,"J 手札",()->page(0));button(198,5,52,"M 地图",()->page(1));button(253,5,45,"关闭",this::onClose);
        if(level()>=0){
            for(int i=0;i<4;i++){
                int n=i;button(164+i%2*66,31+i/2*20,63,(level()==i?"§b◆ ":"")+levels[i],()->showLevel(n));
            }
            button(164,195,129,"定位到所在楼层",()->showLevel(here()));
            return;
        }
        if(court>=3){
            if(data[0].equals("12")){
                button(8,108,64,"暂停",()->send("wi_court pause"));
                button(75,108,64,"继续",()->send("wi_court resume"));
                button(142,108,72,"+30 秒",()->send("wi_court more"));
                button(218,108,72,"-30 秒",()->send("wi_court less"));
                if(court<5)button(62,132,180,"直接投票",()->send("wi_court skip"));
            }
            if(canVote)button(62,132,180,court==7?"重新显示裁决名单":"重新显示选票",()->send("wi_court ballot"));
            button(62,157,180,"回到圆厅",this::onClose);
            return;
        }
        if(staff()){
            button(9,55,92,"§a可交谈",()->send("wi_status 0"));button(105,55,92,"§e忙碌中",()->send("wi_status 1"));button(201,55,92,"暂时离开",()->send("wi_status 2"));
            button(9,100,139,"工作台  /  派发与管理",()->send("wi_desk"));
            trigger(152,100,141,"全岛委托进度",331);
            trigger(9,122,139,"在线名单",329);trigger(152,122,141,"补领角色道具与守则",330);
            if(!data[0].equals("12"))trigger(9,144,139,"本站七人进度",333);
            else button(9,195,139,"召集审判",()->send("wi_court open"));
            trigger(152,144,141,"赠送附近学生小物",910);
        }else if(tab==0){
            for(int i=0;i<4;i++){
                int k=i;button(178,43+i*30,55,"详情",()->page(2+k));
                daily(237,43+i*30,59,i);
            }
            trigger(8,165,68,"调查簿",300);trigger(79,165,69,"好感领奖",346);
            button(151,165,79,"典狱长留言",()->send("wi_jobs"));
            track(233,165,63,25);
        }else{
            int j=tab-2;
            for(int k=0;k<3;k++){
                int idx=10+4*j+k;
                if(k>0&&data[idx].isBlank())continue;
                if(k==0&&j==0&&data[10].isBlank()&&data.length==31&&data[30].equals("1"))continue;
                trigger(177,58+31*k,53,"查看",new int[]{315,325,340}[k]+j);
                track(233,58+31*k,62,idx);
            }
            daily(9,157,69,j);if(!practice)trigger(81,157,69,"打招呼",350+j);trigger(153,157,69,"任务管理",810+j);button(225,157,69,"返回",()->page(0));
        }
        button(152,195,141,"查看附近遗体",()->send("wi_court near"));
        if(!staff())button(9,195,139,"清空屏幕追踪",()->{pins.clear();rebuildWidgets();});
    }
    void line(GuiGraphics g,int a,int b,String t,int c){g.drawString(font,t,x+a,y+b,c,false);}
    @Override public void render(GuiGraphics g,int mx,int my,float dt){
        if(data==null)return;
        frame(g,x,y,x+304,y+222);g.fill(x+7,y+26,x+297,y+27,0xff375263);
        line(g,10,10,"魔女岛  /  第 "+data[1]+" 天   "+data[0]+" 号",gold);
        if(level()>=0)atlas(g);
        else if(court>=3){
            line(g,62,51,"北侧圆厅    /    "+stages[court],gold);
            line(g,62,77,"审判期间，日常计时暂停。",mint);
            line(g,62,95,"按发言顺序讨论，投票请点聊天栏。",light);
            line(g,62,187,"休庭后自动返回原处。",dim);
        }
        else if(staff()){
            line(g,10,36,"在岗状态     "+status[Integer.parseInt(data[Integer.parseInt(data[0])-4])],mint);
            line(g,10,84,"工作台    /    先选学生，再核对任务",gold);
            line(g,10,174,"审判    /    全员弃票则无人出局",gold);
        }else if(tab==0){
            line(g,9,30,"联系人    /    牢房 "+data[2]+"     ·     选任务查看目标与追踪",mint);
            for(int i=0;i<4;i++){
                int b=40+30*i;g.fill(x+7,y+b,x+297,y+b+27,0xff342034);
                line(g,11,b+4,names[i]+"   "+status[Integer.parseInt(data[4+i])],light);
                line(g,11,b+15,posts[i]+"   "+data[9+4*i],dim);
            }
        }else{
            int j=tab-2;line(g,10,36,names[j]+"   /   "+posts[j]+"      "+data[9+4*j],mint);
            for(int k=0;k<3;k++){
                if(k>0&&data[10+j*4+k].isBlank()||k==0&&j==0&&data[10].isBlank()&&data.length==31&&data[30].equals("1"))continue;
                int b=56+31*k;
                g.fill(x+7,y+b,x+297,y+b+23,0xff342034);
                String s=data[10+j*4+k];g.fill(x+7,y+b,x+9,y+b+23,s.isBlank()?dim:pins.contains(10+j*4+k)?gold:mint);line(g,10,63+31*k,new String[]{"日常","约定","请求"}[k]+"   "+(s.isBlank()?"暂无进行中任务":font.plainSubstrByWidth(s,126)),s.isBlank()?dim:light);
            }
        }
        if(level()<0&&court<3&&!staff())line(g,10,184,"已追踪 "+pins.size()+" / 3    ·    第四项会替换最早一项",dim);
        super.render(g,mx,my,dt);
    }

    void atlas(GuiGraphics g){
        int n=level(),x0=new int[]{-96,-58,-55,-46}[n],z0=new int[]{-170,-144,-115,-82}[n];
        double scale=148.0/new int[]{256,116,100,80}[n];
        String file=n==0?"atlas":"floor"+n;
        g.blit(net.minecraft.client.renderer.RenderPipelines.GUI_TEXTURED,net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","textures/"+file+".png"),x+8,y+30,0f,0f,148,185,148,185);
        int[][] points=switch(n){
            case 1->new int[][]{{5,-78},{-34,-59},{-34,-11}};
            case 2->new int[][]{{-6,-104},{-12,-67},{-4,-71},{-14,-46},{-31,-6},{-9,-20},{-43,-88}};
            case 3->new int[][]{{-3,-59},{-2,-2},{22,-2}};
            default->new int[][]{{-6,-104},{-12,-67},{-14,-46},{-31,-6},{-9,-20},{-43,-88},{87,102},{110,-42}};
        };
        String[] areas=switch(n){
            case 1->new String[]{"禁闭区","七号牢房","一号牢房"};
            case 2->new String[]{"北侧圆厅","厨房","食堂","大厅","医务室","中庭","地精之室 ×3"};
            case 3->new String[]{"图书室","放映室","东楼"};
            default->new String[]{"北侧圆厅","厨房 · 食堂","大厅","医务室","中庭","地精之室 ×3","南部花田","东侧热气球"};
        };
        line(g,166,75,"北 ↑   "+levels[n]+"导览",gold);
        for(int i=0;i<areas.length;i++){
            int a=8+(int)((points[i][0]+.5-x0)*scale),b=30+(int)((points[i][1]+.5-z0)*scale);
            if(areas[i].startsWith("地精"))for(int z:new int[]{-68,-108}){
                int r=30+(int)((z+.5-z0)*scale);
                g.fill(x+a-4,y+r-5,x+a+5,y+r+5,0xff142234);line(g,a-2,r-4,""+(i+1),gold);
            }
            g.fill(x+a-4,y+b-5,x+a+5,y+b+5,0xff142234);line(g,a-2,b-4,""+(i+1),gold);
            line(g,167,(n>=2?84+i*10:89+i*11),(i+1)+"   "+areas[i],light);
        }
        if(n==1&&!staff()&&data[2].matches("[1-7]")){
            int id=Integer.parseInt(data[2]),b=30+(int)((-8*id-2.5-z0)*scale);
            int a=8+(int)((-33.5-x0)*scale);
            g.fill(x+a-10,y+b-3,x+a-5,y+b+2,gold);line(g,167,153,"§6■ 我的牢房  "+id+" 号",gold);
        }
        if(n==2||n==3){line(g,167,158,"暖色为木地板或地毯",dim);line(g,167,169,"金色标记门口",dim);}
        var p=minecraft.player;if(p==null)return;
        int a=8+(int)Math.floor((p.getX()-x0)*scale),b=30+(int)Math.floor((p.getZ()-z0)*scale);
        boolean visible=(n==0||n==here())&&a>=8&&a<156&&b>=30&&b<215;
        if(visible){g.fill(x+a-3,y+b-3,x+a+4,y+b+4,0xff102431);g.fill(x+a-2,y+b-2,x+a+3,y+b+3,mint);}
        line(g,167,182,visible?"■ 我的位置":"当前在图外或其他楼层",mint);
    }
}
