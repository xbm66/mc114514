package wi.mixins;

import com.mojang.brigadier.StringReader;
import java.io.*;
import java.nio.charset.StandardCharsets;
import net.minecraft.commands.arguments.item.ItemParser;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(CreativeModeTabs.class)
abstract class Catalog {
    @Inject(method="method_51315",at=@At("RETURN"),remap=false)
    private static void wi$register(Registry<CreativeModeTab> registry,CallbackInfoReturnable<CreativeModeTab> ci){
        // The seven vanilla columns are occupied. Column -1 adds one tab to the
        // left, using the same 27px offset for rendering, clicks and tooltips.
        Registry.register(registry,Identifier.parse("wi:island"),
            CreativeModeTab.builder(CreativeModeTab.Row.TOP,-1)
                .title(Component.literal("魔女岛"))
                .icon(()->{
                    var icon=new ItemStack(Items.SPYGLASS);
                    icon.set(DataComponents.ITEM_MODEL,Identifier.parse("wi:lens"));
                    return icon;
                })
                .displayItems(Catalog::wi$catalog).build());
    }

    private static void wi$catalog(CreativeModeTab.ItemDisplayParameters params,CreativeModeTab.Output output){
        var parser=new ItemParser(params.holders());
        try(var reader=new BufferedReader(new InputStreamReader(
                CreativeModeTab.class.getClassLoader().getResourceAsStream("wi/creative.txt"),StandardCharsets.UTF_8))){
            for(String spec;(spec=reader.readLine())!=null;){
                try{
                    var result=parser.parse(new StringReader(spec));
                    var stack=new ItemStack(result.item(),1,result.components());
                    output.accept(stack);
                }catch(com.mojang.brigadier.exceptions.CommandSyntaxException ex){
                    System.err.println("[Witch Island] Invalid creative item: "+ex.getMessage());
                }
            }
        }catch(IOException ex){throw new UncheckedIOException(ex);}
    }
}
