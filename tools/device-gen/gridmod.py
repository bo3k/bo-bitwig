"""Helpers for Grid modules (.bwmodule): atoms, panel items, the document. Used by the bo Grid modules' builders.

Field ids and enum codes: bitwig.jar 6.1.7 and Bitwig's own modules (read from live instances with bo Grid MCP);
the format is tested by Polarity's Grid modules and bo EQ1. See BUILDING.md, "Grid modules".
"""
import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bwobj  # noqa: E402,F401
from bwobj import Obj, Ref, Field, encode_str  # noqa: E402
from bwgen import u8, u16, i32, flag, f64, text, obj, null, ref, lst, uuidf, blob, desktop  # noqa: E402

DOC_VERSION, BODY_OFFSET = 0x00CA, 0x16ED       # Bitwig 6.1.7's modules

# enum codes as stored (bitwig.jar 6.1.7 / bwgen)
LINEAR, DECIBEL, PITCH, LOG10, CUBE_ROOT = 0, 1, 2, 3, 5   # value domain
U_NONE, U_PERCENT, U_DB, U_HZ, U_MODULE_ST = 0, 1, 2, 4, 17
ORIGIN_MIN, ORIGIN_CENTER = 0, 2
K_SMALL, K_LARGE, K_HUGE = 1, 2, 3              # knob size
S_NORMAL, S_LIGHTEST = 0, 2                     # knob style
RED, ORANGE, WHITE, LIGHT_GREY, GREY, INHERIT = 0, 1, 6, 8, 13, 998
SIGNAL_COLOR = 998


def note(hz):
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
            lo, hi, default = math.log10(lo), math.log10(hi), math.log10(default)
    vt = Obj(0x7B, [f64(0x124, lo), f64(0x125, hi), f64(0x37B, default), u8(0x126, domain), u8(0x127, engine),
                    u8(0xBC6, origin), f64(0x7C4, step), u8(0x128, unit), flag(0x1151, True), flag(0x1152, True)])
    return Obj(0x121, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2BD, ident),
                       text(0x176, name), text(0x335, short), flag(0x2941, False), obj(0x2BE, vt),
                       flag(0x1D41, True), flag(0x1D42, True), f64(0x2C8, default)])


def choice(ident, name, short, x, y, options, default):          # indexed_value_atom
    items = [Obj(0x102, [u8(0x28A, i), text(0x28B, o), text(0x265F, ""), text(0x2660, ""), flag(0x2A2B, False)])
             for i, o in enumerate(options)]
    vt = Obj(0x9B, [lst(0x189, items), u8(0x1B2E, default), flag(0x411B, False)])
    return Obj(0xB4, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2BD, ident),
                      text(0x176, name), text(0x335, short), flag(0x2941, False), text(0xEF2, ""),
                      obj(0x2BE, vt), flag(0x1D41, True), flag(0x1D42, True), u8(0x1C9, default)])


def toggle(ident, name, x, y, default=False):                    # boolean_value_atom
    vt = Obj(0xC6, [text(0x1293, ""), flag(0x1B2D, default)])
    return Obj(0x57, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2BD, ident),
                      text(0x176, name), text(0x335, ""), flag(0x2941, False), obj(0x2BE, vt),
                      flag(0x1D41, True), flag(0x1D42, True), flag(0xD2, default)])


def pitch_proxy(x, y, amount):                                   # device_input_proxy_atom: voice pitch x amount
    return Obj(0xCE4, [obj(0x1832, settings(x, y)), u8(0x25F, 0), u8(0x260, 0), text(0x2642, "PITCH_IN"),
                       flag(0x2837, False), flag(0x34BD, False), ref(0x293B, amount)])


def port_descriptor(name, channels, index, is_input, kind=1, event_size=0, event_type=""):
    return Obj(0x97C, [text(0x216D, name), text(0x216E, ""), u8(0x216F, channels), u8(0x2170, index),
                       u8(0x2171, kind), flag(0x2172, is_input), flag(0x2757, False), i32(0x2173, 0xFFFFFF),
                       flag(0x2174, False), u8(0x2175, event_size), text(0x2176, event_type)])


# Nitro port kinds: (channels, kind, event size, event type)
AUDIO4 = (8, 1, 0, "")          # audio_inport/outport f32<2>[4]: a Grid signal
SCALAR = (1, 1, 0, "")          # audio_inport f32: a knob
VEC4 = (4, 1, 0, "")            # audio_outport f32<4>: values for a drawing
INT = (0, 3, 4, "i32")          # value_inport i32: a choice
BOOL = (0, 3, 1, "i1")          # value_inport bool: a toggle, or a jack's "connected" (its out port 1)


def nitro_atom(x, y, src, inputs, outputs):
    """src: Nitro source; inputs: [(name, kind, source atom, source port)]; outputs: [(name, kind)]; in declaration order."""
    conns = [connection(a, p) for _, _, a, p in inputs]
    return Obj(0x6B9, [obj(0x1832, settings(x, y, conns)), u8(0x25F, 0), u8(0x260, 0),
                       text(0x2C5D, ""), blob(0x28B5, b"\x00" + src.encode("utf-8")),
                       flag(0x3918, False), flag(0x2C60, False), u8(0x19A7, 0), lst(0x26F4, []),
                       lst(0x3D8C, [_port(n, k, i, True) for i, (n, k, _, _) in enumerate(inputs)]),
                       lst(0x3D8D, [_port(n, k, i, False) for i, (n, k) in enumerate(outputs)])])


def _port(name, kind, index, is_input):
    channels, k, size, etype = kind
    return port_descriptor(name, channels, index, is_input, k, size, etype)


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


FONT_SMALL = 2                                   # panel_font_style: NORMAL 0, BOLD 1, SMALL 2, ITALIC 3


def label(txt, r, color=LIGHT_GREY, font=None):                  # text label, centred
    fields = [obj(0x1852, grid_rect(*r)), text(0x184B, txt), u16(0x1978, color), u8(0x1900, 1), u8(0x1901, 1)]
    if font is not None:
        fields.append(u8(0x1C14, font))          # label_panel_item.font (Yti, field 7188)
    return Obj(0x693, fields)


def image(svg, r, color=LIGHT_GREY, opacity=1.0):               # one of Bitwig's own icons
    # 0x1872 = filename (one of Bitwig's icons), 0x1873 = svg_data (inline SVG)
    return Obj(0x6B7, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                       text(0x1872, svg), text(0x1873, ""), u16(0x1979, color), f64(0x1A6F, 1.0), f64(0x1A70, opacity)])


ICON_SCALE_MAX = 16.0                            # Bitwig: an image item's scale is 0.1 .. 16


def colour_fill(r, color=INHERIT):
    """Squares in the module's colour (INHERIT follows the colour picked in the Inspector), tiling r.
    Put them behind a drawing that is opaque except where the colour should show: a drawing cannot read the
    module's colour. Bitwig tints only its own icons, and finds panel icons in resources/icons/device/ only
    (inline SVG is drawn as it is; resources/icons/stop.svg is not found). blockade.svg there is a filled square
    over its whole 15 x 15 px frame; at 4 px per panel unit a square of side s units needs the scale 4 s / 15,
    at most 16 (s <= 60). The tiles are the largest squares whose side divides both w and h."""
    import math
    x, y, w, h = r
    g = math.gcd(w, h)
    side = max(d for d in range(1, g + 1) if g % d == 0 and d * 4 / 15 <= ICON_SCALE_MAX)
    assert side * 4 / 15 >= 0.1, r
    items = []
    for j in range(h // side):
        for i in range(w // side):
            items.append(Obj(0x6B7, [obj(0x1852, grid_rect(x + i * side, y + j * side, side, side)),
                                     flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                                     text(0x1872, "blockade.svg"), text(0x1873, ""), u16(0x1979, color),
                                     f64(0x1A6F, side * 4 / 15), f64(0x1A70, 1.0)]))
    return items


def chooser(atom, r, tooltip=""):                                # button_group_chooser_panel_item, text labels
    return Obj(0x6B0, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, tooltip),
                       text(0x292F, ""), u8(0x2932, 0), ref(0x184C, atom), u16(0x2B04, 0x1C9),
                       flag(0x186F, True), u8(0x1870, 0), u8(0x1871, 0), u8(0x1D7C, 6), u16(0x279F, INHERIT)])


def expression(expr, item, attribute):                          # panel_expression: drives one attribute of an item
    return Obj(0x6C0, [text(0x1882, expr), ref(0x1883, item), u16(0x18AC, attribute)])


# panel item attributes driven by expressions (field ids, as Bitwig's SVF uses them)
A_TITLE, A_TEXT, A_OPACITY, A_ENABLED, A_PIE_COLOR = 0x1862, 0x184B, 0x1A70, 0x18A6, 0x1B91
A_VISIBLE = 0x18A5      # is_visible: takes a boolean expression (opacity takes a number: a boolean there crashes Bitwig)


def toggle_item(atom, title, r, tooltip=""):                     # toggle button with a text title
    return Obj(0x6A6, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, tooltip),
                       ref(0x184C, atom), u8(0x2B04, 255), text(0x1861, title), u8(0x1860, 0), u8(0x187B, 0),
                       u16(0x1D67, INHERIT)])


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


