package dev.tokira.accessories.item;

import dev.tokira.accessories.data.NeckwearAttachments;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Prediction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** A single-use wearable that equips, removes, or swaps the player's neck accessory. */
public final class NeckwearItem extends Item {
    private final String accessoryId;

    public NeckwearItem(String accessoryId, Properties properties) {
        super(properties);
        this.accessoryId = accessoryId;
    }

    public String accessoryId() {
        return accessoryId;
    }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        // Let the predicted client interaction animate immediately; the server owns the saved state.
        if (level.isClientSide()) {
            return InteractionResult.SUCCESS;
        }

        String currentlyWorn = player.getAttached(NeckwearAttachments.WORN);
        boolean creative = player.isCreative();

        if (accessoryId.equals(currentlyWorn)) {
            player.removeAttached(NeckwearAttachments.WORN);
            if (!creative) {
                giveBack(player, this);
            }
            player.sendSystemMessage(Component.translatable("message.tokira_accessories.removed"));
            return InteractionResult.SUCCESS;
        }

        if (currentlyWorn != null && !creative) {
            NeckwearItem previous = NeckwearItems.byId(currentlyWorn);
            if (previous != null) {
                giveBack(player, previous);
            }
        }

        player.setAttached(NeckwearAttachments.WORN, accessoryId);
        if (!creative) {
            player.getItemInHand(hand).shrink(1);
        }
        player.sendSystemMessage(Component.translatable("message.tokira_accessories.equipped"));
        return InteractionResult.SUCCESS;
    }

    private static void giveBack(Player player, NeckwearItem item) {
        ItemStack returned = new ItemStack(item);
        if (!player.addItem(returned)) {
            player.drop(returned, false, Prediction.SERVER_ONLY);
        }
    }
}
