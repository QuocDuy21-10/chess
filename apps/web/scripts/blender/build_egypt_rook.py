"""
The rook: a walking sphinx. A lion's body of painted stone, a human head in the nemes headcloth striped gold and the
team's colour, a lapis-blue false beard and the cobra at the brow. It sits upright on guard, rises to walk, and
strikes with a forepaw. It is a sphinx from first to last: nothing cracks open or changes shape.

Run: npm run egypt rook
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from heroic import LEFT, aim  # noqa: E402

SPEC = {"length": 0.66, "leg": 0.46, "front_leg": 0.62, "chest": 0.36, "neck": 0.2, "head": 0.18, "tail": 0.62}
HEAD_SCALE = 1.4  # a head larger than life, to read from the board


def bone(rig, name):
    return rig.pose.bones[name]


def body_pose(rig, hips, spine, neck, head):
    """Places the hips and aims the trunk: `spine` is the pitch in degrees of its three bones, from the hips up."""
    E.place(rig, "Root", (0, hips[0], hips[1]))
    for name, degrees in zip(("Spine1", "Spine2", "Spine3"), spine):
        a = math.radians(degrees)
        aim(bone(rig, name), (0, -math.cos(a), math.sin(a)))
    aim(bone(rig, "Neck"), neck)
    aim(bone(rig, "Head"), head)


def tail(rig, first, second):
    aim(bone(rig, "Tail1"), first)
    aim(bone(rig, "Tail2"), second)


def paw(rig, leg, dy=0.0, z=0.05, foot=(0.0, -1.0, -0.15)):
    """Sets a paw down `dy` ahead of or behind the point under its shoulder or hip, `z` above the floor."""
    top = bone(rig, leg + "Upper").head
    E.reach(rig, leg, (top.x, top.y + dy, z), foot)


def seated(rig, breathe=0.0, flick=0.0):
    """On guard: haunches on the floor, forelegs straight, head high."""
    body_pose(rig, (0.2, 0.2), (30 + breathe, 42 + breathe, 54 + breathe), (0, -0.3, 0.95), (0, -1.0, 0.0))
    for side, s in (("Left", 1), ("Right", -1)):
        aim(bone(rig, f"Back{side}Upper"), (s * 0.28, -0.93, 0.22))
        aim(bone(rig, f"Back{side}Lower"), (s * 0.04, 0.66, -0.75))
        aim(bone(rig, f"Back{side}Foot"), (s * 0.05, -1.0, -0.12))
        paw(rig, "Front" + side, dy=-0.03)
    tail(rig, (0.5, 0.72, -0.48), (1.0, -0.35 - flick, -0.03 + flick))


def standing(rig, hips=(0.24, 0.44), spine=(9, 12, 16), neck=(0, -0.72, 0.7), head=(0, -1.0, -0.05)):
    body_pose(rig, hips, spine, neck, head)
    tail(rig, (0, 0.85, -0.52), (0, 0.95, 0.3))


STEP, LIFT = 0.26, 0.12
ORDER = {"BackLeft": 0.0, "FrontLeft": 0.25, "BackRight": 0.5, "FrontRight": 0.75}  # a lion's four-beat walk


def walking(t):
    def pose(rig):
        bob = 0.008 * math.cos(t * 4 * math.pi)
        standing(rig, hips=(0.24, 0.44 + bob))
        for leg, offset in ORDER.items():
            p = (t - offset) % 1.0
            if p < 0.75:  # on the floor, sliding back under the body
                dy, z = STEP * (p / 0.75 - 0.5), 0.05
            else:  # lifted and carried forward
                q = (p - 0.75) / 0.25
                dy, z = STEP * (0.5 - q), 0.05 + LIFT * math.sin(math.pi * q)
            paw(rig, leg, dy=dy - (0.03 if leg.startswith("Back") else 0.0), z=z)
        tail(rig, (0.18 * math.sin(t * 2 * math.pi), 0.85, -0.5), (0.35 * math.sin(t * 2 * math.pi), 0.9, 0.3))
    return pose


def rear_up(rig):
    """Rearing with the head thrown back: the roar."""
    standing(rig, hips=(0.24, 0.38), spine=(24, 34, 46), neck=(0, -0.05, 1.0), head=(0, -0.8, 0.6))
    for side in ("Left", "Right"):
        paw(rig, "Back" + side, dy=-0.06)
        paw(rig, "Front" + side, dy=-0.2, z=0.34, foot=(0, -0.6, -0.8))


def strike(rig):
    standing(rig, hips=(0.16, 0.4), spine=(10, 14, 22), neck=(0, -0.75, 0.66), head=(0, -1.0, -0.25))
    paw(rig, "BackLeft", dy=0.08)
    paw(rig, "BackRight", dy=0.02)
    paw(rig, "FrontLeft", dy=0.04)
    paw(rig, "FrontRight", dy=-0.42, z=0.2, foot=(0, -0.75, -0.65))


def recoil(rig):
    seated(rig)
    E.shift(bone(rig, "Root"), (0, 0.06, 0))
    aim(bone(rig, "Neck"), (0, -0.55, 0.83))
    aim(bone(rig, "Head"), (0, -0.8, -0.6))
    for side in ("Left", "Right"):
        paw(rig, "Front" + side, dy=-0.07)


def forelegs_fold(rig):
    standing(rig, hips=(0.24, 0.34), spine=(-4, -6, -8), neck=(0, -0.8, 0.6), head=(0, -1.0, -0.2))
    for side in ("Left", "Right"):
        paw(rig, "Back" + side)
        paw(rig, "Front" + side, dy=-0.28)


def slumped(rig):
    """Flat on the floor, the forelegs stretched out and the chin down."""
    body_pose(rig, (0.2, 0.17), (0, -5, -14), (0, -0.7, -0.72), (0, -0.75, -0.66))
    for side, s in (("Left", 1), ("Right", -1)):
        aim(bone(rig, f"Back{side}Upper"), (s * 0.55, -0.83, -0.05))
        aim(bone(rig, f"Back{side}Lower"), (s * 0.2, 0.97, -0.1))
        aim(bone(rig, f"Back{side}Foot"), (s * 0.2, -1.0, -0.05))
        aim(bone(rig, f"Front{side}Upper"), (s * 0.75, -0.45, -0.5))  # splayed, so the head can reach the floor
        aim(bone(rig, f"Front{side}Lower"), (-s * 0.15, -1.0, -0.06))
        aim(bone(rig, f"Front{side}Foot"), (s * 0.05, -1.0, 0.0))
    tail(rig, (0.5, 0.75, -0.3), (0.9, 0.3, 0.0))


def face():
    """The human head, from an MPFB 2 face, moved off its body. Returns it and where its eyes, brow and crown are."""
    body, rig = E.make_human({"gender": 1.0, "age": 0.45, "muscle": 0.6, "weight": 0.5, "height": 0.55})
    eye_verts = E.finish_body(body)
    box = E.head_box(body, eye_verts)
    eyes = box["eyes"]

    def keep(c, n, bone_name):
        return bone_name == "Head" or (bone_name == "Neck" and c.z > eyes.z - 0.2)

    head = E.shell(body, "Face", keep, 0.0)
    head.parent = None
    head.vertex_groups.clear()
    # painted red-ochre like the sphinx of Hatshepsut, the eyes left dark
    uv = head.data.uv_layers.active.data
    eye_faces = {p.index for p in head.data.polygons if E.swatch_at(*uv[p.loop_start].uv) == E.EYE}
    E.set_uvs(head, lambda p: E.BLACK if p.index in eye_faces else E.SKIN)
    bpy.data.objects.remove(body, do_unlink=True)
    bpy.data.objects.remove(rig, do_unlink=True)
    return head, box


def head_parts(rig):
    """The face on the sphinx's neck, with the nemes, the beard and the cobra."""
    head, box = face()
    skull = bone(rig, "Head")
    at = skull.head + Vector((0, -0.105, 0.095))  # where the eyes go: forward of the neck, so the beard clears the chest
    source = box["eyes"]
    k = HEAD_SCALE

    def moved(p):
        return at + (Vector(p) - source) * k

    for v in head.data.vertices:
        v.co = moved(v.co)
    E.rigid(head, "Head")
    half, front, back = box["half"] * k, moved((0, box["front"], 0)).y, moved((0, box["back"], 0)).y
    top, mid = moved((0, 0, box["top"])).z, (front + back) / 2
    depth = (back - front) / 2
    shape = E.Shape()

    def stripe(i):
        return E.TEAM if i % 2 else E.GOLD

    # The cap: rings from above the brow to the crown, and behind the face further down.
    levels = 9
    low, brow = at.z - 0.075, at.z + 0.052
    rows = []
    for i in range(levels + 1):
        z = low + (top + 0.025 - low) * i / levels
        closing = max(0.0, (z - brow) / (top + 0.025 - brow))
        squeeze = math.sqrt(max(0.06, 1 - closing ** 2))
        rx, ry = (half + 0.022) * squeeze, (depth + 0.022) * squeeze
        rows.append([Vector((math.sin(a) * rx, mid + 0.012 - math.cos(a) * ry, z))
                     for a in [2 * math.pi * s / 24 for s in range(24)]])
    for i in range(levels):
        for s in range(24):
            a = 2 * math.pi * (s + 0.5) / 24
            if rows[i + 1][0].z <= brow + 0.012 and math.cos(a) > 0.15:
                continue  # the face stays open
            shape.poly([rows[i][s], rows[i][(s + 1) % 24], rows[i + 1][(s + 1) % 24], rows[i + 1][s]], stripe(i))
    shape.poly(rows[levels], stripe(levels))
    # The cloth flaring behind the ears to the shoulders, and the two lappets falling on the chest.
    drop = [(at.z + 0.045, 1.0), (at.z - 0.015, 1.28), (at.z - 0.07, 1.52), (at.z - 0.12, 1.74), (at.z - 0.17, 1.9),
            (at.z - 0.215, 1.72), (at.z - 0.255, 1.4)]
    for side in (-1, 1):
        for i, ((z0, w0), (z1, w1)) in enumerate(zip(drop, drop[1:])):
            inner, y = side * half * 0.55, mid + 0.025
            quad = [(inner, y, z0), (side * (half + 0.02) * w0, y, z0), (side * (half + 0.02) * w1, y, z1), (inner, y, z1)]
            if side < 0:
                quad.reverse()
            shape.slab(quad, (0, -1, 0), 0.04, stripe(i))
        for i in range(6):
            z0, z1 = at.z - 0.09 - i * 0.042, at.z - 0.09 - (i + 1) * 0.042
            y0, y1 = front + 0.045 - i * 0.012, front + 0.045 - (i + 1) * 0.012
            x0, x1 = side * (half * 0.68), side * (half * 1.2)
            quad = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]
            if side < 0:
                quad.reverse()
            shape.slab(quad, (0, -1, 0), 0.018, stripe(i))
    # The pigtail down the back.
    for i in range(5):
        a = Vector((0, back + 0.012 + i * 0.012, at.z - 0.07 - i * 0.05))
        b = Vector((0, back + 0.012 + (i + 1) * 0.012, at.z - 0.07 - (i + 1) * 0.05))
        shape.cone(a, b, 0.045 - i * 0.006, 0.039 - i * 0.006, stripe(i), 8)
    # A gold band at the brow, the cobra rearing from it, and the lapis beard.
    ring = [Vector((math.sin(a) * (half + 0.026), mid + 0.012 - math.cos(a) * (depth + 0.026), brow))
            for a in [math.radians(d) for d in range(-84, 85, 12)]]
    shape.tube(ring, 0.012, E.GOLD, 6)
    nose = Vector((0, front - 0.004, brow))
    snake = [nose, nose + Vector((0, -0.032, 0.032)), nose + Vector((0, -0.02, 0.07)), nose + Vector((0, -0.04, 0.095))]
    shape.tube(snake, 0.012, E.GOLD, 6)
    shape.ball(snake[-1], (0.028, 0.014, 0.024), E.GOLD, 8, 5)
    chin = moved((0, box["front"] + 0.035, source.z - 0.118))
    end = chin + Vector((0, -0.055, -0.13))
    shape.cone(chin, end, 0.024, 0.036, E.LAPIS, 8)
    for t in (0.35, 0.65, 0.95):
        ring_at = chin.lerp(end, t)
        shape.torus(ring_at, 0.024 + 0.012 * t, 0.005, E.GOLD, axis=end - chin, segments=10, sides=4)
    return [head, shape.build("Nemes", "Head")]


def idle_breath(rig):
    seated(rig, breathe=1.5, flick=0.35)


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": (1.0, [(i / 8, walking(i / 8)) for i in range(9)]),
    "attack": (0.7, [(0.0, E.REST), (0.35, rear_up), (0.6, strike), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, recoil), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, forelegs_fold), (1.0, E.grounded(slumped))]),
}


def build():
    # sandstone, not red ochre: a red-brown lion reads as the red army on both sides
    body, rig = E.make_quadruped(SPEC, pose=seated, colour=E.HIDE, headless=True)
    E.reset(rig)
    E.join(body, head_parts(rig))
    body.name = "Sphinx"
    return body, rig, CLIPS, E.QUADRUPED_BONES, ()


E.main(build)
