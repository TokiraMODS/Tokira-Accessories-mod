package dev.tokira.accessories.client;

import dev.tokira.accessories.client.render.NeckwearMeshRegistry;
import dev.tokira.accessories.client.render.NeckwearRenderLayer;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityRenderLayerRegistrationCallback;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.world.entity.EntityTypes;

public final class TokiraAccessoriesClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        NeckwearMeshRegistry.loadAll();

        LivingEntityRenderLayerRegistrationCallback.EVENT.register((entityType, entityRenderer, registrationHelper, context) -> {
            if (entityType == EntityTypes.PLAYER && entityRenderer instanceof AvatarRenderer) {
                registrationHelper.register(new NeckwearRenderLayer((AvatarRenderer) entityRenderer));
            }
        });
    }
}
