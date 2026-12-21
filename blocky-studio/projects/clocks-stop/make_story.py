"""Writes story.json for 'Clocks Stop When You Lie' (9:16, for YouTube Shorts).
usage: python projects/clocks-stop/make_story.py   (run from the studio folder)"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helpers as H
from helpers import A, HELD, cam, med, close, wide, track, IMPACT, RUMBLE, props, crowd, FOG, LATE_POST, KITCHEN_DRESS, STREET_DRESS, PLAZA_DRESS, CASSEROLE, BLUE_SKY, stall, banner, barrel

W, fr, shots = H.W, H.fr, H.shots

# ---------------------------------------------------------------- looks
FROZEN_POST = {**LATE_POST, "exposure": 0.86, "grade": {"saturation": 0.22, "contrast": 1.05, "lift": [0, 0.01, 0.03], "gain": [0.9, 0.98, 1.14], "gamma": 1, "vignette": 0}}
THAW_POST = {**LATE_POST, "exposure": 0.84, "grade": {"saturation": 0.55, "contrast": 1.02, "lift": [0, 0, 0.015], "gain": [0.96, 0.99, 1.06], "gamma": 1, "vignette": 0}}
FROZEN = {**FOG, "fog": {"color": "#c8d4e8", "density": 0.0034}, "post": FROZEN_POST}
THAW = {**FOG, "post": THAW_POST}
FAIR_L = {**FOG, "lights": {"hemi": {"sky": "#ffe8d0", "ground": "#9a846c", "intensity": 1.0}, "key": {"color": "#ffe2b8", "intensity": 3.0, "from": [0.5, 0.55, 0.65], "shadow": True}}}
ROOM_L = {"lights": {"hemi": {"sky": "#e8d8c4", "ground": "#6a5a4a", "intensity": 1.5}, "key": {"color": "#fff0d8", "intensity": 2.2, "from": [0.4, 0.6, 0.8], "shadow": True}}}
FIELD = {"houses": {"z": -120, "count": 14, "lit": 0.1, "wall": "#d8c8b0", "roof": "#8a3a30", "height": 9}, "ground": {"dark": "#4a5a36", "light": "#8fa06a"}}
ROOM = {"chairs": [], "table": None, "wall": "#8f8a96", "wallDark": "#6e6878", "mortar": "#4c4856", "tile": "#7a7484", "tileDark": "#5e5868",
        "floor": "#8a6a48", "floorDark": "#6a4e34", "ceiling": "#5a5260", "stone": "#6e6878", "stoneDark": "#4c4856",
        "window": {"z": -5.5, "width": 6, "y0": 5.0, "y1": 10.5, "glow": 1.0, "sky": "#dfeaf8"}}
SH = {"focus": [3, 0, -20], "extent": 60}
H.SCENES.update({
    "town":    dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow=SH),
    "fair":    dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FAIR_L, shadow=SH),
    "frozen":  dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FROZEN, shadow=SH),
    "thaw":    dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=THAW, shadow=SH),
    "kitchen": H.SCENES["kitchen"],
    "plaza":   H.SCENES["plaza"],
    "bridge":  dict(set="nightField", setParams=FIELD, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -20], "extent": 40}),
    "bridgeF": dict(set="nightField", setParams=FIELD, look="DAY_SUN", lookOverrides=FROZEN, shadow={"focus": [0, 0, -20], "extent": 40}),
    "room":    dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides={**ROOM_L, "post": FROZEN_POST}, shadow={"focus": [0, 3, -5], "extent": 26}),
    "ledge":   dict(set="nightField", setParams={**FIELD, "houses": {**FIELD["houses"], "z": -300}}, look="DAY_SUN", lookOverrides=FROZEN, shadow={"focus": [0, 0, -2], "extent": 20}),
    "ledgeT":  dict(set="nightField", setParams={**FIELD, "houses": {**FIELD["houses"], "z": -300}}, look="DAY_SUN", lookOverrides=THAW, shadow={"focus": [0, 0, -2], "extent": 20}),
})

# ---------------------------------------------------------------- props
def hand(c, ang, length, w, color="#1c1a20", dz=0.25):
    a = math.radians(ang)
    return dict(shape="box", pos=[c[0] + math.sin(a) * length / 2, c[1] + math.cos(a) * length / 2, c[2] + dz], size=[w, length, 0.22], color=color, rotZ=-ang)
def face(c, r, hrs=10, mins=40, glow=0.25, ring="#2a2420"):
    """a clock face looking along +Z, centre c, radius r, showing hrs:mins"""
    it = [dict(shape="cyl", pos=[c[0], c[1], c[2] - 0.12], size=[r * 1.12, 0.3], color=ring, rotX=90), dict(shape="cyl", pos=list(c), size=[r, 0.3], color="#f4efe2", rotX=90, glow=glow)]
    for k in range(12):
        a = math.radians(k * 30); it.append(dict(shape="box", pos=[c[0] + math.sin(a) * r * 0.84, c[1] + math.cos(a) * r * 0.84, c[2] + 0.18], size=[r * 0.06, r * 0.16, 0.1], color="#2a2420", rotZ=-k * 30))
    return it + [hand(c, (hrs % 12) * 30 + mins * 0.5, r * 0.55, r * 0.1), hand(c, mins * 6, r * 0.82, r * 0.07), dict(shape="cyl", pos=[c[0], c[1], c[2] + 0.4], size=[r * 0.08, 0.2], color="#1c1a20", rotX=90)]
TC = [4, 33, -54.4]          # the tower's clock centre
def TOWER(mins=40, figure=None):
    it = [dict(shape="box", pos=[4, 17, -61], size=[11, 34, 11], color="#8a7c6c"), dict(shape="box", pos=[4, 1.2, -61], size=[12.4, 2.4, 12.4], color="#6a5e52"),
          dict(shape="box", pos=[4, 33, -61], size=[12.4, 10, 12.4], color="#7a6c5e"), dict(shape="box", pos=[4, 38.6, -61], size=[13.4, 1.2, 13.4], color="#5a4e44"),
          dict(shape="cyl", pos=[4, 44.5, -61], size=[0.2, 11, 9.4], color="#3a4a6a"), dict(shape="cyl", pos=[4, 51, -61], size=[0.12, 3], color="#d8b040"),
          dict(shape="box", pos=[4, 27.6, -53.8], size=[10, 0.6, 2.4], color="#5a4e44"),            # the ledge under the clock
          dict(shape="box", pos=[4, 4.2, -55.3], size=[3.4, 6.2, 0.3], color="#4a3222"), dict(shape="box", pos=[4, 15, -55.4], size=[2.4, 4, 0.2], color="#2a2a36"), dict(shape="box", pos=[4, 21, -55.4], size=[2.4, 4, 0.2], color="#2a2a36")]
    it += face(TC, 4.2, 10, mins, glow=0.35)
    if figure: it += FIGURE(*figure)
    return it
def FIGURE(x, y, z, arms_up=False):
    """a small stand-in for Tick on the tower ledge, seen from far away"""
    s = 0.55
    it = [dict(shape="box", pos=[x - 0.27 * s * 2, y + 1.0 * s * 2, z], size=[0.5 * s * 2, 2.0 * s * 2, 0.6 * s * 2], color="#2b3a67"), dict(shape="box", pos=[x + 0.27 * s * 2, y + 1.0 * s * 2, z], size=[0.5 * s * 2, 2.0 * s * 2, 0.6 * s * 2], color="#2b3a67"),
          dict(shape="box", pos=[x, y + 3.0 * s * 2, z], size=[1.1 * s * 2, 2.0 * s * 2, 0.7 * s * 2], color="#1f9e8a"), dict(shape="box", pos=[x, y + 4.6 * s * 2, z], size=[0.95 * s * 2, 1.0 * s * 2, 0.9 * s * 2], color="#e0ac80"),
          dict(shape="box", pos=[x, y + 5.2 * s * 2, z], size=[1.0 * s * 2, 0.35 * s * 2, 0.95 * s * 2], color="#3a2418")]
    for sx in (-1, 1):
        if arms_up: it.append(dict(shape="box", pos=[x + sx * 0.85 * s * 2, y + 4.7 * s * 2, z], size=[0.45 * s * 2, 1.9 * s * 2, 0.6 * s * 2], color="#1f9e8a", rotZ=-sx * 20))
        else: it.append(dict(shape="box", pos=[x + sx * 0.8 * s * 2, y + 3.0 * s * 2, z], size=[0.45 * s * 2, 1.9 * s * 2, 0.6 * s * 2], color="#1f9e8a"))
    return it
def POST_CLOCK(x, z, mins=40): return [dict(shape="cyl", pos=[x, 3.6, z], size=[0.22, 7.2], color="#2a3a34"), dict(shape="box", pos=[x, 7.9, z], size=[2.4, 2.4, 0.7], color="#2a3a34")] + face([x, 7.9, z + 0.38], 0.95, 4, mins, glow=0.2)
BSPOTS = ((-3, 9, -20), (-1.8, 10.4, -21), (6, 9.6, -26), (7.2, 11, -27), (1, 12, -34), (9, 10, -18), (-5, 11.5, -30), (3.5, 13, -22))
BCOLS = ("#e8423a", "#f2c230", "#3a8ad8", "#e86aa8", "#5ac85a", "#f08a24", "#8a5ad8", "#e8423a")
BALLOONS = lambda y=0: [dict(shape="cyl", pos=[x, yy + y, z], size=[0.75, 1.3, 0.75], color=c, glow=0.1) for (x, yy, z), c in zip(BSPOTS, BCOLS)] + \
                       [dict(shape="cyl", pos=[x, yy + y - 1.9, z], size=[0.03, 2.6], color="#f4f2ee") for x, yy, z in BSPOTS]
BIRDS = lambda dy=0, dx=0: [it for x, y, z in ((-4, 18, -30), (-2, 19.5, -32), (0.5, 18.4, -29), (8, 21, -36), (10, 20, -35), (12.4, 21.6, -37)) for it in
                            (dict(shape="box", pos=[x + dx, y + dy, z], size=[0.9, 0.18, 0.35], color="#1c1a22", rotZ=18), dict(shape="box", pos=[x + dx + 0.75, y + dy, z], size=[0.9, 0.18, 0.35], color="#1c1a22", rotZ=-18))]
CORNDOG = stall(-4, -16, "#e8b83a", 8) + [dict(shape="cyl", pos=[-4 + dx, 3.6, -15], size=[0.32, 1.2], color="#c8782a") for dx in (-0.8, 0, 0.8)]
FAIR_DRESS = STREET_DRESS + CORNDOG + banner(11.5, -40, "#2f8f83") + banner(-8.8, -48, "#c8382c")
def BRIDGE(fixed=False):
    wood, rope = ("#c8a070", "#e8d8b0") if fixed else ("#6a5038", "#8a7a5a")
    it = [dict(shape="box", pos=[0, 0.02, -20], size=[200, 0.04, 13], color="#2a4a3a")]
    it += [dict(shape="box", pos=[0, 0.25, z], size=[200, 0.5, 1.2], color="#5a5048") for z in (-13.4, -26.6)]
    for k in range(17):
        z = -12.4 - k * 0.96
        if not fixed and k in (6, 7, 9): continue
        tilt = 0 if fixed else (8 if k == 8 else 22 if k == 10 else (k * 7) % 5 - 2)
        it.append(dict(shape="box", pos=[0, 0.62 - (0.25 if (not fixed and k == 10) else 0), z], size=[4.2, 0.2, 0.8], color=wood, rotX=tilt, rotZ=(0 if fixed else (k * 13) % 7 - 3)))
    for sx in (-2.2, 2.2):
        for z in (-12, -20, -28):
            it.append(dict(shape="cyl", pos=[sx, 1.6, z], size=[0.18, 3.2], color=wood))
        it.append(dict(shape="box", pos=[sx, 2.9 - (0 if fixed or sx > 0 else 0.9), -20], size=[0.12, 0.12, 16], color=rope, rotX=(0 if fixed or sx > 0 else 6)))
    if not fixed: it += [dict(shape="box", pos=[2.6, 1.3, -11], size=[1.6, 1.0, 0.12], color="#e8e0c8", rotZ=-8), dict(shape="cyl", pos=[2.6, 0.5, -11], size=[0.08, 1.0], color="#4a3a2a")]
    return it
ROOM_DRESS = [dict(shape="cyl", pos=[0, 6.2, -10.85], size=[5.2, 0.3], color="#e2dac6", rotX=90, glow=0.25)] + \
             [hand([0, 6.2, -10.85], 300, 4.4, 0.5, "#2a2430", 0.3), hand([0, 6.2, -10.85], 40, 3.0, 0.6, "#2a2430", 0.3)] + \
             [dict(shape="cyl", pos=[x, y, z], size=[r, 0.6], color=c, rotX=90) for x, y, z, r, c in ((-9, 3.2, -9.2, 2.6, "#b08a3a"), (-6.2, 5.8, -9.6, 1.6, "#8a6a2a"), (-10.8, 7.4, -9.8, 1.9, "#c89a44"), (9.6, 2.6, -9.4, 2.2, "#8a6a2a"))] + \
             [dict(shape="cyl", pos=[x, y, -8.8], size=[r * 0.25, 0.8], color="#3a2a1a", rotX=90) for x, y, r in ((-9, 3.2, 2.6), (-6.2, 5.8, 1.6), (-10.8, 7.4, 1.9), (9.6, 2.6, 2.2))] + \
             [dict(shape="cyl", pos=[8, 6.6, -4], size=[0.9, 3.2, 2.6], color="#a8783a"), dict(shape="box", pos=[8, 9.4, -4], size=[4, 0.4, 0.4], color="#4a3222"), dict(shape="cyl", pos=[8, 4.8, -4], size=[0.35, 0.5], color="#6a4a22")]
KITCHEN_X = KITCHEN_DRESS + face([-7, 10.1, -10.75], 1.2, 7, 42, glow=0.3) + \
            [dict(shape="box", pos=[-1.5, 1.6, -9.6], size=[4, 3.2, 2.4], color="#c8a878"), dict(shape="box", pos=[-1.5, 3.95, -9.6], size=[2.8, 1.5, 1.8], color="#e4e4ea"),
             dict(shape="box", pos=[-1.9, 3.95, -8.68], size=[1.7, 1.1, 0.06], color="#2a2e36"), dict(shape="box", pos=[-0.45, 4.25, -8.68], size=[0.55, 0.3, 0.06], color="#5aff8a", glow=1.4)]
DESKS = [it for x, z in ((-5, -6), (0, -6), (5, -6), (-5, -11), (0, -11), (5, -11)) for it in
         (dict(shape="box", pos=[x, 1.5, z], size=[3.2, 0.25, 2.0], color="#c8a070"), dict(shape="box", pos=[x - 1.4, 0.7, z], size=[0.25, 1.4, 1.8], color="#7a5632"), dict(shape="box", pos=[x + 1.4, 0.7, z], size=[0.25, 1.4, 1.8], color="#7a5632"),
          dict(shape="cyl", pos=[x + 0.8, 2.1, z + 0.4], size=[0.45, 0.25], color="#f4efe2", rotX=70), dict(shape="cyl", pos=[x + 0.8, 2.1, z + 0.32], size=[0.5, 0.2], color="#c8382c", rotX=70))]
LEDGE_DRESS = face([0, 7.5, -4.2], 7.5, 10, 40, glow=0.4) + [dict(shape="box", pos=[0, 0.4, 0], size=[16, 0.8, 4], color="#5a4e44"), dict(shape="box", pos=[0, -6, 0], size=[16, 12, 30], color="#7a6c5e"),
              dict(shape="box", pos=[-8.5, 7, -2], size=[1, 16, 6], color="#7a6c5e"), dict(shape="box", pos=[8.5, 7, -2], size=[1, 16, 6], color="#7a6c5e")]
H.DRESS.update({"town": STREET_DRESS + TOWER(), "fair": FAIR_DRESS + TOWER() + BALLOONS() + BIRDS(), "frozen": FAIR_DRESS + TOWER() + BALLOONS() + BIRDS(),
                "thaw": FAIR_DRESS + TOWER(52) + BALLOONS(7) + BIRDS(9, 14), "kitchen": KITCHEN_X, "plaza": PLAZA_DRESS, "bridge": BRIDGE(), "bridgeF": BRIDGE(),
                "room": ROOM_DRESS, "ledge": LEDGE_DRESS, "ledgeT": LEDGE_DRESS})

# ---------------------------------------------------------------- crowds
def FAIRC(seed=1, frozen=False, mood="cheer", walk=0.4, facing=0, cheer=0.15):
    w = dict(mood=mood, walk=0 if frozen else walk, walkDir=0, bothWays=True)
    c = 0 if frozen else cheer
    return [crowd([-8, -50, 12, -14], 34, "water", facing, c, seed, **w), crowd([-8, -50, 12, -14], 26, "fire", facing, c, seed + 7, **w),
            crowd([7, -13, 13, -5], 5, "fire", -40 if facing == 0 else facing, c, seed + 5, mood=mood)]
TOWNC = lambda seed=1, mood="calm": FAIRC(seed, mood=mood, walk=0.5, cheer=0)

# ---------------------------------------------------------------- shots
S, at = H.S, H.at
TICK = lambda g=-10: [{"type": "clock_tick", "at": 0, "dur": "shot", "gain": g}]
SPECIAL = {}
def X(*a, tick=None, extra=(), **k):
    """a shot, with the clock ticking under it (tick = gain) and extra recorded sounds"""
    S(*a, **k)
    s = shots[-1]; sf = list(s.get("sfx", []))
    if tick is not None: sf += TICK(tick)
    sf += list(extra)
    if sf: s["sfx"] = sf
def lw(i, cue): return fr(i) - fr(cue)     # local frame of word i in a shot starting on word cue

# ===== A. the world (0-51)
X("town", at(0), "town", [A("max", 2, -18, 10, "happyArcs"), A("lia", -2, -20, -10, "dotSmile")], wide(3, -40, side=4, dist=44, h=7, ty=14, push=0.18), crowds=TOWNC(1), tick=-8, sound="whoosh")
X("maxlie", at(3), "town", [A("max", 0, -8, 15, "smug", faces=[(10, "hollowShock")], talk=[3, 9])], cam([0.8, 5.6, -8.6], [3.2, 5.0, 4.5], push=0.12, shake=IMPACT(lw(10, 3))),
  vfx=[props(*POST_CLOCK(1.8, -9.4))], crowds=TOWNC(2), tick=-8, extra=[{"type": "pop_b", "word": 10}])
X("watches", at(11), "town", [A("lia", 0, -8, -12, "neutralTalk", faces=[(15, "smug")], clips=[("presentPlate", 12)], look=[0.03, 0.04])], med(0, -8, ty=4.2, h=4.8, dist=11, push=0.2), crowds=TOWNC(3), tick=-10)
X("kclocks", at(17), "kitchen", [A("tick", -4, -4, 20, "happyArcs", faces=[(21, "smug")], look=[-0.04, -0.02])], cam([-4, 4.6, -6], [2.5, 5.4, 4.5], push=0.15), tick=-8)
X("teeth", at(24), "kitchen", [A("tick", -3, -4, 15, "smug", faces=[(31, "nervous")])], close(-3, -4, push=0.04), tick=-8)
X("micro", at(34), "kitchen", [A("tick", 2.6, -6.5, -40, "blank", look=[-0.05, 0], talk=False)], cam([-1.1, 4.1, -8.6], [1.2, 4.6, -2.0], push=0.12, shake=IMPACT(lw(35, 34))), sound="hit",
  extra=[{"type": "click", "word": 35}])
X("recess", at(38), "plaza", [A("lia", -2.2, -2, 35, "smug", clips=[("reachForward", 40)], talk=False), A("max", 2.2, -2.5, -35, "nervous", faces=[(42, "worried")], look=[-0.05, 0.02], talk=False)],
  cam([0, 4.1, -2], [1.0, 4.6, 9.5], push=0.15), vfx=[props(*POST_CLOCK(5.2, -5))], crowds=[crowd([-12, -24, 12, -12], 14, "water", 0, 0.2, 4, mood="cheer")], tick=-10)
X("desks", at(45), "plaza", [A("teacher", 0, -1.5, 0, "angryTalk", clips=[("pointUp", 47)]), A("max", -5, -9, 0, "worried", talk=False, look=[0, -0.03]), A("lia", 5, -9, 0, "blank", talk=False, look=[0, -0.03])],
  cam([0, 4.5, -5], [2.5, 7.4, 9], push=0.2), vfx=[props(*DESKS)], tick=-6)
X("rule", at(52), "town", [A("tick", 0, -6, 10, "angryTalk", clips=[("handUpQuick", 54)])], med(0, -6, ty=4.1, h=4.7, dist=12, whip=-8, push=0.2), crowds=TOWNC(5), sound="whoosh", tick=-10)
X("tower", at(57), "town", [], cam([4, 26, -55], [2, 2.5, -27], push=0.18), crowds=TOWNC(6), sound="hit", tick=-3)
X("years", at(64), "town", [A("grandpa", -3, -20, 15, "dotSmile", talk=False), A("tick", 0.5, -21, -10, "happyArcs", talk=False, look=[0, -0.05])], wide(2, -40, side=-6, dist=50, h=5, ty=16, push=0.12), crowds=TOWNC(7), tick=-6)
X("notonce", at(73), "town", [], cam(TC, [TC[0] + 1.5, TC[1] - 2, TC[2] + 16], push=0.15), tick=0)

# ===== B. the weird part (75-100)
X("weird", at(75), "plaza", [A("tick", 0, 0, 10, "smug", clips=[("shrugOut", 76)])], med(0, 0, whip=9, push=0.22), sound="whoosh", tick=-12)
X("fine", at(80), "bridge", [A("mayor", -5.5, -4, 50, "bigHappy", clips=[("presentPlate", 82)]), A("aunt", -8.5, -6, 40, "happyArcs", talk=False)],
  cam([-3, 3.4, -14], [6.5, 6.2, 9], push=0.15), tick=-10)
X("louder", at(89), "town", [], cam(TC, [TC[0] - 2, TC[1] - 4, TC[2] + 22], push=0.3, shake=IMPACT(lw(91, 89))), sound="hit", tick=2)
X("says", at(95), "town", [A("aunt", -2, -8, 20, "bigHappy"), A("teacher", 2, -8.5, -20, "happyArcs", faces=[(96, "bigHappy")], talk=[95, 97])], cam([0, 4.3, -8], [1.5, 4.8, 4.5], push=0.15), crowds=TOWNC(8), tick=-10)
X("nobody", at(98), "bridge", [A("aunt", -4.6, -9.5, 160, "worried", talk=False), A("max", 4.4, -9.2, 200, "nervous", talk=False)], cam([0, 1.0, -19], [0.5, 7.5, 1.5], push=0.12), tick=-10)
X("andme", at(101), "town", [A("tick", 0, -6, 8, "blank", faces=[(102, "neutralTalk")])], close(0, -6, whip=8), crowds=TOWNC(9), sound="whoosh", tick=-12)
X("worst", at(103), "town", [A("tick", 0, -6, 8, "deadpan", faces=[(106, "smug")])], med(0, -6, side=-3, push=0.2), crowds=TOWNC(9), tick=-12)
X("cant", at(109), "town", [A("tick", 0, -6, 8, "nervous", faces=[(114, "deadpan")], clips=[("shrugOut", 112)])], med(0, -6, push=0.22), crowds=TOWNC(10), tick=-12)

# ===== C. Aunt May, Tick, Grandpa (118-171)
X("soup", at(118), "kitchen", [A("tick", -4.2, -6, 20, "smug", faces=[(124, "bigHappy")]), A("aunt", 0.2, -2.2, 216, "bigHappy", clips=[HELD("presentPlate")], talk=False)],
  cam([-2.0, 4.3, -4.2], [-1.2, 5.4, 9.5], push=0.1), vfx=[props(*CASSEROLE(-1.4, 2.9, -3.4)), H.STEAM((-1.4, 3.8, -3.4), 5, 1.2, "#ffffff", 0.3)], tick=-10)
X("died", at(127), "kitchen", [A("tick", -4.2, -6, 20, "bigHappy", faces=[(133, "hollowShock")], talk=False), A("aunt", 0.2, -2.2, 216, "bigHappy", faces=[(133, "angryFrown")], clips=[HELD("presentPlate")], talk=False)],
  cam([-7, 7.6, -10.5], [-3.5, 6.2, -1.5], push=0.2, shake=IMPACT(lw(133, 127))), sound="hit", tick=-6)
X("calling", at(134), "plaza", [A("max", 2.5, -2, -25, "laugh", clips=[("handUpQuick", 139)], talk=False), A("lia", 5.5, -3.5, -30, "laugh", talk=False), A("tick", -2.5, -1.5, 25, "deadpan", talk=False)],
  cam([0, 4.1, -2], [-1.5, 4.6, 10], push=0.15), extra=[{"type": "pop_c", "word": 140}])
X("school", at(141), "plaza", [A("tick", 0, 0, 0, "deadpan", faces=[(144, "worried")])], wide(0, -4, side=3, dist=17, h=6.5, ty=4, push=0.22),
  crowds=[crowd([-12, -16, 12, -5], 30, "fire", 0, 0.5, 11, mood="cheer"), crowd([-12, -16, 12, -5], 20, "water", 0, 0.5, 12, mood="cheer")], extra=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -8}])
X("never", at(146), "kitchen", [A("grandpa", -4, -6, 15, "dotSmile", faces=[(148, "happyArcs")], talk=False)], close(-4, -6, push=0.04), tick=-10)
X("watch", at(149), "kitchen", [A("grandpa", -4, -6, 60, "dotSmile", clips=[("presentPlate", 151)], talk=False, look=[0.03, 0.04]), A("tick", 1.6, -6.4, -60, "bigHappy", talk=False, look=[-0.05, 0.03])],
  cam([-1.2, 4.2, -6.2], [-0.6, 4.9, 7.0], push=0.12), tick=-2)
X("taps", at(159), "kitchen", [A("grandpa", -4, -6, 60, "happyArcs", clips=[("handUpQuick", 160)], talk=False), A("tick", 1.6, -6.4, -60, "neutralTalk", talk=False, look=[-0.05, 0])],
  cam([-1.2, 4.2, -6.2], [-2.6, 4.9, 6.5], push=0.12), tick=-8)
X("truth", at(167), "kitchen", [A("grandpa", -4, -6, 15, "dotSmile", talk=True)], close(-4, -6, side=-1.2, push=0.04), tick=-6)

# ===== D. the fair and the lie (172-204)
X("fair", at(172), "fair", [], wide(3, -30, side=8, dist=46, h=9, ty=8, push=0.2, whip=-10), crowds=FAIRC(13), sound="whoosh", tick=-14, extra=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -4}])
X("square", at(177), "fair", [A("tick", 1.2, -8, None, "bigHappy", clips=[("walk", -1000)], to=[1.2, -14], talk=False), A("grandpa", -1.5, -8.6, None, "happyArcs", clips=[("walk", -1000)], to=[-1.5, -14.6], talk=False)],
  track([0, 4.4, -8], [2.2, 5.2, 5], [0, 0, -6]), crowds=FAIRC(14), extra=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -6}], tick=-14)
X("mayor", at(190), "fair", [A("mayor", 4, -46, 0, "bigHappy", clips=[("wave", 194)])], cam([4, 5.2, -46], [3, 9.0, -29], push=0.25), crowds=[crowd([-8, -44, 0.5, -34], 16, "water", 150, 0.3, 15, mood="cheer"), crowd([7.5, -44, 13, -34], 12, "fire", 210, 0.3, 16, mood="cheer")],
  extra=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -8}], tick=-12)
X("safe", at(198), "fair", [A("mayor", 4, -46, 0, "smug", faces=[(202, "bigHappy")], talk=True)], close(4, -46, push=0.04), tick=-8,
  extra=[{"type": "riser_fear", "at": lw(205, 198), "lead": 2.0, "gain": -4}])

# ===== E. time stops (205-229)
X("stopped", at(205), "frozen", [], cam(TC, [TC[0] + 3, TC[1] - 6, TC[2] + 20], push=0.12, shake=IMPACT(lw(207, 205))), sound="hit", extra=[{"type": "transition", "word": 207}])
X("notjust", at(209), "frozen", [A("mayor", 4, -46, 0, "bigHappy", blink=False, talk=False)], wide(3, -30, side=-7, dist=40, h=6, ty=9, push=0.1), crowds=FAIRC(13, frozen=True))
X("everything", at(213), "frozen", [A("max", -2.5, -13, 20, "laugh", blink=False, talk=False)], cam([-3.4, 4.2, -15], [0.5, 4.4, -4], push=0.1), crowds=FAIRC(16, frozen=True))
X("birds", at(214), "frozen", [], cam([4, 19.5, -33], [1.0, 6.0, -6], push=0.15), crowds=FAIRC(17, frozen=True))
X("balloons", at(219), "frozen", [], cam([1, 10.5, -22], [5.5, 6.5, -6], push=0.18), crowds=FAIRC(18, frozen=True))
X("midsmile", at(222), "frozen", [A("mayor", 4, -46, 0, "bigHappy", blink=False, talk=False)], close(4, -46, side=-1.4, push=0.03))
X("exceptme", at(226), "frozen", [A("tick", 1, -12, 0, "worried", faces=[(228, "nervous")], look=[0.05, 0]), A("grandpa", -2.4, -13.5, 30, "happyArcs", blink=False, talk=False)],
  med(0, -12.5, push=0.2), crowds=FAIRC(13, frozen=True), extra=[{"type": "riser", "at": 0, "lead": 0.2, "gain": -8}])

# ===== F. the tower (230-266)
X("run", at(230), "frozen", [A("tick", 1.5, -16, None, "scream", clips=[("runLeaning", -1000)], to=[2.5, -48], talk=False)], track([2, 4.6, -16], [6, 6.0, -2], [0.5, 1.4, -30]),
  crowds=[crowd([-8, -54, -2, -14], 20, "water", 60, 0, 21, mood="cheer", walk=0), crowd([7, -54, 13, -14], 20, "fire", -60, 0, 22, mood="cheer", walk=0)], extra=[{"type": "whoosh_air", "at": 4}])
X("hands", at(239), "room", [A("tick", -1.6, -7.5, 200, "grittedAngry", clips=[("castUpBoth", 240)], talk=False)], cam([-0.5, 4.8, -8], [3.8, 4.6, 3.5], push=0.15))
X("heavy", at(244), "room", [A("tick", -1.6, -7.5, 30, "deadpan")], close(-1.6, -7.5, push=0.03))
X("gears", at(246), "room", [A("tick", -5.6, -5, -60, "grittedAngry", clips=[("castForward", 247)], talk=False)], cam([-7.5, 4.0, -8], [-0.5, 4.4, 1.8], push=0.15), extra=[{"type": "click", "word": 248}])
X("stuck", at(250), "room", [A("tick", -5.6, -5, 20, "blank")], close(-5.6, -5, push=0.03))
X("bell", at(251), "room", [A("tick", 5.4, -2.5, 60, "angryTalk", faces=[(253, "grittedAngry")], clips=[("handUpQuick", 253)], talk=False)], cam([7, 4.6, -3.5], [1.6, 4.9, 7], push=0.15),
  extra=[{"type": "pop_soft", "word": 253, "gain": -6}])
X("nothing", at(255), "room", [A("tick", 5.4, -2.5, 30, "deadpan")], close(5.4, -2.5, side=-1.6, push=0.03))
X("lookdown", at(256), "ledge", [A("tick", 0, 0, 0, "worried", faces=[(262, "hollowShock")], look=[0, 0.05], talk=False)], cam([0, 5.0, 0], [1.5, 2.6, 7.5], push=0.12), sound="whoosh")
X("understood", at(263), "bridgeF", [], cam([0, 0.3, -19.5], [2, 17, 0], push=0.2), sound="hit", extra=[{"type": "riser_fear", "at": 0, "gain": -10}])

# ===== G. the reframe (267-309)
X("mayorslie", at(267), "frozen", [A("mayor", 4, -46, 0, "bigHappy", blink=False, talk=False)], cam([4, 4.8, -46], [8.5, 3.0, -38], push=0.1))
X("townslie", at(275), "frozen", [A("aunt", -2, -24, 10, "bigHappy", blink=False, talk=False), A("teacher", 2.5, -25, -10, "happyArcs", blink=False, talk=False)],
  wide(1, -28, side=-5, dist=26, h=7, ty=5, push=0.15), crowds=FAIRC(23, frozen=True))
X("notfine", at(285), "bridgeF", [], cam([0, 0.4, -19], [-3.4, 2.6, -8.5], push=0.15))
X("neverwas", at(289), "bridgeF", [], cam([0, 0.5, -21], [-6.5, 1.4, -15], push=0.12))
X("onlyone", at(292), "ledge", [A("tick", 0, 0, 0, "worried", faces=[(299, "blank"), (303, "dotSmile")])], close(0, 0, push=0.05), extra=[{"type": "riser", "at": lw(305, 292), "lead": 1.84, "gain": -6}])
X("echo", at(305), "frozen", [A("grandpa", -2.4, -13.5, 30, "happyArcs", blink=False, talk=False)], close(-2.4, -13.5, push=0.03), crowds=FAIRC(13, frozen=True))

# ===== H. the yell (310-341)
X("leaned", at(310), "ledge", [A("tick", 0, 0.6, 0, "angryTalk", clips=[("reachForward", 312)], talk=False)], cam([0, 6.5, 0], [2.2, 1.0, 9], push=0.1), sound="whoosh")
X("broken", at(319), "ledge", [A("tick", 0, 0.6, 0, "angryTalk", clips=[("castUpBoth", 319)], faces=[(321, "scream")], talk=[319, 322])], cam([0, 5.0, 0.6], [0.8, 2.0, 7.6], push=0.06, shake=IMPACT(lw(321, 319))))
X("tick1", at(323), "frozen", [], cam(TC, [TC[0] + 1, TC[1] - 1, TC[2] + 15], push=0.1, shake=IMPACT(0)), sound="hit", extra=[{"type": "clock_tick", "at": 0, "dur": 0.45, "gain": 4}], dress=False,
  vfx=[props(*FAIR_DRESS, *TOWER(41), *BALLOONS(), *BIRDS())])
X("scared", at(324), "ledgeT", [A("tick", 0, 0.6, 0, "angryTalk", faces=[(328, "worried")], clips=[("shrugOut", 326)])], close(0, 0.6, side=-1.6, push=0.04))
X("tick2", at(331), "thaw", [], cam(TC, [TC[0] - 1.5, TC[1] - 1, TC[2] + 14], push=0.1, shake=IMPACT(0)), sound="hit", extra=[{"type": "clock_tick", "at": 0, "dur": 0.45, "gain": 4}], dress=False,
  vfx=[props(*FAIR_DRESS, *TOWER(42, figure=(4, 27.9, -53.4)), *BALLOONS(), *BIRDS())])
X("tick3", at(332), "thaw", [], cam([4, 22, -55], [5, 3.0, -10], push=0.12, shake=IMPACT(0)), sound="hit", extra=[{"type": "clock_tick", "at": 0, "dur": 0.45, "gain": 4}], dress=False,
  vfx=[props(*FAIR_DRESS, *TOWER(43, figure=(4, 27.9, -53.4, True)), *BALLOONS(), *BIRDS())], crowds=FAIRC(13, frozen=True))
X("hate", at(333), "ledgeT", [A("tick", 0, 0.6, 0, "grittedAngry", faces=[(336, "scream")], clips=[("castUpBoth", 333)], talk=True)], close(0, 0.6, push=0.05, shake=IMPACT(lw(337, 333))))
X("ticks", at(339), "thaw", [], cam(TC, [TC[0] + 2, TC[1] - 3, TC[2] + 18], push=0.25, shake=RUMBLE(0, 70)), dress=False,
  vfx=[props(*FAIR_DRESS, *TOWER(46), *BALLOONS(3), *BIRDS(3, 4))], extra=[{"type": "clock_tick", "at": 0, "dur": "shot", "gain": 4}, {"type": "riser_burst", "at": lw(342, 339), "lead": 2.31, "gain": -2}])

# ===== I. time comes back (342-374)
X("crash", at(342), "fair", [A("mayor", 4, -46, 0, "bigHappy")], wide(3, -30, side=7, dist=42, h=6, ty=9, push=0.25, shake=IMPACT(0)), crowds=FAIRC(24), sound="hit", dress=False,
  vfx=[props(*FAIR_DRESS, *TOWER(50), *BALLOONS(4), *BIRDS(5, 8))], extra=[{"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -4}], tick=-10)
X("float", at(345), "thaw", [], cam([4, 22, -33], [1, 7.0, -6], push=0.15, rise=4), crowds=FAIRC(25), lookOverrides=FAIR_L, extra=[{"type": "whoosh_air", "at": 6}], tick=-12)
X("smile", at(352), "fair", [A("mayor", 4, -46, 0, "bigHappy", faces=[(357, "worried"), (359, "blank")], talk=False)], close(4, -46, push=0.04), tick=-12)
X("silence", at(361), "fair", [A("tick", 1, -14, 180, "blank", talk=False)], cam([1, 1.0, -8], [1.5, 26, -50], push=0.1), dress=False,
  vfx=[props(*FAIR_DRESS, *TOWER(52), *BALLOONS(7), *BIRDS(9, 14))], crowds=FAIRC(26, mood="stunned", walk=0, facing=180, cheer=0))
X("clap", at(370), "fair", [A("grandpa", -2.4, -13.5, 10, "laugh", clips=[("castUpBoth", 373)], talk=False, look=[0, -0.05])], close(-2.4, -13.5, push=0.04), crowds=FAIRC(13, mood="stunned", walk=0, facing=180, cheer=0),
  extra=[{"type": "pop_soft_in", "word": 373}])

# ===== J. now (375-413)
X("fixed", at(375), "bridge", [A("lia", -0.8, -10.5, None, "bigHappy", clips=[("walk", -1000)], to=[-0.8, -27], talk=False), A("max", 0.9, -14, None, "happyArcs", clips=[("walk", -1000)], to=[0.9, -30], talk=False)],
  cam([0, 2.8, -18], [6, 5.2, 4], push=0.15), dress=False, vfx=[props(*BRIDGE(True))], lookOverrides=FAIR_L, sound="whoosh")
X("compliment", at(386), "plaza", [A("tick", 0, -2, 0, "bigHappy", faces=[(392, "laugh")]), A("max", -3.6, -3.5, 30, "happyArcs", talk=False), A("lia", 3.6, -3.5, -30, "bigHappy", clips=[("handUpQuick", 390)], talk=False)],
  cam([0, 4.1, -2.5], [0.8, 4.6, 10], push=0.18))
X("stillwatch", at(396), "kitchen", [A("grandpa", -4, -6, 60, "happyArcs", clips=[("presentPlate", 398)], talk=False), A("tick", 1.6, -6.4, -60, "smug", talk=False, look=[-0.05, 0.03])], cam([-1.2, 4.2, -6.2], [-0.6, 4.9, 7.0], push=0.12), tick=-6)
X("started", at(404), "kitchen", [A("tick", 0.5, -4, 0, "neutralTalk", faces=[(406, "hollowShock")])], close(0.5, -4, side=-1.6, push=0.04), sound="hit")
X("wearing", at(409), "kitchen", [A("grandpa", -4, -6, 15, "smug", faces=[(411, "laugh")], talk=False)], close(-4, -6, push=0.05), extra=[{"type": "bell_pop", "word": 413}])

# every face stays alive: a lone expression gets a second one half-way through (helper rule from the skill's example)
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    s["camera"]["fov"] = {47: 60, 40: 52}.get(s["camera"].get("fov", 47), s["camera"]["fov"])   # 9:16 frame: wider vertical angle, same width as 3:4
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if a.get("blink") is False: continue          # frozen people keep their face
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in H.PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": H.PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

story = {"audio": "audio/clocks-stop.wav", "width": 1080, "height": 1920, "names": ["Tick", "Grandpa", "Aunt", "May", "May's"], "sfx": ["Tick", "tick", "Tick,"], "endHoldFrames": 40, "shots": shots}
json.dump(story, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
