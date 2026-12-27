package dev.tokira.accessories.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.tokira.accessories.item.NeckwearItem;
import dev.tokira.accessories.item.NeckwearItems;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;

/** Draws the textured 3D OBJ model over the player's neck in first- and third-person entity renders. */
public final class NeckwearRenderLayer extends RenderLayer<AvatarRenderState, PlayerModel> {
    public NeckwearRenderLayer(RenderLayerParent<AvatarRenderState, PlayerModel> parent) {
        super(parent);
    }

    @Override
    public void submit(
            PoseStack poseStack,
            SubmitNodeCollector nodeCollector,
            int light,
            AvatarRenderState state,
            float limbAngle,
            float limbDistance
    ) {
        String wornId = state.getData(NeckwearRenderState.WORN_NECKWEAR);
        if (wornId == null) {
            return;
        }

        NeckwearItem item = NeckwearItems.byId(wornId);
        NeckwearMesh mesh = NeckwearMeshRegistry.get(wornId);
        if (item == null || mesh == null) {
            return;
        }

        poseStack.pushPose();
        // Avatar layer space: blocks, +Y points down, origin at the neck line (head bottom edge).
        // Flip the Y-up OBJ first, then drop the band a hair below the neck so it hugs the collarbone
        // and hangs the pendant down the chest.
        poseStack.scale(1.0F, -1.0F, 1.0F);
        poseStack.translate(0.0F, -0.06F, 0.0F);
        for (Identifier texture : mesh.textureLayers()) {
            nodeCollector.submitCustomGeometry(
                    poseStack,
                    RenderTypes.entityCutout(texture),
                    (pose, vertices) -> mesh.submit(pose, vertices, texture, light)
            );
        }
        poseStack.popPose();
    }
}
