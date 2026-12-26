package wi;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.sounds.AudioStream;
import net.minecraft.client.sounds.FloatSampleSource;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;

public final class RecordSound extends AbstractTickableSoundInstance {
    public static volatile long seek;
    private static RecordSound current;
    private final int revision;
    private long lastUpdate;
    private RecordSound(int rev){
        super(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(Identifier.parse("wi:rice")),SoundSource.RECORDS,RandomSource.create());
        revision=rev;volume=1;attenuation=Attenuation.LINEAR;
    }
    public static void sync(Minecraft mc,String cue){
        var manager=mc.getSoundManager();
        if(cue.equals("wi:disc:stop")){
            if(current!=null){current.stop();manager.stop(current);current=null;}
            return;
        }
        var a=cue.split(":");
        if(a.length!=7)return;
        int rev=Integer.parseInt(a[2]);
        boolean restart=current==null||current.revision!=rev||current.isStopped()||!manager.isActive(current);
        if(restart){
            if(current!=null){current.stop();manager.stop(current);}
            current=new RecordSound(rev);
            seek=Long.parseLong(a[3]);
        }
        current.x=Double.parseDouble(a[4]);current.y=Double.parseDouble(a[5]);current.z=Double.parseDouble(a[6]);
        current.lastUpdate=System.nanoTime();
        if(restart)manager.play(current);
    }
    public void tick(){
        if(Minecraft.getInstance().level==null||System.nanoTime()-lastUpdate>2500000000L)stop();
    }
    // Discard decoded mono samples on the IO thread when resuming or entering earshot.
    public static AudioStream skip(AudioStream stream,long ms){
        if(stream instanceof FloatSampleSource pcm){
            long[] left={(long)(ms*pcm.getFormat().getSampleRate()/1000)*pcm.getFormat().getChannels()};
            try{
                while(left[0]>0&&pcm.readChunk((float sample)->{left[0]--;})){}
            }catch(java.io.IOException ex){
                try{stream.close();}catch(java.io.IOException ignored){}
                throw new java.io.UncheckedIOException(ex);
            }
        }
        return stream;
    }
}
