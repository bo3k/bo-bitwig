"""bo Reverb (was bo Verb): a stereo FDN reverb Grid module (.bwmodule) with Plate, Room and Hall profiles. Prototype.

Size, Diffusion, Pre-Delay | Tone, Width, Decay; Mode chooser; Drive on the input. Fully wet output. DSP: bo_verb.nitro, with
the profile tables from profiles.py and the Hadamard transform written into it here. Model: reference.py.
"""
from __future__ import annotations

import hashlib
import sys
import uuid as uuidlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = next(d / "tools" / "device-gen" for d in HERE.parents if (d / "tools" / "device-gen" / "gridmod.py").is_file())
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(HERE))

from gridmod import *  # noqa: E402,F401,F403
import bwobj  # noqa: E402
import profiles as P  # noqa: E402

# --compact: the 2-cell variant (35 units high, small knobs, smaller display), a module of its own
COMPACT = "--compact" in sys.argv
NAME = "bo Reverb" if COMPACT else "bo Reverb_large"     # the compact one is the main module now
UUID_KEY = "bo-modules/bo-verb-compact" if COMPACT else "bo-modules/bo-verb"   # pinned: never from the display name
UUID = uuidlib.uuid5(uuidlib.NAMESPACE_URL, UUID_KEY)
CATEGORY = "Delay/FX"
CREATOR = "bo"
DESCRIPTION = "Stereo FDN reverb: Plate, Room and Hall. Fully wet. No latency."
KEYWORDS = "reverb verb fdn plate room hall space"
SORT_ORDER = 0
REVISION = 20
PANEL = (71, 35) if COMPACT else (89, 53)       # 4 x 2 or 5 x 3 Grid cells
K_NORMAL = 0
S_DARKEST = 3                                   # panel_knob_style DARKEST: Wavetable's dark knobs
DISPLAY_BRIGHTNESS = 3                          # panel_container_brightness DISPLAY: the dark panel of Wavetable
U_SECONDS = 3


# ------------------------------------------------------------ Nitro tables

def _num(v):
    return f"{float(v):.9g}" if "." in f"{float(v):.9g}" or "e" in f"{float(v):.9g}" else f"{float(v):.9g}.0"


def _chain(var, values, indent, leaf):
    """if (var == 0) <leaf(v0)> else if ... else <leaf(last)>"""
    out = []
    for i, v in enumerate(values):
        if i < len(values) - 1:
            out.append(f"{indent}{'if' if i == 0 else 'else if'} ({var} == {i})")
        else:
            out.append(f"{indent}else")
        out += leaf(v, indent + "   ")
    return out


def table1(name, var, values):
    body = _chain(var, values, "      ", lambda v, ind: [f"{ind}r = {_num(v)};"])
    return [f"   f32 {name}(i32 {var})", "   {", "      f32 r = 0.0;"] + body + ["      return r;", "   }", ""]


def table2(name, values2):
    def inner(row, ind):
        return [f"{ind}{{"] + _chain("i", row, ind + "   ", lambda v, j: [f"{j}r = {_num(v)};"]) + [f"{ind}}}"]
    body = _chain("m", values2, "      ", inner)
    return [f"   f32 {name}(i32 m, i32 i)", "   {", "      f32 r = 0.0;"] + body + ["      return r;", "   }", ""]


def tables() -> str:
    er_ms = [[t for t, _ in P.ER_L[m]] + [t for t, _ in P.ER_R[m]] for m in range(3)]
    er_g = [[g for _, g in P.ER_L[m]] + [g for _, g in P.ER_R[m]] for m in range(3)]
    lines = ["   // ---- profile tables, generated from profiles.py by build_bo_verb.py", ""]
    lines += table2("lineMs", P.LINE_MS)
    lines += table2("erMs", er_ms)
    lines += table2("erGain", er_g)
    for name, vals in [("erLevel", P.ER_LEVEL), ("erLowpass", P.ER_LOWPASS_HZ), ("hfFactor", P.HF_FACTOR),
                       ("diffusionMax", P.DIFFUSION_MAX), ("modDepth", P.MOD_DEPTH_MS), ("modRate", P.MOD_RATE_HZ),
                       ("outGain", P.OUT_GAIN)]:
        lines += table1(name, "m", vals)
    for name, vals in [("modMult", P.MOD_MULT), ("modPhase", P.MOD_PHASE), ("apMs", P.AP_MS_L + P.AP_MS_R), ("inSign", P.IN_SIGN),
                       ("outL", P.OUT_L), ("outR", P.OUT_R)]:
        lines += table1(name, "i", vals)
    return "\n".join(lines)


def hadamard() -> str:
    out = ["      // 8 x 8 Hadamard, fast transform (normalised below)"]
    for span in (1, 2, 4):
        for i in range(0, 8, 2 * span):
            for j in range(i, i + span):
                out += [f"      f32 a{span}_{j} = h[{j}];", f"      f32 b{span}_{j} = h[{j + span}];",
                        f"      h[{j}] = a{span}_{j} + b{span}_{j};", f"      h[{j + span}] = a{span}_{j} - b{span}_{j};"]
    return "\n".join(out)


def nitro_source() -> str:
    src = (HERE / "bo_verb.nitro").read_text(encoding="utf-8")
    assert "//@TABLES@" in src and "//@HADAMARD@" in src
    return src.replace("//@TABLES@", tables()).replace("//@HADAMARD@", hadamard())


# ------------------------------------------------------------ module

def build() -> bytes:
    src = nitro_source()

    decay = knob("DECAY", "Decay", "Decay", 112, 20, 0.1, 20.0, 1.5, domain=LOG10, unit=U_SECONDS)
    size = knob("SIZE", "Size", "Size", 188, 20, 0.0, 1.0, 0.5, unit=U_PERCENT)
    predelay = knob("PREDELAY", "Pre-Delay", "Pre-Dly", 264, 20, 0.0, 0.25, 0.02, unit=U_SECONDS)
    tone = knob("TONE", "Tone", "Tone", 340, 20, 0.0, 1.0, 0.5, unit=U_PERCENT)
    diffusion = knob("DIFFUSION", "Diffusion", "Diffuse", 416, 20, 0.0, 1.0, 0.7, unit=U_PERCENT)
    width = knob("WIDTH", "Width", "Width", 492, 20, 0.0, 2.0, 1.0, unit=U_PERCENT)
    drive = knob("DRIVE", "Drive", "Drive", 188, 120, 0.0, 2.0, 1.0, domain=CUBE_ROOT, engine=LINEAR, unit=U_DB)
    mode = choice("MODE", "Mode", "Mode", 264, 120, P.MODES, 0)

    jack_in = input_jack("IN", "Signal In", 36, 220)
    inputs = [("input", AUDIO4, jack_in, 0), ("decay", SCALAR, decay, 0), ("size", SCALAR, size, 0),
              ("predelay", SCALAR, predelay, 0), ("tone", SCALAR, tone, 0), ("diffusion", SCALAR, diffusion, 0),
              ("width", SCALAR, width, 0), ("drive", SCALAR, drive, 0),
              ("mode", INT, mode, 0)]
    outputs = [("output", AUDIO4), ("ui", VEC4), ("ui2", VEC4), ("ui3", VEC4)]
    core = nitro_atom(420, 220, src, inputs, outputs)
    jack_out = output_jack("OUT", "Signal Out", 640, 220, core, 0)
    waterfall = drawing(640, 320, core, [1, 2, 3], "VERB_DISPLAY", (HERE / "bo_verb_display.sksl").read_text(encoding="utf-8"))

    W, H = PANEL
    DISPLAY = (28, 4, 24, 24) if COMPACT else (31, 8, 34, 34)   # the waterfall, between the two groups of knobs
    drive_k = knob_item(drive, (5, 5, 7, 7), K_SMALL, tooltip="Drive: input level")

    def column_knob(atom, name, kx, y, style):         # a knob with its name right below
        if COMPACT:                             # small knobs on the same centres
            # knob box 1 unit taller than the knob: the knobs sit half a unit lower
            return [knob_item(atom, (kx + 1, y, 7, 8), K_SMALL, style), label(name, (kx - 3, y + 6, 15, 4), font=FONT_SMALL)]
        return [knob_item(atom, (kx, y, 9, 9), K_NORMAL, style), label(name, (kx - 3, y + 9, 15, 4))]

    # a column of three knobs on each side of the display; the bottom labels sit in line with the Mode chooser.
    # Dark (normal) knobs; the two time controls (Pre-Delay, Decay) light.
    rows = (3, 13, 23) if COMPACT else (5, 20, 35)   # compact: bottom labels in line with the modes
    controls = []
    for kx, atoms in ((13 if COMPACT else 16, [(size, "Size", S_NORMAL), (diffusion, "Diffusion", S_NORMAL), (predelay, "Pre-Delay", S_LIGHTEST)]),
                      (55 if COMPACT else 70, [(tone, "Tone", S_NORMAL), (width, "Width", S_NORMAL), (decay, "Decay", S_LIGHTEST)])):
        for y, (atom, name, style) in zip(rows, atoms):
            controls += column_knob(atom, name, kx, y, style)
    tiles = colour_fill(DISPLAY)
    items = [
        port_item(jack_in, "Signal In", (0, 6, 5, 5), drive), drive_k,
        *controls,
        *tiles, display_item(waterfall, DISPLAY),
        chooser(mode, (26, 29, 28, 4) if COMPACT else (34, 44, 29, 4), "Reverb type"),
        port_item(jack_out, "Signal Out", (W - 5, 6, 5, 5)),
    ]
    root_item = Obj(0x691, [lst(0x184D, items), u8(0x1854, 1), flag(0x27E5, False), flag(0x27E6, False),
                            text(0x1862, NAME), flag(0x1863, True), u16(0x197A, INHERIT),
                            u8(0x1865, DISPLAY_BRIGHTNESS)])
    expressions = [expression("DEVICE_NAME", root_item, A_TITLE),
                   expression("IN_connected", drive_k, A_ENABLED), expression("IN_color", drive_k, A_PIE_COLOR)]
    # the colour behind the waterfall only with the input connected: the browser's thumbnail has no cables and
    # draws no displays, so it would show the bare colour
    expressions += [expression("IN_connected", t, A_VISIBLE) for t in tiles]
    panel = Obj(0x690, [text(0x1843, "Main"), obj(0x1844, root_item), u8(0x1858, W), u8(0x1859, H),
                        lst(0x1885, expressions)])

    children = [decay, size, predelay, tone, diffusion, width, drive, mode, jack_in, core, jack_out, waterfall]
    root = Obj(0x770, [
        null(0x1832), lst(0xAD, children), lst(0x1845, [panel]), lst(0xB1, []), lst(0xB2, []),
        u8(0x19A6, 0), u8(0x2B27, 11), u8(0x2B66, 1), u8(0x354F, REVISION),
        uuidf(0x18E1, UUID), text(0x18E2, NAME), text(0x18E3, DESCRIPTION), text(0x18E4, CREATOR),
        text(0x18E6, KEYWORDS), text(0x18E7, CATEGORY), flag(0x18E8, True), u8(0x2644, 0),
        u8(0x2803, SORT_ORDER),
    ])
    body = bwobj.write_body(root)
    meta = [
        ("application_version_name", "s", "6.1.7"), ("branch", "s", ""), ("comment", "s", ""),
        ("creator", "s", CREATOR), ("device_category", "s", CATEGORY), ("device_description", "s", DESCRIPTION),
        ("device_id", "s", f"module:{UUID}"), ("device_name", "s", NAME),
        ("revision_id", "s", hashlib.sha1(body).hexdigest()), ("tags", "s", KEYWORDS),
        ("type", "s", "application/bitwig-module"),
        ("device_uuid", "u", UUID), ("revision_no", "i", REVISION), ("sort_order", "u8", SORT_ORDER),
    ]
    return document(meta, body)


if __name__ == "__main__":
    out = HERE / "out" / f"{NAME}.bwmodule"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(build())
    (HERE / "out" / "bo_verb.generated.nitro").write_text(nitro_source(), encoding="utf-8")
    print(out, out.stat().st_size, "bytes, uuid", UUID)
