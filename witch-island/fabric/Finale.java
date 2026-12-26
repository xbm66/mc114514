package wi;

import static wi.Powers.*;
import static wi.Court.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.component.CustomData;

// Seats survive disconnects. Never infer death from an empty online list.
public final class Finale {
    static final int LIVE=1, WITCH=2, DEAD=3, SHIP=4, AIR=5, CONTRACT=6;
    static int state(ServerPlayer p){
        if(val(p,"route")==3)return SHIP;
        if(val(p,"route")==1||val(p,"route")==2)return AIR;
        if(val(p,"escaped")==1)return CONTRACT;
        if(has(p,"out")||val(p,"revive")==1||has(p,"fallen"))return DEAD;
        return val(p,"witch")==1?WITCH:LIVE;
    }
    static void remember(ServerPlayer p){
        if(has(p,"player")&&!has(p,"bot")&&seat(p)>=1&&seat(p)<=7){
            put(server(p),"lastState"+seat(p),state(p));
            put(server(p),"lastEye"+seat(p),eye(p)?1:0);
        }
    }
    static boolean eye(ServerPlayer p){
        var bag=p.getInventory();
        for(int i=0;i<bag.getContainerSize();i++)
            if(bag.getItem(i).getOrDefault(DataComponents.CUSTOM_DATA,CustomData.EMPTY).copyTag().getBooleanOr("wi_eye",false))return true;
        return false;
    }
    public static void sentence(MinecraftServer s,int i){
        if(i>7)return;
        var p=person(s,i);
        boolean witch=p==null?get(s,"lastState"+i)==WITCH:val(p,"witch")==1;
        if(witch){
            boolean last=true;
            for(int j=1;j<=7;j++)if(j!=i){
                var q=person(s,j);
                if((q==null?get(s,"lastState"+j):state(q))==WITCH)last=false;
            }
            put(s,"votedWitch",last?1:0);
            if(get(s,"savior")==i)put(s,"heroVote",i);
        }
        put(s,"lastState"+i,DEAD);
    }
    public static void select(MinecraftServer s){
        int phase=get(s,"phase");
        if(phase<1||phase>4||get(s,"ending")!=0||get(s,"reveal")!=0)return;
        boolean end=phase==4;
        int alive=0,witches=0,dead=0,ship=0,air=0,other=0,joined=0,passed=0;
        boolean relic=false,full=true,heroDead=false,unknown=false;
        ServerPlayer[] seats=new ServerPlayer[13];
        for(var p:s.getPlayerList().getPlayers()){
            int i=seat(p);
            if(i>=1&&i<=12&&!has(p,"bot")&&!has(p,"waiting")&&!has(p,"draft")&&(i<=7?has(p,"player"):has(p,"staff")))seats[i]=p;
        }
        for(int i=1;i<=12;i++){
            var p=seats[i];
            if(p==null||!p.isAlive()||has(p,"out")||has(p,"fallen")||p.isSpectator()||get(s,"lostNpc"+i)==1)full=false;
            if(i>7)continue;
            if(p==null&&get(s,"joined"+i)!=1)continue;
            joined++;
            int st=p==null?get(s,"lastState"+i):state(p);
            if(get(s,"sentence"+i)==1)st=DEAD;
            switch(st){
                case LIVE,WITCH -> {
                    alive++;if(st==WITCH)witches++;
                    if(end){
                        int grade=p==null?get(s,"abs"+i):val(p,"personal");
                        if((grade==1||grade==9)&&st==LIVE&&(p==null||val(p,"dead")==0&&val(p,"changed")==0))passed++;
                        if(p==null?get(s,"lastEye"+i)==1:eye(p))relic=true;
                    }
                }
                case DEAD -> {dead++;if(get(s,"heroVote")==i)heroDead=true;}
                case SHIP -> ship++;
                case AIR -> air++;
                case CONTRACT -> other++;
                default -> unknown=true;
            }
        }
        int escaped=ship+air+other;
        boolean tribute=heroDead&&dead==1&&escaped==0&&witches==0&&alive>0;
        int result=0;
        if(get(s,"regicide")==1)result=15;
        else if(!unknown&&joined>0){
            if(dead==joined)result=13;
            else if(alive==0&&escaped>0)result=ship==escaped?1:air==escaped?2:14;
            else if(alive==1&&witches==1&&dead>0&&escaped==0)result=5;
            else if(tribute&&end&&passed==alive&&get(s,"baked")==1)result=17;
            else if(!tribute||end){
                if(get(s,"votedWitch")==1&&witches==0&&alive>0)result=16;
                else if(end&&alive==1&&escaped==joined-1&&escaped>0)result=20;
            }
        }
        if(result==0&&end){
            if(get(s,"watchBroken")==1)result=19;
            else if(get(s,"eligible")!=1||unknown)result=3;
            else if(get(s,"finalAJ")==2)result=9;
            else if(get(s,"finalAJ")==1)result=10;
            else if(relic)result=8;
            else if(full&&get(s,"complete")==1&&get(s,"peace")==1)result=18;
            else result=get(s,"complete")==1?7:6;
        }
        put(s,"chosen",result);
    }
}
