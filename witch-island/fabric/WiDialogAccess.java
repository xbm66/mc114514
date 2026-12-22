package wi.checkutil;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.dialog.DialogConnectionAccess;
import net.minecraft.core.Holder;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.ServerLinks;
import net.minecraft.server.dialog.Dialog;

// Client-only test stub. Lives outside wi.guicheck because Mixin forbids direct references to classes in its package.
public class WiDialogAccess implements DialogConnectionAccess {
    public final List<String> commands=new ArrayList<>();
    public Screen after;
    public void disconnect(Component message){}
    public void runCommand(String command,Screen screenAfterAction){commands.add(command);after=screenAfterAction;}
    public void openDialog(Holder<Dialog> dialog,Screen screenAfterAction){}
    public void sendCustomAction(Identifier id,Optional<Tag> payload){}
    public ServerLinks serverLinks(){return null;}
}
