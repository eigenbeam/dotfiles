# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Score key-event load for editor stack x OS x keyboard.

Usage: uv run docs/keyboard-analysis/score.py [events.toml] [--samples N]

Reads estimates.toml (or a measured.toml with the same schema) and prints the
markdown tables used in docs/keyboard-analysis.md. The cost model is
deliberately simple and every constant is below, so a reader can disagree
with a number and rerun.
"""

import itertools
import random
import sys
import tomllib
from pathlib import Path

# Penalties, in units of one index-finger home-row tap.
SAME_HAND_FINGER_MOD = 0.6  # pinky/finger modifier with a key on the same hand
SAME_HAND_THUMB_MOD = 0.1  # thumb modifier with a key on the same hand
SAME_FINGER = 2.0  # one finger holds a modifier and presses the key
EXTRA_HELD = 0.4  # each held key beyond the first (C-S-v, layer+Shift)
DUAL_ROLE = 0.15  # tap-hold misfire/timing allowance per use
HRM_HOLD = 0.3  # home-row mod hold: timing, plus slowing the roll
TIER_FACTOR = 3.0  # sensitivity: each rate scaled by 1/3, 1 or 3

SHIFTED = {
    "!": "1",
    "@": "2",
    "#": "3",
    "$": "4",
    "%": "5",
    "^": "6",
    "&": "7",
    "*": "8",
    "(": "9",
    ")": "0",
    "_": "-",
    "+": "=",
    "{": "[",
    "}": "]",
    "|": "\\",
    ":": ";",
    '"': "'",
    "<": ",",
    ">": ".",
    "?": "/",
    "~": "`",
}

# QWERTY: key -> (hand, finger, row, center column)
ROWS = {
    "num": "`1234567890-=",
    "top": "qwertyuiop[]\\",
    "home": "asdfghjkl;'",
    "bot": "zxcvbnm,./",
}
FINGER_BY_COL = {
    "num": [
        "pinky",
        "pinky",
        "ring",
        "middle",
        "index",
        "index",
        "index",
        "index",
        "middle",
        "ring",
        "pinky",
        "pinky",
        "pinky",
    ],
    "top": [
        "pinky",
        "ring",
        "middle",
        "index",
        "index",
        "index",
        "index",
        "middle",
        "ring",
        "pinky",
        "pinky",
        "pinky",
        "pinky",
    ],
    "home": [
        "pinky",
        "ring",
        "middle",
        "index",
        "index",
        "index",
        "index",
        "middle",
        "ring",
        "pinky",
        "pinky",
    ],
    "bot": [
        "pinky",
        "ring",
        "middle",
        "index",
        "index",
        "index",
        "index",
        "middle",
        "ring",
        "pinky",
    ],
}
LEFT_COLS = {"num": 6, "top": 5, "home": 5, "bot": 5}
CENTER = set("tgbyhn56")
FAR_PINKY = set("`-=[]\\'")
FINGER_BASE = {"index": 1.0, "middle": 1.0, "ring": 1.1, "pinky": 1.3}
ROW_ADD = {
    "row": {"num": 1.0, "top": 0.3, "home": 0.0, "bot": 0.5},
    "column": {"num": 0.8, "top": 0.25, "home": 0.0, "bot": 0.3},
}


def alpha_instance(ch, geometry):
    for row, chars in ROWS.items():
        col = chars.find(ch)
        if col >= 0:
            finger = FINGER_BY_COL[row][col]
            hand = "L" if col < LEFT_COLS[row] else "R"
            cost = FINGER_BASE[finger] + ROW_ADD[geometry][row]
            cost += 0.3 if ch in CENTER else 0.0
            cost += 0.5 if ch in FAR_PINKY else 0.0
            return {
                "name": ch,
                "pos": ch,
                "hand": hand,
                "finger": finger,
                "cost": round(cost, 2),
            }
    raise KeyError(ch)


class Keyboard:
    def __init__(self, key, spec):
        self.key = key
        self.label = spec["label"]
        self.oses = spec["os"]
        self.family = spec["family"]
        self.geometry = spec["geometry"]
        self.by_name = {}
        for inst in spec["keys"]:
            self.by_name.setdefault(inst["name"], []).append(inst)

    def base(self, ch):
        """Instances for a base key, as (instance, implied held keys)."""
        if ch in self.by_name:
            return [(i, [i["layer"]] if "layer" in i else []) for i in self.by_name[ch]]
        if len(ch) == 1 and (ch.isupper() or ch in SHIFTED):
            plain = ch.lower() if ch.isupper() else SHIFTED[ch]
            return [(inst, held + ["Shift"]) for inst, held in self.base(plain)]
        if ch.startswith("<"):
            raise KeyError(f"{self.key}: no instance for {ch}")
        return [(alpha_instance(ch, self.geometry), [])]

    def held(self, name):
        key = f"LAYER_{name}" if name not in ("Ctrl", "Shift", "Alt", "Gui") else name
        if key not in self.by_name:
            raise KeyError(f"{self.key}: no {key} key")
        return self.by_name[key]


def parse_chord(tok):
    mods = []
    while len(tok) > 2 and tok[1] == "-" and tok[0] in "CSAGM":
        mods.append(tok[0])
        tok = tok[2:]
    return mods, tok


MOD_NAMES = {"C": "Ctrl", "S": "Shift", "A": "Alt", "G": "Gui"}


def chord_cost(kb, os_, tok):
    """Cheapest physical realisation of one chord.

    Returns (cost, held instances, base instance).
    """
    mods, base = parse_chord(tok)
    held_names = []
    for m in mods:
        held_names.append(
            ("Gui" if os_ == "mac" else "Alt") if m == "M" else MOD_NAMES[m]
        )
    best = None
    for base_inst, implied in kb.base(base):
        names = list(dict.fromkeys(held_names + implied))
        options = [kb.held(n) for n in names]
        for combo in itertools.product(*options) if options else [()]:
            positions = [c["pos"] for c in combo]
            if base_inst["pos"] in positions or len(set(positions)) < len(positions):
                continue  # one physical key cannot be held and tapped at once
            cost = base_inst["cost"] + (DUAL_ROLE if base_inst.get("dual") else 0.0)
            ok = True
            for c in combo:
                cost += c["cost"]
                if c.get("dual"):
                    cost += DUAL_ROLE
                if c.get("hrm"):
                    cost += HRM_HOLD
                    if c["hand"] == base_inst["hand"]:
                        ok = False  # chordal hold: same-hand hrm resolves as a tap
                if c["hand"] == base_inst["hand"]:
                    cost += (
                        SAME_HAND_THUMB_MOD
                        if c["finger"] == "thumb"
                        else SAME_HAND_FINGER_MOD
                    )
                    if c["finger"] == base_inst["finger"] and c["finger"] != "thumb":
                        cost += SAME_FINGER
            fingers = [
                (c["hand"], c["finger"]) for c in combo if c["finger"] != "thumb"
            ]
            if len(set(fingers)) < len(fingers):
                cost += SAME_FINGER
            cost += EXTRA_HELD * max(0, len(combo) - 1)
            if ok and (best is None or cost < best[0]):
                best = (cost, combo, base_inst)
    if best is None:
        raise ValueError(f"{kb.key}/{os_}: cannot type {tok}")
    return best


def event_cost(kb, os_, keys):
    """Cost of a chord sequence; a modifier held across chords is paid once."""
    total, prev, detail = 0.0, None, []
    for tok in keys.split():
        cost, combo, base = chord_cost(kb, os_, tok)
        held_ids = tuple(sorted(c["pos"] for c in combo))
        if held_ids and held_ids == prev:
            cost -= sum(c["cost"] for c in combo)
        prev = held_ids
        total += cost
        detail.append((combo, base))
    return total, detail


def keys_for(ev, os_):
    return ev.get(f"keys_{os_}", ev.get("keys"))


def stacks_of(ev):
    return ("nvim", "emacs") if ev["stack"] == "all" else (ev["stack"],)


def cells(keyboards):
    for kb in keyboards.values():
        for os_ in kb.oses:
            for stack in ("nvim", "emacs"):
                yield stack, os_, kb


def score(events, keyboards, rates=None):
    """Per cell: load (commands only), load incl. common keys, pinky-mod/h."""
    out = {}
    for stack, os_, kb in cells(keyboards):
        load = common = pinky = samehand = 0.0
        for i, ev in enumerate(events):
            if stack not in stacks_of(ev):
                continue
            rate = rates[i] if rates else ev["rate"]
            cost, detail = event_cost(kb, os_, keys_for(ev, os_))
            if ev["stack"] == "all":
                common += rate * cost
                continue
            load += rate * cost
            for combo, base in detail:
                mods = [
                    c
                    for c in combo
                    if c["name"] != "Shift" and not c["name"].startswith("LAYER")
                ]
                if any(c["finger"] == "pinky" for c in mods):
                    pinky += rate
                if any(
                    c["finger"] != "thumb" and c["hand"] == base["hand"] for c in mods
                ):
                    samehand += rate
        out[(stack, os_, kb.key)] = {
            "load": load,
            "total": load + common,
            "pinky": pinky,
            "samehand": samehand,
        }
    return out


def cross_os(events, kb, stack):
    """Events whose physical key positions differ between macOS and Linux."""
    diffs = []
    for ev in events:
        if ev["stack"] != stack:
            continue
        seqs = []
        for os_ in ("mac", "linux"):
            _, detail = event_cost(kb, os_, keys_for(ev, os_))
            seqs.append(
                [
                    (tuple(sorted(c["pos"] for c in combo)), b["pos"])
                    for combo, b in detail
                ]
            )
        if seqs[0] != seqs[1]:
            diffs.append(ev["desc"])
    return diffs


def sensitivity(events, keyboards, samples, seed=1):
    """Share of samples each keyboard wins its (stack, os) group, and how often
    nvim beats emacs on the same (os, keyboard)."""
    rng = random.Random(seed)
    kb_wins, nvim_wins = {}, {}
    for _ in range(samples):
        rates = [
            ev["rate"] * rng.choice((1 / TIER_FACTOR, 1.0, TIER_FACTOR))
            for ev in events
        ]
        s = score(events, keyboards, rates)
        groups = {}
        for (stack, os_, k), v in s.items():
            groups.setdefault((stack, os_), []).append((v["total"], k))
            if stack == "nvim":
                e = s[("emacs", os_, k)]
                nvim_wins[(os_, k)] = nvim_wins.get((os_, k), 0) + (
                    v["total"] < e["total"]
                )
        for g, lst in groups.items():
            w = min(lst)[1]
            kb_wins[(g, w)] = kb_wins.get((g, w), 0) + 1
    return kb_wins, nvim_wins


def main():
    args = sys.argv[1:]
    samples = 1000
    if "--samples" in args:
        i = args.index("--samples")
        samples = int(args[i + 1])
        del args[i : i + 2]
    path = Path(args[0]) if args else Path(__file__).with_name("estimates.toml")
    data = tomllib.loads(path.read_text())
    events = data["events"]
    keyboards = {k: Keyboard(k, v) for k, v in data["keyboards"].items()}

    s = score(events, keyboards)
    print(f"## Scores ({path.name}; per active hour)\n")
    print(
        "| Stack | OS | Keyboard | Command load | + common keys | Pinky-mod presses | Same-hand finger-mod chords |"
    )
    print("|---|---|---|---:|---:|---:|---:|")
    for (stack, os_, k), v in sorted(
        s.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[1]["total"])
    ):
        print(
            f"| {stack} | {os_} | {keyboards[k].label} | {v['load']:.0f} | {v['total']:.0f} "
            f"| {v['pinky']:.0f} | {v['samehand']:.0f} |"
        )

    print("\n## Conflicts (workarounds typed because a key is taken)\n")
    for stack in ("nvim", "emacs"):
        c = [ev["desc"] for ev in events if ev["stack"] == stack and ev.get("conflict")]
        print(f"- {stack}: {len(c)}" + (": " + "; ".join(c) if c else ""))

    print("\n## Cross-OS differences (same keyboard, macOS vs Linux)\n")
    for k, kb in keyboards.items():
        if len(kb.oses) < 2:
            continue
        for stack in ("nvim", "emacs"):
            d = cross_os(events, kb, stack)
            print(
                f"- {kb.label}, {stack}: {len(d)}"
                + (" (" + "; ".join(d) + ")" if d else "")
            )

    print(f"\n## Sensitivity ({samples} samples, each rate x1/3, x1 or x3)\n")
    kb_wins, nvim_wins = sensitivity(events, keyboards, samples)
    print("| Stack | OS | Keyboard | Share of samples with lowest load |")
    print("|---|---|---|---:|")
    for ((stack, os_), k), n in sorted(
        kb_wins.items(), key=lambda kv: (kv[0][0], -kv[1])
    ):
        print(f"| {stack} | {os_} | {keyboards[k].label} | {n / samples:.0%} |")
    print("\n| OS | Keyboard | nvim stack lower than Emacs stack |")
    print("|---|---|---:|")
    for (os_, k), n in sorted(nvim_wins.items()):
        print(f"| {os_} | {keyboards[k].label} | {n / samples:.0%} |")


if __name__ == "__main__":
    main()
