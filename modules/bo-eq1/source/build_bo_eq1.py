"""bo EQ1: a one-band EQ Grid module (.bwmodule) for Bitwig 6.1.7.

Gain (+-24 dB), Freq (20 Hz - 20 kHz, as pitch), Q (0.1 - 10), Type (Lo Shelf, Hi Shelf, Peak, Tilt).
DSP: trapezoidal SVF at the Grid's 4x rate (bo_eq1.nitro); display: the exact response (bo_eq1_display.sksl).

Every parameter can be modulated by Bitwig's modulators. Freq also has an orange Grid mod jack with
its amount knob (the jack's attenuator), and Key Tracking (0-200 %),
wired as in Bitwig's own SVF module: a device-input proxy (PITCH_IN) scaled by the Key Tracking knob.

Module format as in bo Grid Dummy (revision 3 tested 4 Dec 2026) and Polarity's Grid modules;
the layout, knob sizes, colours and the jack/attenuator/key-tracking wiring follow Bitwig's own SVF
module (structure read from a live instance in Bitwig). Codes of the panel enums are from
bitwig.jar 6.1.7 (knob size, knob style, colours, label and button styles, brightness).
"""
from __future__ import annotations

import hashlib
import struct
import sys
import uuid as uuidlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
# the device generator: tools/device-gen of the bo-bitwig repo (this file is in modules/bo-eq1/source)
TOOLS = next(d / "tools" / "device-gen" for d in HERE.parents if (d / "tools" / "device-gen" / "bwgen.py").is_file())
sys.path.insert(0, str(TOOLS))
from gridmod import colour_fill  # noqa: E402  (the module's colour behind the display)

import bwobj  # noqa: E402
from bwobj import Obj, Ref, Field, encode_str  # noqa: E402
from bwgen import u8, u16, i32, flag, f64, text, obj, null, ref, lst, uuidf, blob, desktop  # noqa: E402

# --compact: the 2-cell variant (35 units high, small knobs, smaller display), a module of its own
COMPACT = "--compact" in sys.argv
NAME = "bo EQ1" if COMPACT else "bo EQ1_large"     # the compact one is the main module now
UUID_KEY = "bo-modules/bo-eq1-compact" if COMPACT else "bo-modules/bo-eq1"   # pinned: never from the display name
UUID = uuidlib.uuid5(uuidlib.NAMESPACE_URL, UUID_KEY)
CATEGORY = "Filter"                             # Grid module category (Bitwig's SVF uses it)
CREATOR = "bo"
DESCRIPTION = "One EQ band: low shelf, bell, high shelf or tilt. Minimum phase, no latency."
KEYWORDS = "eq equalizer bell shelf tilt filter tone"
SORT_ORDER = 0
REVISION = 19 if COMPACT else 14     # compact: inline Tilt icons (r14-18); the large one has text buttons; r19 / r14: input, knob and state safety
PANEL = (53, 35) if COMPACT else (62, 53)       # compact 3 x 2 Grid cells; large narrower than 4 x 3
DOC_VERSION, BODY_OFFSET = 0x00CA, 0x16ED

# enum codes as stored (bitwig.jar 6.1.7 / bwgen)
LINEAR, DECIBEL, PITCH, LOG10, CUBE_ROOT = 0, 1, 2, 3, 5   # value domain
U_NONE, U_PERCENT, U_DB, U_HZ, U_MODULE_ST = 0, 1, 2, 4, 17
ORIGIN_MIN, ORIGIN_CENTER = 0, 2
K_SMALL, K_LARGE, K_HUGE = 1, 2, 3              # knob size
S_NORMAL, S_LIGHTEST = 0, 2                     # knob style
RED, ORANGE, WHITE, LIGHT_GREY, GREY, INHERIT = 0, 1, 6, 8, 13, 998
SIGNAL_COLOR = 998


def note(hz):
    import math
    return 69.0 + 12.0 * math.log2(hz / 440.0)


# --------------------------------------------------------------- atoms

def settings(x, y, connections=()):
    return Obj(0xEC, [obj(0x264, desktop(x, y, wide=True)), lst(0x266, list(connections)), flag(0x267, True)])


def connection(source=None, port=0, default=0.0):
    src = null(0xF8) if source is None else Field(0xF8, 0x0B, Ref(source))
    return Obj(0x69, [src, u8(0xF9, port), f64(0x192B, default)])


def input_jack(ident, name, x, y, color=SIGNAL_COLOR):          # audio_destination_atom
    return Obj(0x7D2, [obj(0x1832, settings(x, y)), u8(0x25F, 6), u8(0x260, 0), u16(0x288A, color),
                       text(0x1BD3, name), text(0x1BD4, ident), f64(0x1C42, 0.0), flag(0x288C, False)])


def output_jack(ident, name, x, y, source, port=0):              # audio_source_atom
    return Obj(0x7D0, [obj(0x1832, settings(x, y, [connection(source, port)])), u8(0x25F, 6), u8(0x260, 0),
                       u16(0x288A, SIGNAL_COLOR), text(0xE37, name), text(0xE38, ident)])


def knob(ident, name, short, x, y, lo, hi, default, *, domain=LINEAR, engine=LINEAR, unit=U_NONE,
         origin=ORIGIN_MIN, step=-1.0):                           # decimal_value_atom
    if domain == LOG10 and engine == LINEAR:                     # stored in the domain, DSP gets linear
        import math
        lo, hi, default = math.log10(lo), math.log10(hi), math.log10(default)
    vt = Obj(0x7B, [f64(0x124, lo), f64(0x125, hi), f64(0x37B, default), u8(0x126, domain), u8(0x127, engine),
                    u8(0xBC6, origin), f64(0x7C4, step), u8(0x128, unit), flag(0x1151, True), flag(0x1152, True)])
    return Obj(0x121, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2BD, ident),
                       text(0x176, name), text(0x335, short), flag(0x2941, False), obj(0x2BE, vt),
                       flag(0x1D41, True), flag(0x1D42, True), f64(0x2C8, default)])


def choice(ident, name, short, x, y, options, default, icons=None):   # indexed_value_atom
    icons = icons or [""] * len(options)        # an option's icon: one of Bitwig's icons/device files
    items = [Obj(0x102, [u8(0x28A, i), text(0x28B, o), text(0x265F, icons[i]), text(0x2660, ""), flag(0x2A2B, False)])
             for i, o in enumerate(options)]
    vt = Obj(0x9B, [lst(0x189, items), u8(0x1B2E, default), flag(0x411B, False)])
    return Obj(0xB4, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2BD, ident),
                      text(0x176, name), text(0x335, short), flag(0x2941, False), text(0xEF2, ""),
                      obj(0x2BE, vt), flag(0x1D41, True), flag(0x1D42, True), u8(0x1C9, default)])


def pitch_proxy(x, y, amount):                                   # device_input_proxy_atom: voice pitch x amount
    return Obj(0xCE4, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2642, "PITCH_IN"),
                       flag(0x2837, False), flag(0x34BD, False), ref(0x293B, amount)])


def port_descriptor(name, channels, index, is_input, kind=1, event_size=0, event_type=""):
    return Obj(0x97C, [text(0x216D, name), text(0x216E, ""), u8(0x216F, channels), u8(0x2170, index),
                       u8(0x2171, kind), flag(0x2172, is_input), flag(0x2757, False), i32(0x2173, 0xFFFFFF),
                       flag(0x2174, False), u8(0x2175, event_size), text(0x2176, event_type)])


# Nitro ports, in declaration order: (name, channels, kind, event size, event type)
NITRO_IN = [("input", 8, 1, 0, ""), ("freq_in", 8, 1, 0, ""), ("key", 8, 1, 0, ""),
            ("freq", 1, 1, 0, ""), ("gain", 1, 1, 0, ""), ("q", 1, 1, 0, ""),
            ("freq_mod", 1, 1, 0, ""), ("drive", 1, 1, 0, ""), ("type", 0, 3, 4, "i32")]
NITRO_OUT = [("output", 8, 1, 0, ""), ("ui", 4, 1, 0, ""), ("ui_rate", 4, 1, 0, "")]


def nitro_atom(x, y, sources):
    src = (HERE / "bo_eq1.nitro").read_text(encoding="utf-8")
    return Obj(0x6B9, [obj(0x1832, settings(x, y, [connection(s) for s in sources])), u8(0x25F, 0), u8(0x260, 0),
                       text(0x2C5D, ""), blob(0x28B5, b"\x00" + src.encode("utf-8")),
                       flag(0x3918, False), flag(0x2C60, False), u8(0x19A7, 0), lst(0x26F4, []),
                       lst(0x3D8C, [port_descriptor(n, c, i, True, k, es, et) for i, (n, c, k, es, et) in enumerate(NITRO_IN)]),
                       lst(0x3D8D, [port_descriptor(n, c, i, False, k, es, et) for i, (n, c, k, es, et) in enumerate(NITRO_OUT)])])


def drawing(x, y, core, outputs, ident, shader):                 # drawing atom (SkSL display)
    slots = [connection(core, o) for o in outputs] + [connection() for _ in range(9 - len(outputs))]
    return Obj(0x1588, [obj(0x1832, settings(x, y, slots)), u8(0x25F, 0), text(0x176, ""), flag(0x2AFA, False),
                        text(0x2BD, ident), text(0x3FBC, shader)])


# --------------------------------------------------------------- panel items

def grid_rect(x, y, w, h):
    return Obj(0x69E, [u16(0x1847, x), u16(0x1848, y), u16(0x1849, w), u16(0x184A, h)])


def port_item(atom, tooltip, r, attenuator=None):               # port_panel_item
    att = null(0x2933) if attenuator is None else ref(0x2933, attenuator)
    return Obj(0x7D1, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), ref(0x184C, atom),
                       u8(0x2B04, 255), text(0x1861, ""), text(0x1AD3, tooltip), att])


def knob_item(atom, r, size, style=S_NORMAL, pie=INHERIT, tooltip=""):   # knob_panel_item
    return Obj(0x697, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, tooltip),
                       ref(0x184C, atom), u8(0x2B04, 255), text(0x1861, ""), u8(0x184F, size), u8(0x1B8F, style),
                       u16(0x1B91, pie), flag(0x2949, True)])


def label(txt, r, color=LIGHT_GREY):                             # text label, centred
    return Obj(0x693, [obj(0x1852, grid_rect(*r)), text(0x184B, txt), u16(0x1978, color), u8(0x1900, 1), u8(0x1901, 1)])


def image(svg, r, color=LIGHT_GREY, opacity=1.0):               # one of Bitwig's own icons
    # 0x1872 = filename (one of Bitwig's icons), 0x1873 = svg_data (inline SVG)
    return Obj(0x6B7, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                       text(0x1872, svg), text(0x1873, ""), u16(0x1979, color), f64(0x1A6F, 1.0), f64(0x1A70, opacity)])


TILT_PATH = ("M0.50,10.06 L3.20,10.06 L3.64,10.02 L4.06,9.91 L4.44,9.74 L4.79,9.51 L5.12,9.24 L5.42,8.94 L5.69,8.61 "
             "L5.95,8.26 L6.20,7.89 L6.44,7.51 L6.67,7.12 L6.90,6.73 L7.12,6.35 L7.35,5.97 L7.57,5.61 L7.80,5.27 "
             "L8.03,4.96 L8.27,4.68 L8.51,4.43 L8.75,4.23 L9.00,4.07 L9.25,3.96 L9.52,3.88 L9.80,3.86 L12.50,3.86 "
             "L12.50,2.94 L9.80,2.94 L9.36,2.98 L8.94,3.09 L8.56,3.26 L8.21,3.49 L7.88,3.76 L7.58,4.06 L7.31,4.39 "
             "L7.05,4.74 L6.80,5.11 L6.56,5.49 L6.33,5.88 L6.10,6.27 L5.88,6.65 L5.65,7.03 L5.43,7.39 L5.20,7.73 "
             "L4.97,8.04 L4.73,8.32 L4.49,8.57 L4.25,8.77 L4.00,8.93 L3.75,9.04 L3.48,9.12 L3.20,9.14 L0.50,9.14Z")


def inline_image(svg_data, r, color):                             # an image item with inline SVG (0x1873)
    return Obj(0x6B7, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                       text(0x1872, ""), text(0x1873, svg_data), u16(0x1979, color), f64(0x1A6F, 1.0), f64(0x1A70, 1.0)])


def tilt_icons(r):
    """The Tilt button's icon, drawn inline over the chooser: grey while another type is chosen, red (the
    selected colour) while Tilt is. 'TYPE != 3' / 'TYPE == 3' switch them (is_visible)."""
    svg = '<svg width="13" height="13" xmlns="http://www.w3.org/2000/svg"><path fill="{}" d="' + TILT_PATH + '"/></svg>'
    return inline_image(svg.format("#C1C1C1"), r, GREY), inline_image(svg.format("#FF1A3D"), r, RED)


def chooser(atom, r, tooltip="", label_style=0):                 # button_group_chooser_panel_item
    # 0x186F is_horizontal, 0x1870 break_count, 0x1871 label_style (TEXT 0, ICON 1, BOTH 2), 0x1D7C button_style
    return Obj(0x6B0, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, tooltip),
                       text(0x292F, ""), u8(0x2932, 0), ref(0x184C, atom), u16(0x2B04, 0x1C9),
                       flag(0x186F, True), u8(0x1870, 0), u8(0x1871, label_style), u8(0x1D7C, 6), u16(0x279F, INHERIT)])


def expression(expr, item, attribute):                          # panel_expression: drives one attribute of an item
    return Obj(0x6C0, [text(0x1882, expr), ref(0x1883, item), u16(0x18AC, attribute)])


# panel item attributes driven by expressions (field ids, as Bitwig's SVF uses them)
A_TITLE, A_TEXT, A_OPACITY, A_ENABLED, A_PIE_COLOR = 0x1862, 0x184B, 0x1A70, 0x18A6, 0x1B91
A_VISIBLE = 0x18A5      # is_visible: takes a boolean expression (opacity takes a number: a boolean there crashes Bitwig)


def display_item(atom, r):
    return Obj(0x158D, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                        text(0x292F, ""), u8(0x2932, 0), ref(0x184C, atom)])


# --------------------------------------------------------------- document

def document(meta, body: bytes) -> bytes:
    m = bytearray(struct.pack(">II", 4, 4) + b"meta")
    for key, kind, value in meta:
        kb = key.encode()
        m += struct.pack(">II", 1, len(kb)) + kb
        if kind == "s":
            m += b"\x08" + encode_str(value)
        elif kind == "u8":
            m += b"\x01" + bytes([value])
        elif kind == "i":
            m += b"\x03" + struct.pack(">i", value)
        elif kind == "u":
            m += b"\x15" + value.bytes
    m += struct.pack(">I", 0)
    header = b"BtWg" + b"0003" + b"0002" + f"{DOC_VERSION:04x}".encode() + f"{BODY_OFFSET:08x}".encode() + b"0" * 18
    pad = BODY_OFFSET - 1 - len(header) - len(m)
    return bytes(header + m + b" " * pad + b"\n" + body)


def build() -> bytes:
    shader = (HERE / "bo_eq1_display.sksl").read_text(encoding="utf-8")

    # parameters
    freq = knob("FREQ", "Frequency", "Freq", 112, 20, note(20), note(20000), note(1000),
                domain=PITCH, engine=PITCH, unit=U_HZ, step=0.5)
    # stored in dB, the DSP gets linear amplitude (a dB unit on a LINEAR domain formats negative values as NaN)
    gain = knob("GAIN", "Gain", "Gain", 188, 20, -24.0, 24.0, 0.0, domain=DECIBEL, engine=LINEAR, unit=U_DB,
                origin=ORIGIN_CENTER)
    q = knob("Q", "Q", "Q", 264, 20, 0.1, 10.0, 0.7071, domain=LOG10)
    etype = choice("TYPE", "Type", "Type", 340, 20, ["Lo Shelf", "Hi Shelf", "Peak", "Tilt"], 2,
                   ["lowshelf.svg", "highshelf.svg", "bell.svg", ""] if COMPACT else None)
    # Tilt has no icon of Bitwig's: tilt_icons() draws ours inline over its button (nothing goes into Bitwig's folders)   # Nitro maps to its internal order
    keytrack = knob("KEYTRACK", "Key Tracking Amount", "Keytrack", 112, 120, 0.0, 2.0, 1.0, unit=U_PERCENT)
    freq_mod = knob("FREQ_MOD", "Frequency Modulation Amount", "Freq Mod", 188, 120, -1.0, 1.0, 0.0,
                    unit=U_MODULE_ST, origin=ORIGIN_CENTER)

    # Bitwig's standard Drive (as on its SVF): 0..2 in the cube-root domain = -inf..+18 dB, 0 dB default
    drive = knob("DRIVE", "Drive", "Drive", 188, 200, 0.0, 2.0, 1.0, domain=CUBE_ROOT, engine=LINEAR, unit=U_DB)

    # jacks and the key-tracking proxy
    jack_in = input_jack("IN", "Signal In", 36, 220)
    freq_in = input_jack("FREQ_IN", "Frequency In", 36, 300, ORANGE)
    key = pitch_proxy(36, 540, keytrack)

    core = nitro_atom(420, 220, [jack_in, freq_in, key, freq, gain, q, freq_mod, drive, etype])
    jack_out = output_jack("OUT", "Signal Out", 640, 220, core, 0)
    curve = drawing(640, 320, core, [1, 2], "EQ1_DISPLAY", shader)

    W, H = PANEL
    DISPLAY = (13, 17, 36, 12) if COMPACT else (14, 26, 42, 18)   # sides multiples of 6: tiles of 6 behind it
    # knobs evenly spaced: Frequency, Gain, Q at x = 15, 30, 45 (4 units apart), readouts centred below
    freq_mod_k = knob_item(freq_mod, (5, 14, 7, 7), K_SMALL, pie=ORANGE, tooltip="Frequency modulation amount")
    # key tracking as Bitwig's filters: grey icon, orange icon faded in by the amount, "200" icon above 100 %
    kt_on = image("keytrack.svg", (5, 29, 7, 5), ORANGE, 0.0)
    kt_200 = image("keytrack_200.svg", (4, 29, 9, 5), ORANGE, 0.0)
    drive_k = knob_item(drive, (5, 5, 7, 7), K_SMALL, tooltip="Drive: input gain")
    if COMPACT:                                 # small knobs on the same centres, readouts right below
        main = [knob_item(a, (kx, 5, 7, 9), K_SMALL, S_LIGHTEST) for a, kx in ((freq, 15), (gain, 27), (q, 39))]
        freq_lab, gain_lab, q_lab = (label(n, (kx - 3, 12, 13, 4)) for n, kx in (("FREQ", 15), ("GAIN", 27), ("Q", 39)))
    else:
        main = [knob_item(a, (kx, 8, 11, 11), K_LARGE, S_LIGHTEST) for a, kx in ((freq, 15), (gain, 30), (q, 45))]
        freq_lab = label("FREQ", (13, 20, 15, 4))       # value readouts (expressions below)
        gain_lab = label("GAIN", (28, 20, 15, 4))
        q_lab = label("Q", (43, 20, 15, 4))
    tiles = colour_fill(DISPLAY)
    tilt = tilt_icons((43, 29, 3, 4)) if COMPACT else ()
    items = [
        port_item(jack_in, "Signal In", (0, 6, 5, 5), drive),
        drive_k,
        port_item(freq_in, "Frequency modulation in", (0, 15, 5, 5), freq_mod),
        freq_mod_k,
        knob_item(keytrack, (5, 23, 7, 7), K_SMALL, pie=ORANGE,
                  tooltip="Amount that pitch from device's incoming notes affects the frequency"),
        image("keytrack.svg", (5, 29, 7, 5)), kt_on, kt_200,
        # knob arcs reach ~3 units beyond their boxes: labels sit 2 units under the box (as Bitwig's SVF)
        main[0], freq_lab,
        main[1], gain_lab,
        main[2], q_lab,
        # the display: 51 x 17 = three 17-unit squares of the module's colour behind it (see the shader)
        *tiles, display_item(curve, DISPLAY),
        chooser(etype, (13, 29, 36, 4), "EQ type", label_style=1) if COMPACT else chooser(etype, (14, 46, 42, 5), "EQ type"),
        *tilt,
        port_item(jack_out, "Signal Out", (W - 5, 6, 5, 5)),
    ]
    root_item = Obj(0x691, [lst(0x184D, items), u8(0x1854, 1), flag(0x27E5, True), flag(0x27E6, True),
                            text(0x1862, NAME), flag(0x1863, True), u16(0x197A, INHERIT), u8(0x1865, 0)])
    expressions = [
        expression("DEVICE_NAME", root_item, A_TITLE),
        *([expression("TYPE != 3", tilt[0], A_VISIBLE), expression("TYPE == 3", tilt[1], A_VISIBLE)] if COMPACT else []),
        expression("FREQ_display", freq_lab, A_TEXT),
        expression("GAIN_display", gain_lab, A_TEXT),
        expression("Q_display", q_lab, A_TEXT),
        expression("KEYTRACK", kt_on, A_OPACITY),
        expression("KEYTRACK-1", kt_200, A_OPACITY),
        expression("FREQ_IN_connected", freq_mod_k, A_ENABLED),
        expression("IN_connected", drive_k, A_ENABLED),
        expression("IN_color", drive_k, A_PIE_COLOR),
        # the colour behind the curve only with the input connected: the browser's thumbnail has no cables and
        # draws no displays, so it would show the bare colour
        *[expression("IN_connected", t, A_VISIBLE) for t in tiles],
    ]
    panel = Obj(0x690, [text(0x1843, "Main"), obj(0x1844, root_item), u8(0x1858, W), u8(0x1859, H),
                        lst(0x1885, expressions)])

    # atoms that others refer to come first
    children = [freq, gain, q, etype, keytrack, freq_mod, drive, jack_in, freq_in, key, core, jack_out, curve]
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
    out = HERE / "out" / f"{NAME}.bwmodule"         # the repo's copy is ../bo EQ1.bwmodule
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(build())
    print(out, out.stat().st_size, "bytes, uuid", UUID)
