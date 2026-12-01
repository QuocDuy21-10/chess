"""
The knight: a Trần cavalryman on a small horse, in a bronze helmet and scale armour, with a glaive (phác đao). The
saddle cloth and his belt wear the team's colour. He cuts as the horse lunges; the horse rears when hit and sinks to
its knees when it falls.

Run: npm run daiviet knight
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import heroic as E  # noqa: E402
from build_daiviet_king import hair, helmet  # noqa: E402
from build_daiviet_pawn import belt, human  # noqa: E402
from heroic import H, LEFT, UP, aim, pbone, point_prop, shift, turn  # noqa: E402

GLAIVE = Vector((-0.08, 0.72, 0.69)).normalized()  # at rest: upright but leaning back, no higher than the helmet
ROWS, GAP = 20, 0.22  # armour rows per metre, and the dark share of each that sets them apart
LEGS = ("Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg")
FEET = ("LeftFoot", "RightFoot", "LeftToeBase", "RightToeBase")


def bone(rig, name):
    return rig.pose.bones[name]


# ---------------------------------------------------------------- the horse's trappings


def mane(rig, ears=E.HIDE):
    neck, head = rig.data.bones["Neck"], rig.data.bones["Head"]
    shape = E.Shape()
    along = neck.tail_local - neck.head_local
    over = Vector((0, along.z, -along.y)).normalized()  # square to the neck, up and back
    if over.z < 0:
        over.negate()
    for i in range(9):
        t = 0.08 + i * 0.108
        at = neck.head_local + along * t + over * (0.125 - 0.062 * t)
        shape.cone(at - over * 0.02, at + over * (0.075 - 0.02 * t) + Vector((0, 0.045, 0)), 0.038, 0.006, E.BLACK, 6,
                   squash=0.45)
    skull = E.Shape()
    brow, nose = head.head_local, head.tail_local
    face = (nose - brow).normalized()
    up = Vector((0, face.z, -face.y)).normalized()
    if up.z < 0:
        up.negate()
    for s in (-1, 1):
        ear = brow + up * 0.07 + Vector((s * 0.052, 0, 0))
        skull.cone(ear, ear + up * 0.12 - face * 0.02 + Vector((s * 0.025, 0, 0)), 0.028, 0.003, ears, 6, squash=0.6)
        skull.ball(brow + face * 0.1 + up * 0.035 + Vector((s * 0.073, 0, 0)), (0.014, 0.018, 0.018), E.BLACK, 8, 5)
        skull.ball(nose + Vector((s * 0.025, 0, 0)) + up * 0.012, (0.012, 0.014, 0.014), E.BLACK, 6, 4)
    for t, r in ((0.2, 0.09), (0.72, 0.062)):  # a lacquered headstall
        skull.torus(brow.lerp(nose, t), r, 0.011, E.LACQUER, axis=face, segments=16, sides=4)
    return [shape.build("Mane", "Neck"), skull.build("HorseHead", "Head")]


def saddle(rig):
    """The team's cloth over the back and down both flanks, a red-lacquered saddle on it."""
    spine = rig.data.bones["Spine2"]
    a, b = spine.head_local, spine.tail_local
    cloth = E.Shape()
    rows = []
    for i in range(5):
        y = a.y + 0.07 - i * (a.y - b.y + 0.16) / 4
        z = a.z + (b.z - a.z) * i / 4
        rows.append([Vector((math.sin(d) * 0.195, y, z + math.cos(d) * 0.195))
                     for d in [math.radians(v) for v in range(-120, 121, 20)]])
    for i in range(4):
        for j in range(12):
            quad = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
            middle = sum(quad, Vector()) / 4
            if (quad[1] - quad[0]).cross(quad[3] - quad[0]).dot(Vector((middle.x, 0, middle.z - a.z))) < 0:
                quad.reverse()
            cloth.poly(quad, E.TEAM)
    for j in (0, 12):
        cloth.tube([row[j] for row in rows], 0.014, E.GOLD, 5)
    seat = E.Shape()
    mid = (a + b) / 2
    top = mid.z + 0.2
    seat.ball((0, mid.y, top), (0.13, 0.17, 0.045), E.LACQUER, 14, 8)
    for s in (-1, 1):  # the pommel and the cantle
        seat.ball((0, mid.y + s * 0.15, top + 0.035), (0.09, 0.03, 0.055), E.LACQUER, 10, 6)
    return [cloth.build("SaddleCloth", "Spine2"), seat.build("Saddle", "Saddle")]


def add_saddle_bone(rig):
    spine = rig.data.bones["Spine2"]
    mid = (spine.head_local + spine.tail_local) / 2
    E.activate(rig, "EDIT")
    bones = rig.data.edit_bones
    seat = bones.new("Saddle")
    seat.head, seat.tail = mid + UP * 0.2, mid + UP * 0.4
    seat.parent = bones["Spine2"]
    E.activate(rig, "OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"


# ---------------------------------------------------------------- the rider


def sit(rig):
    """Astride: thighs forward and round the horse, shins down its flanks, the glaive in the right hand."""
    E.legs(rig, (0.42, -0.75, -0.52), (0.02, 0.18, -0.98), (-0.42, -0.75, -0.52), (-0.02, 0.18, -0.98))
    aim(pbone(rig, "LeftArm"), (0.2, -0.45, -0.87))
    aim(pbone(rig, "LeftForeArm"), (-0.3, -0.95, -0.1))
    aim(pbone(rig, "RightArm"), (-0.5, -0.2, -0.84))
    aim(pbone(rig, "RightForeArm"), (-0.15, -0.95, -0.05))
    E.curl_fingers(rig, "Left")
    E.curl_fingers(rig, "Right")


def glaive(rig):
    """A glaive: a 1.5 m shaft with a broad curved blade and a red tassel under it."""
    grip = E.grip_point(rig, "Right")
    butt, neck = grip - GLAIVE * 0.98, grip + GLAIVE * 0.47
    edge = Vector((0, -GLAIVE.z, GLAIVE.y)).normalized()  # square to the shaft, forward and up
    shape = E.Shape()
    shape.cone(butt, neck, 0.019, 0.017, E.WOOD)
    shape.cone(butt, butt + GLAIVE * 0.06, 0.024, 0.024, E.BRONZE)
    shape.ball(neck - GLAIVE * 0.03, (0.042, 0.042, 0.05), E.LACQUER)
    outline = [(0.0, -0.02), (0.0, 0.025), (0.12, 0.06), (0.24, 0.095), (0.33, 0.1), (0.4, 0.055), (0.31, 0.02),
               (0.2, -0.012), (0.1, -0.025)]  # (along the shaft, toward the edge)
    shape.slab([neck + GLAIVE * u + edge * v + Vector((0.007, 0, 0)) for u, v in outline], (1, 0, 0), 0.014, E.LINEN)
    return shape.build("Glaive", H("RightHand"))


def armour(body, rig, plate=E.BRONZE, lacing=E.BLACK_LACQUER):
    """Scale armour over the torso and upper arms: rows of `plate` with `lacing` between them."""
    hips = pbone(rig, "Hips").head.z
    neck = pbone(rig, "Neck").head.z

    def keep(c, n, bone_name):
        return bone_name in ("LeftArm", "RightArm") or (bone_name in E.TORSO and hips - 0.08 < c.z < neck - 0.02)

    shell = E.shell(body, "Armour", keep, 0.018)
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    for k in range(int(hips * ROWS) - 1, int(neck * ROWS) + 2):  # cut along the rows, so their edges come out straight
        for z in (k / ROWS, (k + GAP) / ROWS):
            bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, z), plane_no=UP)
    bm.to_mesh(shell.data)
    bm.free()
    swatches = [lacing if p.center.z * ROWS % 1 < GAP else plate for p in shell.data.polygons]
    E.set_uvs(shell, lambda p: swatches[p.index])
    return shell


def make_rider(seat):
    """The rider, dressed and seated, with his hips at `seat`. Returns (body, rig)."""
    body, rig, eyes = human({"gender": 1.0, "age": 0.5, "muscle": 0.75, "weight": 0.45, "height": 0.55})
    E.reset(rig)
    box = E.head_box(body, eyes)
    sash = belt(body, rig)
    sash.vertex_groups.clear()  # seated, a belt that followed the thighs would fold into the lap
    E.rigid(sash, H("Hips"))
    legs = E.shell(body, "Trousers", lambda c, n, b: b in LEGS, 0.01, lambda c: E.BLACK_LACQUER)
    boots = E.shell(body, "Boots", lambda c, n, b: b in FEET, 0.013, lambda c: E.BLACK_LACQUER)
    E.join(body, [armour(body, rig), legs, boots, sash, hair(body, box), helmet(box, trim=E.BRONZE, crest=False)])
    sit(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    blade = glaive(rig)
    top = max(v.co.z for v in body.data.vertices)
    assert max(v.co.z for v in blade.data.vertices) <= top, "the glaive reaches over the helmet"
    E.join(body, [blade])
    move = Matrix.Translation(seat - pbone(rig, "Hips").head)
    body.data.transform(move)
    rig.data.transform(move)
    E.update()
    return body, rig


# ---------------------------------------------------------------- clips


def idle_breath(rig):
    E.stand(rig)
    E.horse(rig, neck=(0.12, -0.62, 0.78), head=(0.1, -0.65, -0.76), tail=((0.28, 0.7, -0.66), (0.5, 0.2, -0.85)))
    for leg in E.LEG_ENDS:
        E.hoof(rig, leg, dy=0.03 if leg.startswith("Back") else -0.01)
    turn(pbone(rig, "Spine1"), LEFT, -2.5)


def trotting(t):
    def pose(rig):
        E.trot(rig, t)
        shift(pbone(rig, "Hips"), (0, 0, 0.03 * abs(math.sin(t * 2 * math.pi))))
        turn(pbone(rig, "Spine"), LEFT, 5)
    return pose


def windup(rig):
    E.stand(rig, drop=0.04)
    turn(pbone(rig, "Spine1"), UP, -20)
    turn(pbone(rig, "Spine"), LEFT, -8)
    aim(pbone(rig, "RightArm"), (-0.75, 0.2, 0.4))
    aim(pbone(rig, "RightForeArm"), (-0.05, 0.0, 1.0))
    point_prop(rig, "RightHand", (-0.1, 0.85, 0.5), GLAIVE)
    aim(pbone(rig, "LeftArm"), (0.45, -0.7, -0.55))


def cut(rig):
    E.trot(rig, 0.25)
    shift(bone(rig, "Root"), (0, -0.08, 0))
    turn(pbone(rig, "Spine1"), UP, 18)
    turn(pbone(rig, "Spine"), LEFT, 18)
    aim(pbone(rig, "RightArm"), (-0.45, -0.85, -0.25))
    aim(pbone(rig, "RightForeArm"), (-0.1, -0.95, -0.3))
    point_prop(rig, "RightHand", (0.15, -0.9, -0.4), GLAIVE)
    aim(pbone(rig, "LeftArm"), (0.5, 0.3, -0.8))


def rear(rig):
    E.horse_rear(rig)
    turn(pbone(rig, "Spine"), LEFT, -9)
    aim(pbone(rig, "RightArm"), (-0.75, 0.15, -0.4))


def buckle(rig):
    E.horse_buckle(rig)
    turn(pbone(rig, "Spine"), LEFT, 14)


def down(rig):
    """The horse on its knees, the rider slumped forward along its neck."""
    E.horse(rig, drop=0.14, pitch=-9, neck=(0.1, -0.95, -0.05), head=(0.1, -0.62, -0.78),
            tail=((0, 0.95, -0.3), (0.3, 0.9, -0.25)))
    for side in ("Left", "Right"):
        aim(bone(rig, f"Front{side}Upper"), (0, -0.55, -0.83))
        aim(bone(rig, f"Front{side}Lower"), (0, 0.96, -0.28))
        aim(bone(rig, f"Front{side}Foot"), (0, 0.95, -0.3))
        E.hoof(rig, "Back" + side, dy=-0.14)
    aim(pbone(rig, "LeftLeg"), (0.15, 0.85, -0.5))  # his knees give too, so his feet stay out of the floor
    aim(pbone(rig, "RightLeg"), (-0.15, 0.85, -0.5))
    turn(pbone(rig, "Spine"), LEFT, 30)
    turn(pbone(rig, "Spine1"), LEFT, 26)
    turn(pbone(rig, "Head"), LEFT, 18)
    aim(pbone(rig, "RightArm"), (-0.7, -0.35, -0.62))
    aim(pbone(rig, "RightForeArm"), (-0.35, -0.5, -0.8))
    aim(pbone(rig, "LeftArm"), (0.45, -0.7, -0.55))
    aim(pbone(rig, "LeftForeArm"), (-0.2, -0.75, -0.63))
    point_prop(rig, "RightHand", (-0.25, -0.95, -0.1), GLAIVE)


CLIPS = {
    "idle": (2.0, [(0.0, E.REST), (0.5, idle_breath), (1.0, E.REST)]),
    "walk": (1.0, [(i / 8, trotting(i / 8)) for i in range(9)]),
    "attack": (0.7, [(0.0, E.REST), (0.35, windup), (0.6, cut), (1.0, E.REST)]),
    "hit": (0.5, [(0.0, E.REST), (0.3, rear), (1.0, E.REST)]),
    "die": (1.0, [(0.0, E.REST), (0.4, buckle), (1.0, down)]),
}


def build():
    horse_body, rig = E.make_quadruped(E.HORSE, colour=E.HIDE)
    E.reset(rig)
    E.stand(rig)  # standing square on its hooves is its rest pose
    E.make_rest(horse_body, rig)
    E.reset(rig)
    add_saddle_bone(rig)
    trappings = [*mane(rig), *saddle(rig)]
    seat = rig.data.bones["Saddle"].head_local + UP * 0.1
    rider_body, rider_rig = make_rider(seat)
    E.mount(rig, rider_rig, "Saddle")  # one armature: the rider's bones join the horse's
    E.join(horse_body, [*trappings, rider_body])
    horse_body.name = "Cavalryman"
    animated = [*E.QUADRUPED_BONES, "Saddle", *E.HUMAN_ANIMATED]
    return horse_body, rig, CLIPS, animated, ()


if __name__ == "__main__":
    E.main(build)
