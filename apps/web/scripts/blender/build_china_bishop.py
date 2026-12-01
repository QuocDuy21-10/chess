"""
The bishop: a Qin–Han strategist in the tall scholar's hat, a short beard, a pale inner robe to the ankles with a red
sash, carrying a roll of bamboo slips. His outer robe, from the waist down and in wide sleeves, wears the team's
colour. He moves like the Đại Việt Zen master: raises the slips as an octagon of light grows before him / staggers /
sits and slumps.

Run: npm run china bishop
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Quaternion, Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_china_pawn import feet, human, scalp  # noqa: E402
from build_daiviet_bishop import CLIPS, LEGS, SLEEVED, guard  # noqa: E402
from build_daiviet_king import beard  # noqa: E402
from heroic import H, UP, pbone  # noqa: E402


def tall_hat(box):
    """The scholar's hat (jinxian guan): a band round the head and a board rising from the crown, leaning back."""
    shape = E.Shape()
    shape.torus((0, box["mid"], box["eyes"].z + 0.07), box["half"] + 0.012, 0.011, E.BLACK_LACQUER, segments=18,
                sides=4)
    lean = Quaternion((1, 0, 0), math.radians(-20))  # the top goes back (+y)
    root = Vector((0, box["mid"] - 0.01, box["top"] - 0.005))
    shape.box(root + lean @ Vector((0, 0, 0.09)), (0.07, 0.16, 0.18), E.BLACK_LACQUER, rotation=lean.to_matrix())
    return shape.build("TallHat", H("Head"))


def clothes(body, rig):
    neck = pbone(rig, "Neck").head.z
    waist = pbone(rig, "Hips").head.z + 0.08
    knee = pbone(rig, "LeftLeg").head.z

    def keep(c, n, bone):
        return bone in SLEEVED or (bone in E.TORSO and waist - 0.12 < c.z < neck - 0.03)

    bodice = E.shell(body, "Bodice", keep, 0.014, lambda c: E.JADE)
    inner = E.drape(body, rig, "InnerRobe", waist, 0.1, lambda r, s: E.JADE, margin=0.02, flare=0.055, rings=14)
    outer = E.drape(body, rig, "OuterRobe", waist, knee - 0.22, lambda r, s: E.TEAM, margin=0.046, flare=0.065,
                    rings=14)
    sash = E.drape(body, rig, "Sash", waist + 0.025, waist - 0.035, lambda r, s: E.CINNABAR, margin=0.058, flare=0.0,
                   rings=4, leg=0.3)
    legs = E.shell(body, "Leggings", lambda c, n, bone: bone in LEGS, 0.008, lambda c: E.JADE)
    return [bodice, inner, outer, sash, legs, feet(body), wide_sleeve(rig, "Left"), wide_sleeve(rig, "Right")]


def wide_sleeve(rig, side):
    """The outer robe's sleeve, open, flaring from the elbow to past the wrist, its mouth edged in red."""
    pb = pbone(rig, side + "ForeArm")
    axis = (pb.tail - pb.head).normalized()
    across = axis.orthogonal().normalized()
    rings = []
    for t, radius, sag in ((0.0, 0.06, 0.0), (0.6, 0.085, 0.025), (1.08, 0.13, 0.065)):
        centre = pb.head.lerp(pb.tail, t) - UP * sag
        rings.append([centre + (across * math.cos(a) + axis.cross(across) * math.sin(a)) * radius
                      for a in [2 * math.pi * k / 12 for k in range(12)]])
    shape = E.Shape()
    for near, far in zip(rings, rings[1:]):
        for k in range(12):
            shape.poly([near[k], near[(k + 1) % 12], far[(k + 1) % 12], far[k]], E.TEAM)
    shape.torus(sum(rings[-1], Vector()) / 12, 0.13, 0.008, E.CINNABAR, axis=axis, segments=12, sides=4)
    return shape.build("Sleeve", H(side + "ForeArm"))


def slips(rig):
    """A roll of bamboo slips, tied twice, held upright in the right hand."""
    grip = E.grip_point(rig, "Right")
    shape = E.Shape()
    shape.cone(grip - UP * 0.08, grip + UP * 0.14, 0.035, 0.035, E.RATTAN, 12)
    for z in (-0.045, 0.1):
        shape.torus(grip + UP * z, 0.036, 0.006, E.BLACK, segments=14, sides=4)
    return shape.build("Slips", H("RightHand"))


def octagon(rig, centre):
    """An octagon of light, two rings joined by eight bars, on its own bone so the attack can grow it."""
    E.add_effect_bone(rig, H("Spine2"), centre, centre + UP * 0.1)
    corners = [Vector((math.cos(a), 0, math.sin(a))) for a in [math.pi / 8 + math.pi / 4 * k for k in range(9)]]
    shape = E.Shape()
    for r in (0.3, 0.22):
        shape.tube([centre + c * r for c in corners], 0.012, E.GOLD, 6)
    for c in corners[:8]:
        shape.cone(centre + c * 0.22, centre + c * 0.3, 0.01, 0.01, E.GOLD, 5)
    return shape.build("Octagon", E.EFFECT)


def build():
    body, rig, eyes = human({"gender": 1.0, "age": 0.6, "muscle": 0.45, "weight": 0.45, "height": 0.55})
    E.reset(rig)
    guard(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    box = E.head_box(body, eyes)
    front = min(v.co.y for v in body.data.vertices if v.co.z > pbone(rig, "Hips").head.z)
    light = octagon(rig, Vector((0, front - 0.22, pbone(rig, "Spine2").head.z + 0.12)))
    E.reset(rig)
    E.join(body, [*clothes(body, rig), scalp(body, box), tall_hat(box), beard(box), slips(rig), light])
    body.name = "QinStrategist"
    return body, rig, CLIPS, E.HUMAN_ANIMATED, (E.EFFECT,)


if __name__ == "__main__":
    E.main(build)
