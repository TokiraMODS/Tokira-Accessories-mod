package dev.tokira.accessories.item;

import dev.tokira.accessories.TokiraAccessories;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;

import java.util.List;
import java.util.Map;

/** Registered neckwear items and lookup by the saved attachment id. */
public final class NeckwearItems {
    public static final NeckwearItem MIDNIGHT_CHOKER = register("midnight_choker");
    public static final NeckwearItem ROSE_CHOKER = register("rose_choker");
    public static final NeckwearItem OBSIDIAN_SPIKED_COLLAR = register("obsidian_spiked_collar");
    public static final NeckwearItem CELESTIAL_COLLAR = register("celestial_collar");
    public static final NeckwearItem MIDNIGHT_CHOKER_O_RING = register("midnight_choker_o_ring");
    public static final NeckwearItem ROSE_CHOKER_O_RING = register("rose_choker_o_ring");
    public static final NeckwearItem OBSIDIAN_SPIKED_COLLAR_O_RING = register("obsidian_spiked_collar_o_ring");
    public static final NeckwearItem CELESTIAL_COLLAR_O_RING = register("celestial_collar_o_ring");
    public static final Item O_RING = registerComponent("o_ring");

    private static final List<NeckwearItem> ALL = List.of(
            MIDNIGHT_CHOKER,
            ROSE_CHOKER,
            OBSIDIAN_SPIKED_COLLAR,
            CELESTIAL_COLLAR,
            MIDNIGHT_CHOKER_O_RING,
            ROSE_CHOKER_O_RING,
            OBSIDIAN_SPIKED_COLLAR_O_RING,
            CELESTIAL_COLLAR_O_RING
    );
    private static final Map<String, NeckwearItem> BY_ID = ALL.stream()
            .collect(java.util.stream.Collectors.toUnmodifiableMap(NeckwearItem::accessoryId, item -> item));

    private NeckwearItems() {
    }

    private static NeckwearItem register(String path) {
        Identifier id = Identifier.fromNamespaceAndPath(TokiraAccessories.MOD_ID, path);
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id);
        NeckwearItem item = new NeckwearItem(id.toString(), new Item.Properties().setId(key).stacksTo(1));
        return Registry.register(BuiltInRegistries.ITEM, key, item);
    }

    private static Item registerComponent(String path) {
        Identifier id = Identifier.fromNamespaceAndPath(TokiraAccessories.MOD_ID, path);
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id);
        Item item = new Item(new Item.Properties().setId(key).stacksTo(64));
        return Registry.register(BuiltInRegistries.ITEM, key, item);
    }

    public static List<NeckwearItem> all() {
        return ALL;
    }

    public static NeckwearItem byId(String id) {
        return BY_ID.get(id);
    }

    public static void initialize() {
        // Intentionally empty: calling this method forces the item fields to register.
    }
}
