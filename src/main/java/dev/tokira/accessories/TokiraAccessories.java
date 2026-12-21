package dev.tokira.accessories;

import dev.tokira.accessories.data.NeckwearAttachments;
import dev.tokira.accessories.item.NeckwearItems;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;

public final class TokiraAccessories implements ModInitializer {
    public static final String MOD_ID = "tokira_accessories";
    private static final ResourceKey<CreativeModeTab> CREATIVE_TAB_KEY = ResourceKey.create(
            Registries.CREATIVE_MODE_TAB,
            Identifier.fromNamespaceAndPath(MOD_ID, "main")
    );

    @Override
    public void onInitialize() {
        // Force registration of the synced, persistent player attachment before players can join.
        NeckwearAttachments.initialize();
        NeckwearItems.initialize();

        Registry.register(
                BuiltInRegistries.CREATIVE_MODE_TAB,
                CREATIVE_TAB_KEY,
                FabricCreativeModeTab.builder()
                        .title(Component.translatable("itemGroup.tokira_accessories.main"))
                        .icon(() -> new ItemStack(NeckwearItems.MIDNIGHT_CHOKER))
                        .displayItems((parameters, output) -> {
                            NeckwearItems.all().forEach(output::accept);
                            output.accept(NeckwearItems.O_RING);
                        })
                        .build()
        );
    }
}
