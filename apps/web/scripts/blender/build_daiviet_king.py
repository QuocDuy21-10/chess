"""
The king: a Trần king leading his army, in a bronze helmet (mũ trụ) with a gold crest, a short beard, an imperial
yellow robe with a gold hem, a bronze breastplate and a straight sword. His cloak wears the team's colour.

Run: npm run daiviet king
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_daiviet_pawn import human  # noqa: E402
from build_egypt_queen import shawl  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402

SLEEVED = ("LeftArm", "RightArm", "LeftForeArm", "RightForeArm")
LEGS = ("LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")
FEET = ("LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase")
BLADE = Vector((-0.12, -0.5, 0.86)).normalized()  # the sword at rest: raised before him, leaning forward


def guard(rig):
    """Standing firm, the sword raised before him."""
    feet = {s: (pbone(rig, s + "Foot").tail - pbone(rig, s + "Foot").head) for s in ("Left", "Right")}
    shift(pbone(rig, "Hips"), (0, 0, -0.02))
    aim(pbone(rig, "LeftArm"), (0.25, 0.02, -0.97))
    aim(pbone(rig, "LeftForeArm"), (0.12, -0.2, -0.97))
    aim(pbone(rig, "RightArm"), (-0.35, -0.15, -0.92))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.95, 0.15))
    E.legs(rig, (0.09, -0.12, -0.99), (0.04, -0.02, -1.0), (-0.09, 0.08, -0.99), (-0.04, 0.1, -0.99))
    for s in ("Left", "Right"):
        aim(pbone(rig, s + "Foot"), feet[s])
    E.curl_fingers(rig, "Right")
    E.curl_fingers(rig, "Left", angles=(45, 55, 45))


def sword(rig, blade=E.LINEN, fittings=E.GOLD, length=0.8):
    """A straight sword: a blade `length` long, `fittings` guard and pommel."""
    grip = E.grip_point(rig, "Right")
    guard_at = grip + BLADE * 0.085
    shape = E.Shape()
    shape.cone(grip - BLADE * 0.08, guard_at, 0.017, 0.017, E.LACQUER)
    shape.ball(grip - BLADE * 0.1, (0.027, 0.027, 0.027), fittings, 8, 5)
    across = Vector((1, 0, 0)) - BLADE * BLADE.x
    across.normalize()
    shape.cone(guard_at - across * 0.07, guard_at + across * 0.07, 0.016, 0.016, fittings, 8)
    flat = BLADE.cross(across).normalized()
    tip = guard_at + BLADE * length
    outline = [guard_at - across * 0.028, tip - BLADE * 0.08 - across * 0.022, tip,
               tip - BLADE * 0.08 + across * 0.022, guard_at + across * 0.028]
    shape.slab([p + flat * 0.006 for p in outline], flat, 0.012, blade)
    return shape.build("Sword", H("RightHand"))


def helmet(box, trim=E.GOLD, crest=True):
    """A bronze dome with a flared brim and a short spike, a band of `trim` at the brow and, with `crest`, a ridge of it
    running over the top. The knight wears it plain (build_daiviet_knight.py)."""
    eyes, top, half, front, mid, back = (box[k] for k in ("eyes", "top", "half", "front", "mid", "back"))
    rx, ry = half + 0.014, (back - front) * 0.52 + 0.012
    brow, crown = eyes.z + 0.045, top + 0.045
    centre = Vector((0, mid + 0.008, brow))

    def ring(z, kx, ky):
        return [Vector((math.sin(a) * rx * kx, centre.y - math.cos(a) * ry * ky, z))
                for a in [2 * math.pi * s / 24 for s in range(24)]]

    rows = [ring(brow - 0.022, 1.3, 1.25), ring(brow, 1.04, 1.04)]  # the brim, then the dome
    for i in range(1, 7):
        t = i / 6 * math.radians(82)
        rows.append(ring(brow + (crown - brow) * math.sin(t), math.cos(t), math.cos(t)))
    shape = E.Shape()
    for i, (low, high) in enumerate(zip(rows, rows[1:])):
        for s in range(24):
            shape.poly([low[s], low[(s + 1) % 24], high[(s + 1) % 24], high[s]], E.BRONZE)
    shape.poly(rows[-1], E.BRONZE)
    shape.tube([*rows[1], rows[1][0]], 0.011, trim, 5)
    if crest:
        arc = [Vector((0, centre.y - math.cos(a) * ry * 1.06, brow + math.sin(a) * (crown - brow) * 1.05))
               for a in [math.radians(d) for d in range(0, 181, 15)]]
        shape.tube(arc, 0.014, trim, 6)
    peak = Vector((0, centre.y, crown))
    shape.cone(peak, peak + UP * 0.1, 0.022, 0.003, trim, 8)
    shape.ball(peak + UP * 0.03, (0.027, 0.027, 0.027), trim, 8, 5)
    return shape.build("Helmet", H("Head"))


def hair(body, box):
    """What shows under the helmet: the hair at the back and the sides."""
    eyes = box["eyes"]
    behind = lambda c, n, bone: box["top"] - 0.3 < c.z < eyes.z + 0.08 and c.y > eyes.y + 0.08 and c.z > eyes.z - 0.07  # noqa: E731
    return E.shell(body, "Hair", behind, 0.008, lambda c: E.BLACK)


def beard(box):
    eyes, front = box["eyes"], box["front"]
    shape = E.Shape()
    chin = Vector((0, front + 0.036, eyes.z - 0.115))
    shape.cone(chin + UP * 0.008, chin + Vector((0, -0.018, -0.075)), 0.028, 0.004, E.BLACK, 8, squash=1.3)
    return shape.build("Beard", H("Head"))


def clothes(body, rig):
    neck = pbone(rig, "Neck").head.z
    waist = pbone(rig, "Hips").head.z + 0.08

    def keep(c, n, bone):
        return bone in SLEEVED or (bone in E.TORSO and waist - 0.12 < c.z < neck - 0.03)

    bodice = E.shell(body, "Bodice", keep, 0.014, lambda c: E.IMPERIAL)
    rings = 14
    robe = E.drape(body, rig, "Robe", waist, 0.1, lambda r, s: E.GOLD if r == rings - 2 else E.IMPERIAL,
                   margin=0.03, flare=0.06, rings=rings)
    belt = E.drape(body, rig, "Belt", waist + 0.025, waist - 0.035, lambda r, s: E.LACQUER, margin=0.044, flare=0.0,
                   rings=4, leg=0.3)
    steps, across = 12, 8
    plate = E.ribbon(body, "Breastplate", E.torso_surface(body), [(0.0, neck - 0.08), (0.0, waist + 0.04)], 0.25, 0.034,
                     lambda i, j: E.GOLD if i in (0, steps - 1) or j in (0, across - 1) else E.BRONZE,
                     steps=steps, across=across, bones=E.TORSO)
    foot = pbone(rig, "LeftFoot").head.z
    cloak = shawl(body, rig, width=(0.215, 0.09), lift=(0.035, 0.12), low=foot + 0.22)
    for extra in cloak[1:]:  # the shawl's two front ends: a cloak has none
        bpy.data.objects.remove(extra, do_unlink=True)
    legs = E.shell(body, "Trousers", lambda c, n, bone: bone in LEGS, 0.008, lambda c: E.BLACK_LACQUER)
    boots = E.shell(body, "Boots", lambda c, n, bone: bone in FEET, 0.012, lambda c: E.BLACK_LACQUER)
    return [bodice, robe, legs, boots, belt, plate, cloak[0]]


def idle_breath(rig):
    E.breath(rig)
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.93, 0.24))


def windup(rig):
    turn(pbone(rig, "Spine"), UP, -22)
    turn(pbone(rig, "Spine1"), LEFT, -8)
    aim(pbone(rig, "RightArm"), (-0.75, 0.1, 0.55))
    aim(pbone(rig, "RightForeArm"), (-0.05, 0.1, 1.0))
    point_prop(rig, "RightHand", (0.0, 0.65, 0.76), BLADE)
    aim(pbone(rig, "LeftArm"), (0.45, -0.6, -0.6))


def cut(rig):
    shift(pbone(rig, "Hips"), (0, -0.1, -0.07))
    turn(pbone(rig, "Spine"), UP, 18)
    turn(pbone(rig, "Spine1"), LEFT, 16)
    aim(pbone(rig, "RightArm"), (-0.2, -0.92, -0.15))
    aim(pbone(rig, "RightForeArm"), (0.4, -0.88, -0.25))
    point_prop(rig, "RightHand", (0.6, -0.7, -0.38), BLADE)
    aim(pbone(rig, "LeftArm"), (0.55, 0.45, -0.7))
    E.legs(rig, (0.09, -0.55, -0.83), (0.05, 0.08, -1.0), (-0.09, 0.42, -0.9), (-0.04, 0.5, -0.87))


def hit(rig):
    E.recoil(rig)
    turn(pbone(rig, "Spine1"), UP, -24)
    E.legs(rig, (0.09, -0.25, -0.97), (0.04, -0.08, -1.0), (-0.09, 0.32, -0.95), (-0.04, 0.42, -0.9))
    aim(pbone(rig, "RightForeArm"), (-0.45, -0.8, 0.2))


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
    point_prop(rig, "RightHand", (-0.9, -0.4, 0.0), BLADE)


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": E.walk_clip(0.7),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, cut), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, hit), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, stagger), (1.0, E.grounded(face_down))]),
}


def build():
    body, rig, eyes = human({"gender": 1.0, "age": 0.5, "muscle": 0.75, "weight": 0.5, "height": 0.65})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    E.join(body, [*clothes(body, rig), hair(body, box), helmet(box), beard(box), sword(rig)])
    body.name = "TranKing"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, ()


if __name__ == "__main__":
    E.main(build)
