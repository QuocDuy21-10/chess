"""
The king: a Qin–Han emperor in the black robe with red trim, the mianguan (a flat board with twelve strings of white
beads before and behind), a long bronze sword and a jade pendant at his hip. His cloak wears the team's colour. He
moves like the Đại Việt king: draws back the sword and cuts down / steps back / falls on his face.

Run: npm run china king
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_china_pawn import feet, human  # noqa: E402
from build_daiviet_king import CLIPS, LEGS, SLEEVED, beard, guard, hair, sword  # noqa: E402
from build_egypt_queen import shawl  # noqa: E402
from heroic import H, UP, pbone  # noqa: E402

BOARD = (0.2, 0.36, 0.02)  # the mianguan's board: wide, deep (front to back), thick
STRINGS = 12


def mianguan(body, box):
    """A black cap, on it the flat board, a little lower in front, and from its front and back edges twelve strings of
    jade-white beads."""
    eyes, top, mid = box["eyes"], box["top"], box["mid"]

    def scalp(c, n, bone):
        return c.z > top - 0.3 and (c.z > eyes.z + 0.055 or (c.y > eyes.y + 0.08 and c.z > eyes.z + 0.02))

    cap = E.shell(body, "Cap", scalp, 0.016, lambda c: E.BLACK_LACQUER)
    tilt = Quaternion((1, 0, 0), math.radians(7))  # the front (-y) dips
    centre = Vector((0, mid, top + 0.055))
    shape = E.Shape()
    shape.cone((0, mid, top - 0.01), centre, 0.065, 0.055, E.BLACK_LACQUER, 14)
    shape.box(centre, BOARD, E.BLACK_LACQUER, rotation=tilt.to_matrix())
    for edge in (-1, 1):
        for k in range(STRINGS):
            x = (k / (STRINGS - 1) - 0.5) * (BOARD[0] - 0.016)
            start = centre + tilt @ Vector((x, edge * (BOARD[1] / 2 - 0.008), -BOARD[2] / 2))
            end = start - UP * 0.1
            shape.cone(start, end, 0.0025, 0.0025, E.JADE, 4)
            shape.ball(end, (0.0075, 0.0075, 0.0075), E.JADE, 6, 4)
    return [cap, shape.build("Mianguan", H("Head"))]


def clothes(body, rig):
    neck = pbone(rig, "Neck").head.z
    chest = pbone(rig, "Spine2").head.z
    waist = pbone(rig, "Hips").head.z + 0.08
    shoulder = pbone(rig, "LeftArm").head

    def keep(c, n, bone):
        return bone in SLEEVED or (bone in E.TORSO and waist - 0.12 < c.z < neck - 0.03)

    bodice = E.shell(body, "Bodice", keep, 0.014, lambda c: E.BLACK_LACQUER)
    rings = 14
    robe = E.drape(body, rig, "Robe", waist, 0.1, lambda r, s: E.CINNABAR if r == rings - 2 else E.BLACK_LACQUER,
                   margin=0.03, flare=0.06, rings=rings)
    belt = E.drape(body, rig, "Belt", waist + 0.025, waist - 0.035, lambda r, s: E.CINNABAR, margin=0.044, flare=0.0,
                   rings=4, leg=0.3)
    torso = E.torso_surface(body)
    collar = [E.ribbon(body, "Collar", torso,
                       [(s * shoulder.x * 0.55, shoulder.z + 0.04), (s * 0.02, chest + 0.01), (-s * 0.11, waist - 0.01)],
                       0.04, 0.026 + 0.005 * (s > 0), lambda i, j: E.CINNABAR, across=2, bones=E.TORSO) for s in (-1, 1)]
    foot = pbone(rig, "LeftFoot").head.z
    cloak = shawl(body, rig, width=(0.215, 0.09), lift=(0.035, 0.12), low=foot + 0.22)
    for extra in cloak[1:]:  # the shawl's two front ends: a cloak has none
        bpy.data.objects.remove(extra, do_unlink=True)
    legs = E.shell(body, "Trousers", lambda c, n, bone: bone in LEGS, 0.008, lambda c: E.BLACK_LACQUER)
    return [bodice, robe, legs, feet(body), belt, *collar, cloak[0], pendant(robe, waist)]


def pendant(robe, waist):
    """A jade ring (bi) on a short red cord at the left hip."""
    z = waist - 0.17
    front = min(v.co.y for v in robe.data.vertices if 0.05 < v.co.x < 0.15 and abs(v.co.z - z) < 0.06)
    at = Vector((0.1, front - 0.022, z))
    shape = E.Shape()
    shape.cone((0.1, front - 0.03, waist - 0.02), at + UP * 0.03, 0.005, 0.005, E.CINNABAR, 5)
    shape.torus(at, 0.027, 0.012, E.JADE, axis=(0, 1, 0), segments=16, sides=6)
    return shape.build("Pendant", H("Hips"))


def build():
    body, rig, eyes = human({"gender": 1.0, "age": 0.5, "muscle": 0.75, "weight": 0.5, "height": 0.65})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    E.join(body, [*clothes(body, rig), hair(body, box), *mianguan(body, box), beard(box),
                  sword(rig, blade=E.BRONZE, fittings=E.JADE, length=0.9)])
    body.name = "QinHanEmperor"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, ()


if __name__ == "__main__":
    E.main(build)
