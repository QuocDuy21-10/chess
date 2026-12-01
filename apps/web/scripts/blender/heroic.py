"""
What every realistic civilization's builds share (build_egypt_*.py, build_daiviet_*.py, build_china_*.py): a flat-swatch palette, an
MPFB 2 human, posing helpers, simple mesh shapes, four-legged rigs (the horse among them), mounting a rider, and the
export of the five clips idle / walk / attack / hit / die (attack strikes at 0.6 of its length).

Each piece is one skinned mesh with two materials sharing one 64x64 palette texture: slot 0 for everything, slot 1
for the team colour, which GlbPiece.tsx recolours (magenta). Faces are painted by putting their UVs on a swatch.

Run a build (MPFB is a user extension, so no --factory-startup):
  npm run egypt pawn        -> assets-src/egypt/pawn.glb and renders in assets-src/egypt/renders/pawn/
  npm run daiviet pawn      -> assets-src/daiviet/pawn.glb and renders in assets-src/daiviet/renders/pawn/
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

FPS = 30
DECIMATE = float(os.environ.get("DECIMATE", "0.35"))

# Palette swatches (sRGB). Index -> 8x8 block in a 64x64 texture.
SWATCHES = ["#8a5a3b", "#1b1410", "#120d0a", "#ece4d0", "#ff00ff", "#d9c7a3", "#6b4a2b", "#b07a3a",
            "#d4a017", "#1f4e9c", "#a4442a", "#c8a050", "#141414",
            # Đại Việt: red lacquer, black lacquer, brown robe, celadon, elephant grey, ivory, rattan, imperial yellow
            "#9e1c1c", "#24140e", "#6e4a2f", "#9fb89a", "#7d7a76", "#efe6cf", "#b8955a", "#e3c04a",
            "#c99367",  # the Đại Việt skin
            # China, the terracotta army's paint: cinnabar, malachite, Han purple, jade white, the bare clay, the skin
            "#c8412f", "#3f8f5f", "#5a4a8a", "#dfe6d8", "#a86b4a", "#dcae86"]
SKIN, HAIR, EYE, LINEN, TEAM, HIDE, WOOD, BRONZE, GOLD, LAPIS, OCHRE, LEOPARD, BLACK = range(13)
LACQUER, BLACK_LACQUER, ROBE, CELADON, GREY, IVORY, RATTAN, IMPERIAL, TAN = range(13, 22)
CINNABAR, MALACHITE, HAN_PURPLE, JADE, CLAY, FAIR = range(22, 28)

FORWARD, UP, LEFT = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))  # Blender -Y is glTF +Z: the front
EFFECT = "Effect"  # the bone of a light effect, shrunk to nothing except while a clip scales it up


def H(name):
    """A human bone's full name in MPFB's Mixamo rig."""
    return "mixamorig:" + name


# ---------------------------------------------------------------- palette

def swatch_uv(index):
    return ((index % 8 + 0.5) / 8, (index // 8 + 0.5) / 8)


def swatch_at(u, v):
    """The swatch a UV falls in: swatch_uv's inverse."""
    return int(v * 8) * 8 + int(u * 8)


def palette_material(path):
    size = 64
    img = bpy.data.images.new("palette", size, size, alpha=False)
    px = [0.0] * (size * size * 4)
    for i, hex_colour in enumerate(SWATCHES):
        rgb = [int(hex_colour[k:k + 2], 16) / 255 for k in (1, 3, 5)]
        col, row = i % 8, i // 8
        for y in range(row * 8, row * 8 + 8):
            for x in range(col * 8, col * 8 + 8):
                o = (y * size + x) * 4
                px[o:o + 4] = [*rgb, 1.0]
    img.pixels = px
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    mat = bpy.data.materials.new("palette")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.7
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def set_uvs(obj, face_swatch):
    """One UV layer, every face's corners on its swatch's centre. face_swatch(poly) -> swatch index."""
    me = obj.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    layer = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        uv = swatch_uv(face_swatch(poly))
        for li in poly.loop_indices:
            layer.data[li].uv = uv


def split_team(obj):
    """Moves the faces painted with the TEAM swatch to material slot 1, so glTF exports them as their own
    primitive: the team-colour test in src/civs/civs.test.ts wants one primitive that is all team colour."""
    uv = obj.data.uv_layers.active.data
    for poly in obj.data.polygons:
        poly.material_index = 1 if swatch_at(*uv[poly.loop_start].uv) == TEAM else 0


def finish_materials(obj, work):
    """The palette twice: slot 0 for everything, slot 1 (a copy) for the team colour."""
    base = palette_material(os.path.join(work, "palette.png"))
    team = base.copy()
    team.name = "palette-team"
    # A hair's difference keeps `gltf-transform optimize` from merging the two materials back into one.
    team.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.69
    obj.data.materials.clear()
    obj.data.materials.append(base)
    obj.data.materials.append(team)
    split_team(obj)


# ---------------------------------------------------------------- blender utilities

def update():
    bpy.context.view_layer.update()


def activate(obj, mode="OBJECT"):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if mode != "OBJECT":
        bpy.ops.object.mode_set(mode=mode)


def apply_modifier(obj, name):
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=name)


def new_object(name, bm):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def rigid(obj, bone):
    """Skins every vertex of `obj` wholly to `bone` (a full bone name)."""
    g = obj.vertex_groups.new(name=bone)
    g.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
    return obj


# ---------------------------------------------------------------- simple shapes (props, headgear, bodies of toys)

class Shape:
    """A bmesh whose faces each remember a swatch; `build` turns it into a painted object."""

    def __init__(self):
        self.bm = bmesh.new()
        self.layer = self.bm.faces.layers.int.new("swatch")

    def _paint(self, before, swatch, smooth=False):
        for f in self.bm.faces:
            if f not in before:
                f[self.layer] = swatch
                f.smooth = smooth

    def cone(self, p0, p1, r0, r1, swatch, segments=8, squash=1.0, smooth=False):
        """A capped cone (or cylinder) from p0 (radius r0) to p1 (radius r1); `squash` flattens its x."""
        p0, p1 = Vector(p0), Vector(p1)
        axis = p1 - p0
        before = set(self.bm.faces)
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segments, radius1=r0, radius2=r1, depth=axis.length)
        turn_to = Vector((0, 0, 1)).rotation_difference(axis.normalized()).to_matrix()
        for v in res["verts"]:
            v.co.x *= squash
            v.co = turn_to @ v.co + (p0 + p1) / 2
        self._paint(before, swatch, smooth)
        return res["verts"]

    def tube(self, points, radius, swatch, segments=6):
        for a, b in zip(points, points[1:]):
            self.cone(a, b, radius, radius, swatch, segments)

    def ball(self, centre, radii, swatch, segments=14, rings=9, smooth=True):
        """An ellipsoid with the given x, y, z radii."""
        before = set(self.bm.faces)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segments, v_segments=rings, radius=1.0)
        for v in res["verts"]:
            v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2])) + Vector(centre)
        self._paint(before, swatch, smooth)
        return res["verts"]

    def box(self, centre, size, swatch, rotation=None):
        before = set(self.bm.faces)
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        for v in res["verts"]:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
            if rotation is not None:
                v.co = rotation @ v.co
            v.co += Vector(centre)
        self._paint(before, swatch)
        return res["verts"]

    def poly(self, points, swatch):
        before = set(self.bm.faces)
        self.bm.faces.new([self.bm.verts.new(p) for p in points])
        self._paint(before, swatch)

    def slab(self, points, normal, thickness, swatch):
        """A flat polygon given a thickness along `normal`."""
        n = Vector(normal).normalized() * thickness
        front = [Vector(p) for p in points]
        back = [p - n for p in front]
        self.poly(front, swatch)
        self.poly(list(reversed(back)), swatch)
        for i in range(len(front)):
            j = (i + 1) % len(front)
            self.poly([front[j], front[i], back[i], back[j]], swatch)

    def torus(self, centre, radius, tube, swatch, axis=UP, segments=28, sides=6):
        turn_to = Vector((0, 0, 1)).rotation_difference(Vector(axis).normalized()).to_matrix()
        rows = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            row = []
            for j in range(sides):
                b = 2 * math.pi * j / sides
                r = radius + tube * math.cos(b)
                row.append(self.bm.verts.new(turn_to @ Vector((r * math.cos(a), r * math.sin(a), tube * math.sin(b)))
                                             + Vector(centre)))
            rows.append(row)
        before = set(self.bm.faces)
        for i in range(segments):
            for j in range(sides):
                a, b = rows[i], rows[(i + 1) % segments]
                self.bm.faces.new((a[j], b[j], b[(j + 1) % sides], a[(j + 1) % sides]))
        self._paint(before, swatch, True)

    def build(self, name, bone=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        swatches = [f[self.layer] for f in self.bm.faces]
        obj = new_object(name, self.bm)
        set_uvs(obj, lambda p: swatches[p.index])
        return rigid(obj, bone) if bone else obj


# ---------------------------------------------------------------- human

def make_human(macro):
    """An MPFB 2 human built from `macro` details, with its Mixamo rig."""
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService

    details = TargetService.get_default_macro_info_dict()
    egyptian = {"african": 0.45, "asian": 0.15, "caucasian": 0.40}
    details.update({"proportions": 0.7, "race": egyptian, **macro})  # a "race" in `macro` wins
    body = HumanService.create_human(macro_detail_dict=details)
    TargetService.bake_targets(body)
    rig = HumanService.add_builtin_rig(body, "mixamo")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return body, rig


def finish_body(body, skin=SKIN):
    """Keeps the body and the eyeballs (drops the other helper geometry), then thins the mesh for the board.
    Returns the indices of the eye vertices."""
    keep = body.vertex_groups.new(name="keep")
    wanted = {body.vertex_groups[n].index for n in ("body", "helper-l-eye", "helper-r-eye")}
    eye_ids = {body.vertex_groups[n].index for n in ("helper-l-eye", "helper-r-eye")}
    for v in body.data.vertices:
        if any(g.group in wanted for g in v.groups):
            keep.add([v.index], 1.0, "REPLACE")
    mask = body.modifiers.get("Hide helpers")
    mask.vertex_group = "keep"
    activate(body)
    bpy.ops.object.modifier_move_to_index(modifier=mask.name, index=0)
    apply_modifier(body, mask.name)
    dec = body.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = DECIMATE
    bpy.ops.object.modifier_move_to_index(modifier=dec.name, index=0)
    apply_modifier(body, dec.name)
    eye_verts = {v.index for v in body.data.vertices if any(g.group in eye_ids and g.weight > 0.5 for g in v.groups)}
    set_uvs(body, lambda p: EYE if all(i in eye_verts for i in p.vertices) else skin)
    bones = {b.name for b in body.parent.data.bones}
    for group in list(body.vertex_groups):
        if group.name not in bones:
            body.vertex_groups.remove(group)
    return sorted(eye_verts)


def human(macro, race, skin):
    """An MPFB 2 human of the given race mix ({"african", "asian", "caucasian"} weights) and skin swatch, thinned for
    the board. Returns (body, rig, eye vertex indices)."""
    body, rig = make_human({**macro, "race": race})
    return body, rig, finish_body(body, skin)


def head_box(body, eye_verts):
    """Where the head is: the eyes' centre and the head's top, half width, front and back."""
    eyes = sum((body.data.vertices[i].co for i in eye_verts), Vector()) / max(len(eye_verts), 1)
    head = [v.co for v in body.data.vertices if v.co.z > eyes.z - 0.03]
    return {"eyes": eyes, "top": max(c.z for c in head), "half": max(abs(c.x) for c in head),
            "front": min(c.y for c in head), "back": max(c.y for c in head),
            "mid": (min(c.y for c in head) + max(c.y for c in head)) / 2}


def face_bones(body):
    """For each face, the short name of the bone that moves it most."""
    names = [g.name.split(":")[-1] for g in body.vertex_groups]
    bones = []
    for poly in body.data.polygons:
        total = {}
        for i in poly.vertices:
            for g in body.data.vertices[i].groups:
                total[g.group] = total.get(g.group, 0.0) + g.weight
        bones.append(names[max(total, key=total.get)] if total else "")
    return bones


TORSO = ("Hips", "Spine", "Spine1", "Spine2", "LeftShoulder", "RightShoulder")


def shell(body, name, keep, offset, swatch=None):
    """A garment lifted off the body: the faces where keep(centre, normal, bone), pushed out by `offset` and painted
    swatch(centre), or left as the body is painted. It keeps the body's weights, so it moves with it."""
    bones = face_bones(body)
    obj = body.copy()
    obj.data = body.data.copy()
    obj.name = name
    for m in list(obj.modifiers):
        obj.modifiers.remove(m)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    drop = [f for f in bm.faces if not keep(f.calc_center_median(), f.normal, bones[f.index])]
    bmesh.ops.delete(bm, geom=drop, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    bm.to_mesh(obj.data)
    bm.free()
    if swatch:
        swatches = [swatch(p.center.copy()) for p in obj.data.polygons]
        set_uvs(obj, lambda p: swatches[p.index])
    return obj


def skin_like(obj, body, bones=None):
    """Gives each vertex of `obj` the weights of the nearest vertex of the body; with `bones` (short names), of the
    nearest one those bones move most, so a band round the waist does not catch a hand hanging beside it."""
    names = [g.name for g in body.vertex_groups]
    near = [v for v in body.data.vertices
            if bones is None or (v.groups and names[max(v.groups, key=lambda g: g.weight).group].split(":")[-1] in bones)]
    tree = KDTree(len(near))
    for v in near:
        tree.insert(v.co, v.index)
    tree.balance()
    for v in obj.data.vertices:
        _, nearest, _ = tree.find(v.co)
        for g in body.data.vertices[nearest].groups:
            group = obj.vertex_groups.get(names[g.group]) or obj.vertex_groups.new(name=names[g.group])
            group.add([v.index], g.weight, "REPLACE")
    return obj


def torso_surface(body, bones=TORSO):
    """The torso's skin as a ray target, so bands can be laid on the chest and back without catching the arms."""
    owner = face_bones(body)
    polys = [list(p.vertices) for p in body.data.polygons if owner[p.index] in bones]
    return BVHTree.FromPolygons([v.co.copy() for v in body.data.vertices], polys)


def ribbon(body, name, surface, path, width, offset, swatch, front=True, steps=14, across=4, bones=None):
    """A band laid on the chest (front) or back along `path`, a list of (x, z) points, painted swatch(step, column).
    It moves with the body, or with only the parts `bones` move."""
    points = [Vector((x, z)) for x, z in path]
    lengths = [(b - a).length for a, b in zip(points, points[1:])]
    total = sum(lengths)

    def along(d):
        for (a, b), n in zip(zip(points, points[1:]), lengths):
            if d <= n:
                return a.lerp(b, d / n), (b - a).normalized()
            d -= n
        return points[-1], (points[-1] - points[-2]).normalized()

    direction = Vector((0, 1, 0)) if front else Vector((0, -1, 0))
    rows, last = [], [None] * (across + 1)
    shape = Shape()
    for i in range(steps + 1):
        at, tangent = along(total * i / steps)
        side = Vector((-tangent.y, tangent.x))
        row = []
        for j in range(across + 1):
            p = at + side * width * (j / across - 0.5)
            hit = surface.ray_cast(Vector((p.x, -2 if front else 2, p.y)), direction)[0]
            if hit is None:  # off the torso: carry on at the depth of the row before, or of the body's middle
                hit = Vector((p.x, last[j] if last[j] is not None else 0.0, p.y))
            last[j] = hit.y
            row.append(Vector((p.x, hit.y - offset * direction.y, p.y)))
        rows.append(row)
    for i in range(steps):
        for j in range(across):
            quad = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]
            normal = (quad[1] - quad[0]).cross(quad[3] - quad[0])
            if normal.dot(direction) > 0:
                quad.reverse()
            shape.poly(quad, swatch(i, j))
    bm = shape.bm
    swatches = [f[shape.layer] for f in bm.faces]
    obj = new_object(name, bm)
    set_uvs(obj, lambda p: swatches[p.index])
    return skin_like(obj, body, bones)


def collar(body, surface):
    """The broad wesekh collar: three bands of faience and gold lying on the chest and shoulders, front and back."""
    neck = body.parent.pose.bones[H("Neck")].head.z
    bands = (LAPIS, GOLD, OCHRE)
    parts = []
    for front in (True, False):
        dip = 0.13 if front else 0.07
        path = [(-0.13, neck - 0.03), (-0.085, neck - 0.03 - dip * 0.65), (0.0, neck - 0.03 - dip),
                (0.085, neck - 0.03 - dip * 0.65), (0.13, neck - 0.03)]
        lift = 0.045 if front else 0.016  # the chest curves under the band; the back is nearly flat
        parts.append(ribbon(body, "Collar", surface, path, 0.075, lift, lambda i, j: bands[j], front=front, across=3))
    return parts


def _ring_radii(points, centre, segments, margin):
    radii = []
    for s in range(segments):
        a = 2 * math.pi * s / segments
        d = Vector((math.cos(a), math.sin(a)))
        best = 0.0
        for p in points:
            q = Vector((p.x - centre.x, p.y - centre.y))
            if q.length > 1e-6 and q.normalized().dot(d) > math.cos(math.pi / segments * 1.5):
                best = max(best, q.length)
        radii.append(best + margin)
    return radii


def drape(body, rig, name, z_top, z_bottom, swatch, margin=0.012, flare=0.065, segments=28, rings=9, leg=0.85):
    """A skirt or kilt hung around the body from z_top to z_bottom, painted swatch(ring, segment). Each side follows
    its own thigh (more the lower it hangs, up to `leg`), so a walking leg does not pass through it."""
    hips = rig.pose.bones[H("Hips")].head
    centre = Vector((hips.x, hips.y))
    knee = rig.pose.bones[H("LeftLeg")].head.z
    names = [g.name.split(":")[-1] for g in body.vertex_groups]
    trunk = ("Hips", "Spine", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")  # not the arms hanging beside
    body_points = [v.co for v in body.data.vertices
                   if v.groups and names[max(v.groups, key=lambda g: g.weight).group] in trunk]
    bm = bmesh.new()
    layer = bm.faces.layers.int.new("swatch")
    prev, rows = None, []
    for r in range(rings):
        t = r / (rings - 1)
        z = z_top + (z_bottom - z_top) * t
        pts = [co for co in body_points if abs(co.z - z) < 0.02]
        radii = _ring_radii(pts, centre, segments, margin + flare * t * t)
        if prev:  # never tighter than the ring above: a skirt hangs, it does not cling between the legs
            radii = [max(a, b * 0.98) for a, b in zip(radii, prev)]
        prev = radii
        rows.append([bm.verts.new((centre.x + math.cos(2 * math.pi * s / segments) * radii[s],
                                   centre.y + math.sin(2 * math.pi * s / segments) * radii[s], z))
                     for s in range(segments)])
    for r in range(rings - 1):
        for s in range(segments):
            a, b = rows[r][s], rows[r][(s + 1) % segments]
            c, d = rows[r + 1][(s + 1) % segments], rows[r + 1][s]
            f = bm.faces.new((a, d, c, b))
            f[layer] = swatch(r, s)
            f.smooth = True
    bm.normal_update()
    for face in bm.faces:  # outward, away from the waist's axis
        mid = face.calc_center_median()
        if face.normal.dot(Vector((mid.x - centre.x, mid.y - centre.y, 0))) < 0:
            face.normal_flip()
    swatches = [f[layer] for f in bm.faces]
    front = min((c.co for c in rows[0]), key=lambda c: c.y).copy()
    obj = new_object(name, bm)
    set_uvs(obj, lambda p: swatches[p.index])
    group = {n: obj.vertex_groups.new(name=H(n))
             for n in ("Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")}
    for v in obj.data.vertices:
        t = min(max((z_top - v.co.z) / (z_top - z_bottom), 0), 1)
        side = v.co.x - centre.x
        which = "Left" if side > 0 else "Right"
        w = leg * min(t * 1.6, 1) * min(abs(side) / 0.03, 1)  # the centre line stays with the hips
        shin = 0.65 * min(max((knee - v.co.z) / 0.2, 0), 1)  # a long robe bends with the knees
        group["Hips"].add([v.index], 1 - w, "REPLACE")
        group[which + "UpLeg"].add([v.index], w * (1 - shin), "REPLACE")
        group[which + "Leg"].add([v.index], w * shin, "REPLACE")
    obj["front"] = tuple(front)
    return obj


def apron(drape_obj, name, z_top, drop, width_top, width_bottom, swatch):
    """A trapezoid panel hanging from the front of a drape, following its weights."""
    front = Vector(drape_obj["front"])
    shape = Shape()
    y = front.y - 0.014
    shape.slab([(front.x - width_top, y, z_top), (front.x + width_top, y, z_top),
                (front.x + width_bottom, y - 0.035, z_top - drop), (front.x - width_bottom, y - 0.035, z_top - drop)],
               FORWARD, 0.006, swatch)
    return shape.build(name, H("Hips"))


# ---------------------------------------------------------------- posing (world-space aims; rig sits at the origin)

def pbone(rig, name):
    return rig.pose.bones[H(name)]


def rotate(pb, quat, pivot=None):
    pivot = pb.head.copy() if pivot is None else Vector(pivot)
    pb.matrix = Matrix.Translation(pivot) @ quat.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ pb.matrix
    update()


def turn(pb, axis, degrees):
    rotate(pb, Quaternion(Vector(axis), math.radians(degrees)))


def aim(pb, target, current=None):
    cur = (pb.tail - pb.head) if current is None else Vector(current)
    rotate(pb, cur.normalized().rotation_difference(Vector(target).normalized()))


def shift(pb, offset):
    pb.matrix = Matrix.Translation(Vector(offset)) @ pb.matrix
    update()


def reset(rig):
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1) if pb.name != EFFECT else (0.001, 0.001, 0.001)
    update()


def grow(rig, factor):
    """Scales the effect (1 = full size)."""
    rig.pose.bones[EFFECT].scale = (factor, factor, factor)
    update()


def held_axis(pb, rest_axis=UP):
    """Where a prop skinned rigidly to `pb` (lying along `rest_axis` at rest) points now."""
    return (pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted()) @ rest_axis


def point_prop(rig, hand, direction, rest_axis=UP):
    """Turns a hand so that the prop rigid to it points along `direction`."""
    pb = pbone(rig, hand)
    aim(pb, direction, current=held_axis(pb, rest_axis))


def curl_fingers(rig, side, angles=(55, 70, 60), thumb=20):
    """Curls a hand into a grip."""
    for finger in ("Index", "Middle", "Ring", "Pinky"):
        for joint, angle in enumerate(angles, start=1):
            pbone(rig, f"{side}Hand{finger}{joint}").rotation_quaternion = Quaternion((1, 0, 0), math.radians(angle))
    for joint in (1, 2, 3):
        pbone(rig, f"{side}HandThumb{joint}").rotation_quaternion = Quaternion((1, 0, 0), math.radians(thumb))
    update()


def grip_point(rig, side):
    """The middle of the hollow a curled hand closes round: where a shaft runs through it."""
    points = [pbone(rig, f"{side}HandMiddle1").head, pbone(rig, f"{side}HandMiddle3").head,
              pbone(rig, f"{side}HandThumb2").head]
    return sum(points, Vector()) / len(points)


def make_rest(body, rig):
    """Bakes the current pose into the mesh and makes it the rig's rest pose."""
    arm = next(m for m in body.modifiers if m.type == "ARMATURE")
    apply_modifier(body, arm.name)
    activate(rig, "POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    mod = body.modifiers.new("Armature", "ARMATURE")
    mod.object = rig


def add_effect_bone(rig, parent, head, tail):
    """A bone named "Effect" for a light effect (a sun disc, a ring): its mesh is skinned rigidly to it, and the
    clips key its scale, nearly zero except during the attack. `parent` is a full bone name."""
    activate(rig, "EDIT")
    bone = rig.data.edit_bones.new(EFFECT)
    bone.head, bone.tail = head, tail
    bone.parent = rig.data.edit_bones[parent]
    activate(rig, "OBJECT")
    rig.pose.bones[EFFECT].rotation_mode = "QUATERNION"
    return EFFECT


def join(body, parts):
    activate(body)
    for p in parts:
        p.select_set(True)
    bpy.ops.object.join()
    body.data.materials.clear()
    return body


# ---------------------------------------------------------------- four-legged animals

LEG_ENDS = [end + side for end in ("Front", "Back") for side in ("Left", "Right")]
LEGS = [leg + part for leg in LEG_ENDS for part in ("Upper", "Lower", "Foot")]
TRUNK = ["Spine1", "Spine2", "Spine3", "Neck", "Head"]
QUADRUPED_BONES = ["Root", *TRUNK, "Tail1", "Tail2", *LEGS]
SNOUT = ["Snout1", "Snout2", "Snout3"]  # an elephant's trunk ("TRUNK" already names the body's chain)


def quad_armature(spec):
    """An armature standing on four legs, facing -Y, sized by `spec` (metres): length (hips to shoulders), leg (hind
    leg height), front_leg (fore leg height, else the same), chest, neck, head and tail."""
    L, leg, fore = spec["length"], spec["leg"], spec.get("front_leg", spec["leg"])
    rig = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig"))
    bpy.context.scene.collection.objects.link(rig)
    activate(rig, "EDIT")
    bones = rig.data.edit_bones

    def bone(name, head, tail, parent=None):
        b = bones.new(name)
        b.head, b.tail = Vector(head), Vector(tail)
        b.parent = bones[parent] if parent else None

    back, front = L / 2, -L / 2
    chin = (0, front - spec["neck"] * 0.45, leg + spec["neck"] * 0.9)
    bone("Root", (0, back, leg), (0, back, leg + 0.1))
    bone("Spine1", (0, back, leg), (0, back - L / 3, leg + 0.02), "Root")
    bone("Spine2", (0, back - L / 3, leg + 0.02), (0, front + L / 3, leg + 0.04), "Spine1")
    bone("Spine3", (0, front + L / 3, leg + 0.04), (0, front, leg + 0.06), "Spine2")
    bone("Neck", (0, front, leg + 0.06), chin, "Spine3")
    bone("Head", chin, (chin[0], chin[1] - spec["head"], chin[2]), "Neck")
    bone("Tail1", (0, back, leg), (0, back + spec["tail"] / 2, leg - 0.12), "Spine1")
    bone("Tail2", (0, back + spec["tail"] / 2, leg - 0.12), (0, back + spec["tail"], leg - 0.2), "Tail1")
    if "snout" in spec:  # hangs from the muzzle (the Head bone's tail), down and a little forward
        nose, step = Vector((chin[0], chin[1] - spec["head"], chin[2])), spec["snout"][0] / 3
        for i, name in enumerate(SNOUT):
            a = nose + Vector((0, -0.25 * step * i, -step * i))
            b = nose + Vector((0, -0.25 * step * (i + 1), -step * (i + 1)))
            bone(name, a, b, SNOUT[i - 1] if i else "Head")
    for end, y, height, parent in (("Front", front + 0.04, fore, "Spine3"), ("Back", back - 0.03, leg, "Spine1")):
        top = leg + (0.02 if end == "Front" else 0.0)
        for side, x in (("Left", spec["chest"] * 0.4), ("Right", -spec["chest"] * 0.4)):
            knee, ankle = top - height * 0.5, top - height * 0.92
            bone(f"{end}{side}Upper", (x, y, top), (x, y, knee), parent)
            bone(f"{end}{side}Lower", (x, y, knee), (x, y, ankle), f"{end}{side}Upper")
            bone(f"{end}{side}Foot", (x, y, ankle), (x, y - height * 0.16, ankle - height * 0.05), f"{end}{side}Lower")
    activate(rig, "OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return rig


def _segment_distance(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (p - (a + ab * t)).length


def _trunk(rig, spec, colour, headless):
    """The body, neck and skull as one smooth mesh, each vertex following the one or two nearest bones."""
    k = spec["chest"] / 0.36
    radius = {"Spine1": (0.15 * k, 0.14 * k), "Spine2": (0.14 * k, 0.155 * k), "Spine3": (0.17 * k, 0.15 * k),
              "Neck": (0.11 * k, 0.065 * k), "Head": (0.075 * k, 0.05 * k), **spec.get("trunk", {})}
    names = [n for n in TRUNK if not (headless and n == "Head")]
    spans = {n: (rig.data.bones[n].head_local.copy(), rig.data.bones[n].tail_local.copy()) for n in TRUNK}
    shape = Shape()
    for name in names:
        a, b = spans[name]
        r0, r1 = radius[name]
        shape.cone(a, b, r0, r1, colour, 14)
        shape.ball(a, (r0, r0, r0), colour, 14, 9)
        shape.ball(b, (r1, r1, r1), colour, 14, 9)
    trunk = shape.build("Body")
    remesh = trunk.modifiers.new("Remesh", "REMESH")
    remesh.mode, remesh.voxel_size = "VOXEL", 0.022
    apply_modifier(trunk, remesh.name)
    smooth = trunk.modifiers.new("Smooth", "SMOOTH")
    smooth.factor, smooth.iterations = 0.5, 6
    apply_modifier(trunk, smooth.name)
    dec = trunk.modifiers.new("Decimate", "DECIMATE")
    dec.ratio = 0.22
    apply_modifier(trunk, dec.name)
    for poly in trunk.data.polygons:
        poly.use_smooth = True
    set_uvs(trunk, lambda p: colour)
    groups = {n: trunk.vertex_groups.new(name=n) for n in TRUNK}
    for v in trunk.data.vertices:
        near = sorted((_segment_distance(v.co, *spans[n]) / max(radius[n]), n) for n in TRUNK)[:2]
        weights = [1.0 / max(d, 0.05) ** 6 for d, _ in near]
        for (_, name), w in zip(near, weights):
            groups[name].add([v.index], w / sum(weights), "REPLACE")
    if headless:  # the Head group still exists, for what is skinned to it later
        skull = Shape()
        a = spans["Head"][0]
        skull.ball(a, (0.03, 0.03, 0.03), colour, 6, 4)
        return [trunk, skull.build("Neckcap", "Head")]
    return [trunk]


def _limbs(rig, spec, colour):
    """Legs and tail: tapering segments with round joints, each rigid to its bone."""
    k = spec["chest"] / 0.36
    profile = spec.get("limbs", {"FrontUpper": (0.095, 0.052), "FrontLower": (0.052, 0.038),
                                 "BackUpper": (0.13, 0.058), "BackLower": (0.056, 0.036)})
    parts = []
    for leg in LEG_ENDS:
        end = "Front" if leg.startswith("Front") else "Back"
        for part in ("Upper", "Lower"):
            b = rig.data.bones[leg + part]
            r0, r1 = (r * k for r in profile[end + part])
            shape = Shape()
            shape.cone(b.head_local, b.tail_local, r0, r1, colour, 10, smooth=True)
            shape.ball(b.head_local, (r0, r0, r0), colour, 10, 6)
            shape.ball(b.tail_local, (r1, r1, r1), colour, 10, 6)
            parts.append(shape.build(b.name, b.name))
        foot = rig.data.bones[leg + "Foot"]
        a, b = foot.head_local.copy(), foot.tail_local.copy()
        along = (b - a).normalized()
        shape = Shape()
        if spec.get("hooves"):
            wall = a.lerp(b, 0.45)
            shape.cone(a, wall, profile[end + "Lower"][1] * k, 0.032 * k, colour, 10, smooth=True)
            shape.cone(wall, b, 0.036 * k, 0.052 * k, BLACK, 10)
        else:
            shape.cone(a, b, 0.038 * k, 0.045 * k, colour, 10, smooth=True)
            shape.ball(b, (0.058 * k, 0.07 * k, 0.045 * k), colour, 10, 6)
            for toe in (-1, 0, 1):
                tip = b + Vector((toe * 0.03 * k, 0, 0)) + along * 0.045 * k
                shape.ball(tip, (0.019 * k, 0.03 * k, 0.022 * k), colour, 6, 4)
        parts.append(shape.build(leg + "Foot", leg + "Foot"))
    # A lion's thin tail with a tuft, or whatever spec["tail_hair"] says: (radius at root, middle, tip) of dark hair.
    hair = spec.get("tail_hair")
    radii = hair or (0.04, 0.028, 0.02)
    for i, name in enumerate(("Tail1", "Tail2")):
        b = rig.data.bones[name]
        shade = HAIR if hair else colour
        shape = Shape()
        shape.cone(b.head_local, b.tail_local, radii[i] * k, radii[i + 1] * k, shade, 8, smooth=True)
        shape.ball(b.head_local, (radii[i] * k,) * 3, shade, 8, 5)
        if name == "Tail2" and not hair:
            shape.ball(b.tail_local, (0.045 * k, 0.045 * k, 0.045 * k), HAIR, 8, 5)
        parts.append(shape.build(name, name))
    if "snout" in spec:  # radii in metres, not scaled by the chest
        _, root, tip = spec["snout"]
        radii = [root + (tip - root) * i / 3 for i in range(4)]
        for i, name in enumerate(SNOUT):
            b = rig.data.bones[name]
            shape = Shape()
            shape.cone(b.head_local, b.tail_local, radii[i], radii[i + 1], colour, 10, smooth=True)
            shape.ball(b.head_local, (radii[i],) * 3, colour, 10, 6)
            parts.append(shape.build(name, name))
    return parts


def make_quadruped(spec, pose=None, colour=OCHRE, headless=False):
    """A four-legged body and its rig. `pose(rig)`, when given, becomes the rest pose the mesh is built around.
    `headless` leaves out the skull, for a head of another make."""
    rig = quad_armature(spec)
    if pose:
        pose(rig)
        activate(rig, "POSE")
        bpy.ops.pose.armature_apply(selected=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
    parts = [*_trunk(rig, spec, colour, headless), *_limbs(rig, spec, colour)]
    body = parts[0]
    join(body, parts[1:])
    body.name = "Body"
    body.parent = rig
    body.modifiers.new("Armature", "ARMATURE").object = rig
    return body, rig


def place(rig, name, point):
    """Moves a bone's head (and all that hangs from it) to `point`."""
    pb = rig.pose.bones[name]
    shift(pb, Vector(point) - pb.head)


def reach(rig, leg, target, foot=(0.0, -1.0, -0.3), knee_back=None):
    """Two-bone inverse kinematics in the side plane: bends `leg` ("FrontLeft", ...) so that its ankle lands on
    `target`. A cat's fore legs bend backwards at the knee and its hind legs forwards (`knee_back` overrides, as for
    a horse, which does the opposite). The paw then points along `foot`."""
    upper, lower = rig.pose.bones[leg + "Upper"], rig.pose.bones[leg + "Lower"]
    a, b = upper.length, lower.length
    to = Vector(target) - upper.head
    d = max(abs(a - b) + 1e-4, min(a + b - 1e-4, to.length))
    bend = math.acos(max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d))))
    if not (leg.startswith("Front") if knee_back is None else knee_back):
        bend = -bend
    aim(upper, Quaternion(LEFT, bend) @ to.normalized())
    aim(lower, upper.head + to.normalized() * d - lower.head)
    aim(rig.pose.bones[leg + "Foot"], foot)


# ---------------------------------------------------------------- the horse (the Egyptian chariot's, the Trần cavalry's)

HORSE = {
    "length": 0.72, "leg": 0.74, "chest": 0.34, "neck": 0.5, "head": 0.34, "tail": 0.5, "hooves": True,
    "trunk": {"Spine1": (0.17, 0.155), "Spine2": (0.155, 0.17), "Spine3": (0.18, 0.16), "Neck": (0.13, 0.068),
              "Head": (0.088, 0.045)},
    "limbs": {"FrontUpper": (0.08, 0.04), "FrontLower": (0.037, 0.027), "BackUpper": (0.125, 0.045),
              "BackLower": (0.042, 0.028)},
    "tail_hair": (0.045, 0.08, 0.015),
}
ANKLE = 0.115  # how high a hoof's joint stands


def horse(rig, drop=0.0, pitch=0.0, neck=(0, -0.55, 0.83), head=(0, -0.72, -0.7), tail=((0, 0.75, -0.66), (0, 0.25, -0.97))):
    """Places the horse: its hips `drop` lower than at rest, its back pitched up by `pitch` degrees."""
    rest = rig.data.bones["Root"].head_local
    place(rig, "Root", rest + Vector((0, 0, -drop)))
    a = math.radians(pitch)
    for name in ("Spine1", "Spine2", "Spine3"):
        aim(rig.pose.bones[name], (0, -math.cos(a), math.sin(a)))
    aim(rig.pose.bones["Neck"], neck)
    aim(rig.pose.bones["Head"], head)
    aim(rig.pose.bones["Tail1"], tail[0])
    aim(rig.pose.bones["Tail2"], tail[1])


def hoof(rig, leg, dy=0.0, z=ANKLE, foot=(0.0, -0.3, -0.95)):
    top = rig.pose.bones[leg + "Upper"].head
    reach(rig, leg, (top.x, top.y + dy, z), foot, knee_back=leg.startswith("Back"))


def stand(rig, drop=0.0):
    horse(rig, drop=drop)
    for leg in LEG_ENDS:
        hoof(rig, leg, dy=0.03 if leg.startswith("Back") else -0.01)


TROT = {"FrontLeft": 0.0, "BackRight": 0.0, "FrontRight": 0.5, "BackLeft": 0.5}  # the diagonal pairs move together
STEP, LIFT = 0.34, 0.17


def trot(rig, t):
    """The horse at phase `t` (0..1) of its trot: body bobbing, each hoof on the floor or carried forward."""
    bob = 0.022 * abs(math.sin(t * 2 * math.pi))
    horse(rig, drop=0.015 - bob, neck=(0, -0.6, 0.8), tail=((0, 0.9, -0.4), (0, 0.8, -0.6)))
    for leg, offset in TROT.items():
        p = (t - offset) % 1.0
        if p < 0.5:  # on the floor, sliding back under the body
            dy, z, foot = STEP * (p / 0.5 - 0.5), ANKLE, (0.0, -0.3, -0.95)
        else:  # lifted high, the hoof folded under, and carried forward
            q = (p - 0.5) / 0.5
            lift = math.sin(math.pi * q)
            dy, z, foot = STEP * (0.5 - q), ANKLE + LIFT * lift, (0.0, -0.3 + 0.9 * lift, -0.95 + 0.5 * lift)
        hoof(rig, leg, dy=dy, z=z, foot=foot)


def horse_rear(rig):
    horse(rig, drop=0.05, pitch=27, neck=(0, -0.2, 0.98), head=(0, -0.9, -0.4))
    hoof(rig, "BackLeft", dy=-0.08)
    hoof(rig, "BackRight", dy=0.02)
    hoof(rig, "FrontLeft", dy=-0.22, z=0.6, foot=(0, 0.4, -0.9))
    hoof(rig, "FrontRight", dy=-0.1, z=0.5, foot=(0, 0.4, -0.9))


def horse_buckle(rig):
    horse(rig, drop=0.14, pitch=-12, neck=(0, -0.7, 0.7), head=(0, -0.6, -0.8))
    for side in ("Left", "Right"):
        hoof(rig, "Back" + side, dy=0.03)
        hoof(rig, "Front" + side, dy=0.18)


TWIN = [name + "B" for name in QUADRUPED_BONES]  # the right horse of a pair


def pair_horses(gap, colour=WOOD):
    """Two horses standing square side by side, `gap` apart centre to centre, as one armature and one mesh: the left
    one (+x) with the usual bone names, the right one with TWIN's. Pose the left one with horse(), hoof(), trot() and
    the rest, then call twin()."""
    pair = []
    for side in (1, -1):
        body, rig = make_quadruped(HORSE, colour=colour)
        move = Matrix.Translation((side * gap / 2, 0, 0))
        body.data.transform(move)
        rig.data.transform(move)
        update()
        reset(rig)
        stand(rig)
        make_rest(body, rig)
        reset(rig)
        pair.append((body, rig))
    (body, rig), (body_b, rig_b) = pair
    for bone in rig_b.data.bones:  # Blender renames body_b's vertex groups with them
        bone.name += "B"
    activate(rig)
    rig_b.select_set(True)
    bpy.ops.object.join()  # body_b now hangs from rig
    join(body, [body_b])
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    reset(rig)
    return body, rig


def twin(rig):
    """Puts the right horse of a pair in the left one's pose. Both have the same rest pose, so the same local
    transforms move them in step."""
    for name in QUADRUPED_BONES:
        a, b = rig.pose.bones[name], rig.pose.bones[name + "B"]
        b.location, b.rotation_quaternion = a.location.copy(), a.rotation_quaternion.copy()
    update()


def mount(rig, rider_rig, seat):
    """Joins a rider's armature into an animal's `rig`, the rider's hips hanging from the bone `seat`."""
    activate(rig)
    rider_rig.select_set(True)
    bpy.ops.object.join()
    activate(rig, "EDIT")
    rig.data.edit_bones[H("Hips")].parent = rig.data.edit_bones[seat]
    activate(rig, "OBJECT")
    reset(rig)


# ---------------------------------------------------------------- shared human poses

HUMAN_ANIMATED = [H(n) for n in (
    "Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftArm", "LeftForeArm", "LeftHand", "RightArm",
    "RightForeArm", "RightHand", "LeftUpLeg", "LeftLeg", "LeftFoot", "RightUpLeg", "RightLeg", "RightFoot")]

REST = lambda rig: None  # noqa: E731


def legs(rig, l_up, l_low, r_up, r_low):
    aim(pbone(rig, "LeftUpLeg"), l_up)
    aim(pbone(rig, "LeftLeg"), l_low)
    aim(pbone(rig, "RightUpLeg"), r_up)
    aim(pbone(rig, "RightLeg"), r_low)


def breath(rig):
    turn(pbone(rig, "Spine1"), LEFT, -2.0)
    shift(pbone(rig, "Hips"), (0, 0, -0.006))


def walk_contact(mirror, stride=1.0):
    def pose(rig):
        shift(pbone(rig, "Hips"), (0, 0, -0.025 * stride))
        fwd = ((0.06, -0.38 * stride, -0.92), (0.03, -0.22 * stride, -0.97))
        back = ((-0.06, 0.32 * stride, -0.95), (-0.03, 0.5 * stride, -0.87))
        if mirror:
            mirrored = [(-v[0], v[1], v[2]) for v in (*back, *fwd)]
            legs(rig, *mirrored)
        else:
            legs(rig, *fwd, *back)
    return pose


def walk_pass(mirror, stride=1.0):
    def pose(rig):
        shift(pbone(rig, "Hips"), (0, 0, 0.012 * stride))
        stance = ((0.06, 0.02, -1.0), (0.03, 0.08, -1.0))
        swing = ((-0.06, -0.2 * stride, -0.98), (-0.03, 0.45 * stride, -0.89))
        if mirror:
            legs(rig, *[(-v[0], v[1], v[2]) for v in (*swing, *stance)])
        else:
            legs(rig, *stance, *swing)
    return pose


def walk_clip(stride=1.0, extra=REST):
    """A walk cycle; `extra` poses the arms on every key."""
    def also(pose):
        def both(rig):
            pose(rig)
            extra(rig)
        return both
    keys = [(0.0, walk_contact(False, stride)), (0.25, walk_pass(False, stride)), (0.5, walk_contact(True, stride)),
            (0.75, walk_pass(True, stride)), (1.0, walk_contact(False, stride))]
    return (1.0, [(t, also(p)) for t, p in keys])


def recoil(rig):
    shift(pbone(rig, "Hips"), (0, 0.05, 0))
    turn(pbone(rig, "Spine1"), LEFT, -12)
    turn(pbone(rig, "Head"), LEFT, -10)


def buckle(rig):
    hips = pbone(rig, "Hips")
    turn(hips, LEFT, -30)
    shift(hips, (0, 0.12, -0.38))
    aim(pbone(rig, "LeftLeg"), (0.05, 0.55, -0.83))
    aim(pbone(rig, "RightLeg"), (-0.05, 0.6, -0.8))
    aim(pbone(rig, "LeftArm"), (0.6, -0.1, -0.6))
    aim(pbone(rig, "RightArm"), (-0.6, 0.1, -0.6))


def give(rig):
    """The knees giving way."""
    legs(rig, (0.08, -0.55, -0.83), (0.04, 0.6, -0.8), (-0.08, -0.5, -0.86), (-0.04, 0.65, -0.76))
    shift(pbone(rig, "Hips"), (0, 0.04, -0.2))


def kneel(rig, bow=30):
    """Down on both knees, the back bent forward by `bow` degrees and the head bowed."""
    hips = pbone(rig, "Hips")
    legs(rig, (0.08, -0.35, -0.94), (0.05, 1.0, -0.08), (-0.08, -0.35, -0.94), (-0.05, 1.0, -0.08))
    shift(hips, (0, 0.05, 0.07 - pbone(rig, "LeftLeg").head.z))  # the knees on the floor, whatever the cloth does
    turn(pbone(rig, "Spine"), LEFT, bow * 0.5)
    turn(pbone(rig, "Spine1"), LEFT, bow * 0.5)
    turn(pbone(rig, "Head"), LEFT, bow * 0.7)
    aim(pbone(rig, "LeftArm"), (0.3, -0.35, -0.9))
    aim(pbone(rig, "RightArm"), (-0.3, -0.35, -0.9))


# ---------------------------------------------------------------- clips and output

def make_clips(rig, clips, animated, scaled=()):
    """One action per clip: {name: (seconds, [(t, pose), ...])}. Keys the rotation of `animated` bones (full names),
    the location of the hips or root, and the scale of the `scaled` bones."""
    if rig.animation_data is None:
        rig.animation_data_create()
    actions = {}
    for name, (seconds, keys) in clips.items():
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        rig.animation_data.action = act
        for t, pose in keys:
            frame = round(1 + t * seconds * FPS)
            reset(rig)
            pose(rig)
            for bone in animated:
                pb = rig.pose.bones[bone]
                pb.keyframe_insert("rotation_quaternion", frame=frame, group=pb.name)
                if bone in (H("Hips"), "Root", "RootB", "Car"):
                    pb.keyframe_insert("location", frame=frame, group=pb.name)
            for bone in scaled:
                rig.pose.bones[bone].keyframe_insert("scale", frame=frame, group=bone)
        actions[name] = act
    reset(rig)
    rig.animation_data.action = None
    reset(rig)
    return actions


def lowest_now(body):
    """The lowest point of the body in its current pose."""
    update()
    evaluated = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return min((evaluated.matrix_world @ v.co).z for v in evaluated.data.vertices)


def grounded(pose):
    """`pose`, then lifted or lowered so the body rests on the floor: for the poses of a fallen piece."""
    def posed(rig):
        pose(rig)
        body = next(child for child in rig.children if child.type == "MESH")
        root = rig.pose.bones.get(H("Hips")) or rig.pose.bones["Root"]
        shift(root, (0, 0, -lowest_now(body)))
    return posed


def lowest(body, rig, action, frame):
    """The lowest point in a clip's frame: a fallen piece should rest on the floor, not float or sink."""
    rig.animation_data.action = action
    bpy.context.scene.frame_set(frame)
    z = lowest_now(body)
    rig.animation_data.action = None
    reset(rig)
    return z


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def statue(body, swatch, max_tris):
    """A still copy of `body` in its rest shape, for a piece's double standing in the courtyard: no rig, no clips, no
    team colour, one swatch, at most `max_tris` triangles (the build stops if decimating cannot get there)."""
    obj = bpy.data.objects.new(body.name + "Statue", body.data.copy())
    bpy.context.scene.collection.objects.link(obj)
    obj.vertex_groups.clear()  # the groups' names live on the mesh, so the copy came with them
    tris = tri_count(obj)
    if tris > max_tris:
        dec = obj.modifiers.new("Decimate", "DECIMATE")
        dec.ratio = max_tris / tris * 0.97
        apply_modifier(obj, dec.name)
    if tri_count(obj) > max_tris:
        sys.exit(f"the statue has {tri_count(obj)} triangles, more than {max_tris}")
    set_uvs(obj, lambda p: swatch)  # after decimating, which blends UVs
    for p in obj.data.polygons:
        p.material_index = 0
    return obj


def render(path, body, yaw_deg=0.0, action=None, frame=1, rig=None):
    scene = bpy.context.scene
    if rig is not None:
        rig.animation_data.action = action
        scene.frame_set(frame)
    cam = bpy.data.objects.get("BuildCam")
    if cam is None:
        cam = bpy.data.objects.new("BuildCam", bpy.data.cameras.new("BuildCam"))
        scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 50
    height = max(max(v.co.z for v in body.data.vertices), max(v.co.y for v in body.data.vertices) - min(
        v.co.y for v in body.data.vertices))  # an animal is as long as it is tall
    dist, yaw = height * 2.5, math.radians(yaw_deg)
    cam.location = (math.sin(yaw) * -dist, -math.cos(yaw) * dist, height * 0.7)
    cam.rotation_euler = (Vector((0, 0, height * 0.47)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "TEXTURE"
    scene.render.resolution_x, scene.render.resolution_y = 480, 600
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_animation_mode="ACTIONS",
                              export_skins=True, export_yup=True, export_force_sampling=True,
                              export_optimize_animation_size=True, export_def_bones=True)


def export_selected(obj, path):
    """One object alone as a binary glTF, with no skin and no animation."""
    for other in bpy.context.selected_objects:
        other.select_set(False)
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_animations=False, export_skins=False)
    print("BUILD exported", path, os.path.getsize(path))


def renders(folder, body, rig, actions, clips):
    def at(clip, t):
        return round(1 + t * clips[clip][0] * FPS)

    os.makedirs(folder, exist_ok=True)
    for name, yaw in (("front", 0), ("quarter", 35), ("side", 90), ("back", 180)):
        reset(rig)
        render(os.path.join(folder, f"rest-{name}.png"), body, yaw)
    for name, clip, t, yaw in (("attack-windup", "attack", 0.35, 55), ("attack-strike", "attack", 0.6, 55),
                               ("walk", "walk", 0.0, 90), ("walk-pass", "walk", 0.25, 35),
                               ("hit", "hit", 0.3, 55), ("die-half", "die", 0.4, 55), ("die", "die", 1.0, 55)):
        render(os.path.join(folder, f"{name}.png"), body, yaw, actions[clip], at(clip, t), rig)
    rig.animation_data.action = None
    reset(rig)


def main(build):
    """Builds one piece: build() -> (body, rig, clips, animated, scaled). Arguments after "--": out.glb [renders].
    Returns the piece's body."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(args[0]) if args else None
    folder = os.path.abspath(args[1]) if len(args) > 1 else None
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.scene.render.fps = FPS
    body, rig, clips, animated, scaled = build()
    work = os.path.dirname(out) if out else bpy.app.tempdir
    os.makedirs(work, exist_ok=True)
    finish_materials(body, work)
    actions = make_clips(rig, clips, animated, scaled)
    size = [max(v.co[i] for v in body.data.vertices) - min(v.co[i] for v in body.data.vertices) for i in range(3)]
    print("BUILD tris", tri_count(body), "bones", len(rig.data.bones),
          "size w/d/h", [round(s, 3) for s in size], "per height", round(size[0] / size[2], 2), round(size[1] / size[2], 2))
    if out:  # before the renders, which leave a clip's pose on the rig
        export(out)
        print("BUILD exported", out, os.path.getsize(out))
    for name in ("walk", "die"):
        end = round(1 + clips[name][0] * FPS) if name == "die" else 1
        print("BUILD lowest point,", name, round(lowest(body, rig, actions[name], end), 3))
    if folder:
        renders(folder, body, rig, actions, clips)
    return body
