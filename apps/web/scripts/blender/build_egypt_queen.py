"""
The queen: a pleated linen sheath, a broad collar, the vulture crown with two plumes and a sun disc, the team's long
shawl and a sistrum. Its attack shakes the sistrum and a ring of light spreads around it.

Run: npm run egypt queen
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402


def hold(rig):
    """The sistrum upright before the chest."""
    aim(pbone(rig, "RightArm"), (-0.42, -0.12, -0.9))
    aim(pbone(rig, "RightForeArm"), (-0.08, -0.85, 0.5))


def guard(rig):
    hold(rig)
    aim(pbone(rig, "LeftArm"), (0.16, 0.0, -0.99))
    aim(pbone(rig, "LeftForeArm"), (0.08, -0.22, -0.97))
    E.legs(rig, (0.035, -0.03, -1.0), (0.01, 0.0, -1.0), (-0.035, 0.03, -1.0), (-0.01, 0.03, -1.0))
    E.curl_fingers(rig, "Right")
    E.curl_fingers(rig, "Left", angles=(12, 15, 12), thumb=5)


def sistrum(rig):
    grip = E.grip_point(rig, "Right")
    top = grip + UP * 0.12
    shape = E.Shape()
    shape.cone(grip - UP * 0.1, top, 0.016, 0.02, E.GOLD)
    shape.ball(top, (0.03, 0.025, 0.028), E.GOLD, 8, 5)
    loop = [top + Vector((math.sin(a) * 0.06, 0, 0.11 - math.cos(a) * 0.11)) for a in
            [math.radians(d) for d in range(-165, 166, 22)]]
    shape.tube([top, *loop, top], 0.009, E.GOLD)
    for z in (0.06, 0.11, 0.16):
        shape.cone(top + Vector((-0.07, 0, z)), top + Vector((0.07, 0, z)), 0.006, 0.006, E.BRONZE, 6)
    return shape.build("Sistrum", H("RightHand"))


def ring_of_light(rig):
    centre = Vector((0, 0, pbone(rig, "Hips").head.z + 0.05))
    E.add_effect_bone(rig, H("Hips"), centre, centre + UP * 0.1)
    shape = E.Shape()
    shape.torus(centre, 0.35, 0.02, E.GOLD)
    return shape.build("Ring", E.EFFECT)


def hair(body, box):
    eyes = box["eyes"]

    def scalp(c, n, bone):
        return c.z > box["top"] - 0.32 and (c.z > eyes.z + 0.035 or (c.y > eyes.y + 0.07 and c.z > eyes.z - 0.1))

    return E.shell(body, "Hair", scalp, 0.01, lambda c: E.BLACK)


def crown(box):
    """The vulture headdress: a gold cap with wings falling beside the face, the bird's head at the brow, two tall
    plumes and the sun disc between them."""
    eyes, top, half, front, mid = box["eyes"], box["top"], box["half"], box["front"], box["mid"]
    shape = E.Shape()
    shape.ball((0, mid + 0.008, top - 0.045), (half * 0.98, (box["back"] - front) * 0.52, 0.07), E.GOLD, 16, 9)
    for s in (-1, 1):
        x = s * (half + 0.012)
        wing = [(x, mid - 0.06, eyes.z + 0.055), (x, mid + 0.07, eyes.z + 0.06), (x * 1.12, mid + 0.07, eyes.z - 0.13),
                (x * 1.12, mid - 0.005, eyes.z - 0.17)]
        shape.slab(wing, (s, 0, 0), 0.012, E.GOLD)
        for k in (0.3, 0.62):  # lapis feathers
            band = [Vector(wing[0]).lerp(Vector(wing[3]), k), Vector(wing[1]).lerp(Vector(wing[2]), k),
                    Vector(wing[1]).lerp(Vector(wing[2]), k + 0.14), Vector(wing[0]).lerp(Vector(wing[3]), k + 0.14)]
            shape.slab([p + Vector((s * 0.005, 0, 0)) for p in band], (s, 0, 0), 0.006, E.LAPIS)
    brow = Vector((0, front + 0.012, eyes.z + 0.065))
    shape.cone(brow, brow + Vector((0, -0.06, 0.012)), 0.018, 0.006, E.GOLD, 6)
    base = top + 0.005
    shape.cone((0, mid, base - 0.03), (0, mid, base + 0.03), 0.065, 0.055, E.LAPIS, 14)
    for s in (-1, 1):  # the plumes
        outline = [(s * 0.008, 0.0), (s * 0.07, 0.03), (s * 0.09, 0.2), (s * 0.06, 0.3), (s * 0.025, 0.31), (s * 0.008, 0.26)]
        if s < 0:
            outline.reverse()
        shape.slab([(x, mid + 0.012, base + 0.025 + z) for x, z in outline], (0, -1, 0), 0.012, E.LINEN)
        shape.cone((s * 0.045, mid - 0.006, base + 0.05), (s * 0.048, mid - 0.006, base + 0.3), 0.006, 0.004, E.GOLD, 5)
    disc = Vector((0, mid - 0.02, base + 0.095))
    shape.cone(disc + Vector((0, 0.012, 0)), disc - Vector((0, 0.012, 0)), 0.058, 0.058, E.OCHRE, 18)
    shape.torus(disc, 0.06, 0.008, E.GOLD, axis=(0, 1, 0), segments=18)
    return shape.build("Crown", H("Head"))


def shawl(body, rig, width=(0.135, 0.07), lift=(0.065, 0.025), low=None):
    """The team's long cloak from the shoulders down behind the knees (or to `low`), and its two ends over the front.
    `width` is its half width at the shoulders and how much that grows to the hem; `lift` likewise how far it stands
    off the back. build_daiviet_king.py hangs a wider one."""
    shoulder = pbone(rig, "LeftArm").head
    hips = pbone(rig, "Hips").head.z
    if low is None:
        low = pbone(rig, "LeftLeg").head.z + 0.02
    surface = E.torso_surface(body, E.TORSO + ("LeftUpLeg", "RightUpLeg"))
    shape = E.Shape()
    rows, columns, depth = [], 6, None
    top = shoulder.z + 0.035
    for r in range(11):
        t = r / 10
        z = top + (low - top) * t
        half = width[0] + width[1] * t
        ys = [surface.ray_cast(Vector((x, 2, z)), Vector((0, -1, 0)))[0] for x in (-0.09, -0.04, 0.0, 0.04, 0.09)]
        back = max((h.y for h in ys if h is not None), default=depth)
        depth = back if depth is None else max(back, depth - 0.012)  # cloth hangs: it does not follow the small of the back
        row = []
        for j in range(columns + 1):
            u = j / columns - 0.5
            wrap = (u * u) * 0.04  # the edges curl a little forward
            row.append(Vector((u * 2 * half, depth + lift[0] + lift[1] * t - wrap, z)))
        rows.append(row)
    for r in range(10):
        for j in range(columns):
            shape.poly([rows[r][j], rows[r + 1][j], rows[r + 1][j + 1], rows[r][j + 1]], E.TEAM)
    cloak = shape.build("Shawl")
    groups = {n: cloak.vertex_groups.new(name=H(n)) for n in ("Spine2", "Spine", "Hips", "LeftUpLeg", "RightUpLeg")}
    for v in cloak.data.vertices:
        z = v.co.z
        if z >= hips:
            k = (z - hips) / (top - hips)
            weights = {"Spine2": max(k * 2 - 1, 0), "Spine": 1 - abs(k * 2 - 1), "Hips": max(1 - k * 2, 0)}
        else:
            k = min((hips - z) / (hips - low), 1) * 0.7
            weights = {"Hips": 1 - k, "LeftUpLeg": k / 2, "RightUpLeg": k / 2}
        for name, w in weights.items():
            if w > 0:
                groups[name].add([v.index], w, "REPLACE")
    chest = E.torso_surface(body)
    ends = [E.ribbon(body, "ShawlEnd", chest, [(s * 0.135, top - 0.005), (s * 0.13, top - 0.14), (s * 0.115, hips + 0.06)],
                     0.045, 0.058, lambda i, j: E.TEAM, across=3) for s in (-1, 1)]
    return [cloak, *ends]


def dress(body, rig):
    chest = pbone(rig, "Spine2").head.z
    waist = pbone(rig, "Hips").head.z + 0.09
    bodice = E.shell(body, "Bodice", lambda c, n, bone: bone in E.TORSO and waist - 0.12 < c.z < chest + 0.12,
                     0.008, lambda c: E.LINEN)
    sheath = E.drape(body, rig, "Dress", waist, 0.1, lambda r, s: E.GOLD if r == 0 else (E.LINEN if s % 2 else E.HIDE),
                     margin=0.03, flare=0.04, segments=32, rings=14)
    return [bodice, sheath]


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "RightForeArm"), (-0.08, -0.8, 0.6))


def windup(rig):
    aim(pbone(rig, "RightArm"), (-0.35, -0.55, -0.2))
    aim(pbone(rig, "RightForeArm"), (0.0, -0.35, 0.94))
    point_prop(rig, "RightHand", (-0.25, -0.1, 0.96))
    aim(pbone(rig, "LeftArm"), (0.4, -0.25, -0.88))


def strike(rig):
    turn(pbone(rig, "Spine1"), LEFT, 5)
    aim(pbone(rig, "RightArm"), (-0.3, -0.75, 0.1))
    aim(pbone(rig, "RightForeArm"), (0.0, -0.35, 0.94))
    point_prop(rig, "RightHand", (0.55, -0.25, 0.8))
    aim(pbone(rig, "LeftArm"), (0.65, -0.35, -0.65))
    aim(pbone(rig, "LeftForeArm"), (0.45, -0.75, -0.2))
    E.grow(rig, 1.0)


def hit(rig):
    E.recoil(rig)
    E.legs(rig, (0.035, -0.2, -0.98), (0.01, -0.05, -1.0), (-0.035, 0.22, -0.97), (-0.01, 0.35, -0.94))
    aim(pbone(rig, "LeftArm"), (0.25, -0.7, -0.3))
    aim(pbone(rig, "LeftForeArm"), (-0.45, -0.35, 0.82))


def give_way(rig):
    E.give(rig)
    turn(pbone(rig, "Head"), LEFT, 15)


def slump(rig):
    E.kneel(rig, bow=30)
    turn(pbone(rig, "Head"), LEFT, 18)


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(0.45),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, strike), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, give_way), (1.0, slump)]),
}


def build():
    body, rig = E.make_human({"gender": 0.0, "age": 0.45, "muscle": 0.45, "weight": 0.4, "height": 0.6})
    eyes = E.finish_body(body)
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    ring = ring_of_light(rig)
    E.reset(rig)
    chest = E.torso_surface(body)
    E.join(body, [*dress(body, rig), *E.collar(body, chest), *shawl(body, rig), hair(body, box), crown(box),
                  sistrum(rig), ring])
    body.name = "EgyptianQueen"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, (E.EFFECT,)


if __name__ == "__main__":  # build_daiviet_king.py imports the shawl
    E.main(build)
