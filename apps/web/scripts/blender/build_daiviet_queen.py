"""
The queen: a Trần queen in the cross-collared robe (giao lĩnh) with wide sleeves, a celadon sash, her hair in a bun
with a phoenix pin, and a fan. The outer robe wears the team's colour. Her attack sweeps the fan and a stroke of light
spreads.

Run: npm run daiviet queen
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_daiviet_pawn import human  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402

SLEEVED = ("LeftArm", "RightArm", "LeftForeArm", "RightForeArm")
LEGS = ("LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")
FEET = ("LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase")


def guard(rig):
    """The fan upright before the chest, the other hand at the waist."""
    aim(pbone(rig, "RightArm"), (-0.4, -0.12, -0.9))
    aim(pbone(rig, "RightForeArm"), (0.0, -1.0, 0.08))
    aim(pbone(rig, "LeftArm"), (0.2, 0.0, -0.98))
    aim(pbone(rig, "LeftForeArm"), (-0.35, -0.8, -0.45))
    E.legs(rig, (0.035, -0.03, -1.0), (0.01, 0.0, -1.0), (-0.035, 0.03, -1.0), (-0.01, 0.03, -1.0))
    E.curl_fingers(rig, "Right")
    E.curl_fingers(rig, "Left", angles=(12, 15, 12), thumb=5)


def fan(rig):
    """A half-round ivory fan, 0.3 m across, on red-lacquered ribs."""
    grip = E.grip_point(rig, "Right")
    hub = grip + UP * 0.07
    rim = [hub + Vector((math.cos(a) * 0.15, 0, math.sin(a) * 0.15)) for a in
           [math.radians(d) for d in range(0, 181, 15)]]
    shape = E.Shape()
    shape.slab([hub, *rim], (0, -1, 0), 0.008, E.IVORY)
    for p in rim[::2]:
        for y in (-0.014, 0.006):  # on both faces
            shape.cone(hub + Vector((0, y, 0)), p + Vector((0, y, 0)), 0.005, 0.004, E.LACQUER, 5)
    shape.cone(grip - UP * 0.06, hub, 0.012, 0.012, E.LACQUER, 6)
    return shape.build("Fan", H("RightHand"))


def stroke_of_light(rig, centre):
    """A quarter circle of light, on its own bone so the attack can grow it."""
    E.add_effect_bone(rig, H("Spine2"), centre, centre + UP * 0.1)
    r = 0.28
    arc = [centre + Vector((math.cos(a) * r, 0, math.sin(a) * r - r * 0.85))
           for a in [math.radians(d) for d in range(45, 136, 9)]]
    shape = E.Shape()
    for a, b in zip(arc, arc[1:]):
        shape.cone(a, b, 0.016, 0.016, E.GOLD, 6)
    return shape.build("Stroke", E.EFFECT)


def hair(body, box):
    """Hair drawn up into a bun at the crown, a gold phoenix pin through it."""
    eyes, top, mid = box["eyes"], box["top"], box["mid"]

    def scalp(c, n, bone):
        return c.z > top - 0.32 and (c.z > eyes.z + 0.035 or (c.y > eyes.y + 0.07 and c.z > eyes.z - 0.1))

    cap = E.shell(body, "Hair", scalp, 0.012, lambda c: E.BLACK)
    bun = Vector((0, mid + 0.025, top + 0.045))
    shape = E.Shape()
    shape.ball(bun, (0.065, 0.065, 0.062), E.BLACK, 14, 9)
    shape.cone(bun + Vector((-0.1, 0, 0.01)), bun + Vector((0.1, 0, 0.01)), 0.006, 0.006, E.GOLD, 6)
    head = bun + Vector((0.105, 0, 0.012))  # the phoenix at one end of the pin, its tail rising from the other side
    bird = [head + Vector(p) for p in ((-0.025, 0, -0.012), (0.012, 0, -0.022), (0.04, 0, 0.012), (0.018, 0, 0.03),
                                       (-0.008, 0, 0.018))]
    shape.slab(bird, (0, -1, 0), 0.012, E.GOLD)
    root = bun + Vector((-0.095, -0.005, 0.012))
    for x, z in ((-0.085, 0.03), (-0.07, 0.07), (-0.04, 0.095)):
        shape.cone(root, root + Vector((x, 0, z)), 0.009, 0.002, E.GOLD, 5)
    return [cap, shape.build("Bun", H("Head"))]


def bell(rig, side):
    """A wide sleeve opening from the elbow to the wrist."""
    pb = pbone(rig, side + "ForeArm")
    axis = (pb.tail - pb.head).normalized()
    across = axis.orthogonal().normalized()
    rings = []
    for t, radius, sag in ((0.0, 0.05, 0.0), (0.55, 0.07, 0.025), (0.88, 0.095, 0.055)):
        centre = pb.head.lerp(pb.tail, t) - UP * sag
        rings.append([centre + (across * math.cos(a) + axis.cross(across) * math.sin(a)) * radius
                      for a in [2 * math.pi * k / 12 for k in range(12)]])
    shape = E.Shape()
    for near, far in zip(rings, rings[1:]):
        for k in range(12):
            shape.poly([near[k], near[(k + 1) % 12], far[(k + 1) % 12], far[k]], E.TEAM)
    shape.torus(sum(rings[-1], Vector()) / 12, 0.095, 0.007, E.GOLD, axis=axis, segments=12, sides=4)
    return shape.build("Sleeve", H(side + "ForeArm"))


def robe(body, rig):
    neck = pbone(rig, "Neck").head.z
    chest = pbone(rig, "Spine2").head.z
    waist = pbone(rig, "Hips").head.z + 0.09
    shoulder = pbone(rig, "LeftArm").head

    def keep(c, n, bone):
        return bone in SLEEVED or (bone in E.TORSO and waist - 0.12 < c.z < neck - 0.045)

    bodice = E.shell(body, "Bodice", keep, 0.012, lambda c: E.TEAM)
    skirt = E.drape(body, rig, "Skirt", waist, 0.1, lambda r, s: E.TEAM, margin=0.03, flare=0.07, segments=32, rings=14)
    torso = E.torso_surface(body)
    collar = [E.ribbon(body, "Collar", torso,
                       [(s * shoulder.x * 0.55, shoulder.z + 0.04), (s * 0.02, chest + 0.01), (-s * 0.11, waist - 0.02)],
                       0.035, 0.026 + 0.005 * (s > 0), lambda i, j: E.GOLD, across=2, bones=E.TORSO) for s in (-1, 1)]
    sash = E.drape(body, rig, "Sash", waist + 0.025, waist - 0.045, lambda r, s: E.CELADON, margin=0.045, flare=0.0,
                   segments=32, rings=4, leg=0.3)
    ends = []
    for s in (-1, 1):
        end = E.apron(skirt, "SashEnd", waist - 0.03, waist - 0.03 - pbone(rig, "LeftLeg").head.z, 0.022, 0.032,
                      E.CELADON)
        for v in end.data.vertices:
            drop = (waist - v.co.z) / waist
            v.co.x += s * 0.05
            v.co.y -= 0.028  # clear of the sash and of the skirt
        ends.append(end)
    legs = E.shell(body, "Leggings", lambda c, n, bone: bone in LEGS and c.z > 0.1, 0.008, lambda c: E.TEAM)
    shoes = E.shell(body, "Shoes", lambda c, n, bone: bone in FEET, 0.008, lambda c: E.LACQUER)
    return [bodice, skirt, legs, shoes, *collar, sash, *ends, bell(rig, "Left"), bell(rig, "Right")]


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "RightForeArm"), (0.0, -0.98, 0.18))


def windup(rig):
    turn(pbone(rig, "Spine1"), UP, 14)
    aim(pbone(rig, "RightArm"), (-0.15, -0.65, -0.55))
    aim(pbone(rig, "RightForeArm"), (0.8, -0.45, 0.4))
    point_prop(rig, "RightHand", (0.5, -0.1, 0.86))
    aim(pbone(rig, "LeftArm"), (0.4, -0.25, -0.88))


def strike(rig):
    turn(pbone(rig, "Spine1"), UP, -18)
    turn(pbone(rig, "Spine1"), LEFT, 5)
    aim(pbone(rig, "RightArm"), (-0.85, -0.5, 0.05))
    aim(pbone(rig, "RightForeArm"), (-0.65, -0.65, 0.4))
    point_prop(rig, "RightHand", (-0.7, -0.2, 0.7))
    aim(pbone(rig, "LeftArm"), (0.55, 0.05, -0.83))
    E.grow(rig, 1.0)


def hit(rig):
    E.recoil(rig)
    E.legs(rig, (0.035, -0.2, -0.98), (0.01, -0.05, -1.0), (-0.035, 0.22, -0.97), (-0.01, 0.35, -0.94))
    aim(pbone(rig, "LeftArm"), (0.3, -0.75, -0.2))
    aim(pbone(rig, "LeftForeArm"), (-0.5, -0.3, 0.8))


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
    body, rig, eyes = human({"gender": 0.0, "age": 0.4, "muscle": 0.4, "weight": 0.4, "height": 0.58})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    front = min(v.co.y for v in body.data.vertices if v.co.z > pbone(rig, "Hips").head.z)
    light = stroke_of_light(rig, Vector((0, front - 0.22, pbone(rig, "LeftArm").head.z)))
    E.reset(rig)
    E.join(body, [*robe(body, rig), *hair(body, box), fan(rig), light])
    body.name = "TranQueen"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, (E.EFFECT,)


if __name__ == "__main__":
    E.main(build)
