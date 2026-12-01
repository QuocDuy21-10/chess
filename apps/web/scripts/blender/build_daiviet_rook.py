"""
The rook: a Trần war elephant with one soldier in a red-lacquered howdah, a spear in his hand. No mahout (spec,
decision 4). The cloth under the howdah and down the flanks wears the team's colour. It walks on four slow beats,
rears its forelegs and lashes its trunk to attack, and sinks onto its belly when it falls.

Run: npm run daiviet rook
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import heroic as E  # noqa: E402
from build_daiviet_pawn import belt, head_wrap, trousers, tunic  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402

ELEPHANT = {
    "length": 0.9, "leg": 0.78, "front_leg": 0.82, "chest": 0.6, "neck": 0.22, "head": 0.32, "tail": 0.45,
    "snout": (0.75, 0.09, 0.035),
    "trunk": {"Spine1": (0.34, 0.38), "Spine2": (0.38, 0.4), "Spine3": (0.4, 0.34), "Neck": (0.3, 0.27),
              "Head": (0.27, 0.17)},  # absolute radii: a barrel body, a big head
    # _limbs multiplies these by chest / 0.36 (1.67 here): columns about 0.2 m thick
    "limbs": {"FrontUpper": (0.088, 0.062), "FrontLower": (0.067, 0.064), "BackUpper": (0.098, 0.062),
              "BackLower": (0.067, 0.064)},
    "tail_hair": (0.02, 0.011, 0.016),
}
SEAT_Y, SEAT_Z = 0.15, 1.63  # where the rider's hips go, above the howdah's floor
FLOOR = 1.33  # the howdah's floor, on its cushion
EAR_OUT = math.radians(48)  # how far the ears stand out from the sides of the head
SPEAR_AXIS = Vector((0, -1, 1)).normalized()  # the spear at rest: slanted forward at 45 degrees


def bone(rig, name):
    return rig.pose.bones[name]


# ---------------------------------------------------------------- the elephant's head and back


def head_parts(rig):
    """Ears, tusks and eyes, rigid to the head."""
    shape = E.Shape()
    outline = [(0.0, 0.17), (0.14, 0.23), (0.3, 0.17), (0.36, 0.0), (0.29, -0.15), (0.17, -0.22), (0.07, -0.16),
               (0.0, -0.05)]  # (back from the hinge, up)
    lift = rig.data.bones["Head"].head_local.z
    for s in (-1, 1):
        hinge = Vector((s * 0.24, -0.64, lift + 0.04))
        back = Vector((s * math.sin(EAR_OUT), math.cos(EAR_OUT), 0))
        points = [hinge + back * u * 1.15 + UP * v * 1.15 for u, v in outline]
        if s < 0:
            points.reverse()
        shape.slab(points, Vector((s * back.y, -s * back.x, 0)), 0.022, E.GREY)  # facing out and forward
        a, b, c = (Vector((s * x, y, lift + z)) for x, y, z in ((0.095, -0.8, -0.1), (0.17, -1.14, -0.32),
                                                               (0.15, -1.24, -0.06)))
        tusk = [a.lerp(b, t).lerp(b.lerp(c, t), t) for t in (k / 6 for k in range(7))]  # one smooth upward curve
        for k, (p, q) in enumerate(zip(tusk, tusk[1:])):
            r0, r1 = 0.042 - k * 0.0063, 0.042 - (k + 1) * 0.0063
            shape.cone(p, q, r0, r1, E.IVORY, 8, smooth=True)
            shape.ball(p, (r0,) * 3, E.IVORY, 8, 5)
        shape.ball((s * 0.205, -0.76, lift + 0.065), (0.022, 0.026, 0.024), E.BLACK, 8, 5)
    return shape.build("EarsTusks", "Head")


def add_howdah_bone(rig):
    E.activate(rig, "EDIT")
    bones = rig.data.edit_bones
    howdah = bones.new("Howdah")
    howdah.head, howdah.tail = (0, 0.0, FLOOR - 0.05), (0, 0.0, FLOOR + 0.15)
    howdah.parent = bones["Spine2"]
    E.activate(rig, "OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"


def cloth(body, axis):
    """The team's cloth lying over the back (round the barrel's axis at height `axis`) and hanging down both flanks,
    with a gold hem."""
    surface = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    angles = [math.radians(d) for d in range(-90, 91, 15)]
    rows = []
    for i in range(7):
        y = -0.36 + i * 0.12
        arc = []
        for a in angles:
            out = Vector((math.sin(a), 0, math.cos(a)))
            hit = surface.ray_cast(Vector((0, y, axis)) + out * 2, -out)[0]
            arc.append(hit + out * 0.03)
        low = axis - 0.26  # the sides hang straight down from where the flank is widest
        rows.append([Vector((arc[0].x - 0.01, y, low)), *arc, Vector((arc[-1].x + 0.01, y, low))])
    shape, hem = E.Shape(), E.Shape()
    for near, far in zip(rows, rows[1:]):
        for j in range(len(near) - 1):
            quad = [near[j], far[j], far[j + 1], near[j + 1]]
            middle = sum(quad, Vector()) / 4
            if (quad[1] - quad[0]).cross(quad[3] - quad[0]).dot(Vector((middle.x, 0, middle.z - axis))) < 0:
                quad.reverse()
            shape.poly(quad, E.TEAM)
    for edge in ([row[0] for row in rows], [row[-1] for row in rows], rows[0], rows[-1]):
        hem.tube(edge, 0.018, E.GOLD, 6)
    return [shape.build("Cloth", "Spine2"), hem.build("ClothHem", "Spine2")]


def howdah():
    """A box seat of red-lacquered wood with a gold rim, on a black cushion, and the rider's bench inside it."""
    shape = E.Shape()
    w, d, h = 0.25, 0.3, 0.28
    shape.box((0, 0, FLOOR - 0.035), (2 * w + 0.07, 2 * d + 0.07, 0.07), E.BLACK_LACQUER)  # the cushion
    shape.box((0, 0, FLOOR + 0.012), (2 * w, 2 * d, 0.025), E.LACQUER)
    for s in (-1, 1):
        shape.box((s * w, 0, FLOOR + h / 2), (0.035, 2 * d, h), E.LACQUER)
        shape.box((0, s * d, FLOOR + h / 2), (2 * w, 0.035, h), E.LACQUER)
    top = FLOOR + h
    corners = [Vector((-w, -d, top)), Vector((w, -d, top)), Vector((w, d, top)), Vector((-w, d, top))]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        shape.cone(a, b, 0.022, 0.022, E.GOLD, 6)
        shape.cone((a.x, a.y, FLOOR), a, 0.022, 0.022, E.GOLD, 6)
        shape.ball(a + UP * 0.025, (0.035, 0.035, 0.045), E.GOLD, 8, 5)
    shape.box((0, SEAT_Y + 0.04, (FLOOR + SEAT_Z - 0.1) / 2), (0.3, 0.22, SEAT_Z - 0.1 - FLOOR), E.WOOD)
    return shape.build("Howdah", "Howdah")


# ---------------------------------------------------------------- the rider


def sit(rig):
    """Seated: thighs forward, shins down, the spear held slanting forward in the right hand."""
    E.legs(rig, (0.14, -0.96, 0.24), (0.06, 0.4, -0.91), (-0.14, -0.96, 0.24), (-0.06, 0.4, -0.91))  # knees up
    aim(pbone(rig, "LeftArm"), (0.25, -0.35, -0.9))
    aim(pbone(rig, "LeftForeArm"), (0.05, -1.0, -0.15))
    aim(pbone(rig, "RightArm"), (-0.3, -0.25, -0.92))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.95, 0.15))
    E.curl_fingers(rig, "Left", angles=(30, 40, 30))
    E.curl_fingers(rig, "Right")


def spear(rig):
    """A short spear (1.4 m) with a red tassel, through the right fist, slanting forward."""
    grip = E.grip_point(rig, "Right")
    along = SPEAR_AXIS
    butt, tip = grip - along * 0.6, grip + along * 0.8
    shape = E.Shape()
    shape.cone(butt, tip - along * 0.2, 0.017, 0.014, E.WOOD)
    shape.ball(tip - along * 0.23, (0.035, 0.035, 0.045), E.LACQUER)
    shape.cone(tip - along * 0.2, tip, 0.05, 0.004, E.BRONZE, 6, squash=0.25)
    return shape.build("Spear", H("RightHand"))


def make_rider():
    """The pawn's soldier, seated, with his hips over the bench. Returns (body, rig)."""
    body, rig = E.make_human({"gender": 1.0, "age": 0.45, "muscle": 0.7, "weight": 0.4, "height": 0.5})
    eyes = E.finish_body(body)
    E.reset(rig)
    box = E.head_box(body, eyes)
    sash = belt(body, rig)
    sash.vertex_groups.clear()  # seated, a belt that followed the thighs would fold into the lap
    E.rigid(sash, H("Hips"))
    E.join(body, [tunic(body, rig), trousers(body, rig), sash, *head_wrap(body, box)])
    sit(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    E.join(body, [spear(rig)])
    hips = pbone(rig, "Hips").head
    move = Matrix.Translation(Vector((0, SEAT_Y, SEAT_Z)) - hips)
    body.data.transform(move)
    rig.data.transform(move)
    E.update()
    return body, rig


# ---------------------------------------------------------------- the elephant's poses


def paw(rig, leg, dy=0.0, lift=0.0):
    """Sets a foot `dy` ahead of or behind where it stands, `lift` above the floor. An elephant's knees all bend
    forward."""
    foot = rig.data.bones[leg + "Foot"]
    top = bone(rig, leg + "Upper").head
    target = (top.x, foot.head_local.y + dy, foot.head_local.z + lift)
    E.reach(rig, leg, target, foot.tail_local - foot.head_local, knee_back=False)


def feet(rig, **moved):
    """All four feet where they stand, except those given as leg=(dy, lift)."""
    for leg in E.LEG_ENDS:
        paw(rig, leg, *moved.get(leg, (0.0, 0.0)))


def snout(rig, *bends, side=0.0):
    """Bends each trunk bone up by its degrees (negative: down and back), and swings the whole trunk sideways."""
    if side:
        turn(bone(rig, "Snout1"), (0, 1, 0), side)
    for name, degrees in zip(E.SNOUT, bends):
        turn(bone(rig, name), LEFT, -degrees)


def rider_breathes(rig, lift=0.0):
    turn(pbone(rig, "Spine1"), LEFT, -2.0)
    shift(pbone(rig, "Hips"), (0, 0, lift))


def idle_breath(rig):
    turn(bone(rig, "Head"), UP, 3)
    snout(rig, 6, 6, 6, side=4)
    turn(bone(rig, "Tail1"), (0, 1, 0), 14)
    turn(bone(rig, "Tail2"), (0, 1, 0), 12)
    feet(rig)
    rider_breathes(rig, 0.005)


ORDER = {"BackLeft": 0.0, "FrontLeft": 0.25, "BackRight": 0.5, "FrontRight": 0.75}
STEP, LIFT = 0.3, 0.1


def walking(t):
    def pose(rig):
        bob = 0.01 * math.cos(t * 4 * math.pi)
        shift(bone(rig, "Root"), (0, 0, -0.022 + bob))  # a touch low, so a straight leg still reaches the floor
        sway = math.sin(t * 2 * math.pi)
        turn(bone(rig, "Head"), UP, 3 * sway)
        snout(rig, 4 + 5 * sway, 6 * sway, 6 * sway, side=8 * sway)
        turn(bone(rig, "Tail1"), (0, 1, 0), 10 * sway)
        for leg, offset in ORDER.items():
            p = (t - offset) % 1.0
            if p < 0.75:  # on the floor, sliding back under the body
                paw(rig, leg, dy=STEP * (p / 0.75 - 0.5))
            else:  # lifted and carried forward
                q = (p - 0.75) / 0.25
                paw(rig, leg, dy=STEP * (0.5 - q), lift=LIFT * math.sin(math.pi * q))
        shift(pbone(rig, "Hips"), (0, 0, 0.015 * abs(sway)))
    return pose


def windup(rig):
    turn(bone(rig, "Spine1"), LEFT, -10)
    snout(rig, 35, 35, 35)
    feet(rig, FrontLeft=(-0.08, 0.3), FrontRight=(0.0, 0.22))
    turn(pbone(rig, "Spine1"), UP, -20)
    turn(pbone(rig, "Spine"), LEFT, -8)
    aim(pbone(rig, "RightArm"), (-0.6, 0.55, -0.55))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.5, 0.85))
    point_prop(rig, "RightHand", (0.0, -1.0, 0.25), SPEAR_AXIS)


def strike(rig):
    turn(bone(rig, "Head"), LEFT, 6)
    snout(rig, 45, 5, -5)
    feet(rig, FrontLeft=(-0.1, 0.0), FrontRight=(-0.04, 0.0))
    turn(pbone(rig, "Spine1"), UP, 14)
    turn(pbone(rig, "Spine"), LEFT, 18)
    aim(pbone(rig, "RightArm"), (-0.25, -0.9, -0.3))
    aim(pbone(rig, "RightForeArm"), (-0.05, -1.0, -0.1))
    point_prop(rig, "RightHand", (0.05, -1.0, -0.35), SPEAR_AXIS)


def recoil(rig):
    shift(bone(rig, "Root"), (0, 0.1, -0.015))
    turn(bone(rig, "Head"), UP, 15)
    snout(rig, 8, 8, 8, side=28)
    feet(rig, BackLeft=(0.16, 0.0), FrontRight=(0.1, 0.06))
    turn(pbone(rig, "Spine"), LEFT, -16)
    turn(pbone(rig, "Head"), LEFT, -8)


def fold_forelegs(rig):
    for side in ("Left", "Right"):
        aim(bone(rig, f"Front{side}Upper"), (0, -0.6, -0.8))
        aim(bone(rig, f"Front{side}Lower"), (0, 0.98, -0.2))
        aim(bone(rig, f"Front{side}Foot"), (0, 0.95, -0.3))


def kneeling(rig):
    """Down on its fore knees, the hind legs still standing."""
    shift(bone(rig, "Root"), (0, 0, -0.1))
    turn(bone(rig, "Spine1"), LEFT, 15)
    snout(rig, 10, 15, 20)
    fold_forelegs(rig)
    for side in ("Left", "Right"):
        paw(rig, "Back" + side)
    turn(pbone(rig, "Spine"), LEFT, 6)


def sunk(rig):
    """Flat on its belly, the legs along the floor, head and trunk down, the rider slumped over the howdah's rim."""
    shift(bone(rig, "Root"), (0, 0, -0.42))
    turn(bone(rig, "Neck"), LEFT, 22)
    turn(bone(rig, "Head"), LEFT, 12)
    for side, s in (("Left", 1), ("Right", -1)):
        aim(bone(rig, f"Front{side}Upper"), (s * 0.55, -0.8, -0.2))
        aim(bone(rig, f"Front{side}Lower"), (s * 0.05, -1.0, -0.05))
        aim(bone(rig, f"Front{side}Foot"), (0, -1.0, -0.15))
        aim(bone(rig, f"Back{side}Upper"), (s * 0.75, -0.6, -0.25))
        aim(bone(rig, f"Back{side}Lower"), (s * 0.1, 1.0, -0.08))
        aim(bone(rig, f"Back{side}Foot"), (s * 0.05, 1.0, -0.1))
    aim(bone(rig, "Snout1"), (0.05, -0.75, -0.65))
    aim(bone(rig, "Snout2"), (0.25, -0.97, -0.05))
    aim(bone(rig, "Snout3"), (0.6, -0.8, 0.0))
    aim(bone(rig, "Tail1"), (0.3, 0.8, -0.5))
    turn(pbone(rig, "Spine"), LEFT, 24)
    turn(pbone(rig, "Spine1"), LEFT, 24)
    turn(pbone(rig, "Head"), LEFT, 26)
    aim(pbone(rig, "RightArm"), (-0.55, -0.6, -0.55))
    aim(pbone(rig, "RightForeArm"), (-0.35, -0.5, -0.8))
    aim(pbone(rig, "LeftArm"), (0.5, -0.65, -0.55))
    aim(pbone(rig, "LeftForeArm"), (0.2, -0.5, -0.85))
    point_prop(rig, "RightHand", (-0.5, -0.85, -0.1), SPEAR_AXIS)
    body = next(child for child in rig.children if child.type == "MESH")
    shift(bone(rig, "Root"), (0, 0, -E.lowest_now(body)))  # E.grounded would move the rider's hips, not the elephant


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": (1.2, [(i / 8, walking(i / 8)) for i in range(9)]),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, strike), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, recoil), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, kneeling), (1.0, sunk)]),
}


def hang_tail(rig):
    """The barrel swallows a tail that starts at the hips: this one starts on the rump and hangs."""
    E.place(rig, "Tail1", (0, 0.77, 0.93))
    aim(bone(rig, "Tail1"), (0, 0.45, -0.89))
    aim(bone(rig, "Tail2"), (0, 0.15, -1.0))


def build():
    body, rig = E.make_quadruped(ELEPHANT, pose=hang_tail, colour=E.GREY)
    up = Matrix.Translation((0, 0, -min(v.co.z for v in body.data.vertices)))  # standing on its soles
    body.data.transform(up)
    rig.data.transform(up)
    E.update()
    add_howdah_bone(rig)
    top = max(v.co.z for v in body.data.vertices if abs(v.co.y) < 0.3)  # the top of the back
    assert top < FLOOR - 0.02, f"the back ({top:.3f}) comes through the howdah's floor"
    axis = rig.data.bones["Spine2"].head_local.z
    parts = [head_parts(rig), *cloth(body, axis), howdah()]
    rider_body, rider_rig = make_rider()
    E.mount(rig, rider_rig, "Howdah")  # one armature: the soldier's bones join the elephant's
    E.join(body, [*parts, rider_body])
    body.name = "WarElephant"
    animated = [*E.QUADRUPED_BONES, *E.SNOUT, "Howdah", *E.HUMAN_ANIMATED]
    return body, rig, CLIPS, animated, ()


if __name__ == "__main__":
    E.main(build)
