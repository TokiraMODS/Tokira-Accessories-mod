package dev.tokira.accessories.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.resources.Identifier;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Small OBJ/MTL reader for the project's static, textured neckwear meshes. */
public final class NeckwearMesh {
    private static final String MOD_ID = "tokira_accessories";
    private static final String RESOURCE_ROOT = "/assets/tokira_accessories/models/neckwear/";
    private static final Identifier FABRIC_TEXTURE = texture("tokira_fabric.png");
    private static final Map<String, Identifier> TEXTURES = Map.of(
            "tokira_fabric.png", FABRIC_TEXTURE,
            "tokira_leather.png", texture("tokira_leather.png"),
            "tokira_metal.png", texture("tokira_metal.png"),
            "tokira_gem.png", texture("tokira_gem.png"),
            "tokira_leaf.png", texture("tokira_leaf.png"),
            "tokira_shadow.png", texture("tokira_shadow.png")
    );
    private static final Material DEFAULT_MATERIAL = new Material(0xFFFFFFFF, FABRIC_TEXTURE);

    private final Map<Identifier, List<Triangle>> batches;
    private final List<Identifier> textureLayers;

    private NeckwearMesh(Map<Identifier, List<Triangle>> batches) {
        Map<Identifier, List<Triangle>> immutableBatches = new LinkedHashMap<>();
        batches.forEach((texture, triangles) -> immutableBatches.put(texture, List.copyOf(triangles)));
        this.batches = Collections.unmodifiableMap(immutableBatches);
        this.textureLayers = List.copyOf(immutableBatches.keySet());
    }

    public static NeckwearMesh load(String modelName) throws IOException {
        Map<String, Material> materials = loadMaterials(modelName + ".mtl");
        List<Position> positions = new ArrayList<>();
        List<TextureCoordinate> textureCoordinates = new ArrayList<>();
        Map<Identifier, List<Triangle>> trianglesByTexture = new LinkedHashMap<>();
        String materialName = "cloth";

        try (BufferedReader reader = open(modelName + ".obj")) {
            String line;
            while ((line = reader.readLine()) != null) {
                String trimmed = line.trim();
                if (trimmed.isEmpty() || trimmed.startsWith("#")) {
                    continue;
                }

                if (trimmed.startsWith("v ")) {
                    String[] parts = trimmed.split("\\s+");
                    positions.add(new Position(
                            Float.parseFloat(parts[1]),
                            Float.parseFloat(parts[2]),
                            Float.parseFloat(parts[3])
                    ));
                } else if (trimmed.startsWith("vt ")) {
                    String[] parts = trimmed.split("\\s+");
                    textureCoordinates.add(new TextureCoordinate(
                            Float.parseFloat(parts[1]),
                            Float.parseFloat(parts[2])
                    ));
                } else if (trimmed.startsWith("usemtl ")) {
                    materialName = trimmed.substring("usemtl ".length()).trim();
                } else if (trimmed.startsWith("f ")) {
                    String[] parts = trimmed.substring(2).trim().split("\\s+");
                    if (parts.length < 3) {
                        continue;
                    }

                    Material material = materials.getOrDefault(materialName, DEFAULT_MATERIAL);
                    List<Triangle> triangles = trianglesByTexture.computeIfAbsent(
                            material.texture(), ignored -> new ArrayList<>()
                    );
                    Corner first = resolveCorner(parts[0], positions, textureCoordinates);
                    Corner previous = resolveCorner(parts[1], positions, textureCoordinates);
                    for (int index = 2; index < parts.length; index++) {
                        Corner current = resolveCorner(parts[index], positions, textureCoordinates);
                        triangles.add(createTriangle(first, previous, current, material.color()));
                        previous = current;
                    }
                }
            }
        }

        if (trianglesByTexture.values().stream().allMatch(List::isEmpty)) {
            throw new IOException("OBJ model contains no faces: " + modelName);
        }
        return new NeckwearMesh(trianglesByTexture);
    }

    public List<Identifier> textureLayers() {
        return textureLayers;
    }

    public void submit(
            PoseStack.Pose pose,
            VertexConsumer vertices,
            Identifier texture,
            int light
    ) {
        List<Triangle> triangles = batches.get(texture);
        if (triangles == null) {
            return;
        }

        for (Triangle triangle : triangles) {
            int shadedColor = shade(triangle.color(), triangle.normalY(), triangle.normalZ(), triangle.normalX());
            emit(vertices, pose, triangle.a(), shadedColor, triangle, light);
            emit(vertices, pose, triangle.b(), shadedColor, triangle, light);
            emit(vertices, pose, triangle.c(), shadedColor, triangle, light);
            // Entity render pipelines consume quads; repeat C to encode each OBJ triangle without adding a face.
            emit(vertices, pose, triangle.c(), shadedColor, triangle, light);
        }
    }

    private static void emit(
            VertexConsumer consumer,
            PoseStack.Pose pose,
            Corner vertex,
            int color,
            Triangle triangle,
            int light
    ) {
        consumer.addVertex(pose, vertex.x(), vertex.y(), vertex.z())
                .setColor(color | 0xFF000000)
                .setUv(vertex.u(), vertex.v())
                .setUv1(0, 0)
                .setLight(light)
                .setNormal(pose, triangle.normalX(), triangle.normalY(), triangle.normalZ());
    }

    private static Map<String, Material> loadMaterials(String fileName) throws IOException {
        Map<String, Material> materials = new HashMap<>();
        String current = null;
        try (BufferedReader reader = open(fileName)) {
            String line;
            while ((line = reader.readLine()) != null) {
                String trimmed = line.trim();
                if (trimmed.startsWith("newmtl ")) {
                    current = trimmed.substring("newmtl ".length()).trim();
                    materials.put(current, DEFAULT_MATERIAL);
                } else if (current != null && trimmed.startsWith("Kd ")) {
                    String[] parts = trimmed.split("\\s+");
                    int red = channel(Float.parseFloat(parts[1]));
                    int green = channel(Float.parseFloat(parts[2]));
                    int blue = channel(Float.parseFloat(parts[3]));
                    Material previous = materials.get(current);
                    materials.put(current, new Material(
                            0xFF000000 | red << 16 | green << 8 | blue,
                            previous.texture()
                    ));
                } else if (current != null && trimmed.startsWith("map_Kd ")) {
                    String path = trimmed.substring("map_Kd ".length()).trim().replace('\\', '/');
                    int lastSlash = path.lastIndexOf('/');
                    String fileNameOnly = lastSlash >= 0 ? path.substring(lastSlash + 1) : path;
                    Identifier texture = TEXTURES.getOrDefault(fileNameOnly, FABRIC_TEXTURE);
                    Material previous = materials.get(current);
                    materials.put(current, new Material(previous.color(), texture));
                }
            }
        }
        return materials;
    }

    private static Corner resolveCorner(
            String token,
            List<Position> positions,
            List<TextureCoordinate> textureCoordinates
    ) {
        String[] indices = token.split("/", -1);
        Position position = positions.get(resolveIndex(indices[0], positions.size()));
        if (indices.length > 1 && !indices[1].isEmpty()) {
            TextureCoordinate uv = textureCoordinates.get(resolveIndex(indices[1], textureCoordinates.size()));
            return new Corner(position.x(), position.y(), position.z(), uv.u(), uv.v());
        }
        return new Corner(position.x(), position.y(), position.z(), 0.0F, 0.0F);
    }

    private static BufferedReader open(String fileName) throws IOException {
        InputStream stream = NeckwearMesh.class.getResourceAsStream(RESOURCE_ROOT + fileName);
        if (stream == null) {
            throw new IOException("Missing neckwear asset " + RESOURCE_ROOT + fileName);
        }
        return new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8));
    }

    private static int resolveIndex(String indexText, int count) {
        int index = Integer.parseInt(indexText);
        return index > 0 ? index - 1 : count + index;
    }

    private static Triangle createTriangle(Corner a, Corner b, Corner c, int color) {
        float abX = b.x() - a.x();
        float abY = b.y() - a.y();
        float abZ = b.z() - a.z();
        float acX = c.x() - a.x();
        float acY = c.y() - a.y();
        float acZ = c.z() - a.z();
        float normalX = abY * acZ - abZ * acY;
        float normalY = abZ * acX - abX * acZ;
        float normalZ = abX * acY - abY * acX;
        float length = (float) Math.sqrt(normalX * normalX + normalY * normalY + normalZ * normalZ);
        if (length > 0.00001F) {
            normalX /= length;
            normalY /= length;
            normalZ /= length;
        }
        return new Triangle(a, b, c, color, normalX, normalY, normalZ);
    }

    private static int channel(float value) {
        return Math.max(0, Math.min(255, Math.round(value * 255.0F)));
    }

    private static int shade(int color, float normalY, float normalZ, float normalX) {
        // Hand-baked soft studio lighting preserves form; the opaque texture adds a subtle material grain.
        float factor = 0.70F
                + Math.max(0.0F, normalY) * 0.18F
                + Math.max(0.0F, normalZ) * 0.11F
                + Math.max(0.0F, normalX) * 0.04F;
        int red = channel(((color >> 16) & 0xFF) / 255.0F * factor);
        int green = channel(((color >> 8) & 0xFF) / 255.0F * factor);
        int blue = channel((color & 0xFF) / 255.0F * factor);
        return 0xFF000000 | red << 16 | green << 8 | blue;
    }

    private static Identifier texture(String fileName) {
        return Identifier.fromNamespaceAndPath(MOD_ID, "textures/models/neckwear/" + fileName);
    }

    private record Position(float x, float y, float z) {
    }

    private record TextureCoordinate(float u, float v) {
    }

    private record Corner(float x, float y, float z, float u, float v) {
    }

    private record Material(int color, Identifier texture) {
    }

    private record Triangle(
            Corner a,
            Corner b,
            Corner c,
            int color,
            float normalX,
            float normalY,
            float normalZ
    ) {
    }
}
