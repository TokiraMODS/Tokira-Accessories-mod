package dev.tokira.accessories.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Small OBJ/MTL reader for the project's static, triangle/quad neckwear meshes. */
public final class NeckwearMesh {
    private static final String RESOURCE_ROOT = "/assets/tokira_accessories/models/neckwear/";
    private final List<Triangle> triangles;

    private NeckwearMesh(List<Triangle> triangles) {
        this.triangles = List.copyOf(triangles);
    }

    public static NeckwearMesh load(String modelName) throws IOException {
        Map<String, Integer> materials = loadMaterials(modelName + ".mtl");
        List<Vertex> vertices = new ArrayList<>();
        List<Triangle> triangles = new ArrayList<>();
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
                    vertices.add(new Vertex(
                            Float.parseFloat(parts[1]),
                            Float.parseFloat(parts[2]),
                            Float.parseFloat(parts[3])
                    ));
                } else if (trimmed.startsWith("usemtl ")) {
                    materialName = trimmed.substring("usemtl ".length()).trim();
                } else if (trimmed.startsWith("f ")) {
                    String[] parts = trimmed.substring(2).trim().split("\\s+");
                    if (parts.length < 3) {
                        continue;
                    }

                    int first = resolveIndex(parts[0], vertices.size());
                    int previous = resolveIndex(parts[1], vertices.size());
                    int color = materials.getOrDefault(materialName, 0xFFFFFFFF);
                    for (int index = 2; index < parts.length; index++) {
                        int current = resolveIndex(parts[index], vertices.size());
                        triangles.add(createTriangle(
                                vertices.get(first),
                                vertices.get(previous),
                                vertices.get(current),
                                color
                        ));
                        previous = current;
                    }
                }
            }
        }

        if (triangles.isEmpty()) {
            throw new IOException("OBJ model contains no faces: " + modelName);
        }
        return new NeckwearMesh(triangles);
    }

    public void submit(PoseStack.Pose pose, VertexConsumer vertices) {
        for (Triangle triangle : triangles) {
            int shadedColor = shade(triangle.color, triangle.normalY, triangle.normalZ, triangle.normalX);
            emit(vertices, pose, triangle.a, shadedColor);
            emit(vertices, pose, triangle.b, shadedColor);
            emit(vertices, pose, triangle.c, shadedColor);
            // debugFilledBox is a QUADS pipeline; repeat C to encode this OBJ triangle as a degenerate quad.
            emit(vertices, pose, triangle.c, shadedColor);
        }
    }

    private static void emit(VertexConsumer consumer, PoseStack.Pose pose, Vertex vertex, int color) {
        consumer.addVertex(pose, vertex.x, vertex.y, vertex.z).setColor(color);
    }

    private static Map<String, Integer> loadMaterials(String fileName) throws IOException {
        Map<String, Integer> materials = new HashMap<>();
        String current = null;
        try (BufferedReader reader = open(fileName)) {
            String line;
            while ((line = reader.readLine()) != null) {
                String trimmed = line.trim();
                if (trimmed.startsWith("newmtl ")) {
                    current = trimmed.substring("newmtl ".length()).trim();
                } else if (current != null && trimmed.startsWith("Kd ")) {
                    String[] parts = trimmed.split("\\s+");
                    int red = channel(Float.parseFloat(parts[1]));
                    int green = channel(Float.parseFloat(parts[2]));
                    int blue = channel(Float.parseFloat(parts[3]));
                    materials.put(current, 0xFF000000 | red << 16 | green << 8 | blue);
                }
            }
        }
        return materials;
    }

    private static BufferedReader open(String fileName) throws IOException {
        InputStream stream = NeckwearMesh.class.getResourceAsStream(RESOURCE_ROOT + fileName);
        if (stream == null) {
            throw new IOException("Missing neckwear asset " + RESOURCE_ROOT + fileName);
        }
        return new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8));
    }

    private static int resolveIndex(String token, int vertexCount) {
        String indexText = token.split("/", 2)[0];
        int index = Integer.parseInt(indexText);
        return index > 0 ? index - 1 : vertexCount + index;
    }

    private static Triangle createTriangle(Vertex a, Vertex b, Vertex c, int color) {
        float abX = b.x - a.x;
        float abY = b.y - a.y;
        float abZ = b.z - a.z;
        float acX = c.x - a.x;
        float acY = c.y - a.y;
        float acZ = c.z - a.z;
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
        // Hand-baked soft studio lighting keeps the faceted OBJ readable in the mesh-only render pass.
        float factor = 0.70F
                + Math.max(0.0F, normalY) * 0.18F
                + Math.max(0.0F, normalZ) * 0.11F
                + Math.max(0.0F, normalX) * 0.04F;
        int red = channel(((color >> 16) & 0xFF) / 255.0F * factor);
        int green = channel(((color >> 8) & 0xFF) / 255.0F * factor);
        int blue = channel((color & 0xFF) / 255.0F * factor);
        return (color & 0xFF000000) | red << 16 | green << 8 | blue;
    }

    private record Vertex(float x, float y, float z) {
    }

    private record Triangle(Vertex a, Vertex b, Vertex c, int color, float normalX, float normalY, float normalZ) {
    }
}
