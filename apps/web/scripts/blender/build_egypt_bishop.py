"""
The bishop: a priest, shaved head, a long white linen robe, a leopard skin over the left shoulder and the team's sash
over the right, holding an incense censer. Its attack raises the censer and a gold sun disc grows before it.

Run: npm run egypt bishop
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402

FWD = (0, -1, 0)  # the censer lies along the front at rest


def hold(rig):
    """The censer held level at the waist."""
    aim(pbone(rig, "RightArm"), (-0.14, -0.2, -0.97))
    aim(pbone(rig, "RightForeArm"), (0.0, -1.0, 0.02))


def guard(rig):
    shift(pbone(rig, "Hips"), (0, 0, -0.01))
    hold(rig)
    aim(pbone(rig, "LeftArm"), (0.16, -0.06, -0.98))
    aim(pbone(rig, "LeftForeArm"), (0.06, -0.28, -0.96))
    E.legs(rig, (0.05, -0.05, -1.0), (0.02, 0.0, -1.0), (-0.05, 0.03, -1.0), (-0.02, 0.04, -1.0))
    E.curl_fingers(rig, "Right")
    E.curl_fingers(rig, "Left", angles=(15, 20, 15), thumb=5)


def censer(rig):
    """An arm-shaped censer: a long bronze handle with a cup of smouldering incense at its end."""
    grip = E.grip_point(rig, "Right")
    tip = grip + Vector((0, -0.34, 0))
    shape = E.Shape()
    shape.cone(grip + Vector((0, 0.07, 0)), tip, 0.016, 0.016, E.BRONZE)
    shape.cone(tip - UP * 0.025, tip + UP * 0.035, 0.03, 0.065, E.BRONZE, 10)
    shape.ball(tip + UP * 0.05, (0.035, 0.035, 0.03), E.GOLD, 8, 5)
    return shape.build("Censer", H("RightHand"))


def sun_disc(rig, centre):
    """The light the censer calls up, on its own bone so the attack can grow it."""
    E.add_effect_bone(rig, H("Spine2"), centre, centre + UP * 0.1)
    shape = E.Shape()
    shape.cone(centre + Vector((0, 0.012, 0)), centre - Vector((0, 0.012, 0)), 0.11, 0.11, E.GOLD, 20)
    shape.torus(centre, 0.14, 0.012, E.GOLD, axis=(0, 1, 0))
    return shape.build("SunDisc", E.EFFECT)


def clothes(body, rig, box):
    chest = pbone(rig, "Spine2").head.z
    neck = pbone(rig, "Neck").head.z
    waist = pbone(rig, "Hips").head.z + 0.08
    shoulder = pbone(rig, "LeftArm").head
    torso = E.torso_surface(body)
    bodice = E.shell(body, "Bodice", lambda c, n, bone: bone in E.TORSO and waist - 0.12 < c.z < neck - 0.04,
                     0.008, lambda c: E.LINEN)
    robe = E.drape(body, rig, "Robe", waist, 0.12, lambda r, s: E.GOLD if r == 0 else E.LINEN, margin=0.032,
                   flare=0.05, rings=14, leg=0.85)
    left, right = shoulder.x * 0.75, -shoulder.x * 0.75
    top, low = shoulder.z + 0.03, waist - 0.06

    def spots(i, j):
        return E.BLACK if (i * 3 + j * 2) % 5 == 0 else E.LEOPARD

    parts = [bodice, robe]
    for front in (True, False):
        parts.append(E.ribbon(body, "Leopard", torso, [(left, top), (0.02, chest), (-0.1, low)], 0.17, 0.022,
                              spots, front=front, across=5))
        parts.append(E.ribbon(body, "Sash", torso, [(right, top), (-0.02, chest), (0.11, low)], 0.085, 0.034,
                              lambda i, j: E.TEAM, front=front))
    return parts


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "RightForeArm"), (0.0, -1.0, 0.1))


def windup(rig):
    turn(pbone(rig, "Spine1"), LEFT, -5)
    aim(pbone(rig, "RightArm"), (-0.2, -0.75, -0.45))
    aim(pbone(rig, "RightForeArm"), (0.0, -0.65, 0.75))
    point_prop(rig, "RightHand", (0.0, -0.85, 0.5), rest_axis=Vector(FWD))
    aim(pbone(rig, "LeftArm"), (0.45, -0.45, -0.7))
    aim(pbone(rig, "LeftForeArm"), (0.15, -0.85, 0.2))


def strike(rig):
    turn(pbone(rig, "Spine1"), LEFT, 6)
    turn(pbone(rig, "Head"), LEFT, -8)
    aim(pbone(rig, "RightArm"), (-0.28, -0.72, 0.62))
    aim(pbone(rig, "RightForeArm"), (0.0, -0.45, 0.9))
    point_prop(rig, "RightHand", (0.0, -1.0, 0.25), rest_axis=Vector(FWD))
    aim(pbone(rig, "LeftArm"), (0.6, -0.6, 0.35))
    aim(pbone(rig, "LeftForeArm"), (0.2, -0.65, 0.75))
    E.grow(rig, 1.0)


def hit(rig):
    E.recoil(rig)
    aim(pbone(rig, "RightForeArm"), (-0.55, -0.8, 0.15))


def slump(rig):
    E.kneel(rig, bow=55)


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(0.5),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, strike), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, E.buckle), (1.0, slump)]),
}


def build():
    body, rig = E.make_human({"gender": 1.0, "age": 0.7, "muscle": 0.5, "weight": 0.5, "height": 0.55})
    eyes = E.finish_body(body)
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    disc = sun_disc(rig, Vector((0, box["front"] - 0.34, pbone(rig, "Spine2").head.z + 0.22)))
    E.reset(rig)
    E.join(body, [*clothes(body, rig, box), censer(rig), disc])
    body.name = "EgyptianPriest"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, (E.EFFECT,)


E.main(build)
