#!/usr/bin/env python3
"""Generate the low-poly OBJ/MTL accessory meshes, item icons, and resource JSON."""

from __future__ import annotations

import json
import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src/main/resources/assets/tokira_accessories"
MODELS = ASSETS / "models/neckwear"
MESH_TEXTURES = ASSETS / "textures/models/neckwear"
ITEM_TEXTURES = ASSETS / "textures/item"
ITEM_MODELS = ASSETS / "models/item"
ITEM_DEFS = ASSETS / "items"
LANG = ASSETS / "lang/en_us.json"
DATA = ROOT / "src/main/resources/data/tokira_accessories"

ORING_VARIANTS = {
    "midnight_choker_o_ring": {
        "base": "midnight_choker", "band_bottom": -0.052, "front_z": 0.134, "center_y": -0.150,
    },
    "rose_choker_o_ring": {
        "base": "rose_choker", "band_bottom": -0.052, "front_z": 0.134, "center_y": -0.162,
    },
    "obsidian_spiked_collar_o_ring": {
        "base": "obsidian_spiked_collar", "band_bottom": -0.083, "front_z": 0.140, "center_y": -0.194,
    },
    "celestial_collar_o_ring": {
        "base": "celestial_collar", "band_bottom": -0.060, "front_z": 0.136, "center_y": -0.120,
        "remove_materials": ("moon",),
    },
}


def material_texture_name(material: str) -> str:
    if material in {"metal", "trim", "bronze", "silver"}:
        texture = "tokira_metal.png"
    elif material in {"gem", "glint", "turquoise", "moon", "pearl"}:
        texture = "tokira_gem.png"
    elif material == "leaf":
        texture = "tokira_leaf.png"
    elif material == "shadow":
        texture = "tokira_shadow.png"
    elif material == "leather":
        texture = "tokira_leather.png"
    else:
        texture = "tokira_fabric.png"
    # MTL resolves map_Kd relative to models/neckwear; mirror the game resource layout.
    return f"../../textures/models/neckwear/{texture}"


class ObjBuilder:
    def __init__(self, name: str, materials: dict[str, str]):
        self.name = name
        self.materials = materials
        self.vertices: list[tuple[float, float, float]] = []
        self.faces: list[tuple[str, tuple[int, ...]]] = []

    def vertex(self, x: float, y: float, z: float) -> int:
        self.vertices.append((x, y, z))
        return len(self.vertices)

    def face(self, material: str, *points: int) -> None:
        self.faces.append((material, tuple(points)))

    def quad(self, material: str, a: int, b: int, c: int, d: int) -> None:
        self.face(material, a, b, c, d)

    def write(self) -> None:
        MODELS.mkdir(parents=True, exist_ok=True)
        minimum_y = min(vertex[1] for vertex in self.vertices)
        y_range = max(max(vertex[1] for vertex in self.vertices) - minimum_y, 0.000001)
        faces_with_uv = []
        texture_coordinates: list[tuple[float, float]] = []
        for material, face in self.faces:
            us = [((math.atan2(self.vertices[index - 1][0], self.vertices[index - 1][2]) / math.tau) + 0.5) % 1.0 for index in face]
            if max(us) - min(us) > 0.5:
                us = [u + 1.0 if u < 0.5 else u for u in us]
            uv_indices = []
            for vertex_index, u in zip(face, us):
                y = self.vertices[vertex_index - 1][1]
                texture_coordinates.append((u, (y - minimum_y) / y_range))
                uv_indices.append(len(texture_coordinates))
            faces_with_uv.append((material, face, uv_indices))

        with (MODELS / f"{self.name}.obj").open("w", encoding="utf-8") as out:
            out.write(f"# Tokira Accessories low-poly mesh: {self.name}\n")
            out.write(f"mtllib {self.name}.mtl\n")
            out.write("# Dimensions are in block-sized units; local Y is up. UVs wrap around the neck.\n")
            for x, y, z in self.vertices:
                out.write(f"v {x:.6f} {y:.6f} {z:.6f}\n")
            for u, v in texture_coordinates:
                out.write(f"vt {u:.6f} {v:.6f}\n")
            current = None
            for material, face, uv_indices in faces_with_uv:
                if material != current:
                    current = material
                    out.write(f"usemtl {current}\n")
                out.write("f " + " ".join(f"{vertex}/{uv}" for vertex, uv in zip(face, uv_indices)) + "\n")
        with (MODELS / f"{self.name}.mtl").open("w", encoding="utf-8") as out:
            out.write(f"# Materials for {self.name}; all diffuse textures are fully opaque.\n")
            materials = list(self.materials.items())
            for index, (name, color) in enumerate(materials):
                out.write(f"newmtl {name}\n")
                out.write("Ka 0.180000 0.180000 0.180000\n")
                out.write(f"Kd {color}\n")
                out.write(f"map_Kd {material_texture_name(name)}\n")
                out.write("d 1.000000\n")
                out.write("Ks 0.220000 0.220000 0.220000\n")
                out.write("Ns 36.000000\n")
                out.write("illum 2\n")
                if index < len(materials) - 1:
                    out.write("\n")


def material_set(**values: str) -> dict[str, str]:
    return values


def add_band(
    obj: ObjBuilder,
    *,
    outer_x: float,
    outer_z: float,
    inner_x: float,
    inner_z: float,
    y_top: float,
    y_bottom: float,
    material: str,
    inner_material: str = "shadow",
    top_material: str | None = None,
    bottom_material: str | None = None,
    segments: int = 32,
) -> None:
    height = abs(y_bottom - y_top)
    direction = 1.0 if y_bottom >= y_top else -1.0
    bevel = min(0.006, height * 0.24, (outer_x - inner_x) * 0.22, (outer_z - inner_z) * 0.22)
    profile_y = (y_top, y_top + direction * bevel, y_bottom - direction * bevel, y_bottom)
    outer_x_profile = (outer_x - bevel, outer_x, outer_x, outer_x - bevel)
    outer_z_profile = (outer_z - bevel, outer_z, outer_z, outer_z - bevel)
    inner_x_profile = (inner_x + bevel, inner_x, inner_x, inner_x + bevel)
    inner_z_profile = (inner_z + bevel, inner_z, inner_z, inner_z + bevel)
    outer: list[list[int]] = [[] for _ in profile_y]
    inner: list[list[int]] = [[] for _ in profile_y]

    for i in range(segments):
        angle = math.tau * i / segments
        cosine, sine = math.cos(angle), math.sin(angle)
        for layer, y in enumerate(profile_y):
            outer[layer].append(obj.vertex(outer_x_profile[layer] * cosine, y, outer_z_profile[layer] * sine))
            inner[layer].append(obj.vertex(inner_x_profile[layer] * cosine, y, inner_z_profile[layer] * sine))

    top_mat = top_material or material
    bottom_mat = bottom_material or material
    for i in range(segments):
        j = (i + 1) % segments
        for layer in range(len(profile_y) - 1):
            # Separate bevel rings soften both band edges and expose a bright chamfer.
            obj.quad(material, outer[layer][i], outer[layer + 1][i], outer[layer + 1][j], outer[layer][j])
            obj.quad(inner_material, inner[layer][j], inner[layer + 1][j], inner[layer + 1][i], inner[layer][i])
        obj.quad(top_mat, outer[0][j], outer[0][i], inner[0][i], inner[0][j])
        obj.quad(bottom_mat, outer[-1][i], outer[-1][j], inner[-1][j], inner[-1][i])


def add_box(obj: ObjBuilder, center: tuple[float, float, float], size: tuple[float, float, float], material: str) -> None:
    cx, cy, cz = center
    sx, sy, sz = (v / 2 for v in size)
    v = [
        obj.vertex(cx - sx, cy - sy, cz - sz),
        obj.vertex(cx + sx, cy - sy, cz - sz),
        obj.vertex(cx + sx, cy + sy, cz - sz),
        obj.vertex(cx - sx, cy + sy, cz - sz),
        obj.vertex(cx - sx, cy - sy, cz + sz),
        obj.vertex(cx + sx, cy - sy, cz + sz),
        obj.vertex(cx + sx, cy + sy, cz + sz),
        obj.vertex(cx - sx, cy + sy, cz + sz),
    ]
    for face in (
        (0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7),
        (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0),
    ):
        obj.quad(material, *(v[i] for i in face))


def add_octahedron(obj: ObjBuilder, center: tuple[float, float, float], scale: tuple[float, float, float], material: str) -> None:
    cx, cy, cz = center
    sx, sy, sz = scale
    top = obj.vertex(cx, cy + sy, cz)
    bottom = obj.vertex(cx, cy - sy, cz)
    around = [
        obj.vertex(cx + sx, cy, cz),
        obj.vertex(cx, cy, cz + sz),
        obj.vertex(cx - sx, cy, cz),
        obj.vertex(cx, cy, cz - sz),
    ]
    for i in range(4):
        j = (i + 1) % 4
        obj.face(material, top, around[i], around[j])
        obj.face(material, bottom, around[j], around[i])


def add_uv_sphere(
    obj: ObjBuilder,
    center: tuple[float, float, float],
    scale: tuple[float, float, float],
    material: str,
    longitude: int = 10,
    latitude: int = 5,
) -> None:
    cx, cy, cz = center
    sx, sy, sz = scale
    rows: list[list[int]] = []
    for row in range(latitude + 1):
        phi = -math.pi / 2 + math.pi * row / latitude
        ring: list[int] = []
        for col in range(longitude):
            theta = math.tau * col / longitude
            ring.append(obj.vertex(
                cx + sx * math.cos(phi) * math.cos(theta),
                cy + sy * math.sin(phi),
                cz + sz * math.cos(phi) * math.sin(theta),
            ))
        rows.append(ring)
    for row in range(latitude):
        for col in range(longitude):
            nxt = (col + 1) % longitude
            obj.quad(material, rows[row][col], rows[row + 1][col], rows[row + 1][nxt], rows[row][nxt])


def add_star(obj: ObjBuilder, center: tuple[float, float, float], radius: float, material: str, depth: float = 0.012) -> None:
    cx, cy, cz = center
    outer: list[tuple[float, float]] = []
    for i in range(10):
        angle = math.pi / 2 + math.tau * i / 10
        r = radius if i % 2 == 0 else radius * 0.43
        outer.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
    front_center = obj.vertex(cx, cy, cz + depth / 2)
    back_center = obj.vertex(cx, cy, cz - depth / 2)
    front = [obj.vertex(x, y, cz + depth / 2) for x, y in outer]
    back = [obj.vertex(x, y, cz - depth / 2) for x, y in outer]
    for i in range(10):
        j = (i + 1) % 10
        obj.face(material, front_center, front[i], front[j])
        obj.face(material, back_center, back[j], back[i])
        obj.quad(material, front[i], back[i], back[j], front[j])


def add_spike(obj: ObjBuilder, angle: float, outer_x: float, outer_z: float, material: str = "metal") -> None:
    ux, uz = math.cos(angle), math.sin(angle)
    tx, tz = -uz, ux
    base_x, base_z = outer_x * ux, outer_z * uz
    base_y = 0.0
    base_radius = 0.018
    base: list[int] = []
    for i in range(6):
        phi = math.tau * i / 6
        base.append(obj.vertex(
            base_x + tx * math.cos(phi) * base_radius,
            base_y + math.sin(phi) * base_radius,
            base_z + tz * math.cos(phi) * base_radius,
        ))
    tip = obj.vertex(base_x + ux * 0.055, base_y + 0.006, base_z + uz * 0.055)
    center = obj.vertex(base_x, base_y, base_z)
    for i in range(6):
        j = (i + 1) % 6
        obj.face(material, base[i], base[j], tip)
        obj.face("trim", center, base[j], base[i])


def add_front_buckle(obj: ObjBuilder, outer_z: float, y: float = 0.0, material: str = "metal", gem_material: str | None = None) -> None:
    add_box(obj, (0.0, y, outer_z + 0.006), (0.115, 0.060, 0.018), material)
    if gem_material:
        add_octahedron(obj, (0.0, y - 0.002, outer_z + 0.023), (0.022, 0.028, 0.014), gem_material)


def add_torus(
    obj: ObjBuilder,
    center: tuple[float, float, float],
    major_radius: float,
    tube_radius: float,
    material: str,
    segments: int = 24,
    tube_segments: int = 8,
) -> None:
    """Create a closed, hollow metal loop facing the mannequin's front (+Z)."""
    cx, cy, cz = center
    rings: list[list[int]] = []
    for segment in range(segments):
        angle = math.tau * segment / segments
        ring: list[int] = []
        for side in range(tube_segments):
            tube_angle = math.tau * side / tube_segments
            radius = major_radius + tube_radius * math.cos(tube_angle)
            ring.append(obj.vertex(
                cx + radius * math.cos(angle),
                cy + radius * math.sin(angle),
                cz + tube_radius * math.sin(tube_angle),
            ))
        rings.append(ring)

    for segment in range(segments):
        next_segment = (segment + 1) % segments
        for side in range(tube_segments):
            next_side = (side + 1) % tube_segments
            obj.quad(
                material,
                rings[segment][side],
                rings[next_segment][side],
                rings[next_segment][next_side],
                rings[segment][next_side],
            )


def add_o_ring(
    obj: ObjBuilder,
    *,
    band_bottom: float,
    front_z: float,
    center_y: float,
    material: str = "metal",
) -> None:
    major_radius = 0.034
    tube_radius = 0.007
    ring_top = center_y + major_radius + tube_radius
    bridge_height = abs(band_bottom - ring_top) + 0.016
    bridge_y = (band_bottom + ring_top) / 2

    # A small metal hanger overlaps the collar's lower edge and the top of the loop.
    add_box(obj, (0.0, bridge_y, front_z + 0.014), (0.034, bridge_height, 0.018), material)
    add_torus(
        obj,
        (0.0, center_y, front_z + 0.031),
        major_radius,
        tube_radius,
        material,
    )


def build_models() -> None:
    # Local +Z is the mannequin's front. The mesh itself is centered on the neck.
    models: dict[str, ObjBuilder] = {}

    midnight = ObjBuilder("midnight_choker", material_set(
        velvet="0.105000 0.063000 0.105000", shadow="0.035000 0.026000 0.050000",
        trim="0.840000 0.600000 0.245000", metal="0.960000 0.755000 0.345000",
        gem="0.460000 0.180000 0.600000", glint="1.000000 0.900000 0.610000",
    ))
    add_band(midnight, outer_x=0.158, outer_z=0.132, inner_x=0.132, inner_z=0.106,
             y_top=-0.052, y_bottom=0.052, material="velvet", inner_material="shadow")
    add_band(midnight, outer_x=0.160, outer_z=0.134, inner_x=0.131, inner_z=0.105,
             y_top=-0.052, y_bottom=-0.039, material="trim", inner_material="trim")
    add_band(midnight, outer_x=0.160, outer_z=0.134, inner_x=0.131, inner_z=0.105,
             y_top=0.039, y_bottom=0.052, material="trim", inner_material="trim")
    add_front_buckle(midnight, 0.136, y=0.0, material="metal", gem_material="gem")
    add_octahedron(midnight, (-0.102, -0.006, 0.118), (0.010, 0.010, 0.008), "glint")
    add_octahedron(midnight, (0.102, -0.006, 0.118), (0.010, 0.010, 0.008), "glint")
    models[midnight.name] = midnight

    rose = ObjBuilder("rose_choker", material_set(
        rose="0.470000 0.115000 0.235000", shadow="0.190000 0.045000 0.105000",
        trim="0.910000 0.455000 0.485000", metal="0.940000 0.700000 0.520000",
        petal="0.820000 0.105000 0.255000", petal_light="1.000000 0.285000 0.390000",
        leaf="0.175000 0.380000 0.235000", pearl="1.000000 0.850000 0.700000",
    ))
    add_band(rose, outer_x=0.158, outer_z=0.132, inner_x=0.132, inner_z=0.106,
             y_top=-0.052, y_bottom=0.052, material="rose", inner_material="shadow")
    add_band(rose, outer_x=0.160, outer_z=0.134, inner_x=0.131, inner_z=0.105,
             y_top=-0.052, y_bottom=-0.041, material="trim", inner_material="trim")
    add_band(rose, outer_x=0.160, outer_z=0.134, inner_x=0.131, inner_z=0.105,
             y_top=0.041, y_bottom=0.052, material="trim", inner_material="trim")
    # Small dimensional rose pendant rather than a flat decal.
    for i in range(5):
        angle = math.tau * i / 5
        add_uv_sphere(rose, (math.cos(angle) * 0.019, -0.080 + math.sin(angle) * 0.012, 0.145),
                      (0.021, 0.018, 0.012), "petal_light" if i % 2 == 0 else "petal", 8, 4)
    add_uv_sphere(rose, (0.0, -0.080, 0.160), (0.017, 0.018, 0.015), "petal", 8, 4)
    add_uv_sphere(rose, (-0.032, -0.065, 0.135), (0.018, 0.008, 0.007), "leaf", 8, 3)
    add_uv_sphere(rose, (0.032, -0.065, 0.135), (0.018, 0.008, 0.007), "leaf", 8, 3)
    add_octahedron(rose, (-0.112, 0.0, 0.115), (0.008, 0.008, 0.008), "pearl")
    add_octahedron(rose, (0.112, 0.0, 0.115), (0.008, 0.008, 0.008), "pearl")
    models[rose.name] = rose

    obsidian = ObjBuilder("obsidian_spiked_collar", material_set(
        leather="0.065000 0.071000 0.090000", shadow="0.025000 0.028000 0.040000",
        trim="0.390000 0.420000 0.485000", metal="0.760000 0.800000 0.860000",
        bronze="0.740000 0.445000 0.190000", gem="0.180000 0.365000 0.635000",
    ))
    add_band(obsidian, outer_x=0.165, outer_z=0.138, inner_x=0.132, inner_z=0.105,
             y_top=-0.083, y_bottom=0.083, material="leather", inner_material="shadow")
    add_band(obsidian, outer_x=0.167, outer_z=0.140, inner_x=0.130, inner_z=0.103,
             y_top=-0.083, y_bottom=-0.067, material="bronze", inner_material="bronze")
    add_band(obsidian, outer_x=0.167, outer_z=0.140, inner_x=0.130, inner_z=0.103,
             y_top=0.067, y_bottom=0.083, material="bronze", inner_material="bronze")
    add_front_buckle(obsidian, 0.143, material="bronze", gem_material="gem")
    for i in range(10):
        angle = math.tau * i / 10 + math.pi / 10
        if math.sin(angle) > 0.84 and abs(math.cos(angle)) < 0.35:
            continue
        add_spike(obsidian, angle, 0.169, 0.142, "metal")
    for i in range(12):
        angle = math.tau * i / 12
        add_octahedron(obsidian, (0.166 * math.cos(angle), 0.0, 0.139 * math.sin(angle)),
                       (0.008, 0.008, 0.008), "trim")
    models[obsidian.name] = obsidian

    celestial = ObjBuilder("celestial_collar", material_set(
        midnight="0.055000 0.105000 0.270000", shadow="0.020000 0.040000 0.120000",
        trim="0.900000 0.610000 0.245000", metal="1.000000 0.785000 0.390000",
        turquoise="0.120000 0.690000 0.730000", silver="0.720000 0.870000 0.930000",
        moon="0.950000 0.870000 0.590000",
    ))
    add_band(celestial, outer_x=0.160, outer_z=0.134, inner_x=0.133, inner_z=0.107,
             y_top=-0.060, y_bottom=0.060, material="midnight", inner_material="shadow")
    add_band(celestial, outer_x=0.162, outer_z=0.136, inner_x=0.131, inner_z=0.105,
             y_top=-0.060, y_bottom=-0.047, material="trim", inner_material="trim")
    add_band(celestial, outer_x=0.162, outer_z=0.136, inner_x=0.131, inner_z=0.105,
             y_top=0.047, y_bottom=0.060, material="trim", inner_material="trim")
    add_front_buckle(celestial, 0.139, y=0.005, material="metal", gem_material="turquoise")
    add_star(celestial, (-0.072, -0.045, 0.124), 0.025, "silver")
    add_star(celestial, (0.072, -0.045, 0.124), 0.025, "silver")
    add_star(celestial, (0.0, -0.103, 0.145), 0.040, "moon", depth=0.018)
    add_octahedron(celestial, (-0.119, 0.010, 0.094), (0.008, 0.008, 0.008), "turquoise")
    add_octahedron(celestial, (0.119, 0.010, 0.094), (0.008, 0.008, 0.008), "turquoise")
    models[celestial.name] = celestial

    for variant_name, spec in ORING_VARIANTS.items():
        base = models[spec["base"]]
        variant = ObjBuilder(variant_name, dict(base.materials))
        variant.vertices = base.vertices.copy()
        removed_materials = set(spec.get("remove_materials", ()))
        variant.faces = [face for face in base.faces if face[0] not in removed_materials]
        add_o_ring(
            variant,
            band_bottom=spec["band_bottom"],
            front_z=spec["front_z"],
            center_y=spec["center_y"],
        )
        models[variant_name] = variant

    for model in models.values():
        model.write()


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


class PixelArt:
    def __init__(self, width: int = 32, height: int = 32):
        self.width = width
        self.height = height
        self.pixels = [[(0, 0, 0, 0) for _ in range(width)] for _ in range(height)]

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.pixels[y][x] = color

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int], width: int = 1) -> None:
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        error = dx - dy
        while True:
            for oy in range(-(width // 2), width // 2 + 1):
                for ox in range(-(width // 2), width // 2 + 1):
                    self.put(x0 + ox, y0 + oy, color)
            if x0 == x1 and y0 == y1:
                break
            twice = 2 * error
            if twice > -dy:
                error -= dy
                x0 += sx
            if twice < dx:
                error += dx
                y0 += sy

    def arc(self, center_x: int, center_y: int, rx: int, ry: int, start: int, end: int, color: tuple[int, int, int, int], width: int) -> None:
        points = []
        for degree in range(start, end + 1, 4):
            angle = math.radians(degree)
            points.append((round(center_x + rx * math.cos(angle)), round(center_y + ry * math.sin(angle))))
        for a, b in zip(points, points[1:]):
            self.line(*a, *b, color, width)

    def save(self, path: Path) -> None:
        raw = bytearray()
        for row in self.pixels:
            raw.append(0)  # PNG filter: None
            for rgba in row:
                raw.extend(rgba)
        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 6, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header) + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + png_chunk(b"IEND", b"")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(png)


def make_mesh_texture(style: str) -> PixelArt:
    image = PixelArt(32, 32)
    for y in range(32):
        for x in range(32):
            if style == "fabric":
                value = 224 - (18 if x % 4 == 0 else 0) - (12 if y % 4 == 0 else 0)
            elif style == "leather":
                grain = (x * 17 + y * 29 + (x * y) % 11) % 23
                value = 202 + grain - (22 if (x + 2 * y) % 9 == 0 else 0)
            elif style == "metal":
                value = 174 + round(72 * (0.5 + 0.5 * math.cos(math.tau * x / 32)))
                if y % 8 == 0:
                    value = min(255, value + 8)
            elif style == "gem":
                facet = (x // 4 + y // 4) % 2
                value = (226 if facet else 176) + ((x + y) % 4) * 5
            elif style == "leaf":
                value = 210 - (28 if x % 8 in (0, 1) else 0) + (y % 4) * 3
            else:  # shadow: opaque, low-contrast texture so the collar itself never alpha-fades.
                value = 226 - (9 if (x + y) % 7 == 0 else 0)
            value = max(0, min(255, value))
            image.put(x, y, (value, value, value, 255))
    return image


def write_mesh_textures() -> None:
    for style in ("fabric", "leather", "metal", "gem", "leaf", "shadow"):
        make_mesh_texture(style).save(MESH_TEXTURES / f"tokira_{style}.png")


def make_icon(name: str, *, base: tuple[int, int, int, int], edge: tuple[int, int, int, int], charm: tuple[int, int, int, int], detail: str) -> PixelArt:
    image = PixelArt()
    dark = (24, 25, 36, 255)
    # Cropped studio card behind the necklace.
    image.rect(4, 4, 27, 27, (31, 35, 49, 255))
    image.rect(5, 5, 26, 26, (43, 48, 63, 255))
    image.arc(16, 12, 10, 9, 3, 177, dark, 7)
    image.arc(16, 11, 9, 8, 5, 175, edge, 5)
    image.arc(16, 10, 8, 7, 8, 172, base, 3)
    # Inner glints define the band as a raised, curved 3D accessory.
    image.line(9, 14, 11, 21, (218, 191, 156, 255), 1)
    image.line(23, 14, 21, 21, (218, 191, 156, 255), 1)
    if detail == "spikes":
        for x in (8, 12, 20, 24):
            image.line(x, 15, x - (1 if x > 16 else -1), 11, (205, 214, 228, 255), 2)
        image.rect(14, 20, 18, 23, edge)
        image.rect(15, 21, 17, 22, charm)
    elif detail == "rose":
        image.rect(14, 19, 18, 23, charm)
        image.put(13, 21, (252, 188, 174, 255))
        image.put(19, 21, (252, 188, 174, 255))
        image.put(16, 18, (252, 188, 174, 255))
        image.put(16, 24, (60, 130, 87, 255))
    elif detail == "star":
        image.line(16, 19, 16, 27, edge, 1)
        image.line(12, 23, 20, 23, edge, 1)
        image.line(13, 20, 19, 26, edge, 1)
        image.line(19, 20, 13, 26, edge, 1)
        image.put(16, 23, charm)
        image.put(8, 12, (235, 231, 194, 255))
        image.put(24, 12, (235, 231, 194, 255))
    else:
        image.rect(14, 20, 18, 23, edge)
        image.put(16, 22, charm)
        image.put(16, 21, (255, 239, 194, 255))
    image.put(7, 7, (226, 190, 127, 255))
    image.put(24, 7, (226, 190, 127, 255))
    return image


def add_o_ring_icon_detail(image: PixelArt) -> None:
    """Add a tiny pixel-art metal loop to the lower edge of a collar icon."""
    center_x, center_y = 16, 27
    dark = (35, 40, 48, 255)
    silver = (190, 200, 211, 255)
    highlight = (245, 238, 220, 255)
    for y in range(center_y - 4, center_y + 5):
        for x in range(center_x - 4, center_x + 5):
            distance = math.hypot(x - center_x, y - center_y)
            if 2.8 <= distance <= 4.2:
                image.put(x, y, dark)
            if 3.1 <= distance <= 3.8:
                image.put(x, y, silver)
    image.put(14, 24, highlight)


def make_o_ring_icon() -> PixelArt:
    image = PixelArt()
    background = (43, 48, 63, 255)
    image.rect(4, 4, 27, 27, (31, 35, 49, 255))
    image.rect(5, 5, 26, 26, background)
    for y in range(6, 27):
        for x in range(6, 27):
            distance = math.hypot(x - 16, y - 16)
            if 6.0 <= distance <= 9.3:
                color = (38, 43, 53, 255) if distance > 8.4 else (160, 174, 192, 255)
                image.put(x, y, color)
    image.put(10, 11, (239, 242, 246, 255))
    image.put(11, 10, (239, 242, 246, 255))
    return image


def write_item_json() -> None:
    entries = {
        "midnight_choker": ("minecraft:black_dye", "minecraft:leather", "minecraft:gold_nugget", "minecraft:string"),
        "rose_choker": ("minecraft:pink_dye", "minecraft:leather", "minecraft:red_dye", "minecraft:gold_nugget"),
        "obsidian_spiked_collar": ("minecraft:black_dye", "minecraft:leather", "minecraft:iron_nugget", "minecraft:amethyst_shard"),
        "celestial_collar": ("minecraft:lapis_lazuli", "minecraft:leather", "minecraft:gold_ingot", "minecraft:amethyst_shard"),
    }
    icons = {
        "midnight_choker": dict(base=(54, 35, 64, 255), edge=(213, 158, 74, 255), charm=(129, 76, 163, 255), detail="gem"),
        "rose_choker": dict(base=(165, 58, 95, 255), edge=(240, 159, 158, 255), charm=(208, 50, 91, 255), detail="rose"),
        "obsidian_spiked_collar": dict(base=(41, 47, 62, 255), edge=(167, 178, 194, 255), charm=(100, 162, 212, 255), detail="spikes"),
        "celestial_collar": dict(base=(34, 67, 127, 255), edge=(230, 174, 82, 255), charm=(73, 207, 211, 255), detail="star"),
    }
    display_names = {
        "midnight_choker": "Midnight Choker",
        "rose_choker": "Rose Choker",
        "obsidian_spiked_collar": "Obsidian Spiked Collar",
        "celestial_collar": "Celestial Collar",
    }

    entries["o_ring"] = ("minecraft:iron_nugget",) * 4
    display_names["o_ring"] = "O-Ring"
    for variant_name, spec in ORING_VARIANTS.items():
        entries[variant_name] = (f"tokira_accessories:{spec['base']}", "tokira_accessories:o_ring")
        display_names[variant_name] = f"{display_names[spec['base']]} with O-Ring"

    for name, ingredients in entries.items():
        ITEM_DEFS.mkdir(parents=True, exist_ok=True)
        ITEM_MODELS.mkdir(parents=True, exist_ok=True)
        (ITEM_DEFS / f"{name}.json").write_text(json.dumps({
            "model": {
                "type": "minecraft:model",
                "model": f"tokira_accessories:item/{name}",
            },
        }, indent=2) + "\n", encoding="utf-8")
        (ITEM_MODELS / f"{name}.json").write_text(json.dumps({
            "parent": "minecraft:item/generated",
            "textures": {"layer0": f"tokira_accessories:item/{name}"},
        }, indent=2) + "\n", encoding="utf-8")

        if name == "o_ring":
            image = make_o_ring_icon()
        elif name in ORING_VARIANTS:
            base_name = ORING_VARIANTS[name]["base"]
            icon_style = dict(icons[base_name])
            if base_name == "celestial_collar":
                # Retain the two small collar stars, but replace the hanging star charm with the O-ring.
                icon_style["detail"] = "plain"
            image = make_icon(name, **icon_style)
            if base_name == "celestial_collar":
                image.put(8, 12, (235, 231, 194, 255))
                image.put(24, 12, (235, 231, 194, 255))
            add_o_ring_icon_detail(image)
        else:
            image = make_icon(name, **icons[name])
        image.save(ITEM_TEXTURES / f"{name}.png")

        is_component = name == "o_ring"
        recipe = {
            "type": "minecraft:crafting_shapeless",
            "category": "misc" if is_component else "equipment",
            "group": "tokira_accessories_components" if is_component else "tokira_accessories_neckwear",
            "ingredients": list(ingredients),
            "result": {"id": f"tokira_accessories:{name}"},
        }
        recipe_path = DATA / "recipe" / f"{name}.json"
        recipe_path.parent.mkdir(parents=True, exist_ok=True)
        recipe_path.write_text(json.dumps(recipe, indent=2) + "\n", encoding="utf-8")

        advancement = {
            "parent": "minecraft:recipes/root",
            "criteria": {
                "has_material": {
                    "trigger": "minecraft:inventory_changed",
                    "conditions": {"items": [{"items": ingredients[0]}]},
                },
                "has_the_recipe": {
                    "trigger": "minecraft:recipe_unlocked",
                    "conditions": {"recipes": f"tokira_accessories:{name}"},
                },
            },
            "requirements": [["has_material", "has_the_recipe"]],
            "rewards": {"recipes": [f"tokira_accessories:{name}"]},
        }
        advancement_path = DATA / "advancement" / "recipes" / "misc" / f"{name}.json"
        advancement_path.parent.mkdir(parents=True, exist_ok=True)
        advancement_path.write_text(json.dumps(advancement, indent=2) + "\n", encoding="utf-8")

    translations = {
        "itemGroup.tokira_accessories.main": "Tokira Accessories",
        "message.tokira_accessories.equipped": "You put on the neck accessory.",
        "message.tokira_accessories.removed": "You take off the neck accessory.",
    }
    translations.update({f"item.tokira_accessories.{name}": label for name, label in display_names.items()})
    LANG.parent.mkdir(parents=True, exist_ok=True)
    LANG.write_text(json.dumps(translations, indent=2) + "\n", encoding="utf-8")
    make_icon("icon", **icons["midnight_choker"]).save(ASSETS / "icon.png")


def main() -> None:
    build_models()
    write_mesh_textures()
    write_item_json()
    print("Generated eight UV-mapped OBJ/MTL neckwear meshes, opaque surface textures, the O-Ring item, icons, and recipes.")


if __name__ == "__main__":
    main()
