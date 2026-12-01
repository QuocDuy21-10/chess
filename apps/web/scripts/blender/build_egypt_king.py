"""
The king: the blue war crown with its uraeus, a false beard, a broad collar, gold armbands, a white kilt with the
team's royal apron and belt, a khopesh in the right hand and the crook tucked into the belt.

Run: npm run egypt king
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402


def guard(rig):
    """Striding like a royal statue, the khopesh raised before him."""
    feet = {s: (pbone(rig, s + "Foot").tail - pbone(rig, s + "Foot").head) for s in ("Left", "Right")}
    shift(pbone(rig, "Hips"), (0, 0, -0.02))
    aim(pbone(rig, "LeftArm"), (0.22, 0.02, -0.97))
    aim(pbone(rig, "LeftForeArm"), (0.1, -0.18, -0.98))
    aim(pbone(rig, "RightArm"), (-0.3, -0.18, -0.94))
    aim(pbone(rig, "RightForeArm"), (-0.08, -0.95, 0.25))
    E.legs(rig, (0.07, -0.17, -0.98), (0.03, -0.04, -1.0), (-0.07, 0.12, -0.99), (-0.03, 0.15, -0.99))
    for s in ("Left", "Right"):
        aim(pbone(rig, s + "Foot"), feet[s])
    E.curl_fingers(rig, "Right")
    E.curl_fingers(rig, "Left", angles=(45, 55, 45))


def khopesh(rig):
    """The sickle sword, upright in the fist with its hooked blade curving forward."""
    grip = E.grip_point(rig, "Right")
    shape = E.Shape()
    shape.cone(grip - UP * 0.08, grip + UP * 0.09, 0.017, 0.017, E.WOOD)
    shape.ball(grip - UP * 0.09, (0.025, 0.025, 0.022), E.GOLD, 8, 5)
    shape.cone(grip + UP * 0.08, grip + UP * 0.11, 0.032, 0.028, E.GOLD)
    blade = [(0.014, 0.1), (0.014, 0.27), (-0.025, 0.35), (-0.085, 0.42), (-0.115, 0.52), (-0.095, 0.64),
             (-0.175, 0.56), (-0.205, 0.45), (-0.16, 0.36), (-0.075, 0.29), (-0.022, 0.22), (-0.014, 0.1)]
    shape.slab([grip + Vector((0.007, y, z)) for y, z in blade], (1, 0, 0), 0.014, E.BRONZE)
    return shape.build("Khopesh", H("RightHand"))


def crook(rig, waist):
    """The crook, striped gold and lapis, tucked into the belt at the left hip."""
    hips = pbone(rig, "Hips").head
    start = Vector((0.11, hips.y - 0.13, waist - 0.2))
    end = start + Vector((0.04, -0.02, 0.34))
    points = [start.lerp(end, k / 6) for k in range(7)]
    points += [end + Vector((0.045 * (1 - math.cos(a)), 0.0, 0.045 * math.sin(a)))
               for a in [math.radians(d) for d in range(20, 201, 20)]]
    shape = E.Shape()
    for i, (a, b) in enumerate(zip(points, points[1:])):
        reach = (b - a).normalized() * 0.006  # the segments overlap, so the bend has no gaps
        shape.cone(a - reach, b + reach, 0.015, 0.015, E.GOLD if (i // 2) % 2 else E.LAPIS, 6)
    return shape.build("Crook", H("Hips"))


def armbands(rig):
    parts = []
    for side in ("Left", "Right"):
        for bone, k, radius in ((side + "Arm", 0.55, 0.052), (side + "ForeArm", 0.82, 0.034)):
            pb = pbone(rig, bone)
            axis = pb.tail - pb.head
            shape = E.Shape()
            shape.torus(pb.head + axis * k, radius, 0.011, E.GOLD, axis=axis, segments=14, sides=5)
            parts.append(shape.build("Armband", H(bone)))
    return parts


def crown(box):
    """The khepresh: a tall rounded blue crown dotted with gold, a gold band at the brow and the cobra before it."""
    eyes, top, half, front, mid, back = (box[k] for k in ("eyes", "top", "half", "front", "mid", "back"))
    depth = (back - front) * 0.52
    shape = E.Shape()
    cap = Vector((0, mid + 0.01, top - 0.035))
    shape.ball(cap, (half * 1.02, depth * 1.02, 0.075), E.LAPIS, 16, 10)
    bulb = Vector((0, mid + 0.035, top + 0.05))
    radii = (half * 1.08, depth * 0.92, 0.135)
    shape.ball(bulb, radii, E.LAPIS, 16, 11)
    for i in range(26):  # gold dots spread over the bulb
        u, v = (i * 0.618) % 1.0, 0.15 + 0.75 * ((i + 0.5) / 26)
        a, b = u * 2 * math.pi, math.acos(1 - 1.4 * v)
        p = bulb + Vector((radii[0] * math.sin(b) * math.cos(a), radii[1] * math.sin(b) * math.sin(a), radii[2] * math.cos(b)))
        shape.ball(p, (0.011, 0.011, 0.011), E.GOLD, 6, 4)
    brow = eyes.z + 0.055
    ring = [Vector((math.sin(a) * (half + 0.006), mid + 0.008 - math.cos(a) * (depth + 0.006), brow + (1 - math.cos(a)) * 0.006))
            for a in [2 * math.pi * k / 20 for k in range(21)]]
    shape.tube(ring, 0.011, E.GOLD, 5)
    snake = [Vector((0, front - 0.004, brow)), Vector((0, front - 0.028, brow + 0.03)),
             Vector((0, front - 0.018, brow + 0.065)), Vector((0, front - 0.035, brow + 0.085))]
    shape.tube(snake, 0.01, E.GOLD, 6)
    shape.ball(snake[-1], (0.022, 0.012, 0.02), E.GOLD, 8, 5)
    return shape.build("Khepresh", H("Head"))


def beard(box):
    eyes, front = box["eyes"], box["front"]
    shape = E.Shape()
    chin = Vector((0, front + 0.035, eyes.z - 0.118))
    shape.cone(chin, chin + Vector((0, -0.022, -0.1)), 0.018, 0.028, E.BLACK, 8)
    return shape.build("Beard", H("Head"))


def clothes(body, rig):
    hips = pbone(rig, "Hips").head.z
    z_top = hips + 0.07
    z_bottom = (pbone(rig, "LeftLeg").head.z + z_top) / 2 - 0.1
    kilt = E.drape(body, rig, "Shendyt", z_top, z_bottom, lambda r, s: E.TEAM if r == 0 else (E.LINEN if s % 2 else E.HIDE),
                   margin=0.018, flare=0.07)
    apron = E.apron(kilt, "RoyalApron", z_top - 0.02, (z_top - z_bottom) * 1.15, 0.075, 0.14, E.TEAM)
    hem = E.apron(kilt, "ApronHem", z_top - 0.02 - (z_top - z_bottom) * 1.0, 0.03, 0.135, 0.14, E.GOLD)
    return [kilt, apron, hem, crook(rig, z_top)]


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "RightForeArm"), (-0.08, -0.92, 0.33))


def windup(rig):
    turn(pbone(rig, "Spine"), UP, -24)
    turn(pbone(rig, "Spine1"), LEFT, -8)
    aim(pbone(rig, "RightArm"), (-0.7, 0.2, 0.5))
    aim(pbone(rig, "RightForeArm"), (-0.1, 0.35, 0.93))
    point_prop(rig, "RightHand", (0.05, 0.85, 0.5))
    aim(pbone(rig, "LeftArm"), (0.45, -0.6, -0.6))


def slash(rig):
    shift(pbone(rig, "Hips"), (0, -0.1, -0.07))
    turn(pbone(rig, "Spine"), UP, 18)
    turn(pbone(rig, "Spine1"), LEFT, 16)
    aim(pbone(rig, "RightArm"), (-0.2, -0.92, -0.12))
    aim(pbone(rig, "RightForeArm"), (0.4, -0.88, -0.28))
    point_prop(rig, "RightHand", (0.55, -0.72, -0.4))
    aim(pbone(rig, "LeftArm"), (0.55, 0.45, -0.7))
    E.legs(rig, (0.07, -0.55, -0.83), (0.04, 0.08, -1.0), (-0.07, 0.42, -0.9), (-0.03, 0.5, -0.87))


def hit(rig):
    E.recoil(rig)
    turn(pbone(rig, "Spine1"), UP, -22)
    E.legs(rig, (0.07, -0.25, -0.97), (0.03, -0.08, -1.0), (-0.07, 0.32, -0.95), (-0.03, 0.42, -0.9))
    aim(pbone(rig, "RightForeArm"), (-0.45, -0.8, 0.25))


def stagger(rig):
    E.give(rig)
    turn(pbone(rig, "Spine1"), LEFT, 14)
    aim(pbone(rig, "LeftArm"), (0.6, -0.4, -0.65))


def face_down(rig):
    hips = pbone(rig, "Hips")
    turn(hips, LEFT, 84)  # forward onto his face; the legs follow the hips
    shift(hips, (0, -0.15, 0.16 - hips.head.z))
    turn(pbone(rig, "Head"), LEFT, -25)
    aim(pbone(rig, "LeftArm"), (0.75, -0.65, 0.0))
    aim(pbone(rig, "RightArm"), (-0.75, -0.65, 0.0))
    aim(pbone(rig, "LeftForeArm"), (0.15, -1.0, 0.0))
    aim(pbone(rig, "RightForeArm"), (-0.15, -1.0, 0.0))
    point_prop(rig, "RightHand", (-0.9, -0.4, 0.0))


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(0.85),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, slash), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, stagger), (1.0, E.grounded(face_down))]),
}


def build():
    body, rig = E.make_human({"gender": 1.0, "age": 0.55, "muscle": 0.75, "weight": 0.45, "height": 0.65})
    eyes = E.finish_body(body)
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    chest = E.torso_surface(body)
    E.join(body, [*clothes(body, rig), *E.collar(body, chest), *armbands(rig), crown(box), beard(box), khopesh(rig)])
    body.name = "Pharaoh"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, ()


E.main(build)
