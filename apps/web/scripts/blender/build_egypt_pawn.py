"""
The pawn: a New Kingdom spearman after the Mesehti tomb models: bare chest, white kilt, a tall round-topped hide
shield with the team's colour on its face, belt and apron, and a bronze spear.

Run: npm run egypt pawn
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402


def guard(rig):
    """The resting stance: shield forward on the left forearm, spear upright in the right hand."""
    feet = {s: (pbone(rig, s + "Foot").tail - pbone(rig, s + "Foot").head) for s in ("Left", "Right")}
    shift(pbone(rig, "Hips"), (0, 0, -0.02))
    aim(pbone(rig, "LeftArm"), (0.18, -0.25, -0.95))
    aim(pbone(rig, "LeftForeArm"), (0.08, -1.0, 0.08))
    aim(pbone(rig, "RightArm"), (-0.12, -0.15, -0.98))
    aim(pbone(rig, "RightForeArm"), (-0.05, -0.85, 0.5))
    E.legs(rig, (0.07, -0.16, -0.98), (0.03, -0.04, -1.0), (-0.07, 0.12, -0.99), (-0.03, 0.16, -0.99))
    for s in ("Left", "Right"):
        aim(pbone(rig, s + "Foot"), feet[s])
    E.curl_fingers(rig, "Left")
    E.curl_fingers(rig, "Right")


def hair(body, box):
    """Short cropped hair: the scalp's faces lifted off the head."""
    eyes = box["eyes"]

    def scalp(c, n, bone):
        return c.z > box["top"] - 0.30 and (c.z > eyes.z + 0.035 or (c.y > eyes.y + 0.075 and c.z > eyes.z - 0.07))

    return E.shell(body, "Hair", scalp, 0.008, lambda c: E.HAIR)


def shield(rig):
    """A New Kingdom shield: tall, round-topped, hide rim around the team's face. Faces forward from the left hand."""
    grip = E.grip_point(rig, "Left")
    centre = grip + E.FORWARD * 0.09 + UP * 0.02
    w, h, depth = 0.25, 0.80, 0.03
    outline = [(-w, -h / 2), (w, -h / 2)]
    for k in range(13):  # the round top
        a = math.pi * k / 12
        outline.append((math.cos(a) * w, h / 2 - w + math.sin(a) * w))
    shape = E.Shape()
    at = [Vector((centre.x + x, centre.y, centre.z + z)) for x, z in outline]
    shape.slab(at, E.FORWARD, depth, E.HIDE)
    inner = [centre + (p - centre) * 0.86 + E.FORWARD * 0.006 for p in at]
    shape.slab(inner, E.FORWARD, 0.006, E.TEAM)
    shape.cone(grip - UP * 0.07, grip + UP * 0.07, 0.014, 0.014, E.WOOD)  # the handle in the fist
    for end in (-0.07, 0.07):
        shape.cone(grip + UP * end, Vector((grip.x, centre.y, grip.z + end)), 0.012, 0.012, E.WOOD)
    return shape.build("Shield", H("LeftHand"))


def spear(rig):
    """An upright spear: wooden shaft, bronze leaf blade and butt cap, gripped by the right hand."""
    grip = E.grip_point(rig, "Right")
    x, y = grip.x, grip.y
    bottom, top = 0.03, 2.0
    shape = E.Shape()
    shape.cone((x, y, bottom + 0.05), (x, y, top - 0.26), 0.018, 0.015, E.WOOD)
    shape.cone((x, y, bottom), (x, y, bottom + 0.05), 0.022, 0.022, E.BRONZE)
    shape.cone((x, y, top - 0.28), (x, y, top - 0.24), 0.024, 0.018, E.BRONZE)
    shape.cone((x, y, top - 0.24), (x, y, top), 0.065, 0.004, E.BRONZE, 6, squash=0.25)  # leaf blade
    return shape.build("Spear", H("RightHand"))


def spear_to(rig, direction):
    point_prop(rig, "RightHand", direction)


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "LeftForeArm"), (0.08, -0.98, 0.14))


def windup(rig):
    turn(pbone(rig, "Spine"), UP, -22)
    aim(pbone(rig, "RightArm"), (-0.25, 0.45, -0.86))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.55, 0.3))
    spear_to(rig, (0.0, -1.0, 0.12))


def thrust(rig):
    shift(pbone(rig, "Hips"), (0, -0.10, -0.06))
    turn(pbone(rig, "Spine"), UP, 14)
    turn(pbone(rig, "Spine1"), LEFT, 10)
    aim(pbone(rig, "RightArm"), (-0.1, -0.78, -0.62))
    aim(pbone(rig, "RightForeArm"), (-0.02, -1.0, -0.04))
    spear_to(rig, (0.04, -1.0, -0.1))
    E.legs(rig, (0.06, -0.55, -0.83), (0.04, 0.08, -1.0), (-0.06, 0.42, -0.9), (-0.03, 0.5, -0.87))


def hit(rig):
    E.recoil(rig)
    aim(pbone(rig, "LeftForeArm"), (0.12, -0.85, 0.5))


def fall_sideways(rig):
    hips = pbone(rig, "Hips")
    turn(hips, (0, 1, 0), 84)  # rolls onto its side; the legs follow the hips
    shift(hips, (-0.2, 0.0, 0.16 - hips.head.z))
    turn(pbone(rig, "LeftUpLeg"), LEFT, -18)
    turn(pbone(rig, "LeftLeg"), LEFT, 30)
    aim(pbone(rig, "RightArm"), (-0.1, -1.0, 0.0))
    aim(pbone(rig, "LeftArm"), (0.2, -1.0, -0.15))
    spear_to(rig, (-1.0, -0.2, 0.0))


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, thrust), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, E.buckle), (1.0, E.grounded(fall_sideways))]),
}


def build():
    body, rig = E.make_human({"gender": 1.0, "age": 0.5, "muscle": 0.72, "weight": 0.42, "height": 0.55})
    eyes = E.finish_body(body)
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    z_top = pbone(rig, "Hips").head.z + 0.06
    z_bottom = (pbone(rig, "LeftLeg").head.z + z_top) / 2 - 0.08
    kilt = E.drape(body, rig, "Kilt", z_top, z_bottom, lambda r, s: E.TEAM if r == 0 else E.LINEN, flare=0.065)
    apron = E.apron(kilt, "Apron", z_top - 0.03, (z_top - z_bottom) * 0.8, 0.07, 0.11, E.TEAM)
    E.join(body, [kilt, apron, hair(body, box), shield(rig), spear(rig)])
    body.name = "EgyptianSpearman"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, ()


if __name__ == "__main__":  # Blender runs a --python script as __main__; build_daiviet_pawn.py imports the poses
    E.main(build)
