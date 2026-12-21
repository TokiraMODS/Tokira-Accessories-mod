package dev.tokira.accessories.client.mixin;

import dev.tokira.accessories.data.NeckwearAttachments;
import dev.tokira.accessories.client.render.NeckwearRenderState;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.EntityTypes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AvatarRenderer.class)
public abstract class AvatarRendererMixin {
    @Inject(
            method = "extractRenderState(Lnet/minecraft/world/entity/Avatar;Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;F)V",
            at = @At("RETURN")
    )
    private void tokira$copyWornNeckwear(Avatar avatar, AvatarRenderState state, float partialTick, CallbackInfo ci) {
        String wornId = avatar.getType() == EntityTypes.PLAYER
                ? avatar.getAttached(NeckwearAttachments.WORN)
                : null;
        state.setData(NeckwearRenderState.WORN_NECKWEAR, wornId);
    }
}
