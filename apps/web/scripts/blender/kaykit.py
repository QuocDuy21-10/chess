"""What the build_kaykit_*.py scripts share: team colours, and meshes made here that ride on the KayKit rig."""
import math

import bmesh
import bpy
from mathutils import Matrix

COLUMNS, ROWS = 8, 4  # a KayKit texture is a grid of gradient swatches, counted from its top left


def uv(column, row):
    """The Blender UV in the middle of a swatch (Blender counts v from the bottom)."""
    return ((column + 0.5) / COLUMNS, 1 - (row + 0.3) / ROWS)


def wear_team_colour(material_name, swatches):
    """Repaints these swatches magenta, keeping their shading: GlbPiece.tsx swaps magenta for the team's colour."""
    texture = next(n for n in bpy.data.materials[material_name].node_tree.nodes if n.type == "TEX_IMAGE")
    width, height = texture.image.size
    pixels = list(texture.image.pixels)
    for column, row in swatches:
        cells = [
            (y * width + x) * 4
            for y in range(height - (row + 1) * height // ROWS, height - row * height // ROWS)
            for x in range(column * width // COLUMNS, (column + 1) * width // COLUMNS)
        ]
        light = [max(pixels[i : i + 3]) for i in cells]
        low, high = min(light), max(light)
        for i, value in zip(cells, light):
            shade = 0.67 + 0.33 * ((value - low) / (high - low) if high > low else 1)
            pixels[i : i + 3] = (shade, 0.0, shade)
    team = bpy.data.images.new(f"{material_name}_texture_team", width, height, alpha=True)
    team.pixels = pixels
    team.pack()
    texture.image = team


def follow(obj, rig, bone):
    """Makes a mesh modelled in the rig's rest space move with one bone."""
    obj.vertex_groups.new(name=bone).add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    obj.parent = rig


class Parts:
    """A mesh built part by part, each part painted with one swatch of the texture."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def paint(self, swatch):
        for face in self.bm.faces:
            if not face.tag:
                face.tag = True
                for loop in face.loops:
                    loop[self.uv].uv = uv(*swatch)

    def box(self, centre, size, swatch, tilt=0.0, bevel=0.05):
        """A chunky box; `tilt` degrees about X leans its top towards the front (-Y)."""
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1.0)
        bmesh.ops.scale(part, vec=size, verts=part.verts)
        if bevel:
            bmesh.ops.bevel(part, geom=part.edges[:], offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
        matrix = Matrix.Translation(centre) @ Matrix.Rotation(math.radians(tilt), 4, "X")
        bmesh.ops.transform(part, matrix=matrix, verts=part.verts)
        mesh = bpy.data.meshes.new("part")
        part.to_mesh(mesh)
        part.free()
        self.bm.from_mesh(mesh)  # new faces come in untagged
        bpy.data.meshes.remove(mesh)
        self.paint(swatch)

    def cone(self, centre, bottom, top, depth, swatch, segments=6, caps=True):
        bmesh.ops.create_cone(
            self.bm, cap_ends=caps, segments=segments, radius1=bottom, radius2=top, depth=depth,
            matrix=Matrix.Translation(centre),
        )
        self.paint(swatch)

    def object(self, name, material_name):
        mesh = bpy.data.meshes.new(name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        mesh.materials.append(bpy.data.materials[material_name])
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def crown(rig, material_name, gold, centre_y, base, radius, points):
    """A gold crown whose band starts `base` above the ground, worn on the head."""
    parts = Parts()
    parts.cone((0, centre_y, base + 0.08), radius, radius * 1.08, 0.16, gold, segments=16, caps=False)
    for i in range(points):
        angle = i * 2 * math.pi / points
        x, y = radius * 1.04 * math.sin(angle), radius * 1.04 * math.cos(angle)
        parts.cone((x, centre_y + y, base + 0.28), 0.09, 0.005, 0.26, gold, segments=4)
    obj = parts.object("Crown", material_name)
    follow(obj, rig, "head")
    return obj
