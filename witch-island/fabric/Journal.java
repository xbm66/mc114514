
package wi;
import static wi.Powers.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import java.util.*;

public final class Journal {
    static final String[] names={"阿基","雪莉","溯源","小白米","典狱长"};
    static final String[][] daily={{"图书室打扫","放映室打扫"},{"找回遗失的书","带食堂糊粥回来"},{"户外采风","图书室借书"},{"试吃料理","再尝一口"}};
    static final String[][] bond={{"毕业愿望","地下找玩具"},{"墨水恶作剧","收集档案"},{"送晚餐","收集唱片"},{"花田寻蜜","冰库取冰"}};
    static final String[] tasks={"七人旧约","她的选择","毕业合照","制作毕业蛋糕"};
    public static String objective(ServerPlayer p,int j,int kind){
        int t=val(p,"thorn");
        if(j==0&&kind==1&&t==2&&has(p,"oathActive")&&!has(p,"eclipseDrank"))return "喝下无声月蚀";
        if(j==0&&kind==1&&t>=1&&t<=3&&has(p,"oathActive"))
            return new String[]{"","医务室病历","林中剑鞘","密室印章"}[t]+(val(p,"stolen")==1?"·交回":"");
        int n=val(p,new String[]{"daily","bond","task"}[kind]+j);
        if(n!=1&&n!=2)return "";
        if(n==2)return kind==2?"待领奖":"待确认";
        if(kind==0){
            int k=Math.min(1,val(p,"today"+j));String desc=daily[j][k];
            if(j==0||j==2&&k==0)desc+=" "+val(p,j==0?"clean":"outside")/12+"%";
            if(j==1&&k==0)desc+=switch(val(p,"lost")){case 1->"·中庭";case 2->"·医务室";case 3->"·大厅";default->"";};
            return desc;
        }
        if(kind==1){
            if(j==0&&val(p,"raid")==1)return "潜入秘密房间";
            int k=Math.min(1,val(p,"hearts"+j));
            if(j==3&&val(p,"pantry")>0)return "右键小白米交付";
            return bond[j][k]+(k==1&&(j==1||j==2)?" "+Court.get(Court.server(p),"count"+j)+"/5":"");
        }
        if(j==0&&val(p,"risk")>0||j>0&&j<3&&val(p,"hunt"+j)==1)return "秘密委托";
        return val(p,"find"+j)==2?"已交付":tasks[j];
    }
    public static void sync(ServerPlayer p){
        var s=Court.server(p);if(has(p,"bot")||Court.get(s,"hall")!=1)return;
        StringJoiner data=new StringJoiner("|");
        data.add(""+val(p,"seat")).add(""+Court.get(s,"day")).add(""+val(p,"room")).add(""+Court.get(s,"round"));
        for(int j=0;j<5;j++){
            var q=Court.person(s,8+j);
            data.add(q!=null?""+Court.get(s,"busy"+(8+j)):Court.get(s,"lostNpc"+(8+j))==1?"4":Court.get(s,"joined"+(8+j))==0?"3":"2");
        }
        for(int j=0;j<4;j++){
            data.add(val(p,"favor"+j)+" ♥   今日 "+val(p,"today"+j)+"/2");
            for(int k=0;k<3;k++)data.add(objective(p,j,k));
        }
        var rows=s.getCommandStorage().get(net.minecraft.resources.Identifier.fromNamespaceAndPath("wi","review")).getCompoundOrEmpty("jobs").getListOrEmpty("s"+val(p,"seat"));
        String goal="";
        for(int k=0;k<rows.size();k++){var r=rows.getCompoundOrEmpty(k);if(!r.getBooleanOr("done",false)){goal=r.getStringOr("goal","").replace('|',' ').replace('§',' ');break;}}
        int phase=Court.get(s,"court"),seat=val(p,"seat");
        boolean vote=phase==7?seat==12:phase>=5&&(Court.get(s,"jury")&(1<<seat))!=0;
        data.add(goal).add(""+phase).add(vote&&Court.alive(p)?"1":"0").add(has(p,"practice")?"1":"0");
        int stage=Court.get(s,"phase");
        boolean hidden=stage==1&&Court.get(s,"festival")==4&&!has(p,"dm");
        int sec=Math.max(0,Court.get(s,"remain"));
        String clock=hidden||stage<1||stage>2?"":(stage==1?"白昼":Court.get(s,"sealed")==1?"休息":"夜间")
            +String.format(java.util.Locale.ROOT," %02d:%02d",sec/60,sec%60);
        if(Court.get(s,"shatter")==1)clock=stage==1?"碎印 · 追猎":"";
        int left=(val(p,"deadline")+19)/20;
        if(left>0&&stage<=2)clock+=(val(p,"thorn")==2?"  饮药 ":"  约定 ")+left/60+":"+String.format("%02d",left%60);
        boolean oath=val(p,"thorn")>=2||has(p,"oathActive");
        String cue="wi:desk:"+data.add(clock).add(oath?"1":"0");
        p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetActionBarTextPacket(Component.empty().withStyle(style->style.withInsertion(cue))));
    }
    public static void commands(Commands c){
        Masquerade.register(c);
        c.getDispatcher().register(Commands.literal("wi_desk").executes(ctx->{
            var p=ctx.getSource().getPlayerOrException();if(!Court.alive(p)||!has(p,"staff")||Court.locked(p)||val(p,"lease")>0&&val(p,"proxy")==-1)return 0;
            story(p,"quest/home");return 1;
        }));
        c.getDispatcher().register(Commands.literal("wi_status").then(Commands.argument("state",com.mojang.brigadier.arguments.IntegerArgumentType.integer(0,2)).executes(ctx->{
            var p=ctx.getSource().getPlayerOrException();
            if(!Court.alive(p)||!has(p,"staff")||Court.locked(p))return 0;
            int status=ctx.getArgument("state",Integer.class);
            Court.put(Court.server(p),"busy"+val(p,"seat"),status);
            p.sendSystemMessage(Component.literal("§b工作状态 · "+new String[]{"可交谈","忙碌中","暂时离开"}[status]));sync(p);return 1;
        })));
    }
}
