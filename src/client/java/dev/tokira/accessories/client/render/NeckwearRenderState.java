package dev.tokira.accessories.client.render;

import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;

/** Render-state bridge populated while the avatar is extracted. */
public final class NeckwearRenderState {
    public static final RenderStateDataKey<String> WORN_NECKWEAR = RenderStateDataKey.create(
            () -> "tokira accessories worn neckwear id"
    );

    private NeckwearRenderState() {
    }
}
