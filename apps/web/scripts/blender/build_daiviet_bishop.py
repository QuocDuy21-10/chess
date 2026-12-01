"""
The bishop: a Trúc Lâm Zen master, shaved head, a brown robe to the ankles, prayer beads and a ringed monk's staff
(tích trượng). The kasaya over his left shoulder wears the team's colour. His attack raises the staff and a lotus of
light grows before him.

Run: npm run daiviet bishop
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


def guard(rig):
    """The staff upright in the right hand, the left hand low."""
    shift(pbone(rig, "Hips"), (0, 0, -0.01))
    aim(pbone(rig, "RightArm"), (-0.22, -0.12, -0.97))
    aim(pbone(rig, "RightForeArm"), (-0.08, -0.85, 0.4))
    aim(pbone(rig, "LeftArm"), (0.16, -0.06, -0.98))
    aim(pbone(rig, "LeftForeArm"), (-0.1, -0.7, -0.7))
    E.legs(rig, (0.05, -0.05, -1.0), (0.02, 0.0, -1.0), (-0.05, 0.03, -1.0), (-0.02, 0.04, -1.0))
    E.curl_fingers(rig, "Right")
    E.curl_fingers(rig, "Left", angles=(15, 20, 15), thumb=5)


def staff(rig):
    """A wooden staff 1.6 m long, headed by a gold ring with four small rings hung on it."""
    grip = E.grip_point(rig, "Right")
    x, y = grip.x, grip.y
    top = Vector((x, y, 1.63))
    shape = E.Shape()
    shape.cone((x, y, 0.03), top, 0.017, 0.015, E.WOOD)
    shape.cone((x, y, 0.03), (x, y, 0.08), 0.021, 0.021, E.BRONZE)
    centre = top + UP * 0.075
    shape.torus(centre, 0.065, 0.011, E.GOLD, axis=(0, 1, 0), segments=20)
    shape.ball(top, (0.025, 0.025, 0.025), E.GOLD, 8, 5)
    shape.cone(centre + UP * 0.065, centre + UP * 0.12, 0.016, 0.003, E.GOLD, 6)
    for side in (-1, 1):
        for k, drop in enumerate((0.0, 0.055)):  # two rings hang inside each side of the head
            at = centre + Vector((side * (0.062 - 0.012 * k), 0, -0.012 - drop))
            shape.torus(at, 0.026, 0.006, E.GOLD, axis=(side * 0.4, 1, 0), segments=12, sides=4)
    return shape.build("Staff", H("RightHand"))


def lotus(rig, centre):
    """The lotus of light the staff calls up, on its own bone so the attack can grow it."""
    E.add_effect_bone(rig, H("Spine2"), centre, centre + UP * 0.1)
    shape = E.Shape()
    shape.ball(centre, (0.04, 0.03, 0.04), E.GOLD, 10, 6)
    for k in range(8):
        a = math.pi * k / 4
        d = Vector((math.cos(a), -0.3, math.sin(a))).normalized()
        shape.cone(centre + d * 0.045, centre + d * 0.165, 0.042, 0.004, E.GOLD, 8, squash=0.45)
    return shape.build("Lotus", E.EFFECT)


def beads(body, rig):
    """Twenty prayer beads round the neck, falling onto the chest."""
    neck = pbone(rig, "Neck").head.z
    surface = E.torso_surface(body)
    shape = E.Shape()
    for k in range(20):
        a = 2 * math.pi * k / 20
        x, z = 0.095 * math.sin(a), neck - 0.015 - 0.085 * (1 + math.cos(a))
        way = 1 if math.cos(a) > -0.3 else -1  # on the chest, else behind the neck
        hit = surface.ray_cast(Vector((x, -2 * way, z)), Vector((0, way, 0)))[0]
        y = (hit.y if hit else 0.0) - way * 0.036
        shape.ball((x, y, z), (0.017, 0.017, 0.017), E.BLACK_LACQUER, 8, 5)
    return shape.build("Beads", H("Spine2"))


def clothes(body, rig):
    chest = pbone(rig, "Spine2").head.z
    neck = pbone(rig, "Neck").head.z
    waist = pbone(rig, "Hips").head.z + 0.08
    shoulder = pbone(rig, "LeftArm").head
    torso = E.torso_surface(body)

    def keep(c, n, bone):
        return bone in SLEEVED or (bone in E.TORSO and waist - 0.12 < c.z < neck - 0.03)

    bodice = E.shell(body, "Bodice", keep, 0.015, lambda c: E.ROBE)
    robe = E.drape(body, rig, "Robe", waist, 0.12, lambda r, s: E.ROBE, margin=0.032, flare=0.06, rings=14, leg=0.85)
    path = [(shoulder.x * 0.72, shoulder.z + 0.03), (0.02, chest - 0.02), (-0.13, waist + 0.045)]
    kasaya = [E.ribbon(body, "Kasaya", torso, path, 0.2, 0.05, lambda i, j: E.TEAM, front=front, across=6,
                       bones=E.TORSO) for front in (True, False)]
    legs = E.shell(body, "Leggings", lambda c, n, bone: bone in LEGS and c.z > 0.14, 0.01, lambda c: E.ROBE)
    return [bodice, robe, legs, *kasaya, beads(body, rig)]


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "LeftForeArm"), (-0.1, -0.76, -0.62))


def windup(rig):
    turn(pbone(rig, "Spine1"), LEFT, -5)
    aim(pbone(rig, "RightArm"), (-0.35, -0.65, -0.35))
    aim(pbone(rig, "RightForeArm"), (-0.05, -0.55, 0.83))
    point_prop(rig, "RightHand", (0.0, -0.1, 1.0))
    aim(pbone(rig, "LeftArm"), (0.35, -0.55, -0.75))


def strike(rig):
    turn(pbone(rig, "Spine1"), LEFT, 5)
    turn(pbone(rig, "Head"), LEFT, -8)
    aim(pbone(rig, "RightArm"), (-0.5, -0.55, 0.35))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.35, 0.93))
    point_prop(rig, "RightHand", (-0.05, -0.2, 1.0))
    aim(pbone(rig, "LeftArm"), (0.4, -0.75, -0.2))
    aim(pbone(rig, "LeftForeArm"), (-0.2, -0.75, 0.6))
    E.grow(rig, 1.0)


def hit(rig):
    """Staggers back, leaning on the staff."""
    E.recoil(rig)
    E.legs(rig, (0.05, -0.2, -0.98), (0.02, -0.05, -1.0), (-0.05, 0.28, -0.96), (-0.02, 0.4, -0.92))
    aim(pbone(rig, "RightForeArm"), (-0.1, -1.0, 0.05))
    point_prop(rig, "RightHand", (0.0, 0.25, 0.97))
    aim(pbone(rig, "LeftArm"), (0.6, -0.15, -0.75))


def sit_slumped(rig):
    """Sits back on his heels and slumps forward over the staff lying across his knees."""
    E.kneel(rig, bow=55)
    shift(pbone(rig, "Hips"), (0, 0.08, 0))
    aim(pbone(rig, "RightArm"), (-0.2, -0.7, -0.7))
    aim(pbone(rig, "RightForeArm"), (0.2, -0.85, -0.48))
    aim(pbone(rig, "LeftArm"), (0.2, -0.7, -0.7))
    aim(pbone(rig, "LeftForeArm"), (-0.35, -0.8, -0.48))
    point_prop(rig, "RightHand", (1.0, -0.15, 0.0))


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(0.5),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, strike), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, E.buckle), (1.0, sit_slumped)]),
}


def build():
    body, rig, _ = human({"gender": 1.0, "age": 0.65, "muscle": 0.45, "weight": 0.45, "height": 0.55})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    front = min(v.co.y for v in body.data.vertices if v.co.z > pbone(rig, "Hips").head.z)
    light = lotus(rig, Vector((0, front - 0.22, pbone(rig, "Spine2").head.z + 0.12)))
    E.reset(rig)
    E.join(body, [*clothes(body, rig), staff(rig), light])
    body.name = "ZenMaster"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, (E.EFFECT,)


if __name__ == "__main__":
    E.main(build)
