"""Cast for What If the Earth Stopped Spinning. Original designs in the house 'ricks' style."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from engine.rig import Character, Look  # noqa: E402

YOU = Character("you", Look(coat="#ff7a2f", coat_dark="#d65a17", sleeve="#ff7a2f", boots="#2b2b33", hair="tuft",
                            belt="#2b2b33", style="ricks"), seed=0.5)
PED1 = Character("ped1", Look(coat="#3c6fd1", coat_dark="#2a51a3", sleeve="#3c6fd1", boots="#26262c", hat="flatcap",
                              hat_color="#555a66", style="ricks"), seed=1.4)
PED2 = Character("ped2", Look(coat="#2fae6a", coat_dark="#228050", outfit="vest", vest="#f2efe6",
                              sleeve="#2fae6a", boots="#3a2a20", hair="curl", style="ricks", height=0.94), seed=2.7)

# ---------------------------------------------------------------- vetted pose library (IK targets, rig units)
REST = dict(ba=-9, bb=7, fa=9, fb=7)
HOLD_MUG = dict(hand_f_at=(70, 250), ba=-9, bb=7)        # mug held at chest height
SIP = dict(hand_f_at=(45, 330), ba=-9, bb=7)             # mug at the mouth
HANDS_UP = dict(hand_f_at=(150, 420), hand_b_at=(-150, 420))
FLAIL = dict(hand_f_at=(170, 470), hand_b_at=(-170, 470), foot_f_at=(70, 30), foot_b_at=(-60, 70))
THINK = dict(hand_f_at="chin", ba=-9, bb=7)
SHRUG = dict(hand_f_at=(130, 260), hand_b_at=(-130, 260))
POINT = dict(hand_f_at=(250, 300), ba=-9, bb=7)
