"""bo Compressor (was bo Comp): a VCA bus compressor Grid module (.bwmodule), in the manner of the SSL bus compressor. No latency.

Threshold, Ratio, Makeup | Attack, Release, Knee; Drive on the input; SC In jack with SC Freq (sidechain
high-pass); a display of the transfer curve and the gain reduction between the two columns of knobs. DSP: bo_comp.nitro; display: bo_comp_display.sksl.

Ratio, Attack and Release are continuous and log-scaled, so the SSL bus compressor's settings sit at even
steps of the knobs' travel (attack 0.1, 0.3, 1, 3, 10, 30 ms).
"""
from __future__ import annotations

import hashlib
import sys
import uuid as uuidlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = next(d / "tools" / "device-gen" for d in HERE.parents if (d / "tools" / "device-gen" / "gridmod.py").is_file())
sys.path.insert(0, str(TOOLS))

from gridmod import *  # noqa: E402,F401,F403
import bwobj  # noqa: E402

# --compact: the 2-cell variant (35 units high, small knobs, smaller graph), a module of its own
COMPACT = "--compact" in sys.argv
NAME = "bo Compressor" if COMPACT else "bo Compressor_large"     # the compact one is the main module now
UUID_KEY = "bo-modules/bo-comp-compact" if COMPACT else "bo-modules/bo-comp"   # pinned: never from the display name
UUID = uuidlib.uuid5(uuidlib.NAMESPACE_URL, UUID_KEY)
CATEGORY = "Level"                              # a Grid module category
CREATOR = "bo"
DESCRIPTION = "VCA bus compressor in the manner of the SSL bus compressor. No latency."
KEYWORDS = "compressor comp dynamics bus glue vca ssl sidechain"
SORT_ORDER = 0
REVISION = 13
PANEL = (71, 35) if COMPACT else (107, 53)      # 4 x 2 or 6 x 3 Grid cells
U_SECONDS = 3


def combined_shader(curve_src: str, meter_src: str, graph=22, gap=1, slot=2) -> str:
    """Compact: the transfer curve and the meter in one drawing (see build)."""
    size_line = "    float2 size = max(iResolution.xy, float2(1.));\n"
    assert curve_src.count(size_line) == 1 and meter_src.count(size_line) == 1
    c = curve_src.replace("half4 main(float2 p) {\n" + size_line, "half4 curveMain(float2 p, float2 size) {\n")
    body = meter_src[meter_src.index("const float GR_MAX"):].replace("const float DARK = .102;", "")
    body = body.replace("const float DARK = .102;          // 26/255: the grey behind the native Spectrum and Delay displays\n", "")
    m = body.replace("half4 main(float2 p) {\n" + size_line, "half4 meterMain(float2 p, float2 size) {\n")
    total = graph + gap + slot
    return (c + "\n// ---- the meter (bo_comp_meter.sksl)\n" + m + f"""
// ---- compact: graph, gap and meter in one drawing ({graph} + {gap} + {slot} units)
half4 main(float2 p) {{
    float u = max(iResolution.x, 1.) / {total}.;
    if (p.x < {graph}. * u) {{
        return curveMain(p, float2({graph}. * u, max(iResolution.y, 1.)));
    }}
    if (p.x < {graph + gap}. * u) {{
        return half4(0.);                       // the gap: transparent, the panel shows
    }}
    return meterMain(float2(p.x - {graph + gap}. * u, p.y), float2({slot}. * u, max(iResolution.y, 1.)));
}}
""")


def build() -> bytes:
    shader = (HERE / "bo_comp_display.sksl").read_text(encoding="utf-8")
    src = (HERE / "bo_comp.nitro").read_text(encoding="utf-8")

    threshold = knob("THRESHOLD", "Threshold", "Thresh", 112, 20, -50.0, 0.0, -10.0,
                     domain=DECIBEL, engine=LINEAR, unit=U_DB)
    ratio = knob("RATIO", "Ratio", "Ratio", 188, 20, 1.0, 20.0, 4.0, domain=LOG10)
    makeup = knob("MAKEUP", "Makeup", "Makeup", 264, 20, 0.0, 24.0, 0.0, domain=DECIBEL, engine=LINEAR, unit=U_DB)
    attack = knob("ATTACK", "Attack", "Attack", 340, 20, 0.0001, 0.03, 0.01, domain=LOG10, unit=U_SECONDS)
    release = knob("RELEASE", "Release", "Release", 416, 20, 0.05, 2.0, 0.3, domain=LOG10, unit=U_SECONDS)
    # knee width in dB, shown in dB: stored in the DECIBEL domain, the DSP gets 10^(dB/20) and takes the log
    knee = knob("KNEE", "Knee", "Knee", 492, 20, 0.0, 36.0, 6.0, domain=DECIBEL, engine=LINEAR, unit=U_DB)
    sc_freq = knob("SC_FREQ", "Sidechain Frequency", "SC Freq", 112, 120, note(20), note(300), note(20),
                   domain=PITCH, engine=PITCH, unit=U_HZ, step=0.5)
    # Bitwig's standard Drive (as on its filters): 0..2 in the cube-root domain = -inf..+18 dB, 0 dB default
    drive = knob("DRIVE", "Drive", "Drive", 188, 120, 0.0, 2.0, 1.0, domain=CUBE_ROOT, engine=LINEAR, unit=U_DB)

    jack_in = input_jack("IN", "Signal In", 36, 220)
    sc_in = input_jack("SC_IN", "Sidechain In", 36, 300)

    inputs = [("input", AUDIO4, jack_in, 0), ("sc", AUDIO4, sc_in, 0), ("sc_connected", BOOL, sc_in, 1),
              ("threshold", SCALAR, threshold, 0), ("ratio", SCALAR, ratio, 0), ("attack", SCALAR, attack, 0),
              ("release", SCALAR, release, 0), ("makeup", SCALAR, makeup, 0), ("sc_freq", SCALAR, sc_freq, 0),
              ("knee", SCALAR, knee, 0), ("drive", SCALAR, drive, 0)]
    outputs = [("output", AUDIO4), ("ui", VEC4), ("ui_level", VEC4)]
    core = nitro_atom(420, 220, src, inputs, outputs)
    jack_out = output_jack("OUT", "Signal Out", 640, 220, core, 0)
    curve = drawing(640, 320, core, [1, 2], "COMP_DISPLAY", shader)
    meter_src = (HERE / "bo_comp_meter.sksl").read_text(encoding="utf-8")
    if COMPACT:                                 # compact: the bar 80 % of its 2-unit slot (about 8 px)
        old = "float colA = clamp(g - p.y + .5, 0., 1.) * .9;   // the bar, its edge antialiased"
        assert old in meter_src
        meter_src = meter_src.replace(old, old + "\n    colA *= abs(p.x - .5 * size.x) <= .4 * size.x ? 1. : 0.;   // compact: 80 % wide")
    meter = drawing(640, 420, core, [1, 2], "COMP_METER", meter_src)
    if COMPACT:
        # Bitwig draws a display at least ~5 units wide, so a 2-unit meter came out ~25 px. Compact: one
        # drawing for graph, gap and meter: units 0..22 the graph, 22..23 transparent (no colour behind it,
        # the panel shows), 23..25 the meter slot with its bar 80 % wide (about 8 px).
        curve = drawing(640, 320, core, [1, 2], "COMP_DISPLAY", combined_shader(shader, meter_src))

    W, H = PANEL
    drive_k = knob_item(drive, (5, 5, 7, 7), K_SMALL, tooltip="Drive: input level")
    sc_k = knob_item(sc_freq, (5, 14, 7, 7), K_SMALL, tooltip="Sidechain high-pass frequency")
    # two columns of three knobs, each with its name above it (values: the popup while turning or hovering);
    # the graph and the meter between them
    left = [(threshold, "Thresh" if COMPACT else "Threshold"), (ratio, "Ratio"), (makeup, "Makeup")]
    right = [(attack, "Attack"), (release, "Release"), (knee, "Knee")]
    controls = []
    if COMPACT:                                 # small knobs on the same centres, names right below
        for kx, params in ((14, left), (58, right)):
            for y, (atom, name) in zip((4, 14, 24), params):
                controls += [knob_item(atom, (kx, y, 7, 7), K_SMALL, S_LIGHTEST), label(name, (kx - 4, y + 6, 15, 3))]
        GX, GY, GS = 25, 6, 22                  # the graph scaled down
    else:
        for kx, lx, params in ((15, 13, left), (86, 84, right)):
            for y, (atom, name) in zip((3, 19, 35), params):
                controls += [knob_item(atom, (kx, y + 1, 11, 11), K_LARGE, S_LIGHTEST), label(name, (lx, y + 12, 15, 3))]
        GX, GY, GS = 30, 7, 42
    # the graph (a square), the meter and its scale; behind both, the module's colour (see the shaders)
    MX, MW = GX + GS + (1 if COMPACT else 2), 2
    lh = 3 if COMPACT else 4
    scale = [label(str(db), (MX + MW + 1, GY + round(db / 20 * GS) - lh // 2, 5, lh), GREY) for db in (0, 4, 8, 12, 16, 20)]
    if COMPACT:
        MX = GX + GS + 1                        # the meter slot inside the combined drawing
        scale = [label(str(db), (MX + MW - 1, GY + round(db / 20 * GS) - lh // 2, 5, lh), GREY)
                 for db in (0, 4, 8, 12, 16)]     # right next to the meter; no 20 at the bottom
    tiles = colour_fill((GX, GY, GS, GS))
    tiles_m = colour_fill((MX, GY, MW, GS))
    items = [
        port_item(jack_in, "Signal In", (0, 6, 5, 5), drive), drive_k,
        port_item(sc_in, "Sidechain In: when a cable is plugged in, the compressor listens to it", (0, 15, 5, 5), sc_freq),
        sc_k,
        *controls,
        *([*tiles, *tiles_m, display_item(curve, (GX, GY, GS + 1 + MW, GS))] if COMPACT else
          [*tiles, display_item(curve, (GX, GY, GS, GS)), *tiles_m, display_item(meter, (MX, GY, MW, GS))]),
        *scale,
        port_item(jack_out, "Signal Out", (W - 5, 6, 5, 5)),
    ]
    root_item = Obj(0x691, [lst(0x184D, items), u8(0x1854, 1), flag(0x27E5, True), flag(0x27E6, True),
                            text(0x1862, NAME), flag(0x1863, True), u16(0x197A, INHERIT), u8(0x1865, 0)])
    expressions = [expression("DEVICE_NAME", root_item, A_TITLE),
                   expression("IN_connected", drive_k, A_ENABLED), expression("IN_color", drive_k, A_PIE_COLOR)]
    # the colour behind the curve and meter only with the input connected: the browser's thumbnail has no cables
    # and draws no displays, so it would show the bare colour
    expressions += [expression("IN_connected", t, A_VISIBLE) for t in tiles + tiles_m]
    panel = Obj(0x690, [text(0x1843, "Main"), obj(0x1844, root_item), u8(0x1858, W), u8(0x1859, H),
                        lst(0x1885, expressions)])

    children = [threshold, ratio, makeup, attack, release, knee, sc_freq, drive, jack_in, sc_in, core, jack_out, curve]
    if not COMPACT:
        children.append(meter)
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
    print(out, out.stat().st_size, "bytes, uuid", UUID)
