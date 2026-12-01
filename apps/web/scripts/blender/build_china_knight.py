"""
The knight: a Qin cavalryman, as the terracotta army's cavalry: a small round cap, short lamellar armour laced in red,
green trousers, a long bronze sword. The horse, its saddle cloth in the team's colour, the seat and every clip are the
Đại Việt cavalryman's.

Run: npm run china knight
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mathutils import Matrix  # noqa: E402

import heroic as E  # noqa: E402
from build_china_pawn import QIN_ARMOUR, human, scalp, scarf  # noqa: E402
from build_daiviet_king import sword  # noqa: E402
from build_daiviet_knight import CLIPS, FEET, LEGS, add_saddle_bone, armour, mane, saddle, sit  # noqa: E402
from build_daiviet_pawn import belt  # noqa: E402
from heroic import H, UP, pbone  # noqa: E402


def cap(box):
    """The cavalryman's small round cap, flat on top."""
    shape = E.Shape()
    top = box["top"]
    shape.cone((0, box["mid"], top - 0.035), (0, box["mid"], top + 0.03), box["half"] + 0.012, box["half"] - 0.01,
               E.BLACK_LACQUER, 14)
    return shape.build("Cap", H("Head"))


def make_rider(seat):
    """The rider, dressed and seated, with his hips at `seat`. Returns (body, rig)."""
    body, rig, eyes = human({"gender": 1.0, "age": 0.45, "muscle": 0.75, "weight": 0.45, "height": 0.55})
    E.reset(rig)
    box = E.head_box(body, eyes)
    sash = belt(body, rig)
    sash.vertex_groups.clear()  # seated, a belt that followed the thighs would fold into the lap
    E.rigid(sash, H("Hips"))
    legs = E.shell(body, "Trousers", lambda c, n, b: b in LEGS, 0.01, lambda c: E.MALACHITE)
    boots = E.shell(body, "Boots", lambda c, n, b: b in FEET, 0.013, lambda c: E.BLACK)
    sleeves = E.shell(body, "Sleeves", lambda c, n, b: b in ("LeftForeArm", "RightForeArm"), 0.012,
                      lambda c: E.MALACHITE)
    E.join(body, [armour(body, rig, *QIN_ARMOUR), scarf(rig), legs, boots, sleeves, sash, scalp(body, box), cap(box)])
    sit(rig)
    E.make_rest(body, rig)
    E.reset(rig)
    blade = sword(rig, blade=E.BRONZE, fittings=E.JADE, length=0.56)  # the longest that stays under the cap
    top = max(v.co.z for v in body.data.vertices)
    assert max(v.co.z for v in blade.data.vertices) <= top, "the sword reaches over the cap"
    E.join(body, [blade])
    move = Matrix.Translation(seat - pbone(rig, "Hips").head)
    body.data.transform(move)
    rig.data.transform(move)
    E.update()
    return body, rig


def build():
    horse_body, rig = E.make_quadruped(E.HORSE, colour=E.ROBE)
    E.reset(rig)
    E.stand(rig)  # standing square on its hooves is its rest pose
    E.make_rest(horse_body, rig)
    E.reset(rig)
    add_saddle_bone(rig)
    trappings = [*mane(rig, ears=E.ROBE), *saddle(rig)]
    seat = rig.data.bones["Saddle"].head_local + UP * 0.1
    rider_body, rider_rig = make_rider(seat)
    E.mount(rig, rider_rig, "Saddle")  # one armature: the rider's bones join the horse's
    E.join(horse_body, [*trappings, rider_body])
    horse_body.name = "QinCavalryman"
    return horse_body, rig, CLIPS, [*E.QUADRUPED_BONES, "Saddle", *E.HUMAN_ANIMATED], ()


if __name__ == "__main__":
    E.main(build)
