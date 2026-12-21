package dev.tokira.accessories.client.render;

import dev.tokira.accessories.item.NeckwearItem;
import dev.tokira.accessories.item.NeckwearItems;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/** Loads the same OBJ geometry used by the no-game-needed preview page. */
public final class NeckwearMeshRegistry {
    private static final Logger LOGGER = LoggerFactory.getLogger("tokira_accessories/neckwear_meshes");
    private static final Map<String, NeckwearMesh> MESHES = new HashMap<>();

    private NeckwearMeshRegistry() {
    }

    public static void loadAll() {
        for (NeckwearItem item : NeckwearItems.all()) {
            String modelName = item.accessoryId().substring(item.accessoryId().indexOf(':') + 1);
            try {
                MESHES.put(item.accessoryId(), NeckwearMesh.load(modelName));
                LOGGER.info("Loaded Tokira neckwear model: {}", modelName);
            } catch (IOException exception) {
                LOGGER.error("Could not load neckwear model '{}'", modelName, exception);
            }
        }
    }

    public static NeckwearMesh get(String accessoryId) {
        return MESHES.get(accessoryId);
    }
}
