package dev.tokira.accessories.data;

import com.mojang.serialization.Codec;
import dev.tokira.accessories.TokiraAccessories;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;

/** Persistent player data for the one currently worn neck accessory. */
public final class NeckwearAttachments {
    public static final AttachmentType<String> WORN = AttachmentRegistry.create(
            Identifier.fromNamespaceAndPath(TokiraAccessories.MOD_ID, "worn_neckwear"),
            builder -> builder
                    .persistent(Codec.STRING)
                    .copyOnDeath()
                    .syncWith(ByteBufCodecs.STRING_UTF8, AttachmentSyncPredicate.all())
    );

    private NeckwearAttachments() {
    }

    public static void initialize() {
        // Intentionally empty: calling this method eagerly initializes and registers WORN.
    }
}
