"""bo Convolution (was bo Conv): a stripped-down Convolution device as a Grid module (4 x 2 cells, fully wet).

Signal In -> Nitro down (4x Grid frames to one stereo frame, pre-delay) -> convolution_atom (Bitwig's engine
of the Convolution device; Tune linked to a knob) -> Nitro up -> Signal Out. The convolution panel item gives
the impulse display, browsing of Library/Impulses, drag and drop and the S / M / E handles.
Wet Gain feeds the engine's gain input (as in the device); Mix, Width and Brightness are left to other modules. Field ids and types from
bitwig.jar 6.1.7 (convolution_atom cqA / iYR / vcN, convolution_panel_item gIs / eJD / JoE).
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

NAME = "bo Convolution"   # renamed 6 Dec 2026 (UUID unchanged)
UUID_KEY = "bo-modules/bo-conv"                 # pinned
UUID = uuidlib.uuid5(uuidlib.NAMESPACE_URL, UUID_KEY)
CATEGORY = "Delay/FX"
CREATOR = "bo"
DESCRIPTION = "Convolution reverb: Bitwig's impulse engine, browser and envelope, fully wet."
KEYWORDS = "convolution impulse reverb IR"
REVISION = 20
STEREO2 = (2, 1, 0, "")         # audio port f32<2>: one stereo frame per call
PANEL = (71, 35)                 # 4 x 2 Grid cells
U_SECONDS = 3
K_NORMAL = 0                     # knob size NORMAL
U_SEMITONES = 5                  # value_unit SEMITONES
# Bitwig shows a value from its domain: PITCH stores a note number and shows it as Hz (EQ1's Freq), and the
# SEMITONES unit turns Hz back into a note number. So Tune is PITCH / PITCH / SEMITONES: it shows the stored
# -12 .. +12, and the engine (and the convolution atom's tune link) gets it unconverted.
# (LINEAR + SEMITONES showed the note of v Hz: 6.64 at 12, NaN below 0; SEMITONES_RELATIVE showed 12 log2 v;
# MODULE_SEMITONES shows 120 x the value.)


def convolution_atom(x, y, source, port=0, gain_source=None, gain_port=0, tune=None, env=None):
    """float_common_atoms.convolution_atom (class 4252): no impulse yet; the user browses one."""
    return Obj(0x109C, [
        # in-ports: 0 "in" (STEREO), 1 "gain" (MONO, Wet Gain); both required
        obj(0x1832, settings(x, y, [connection(source, port), connection(gain_source, gain_port)])),
        u8(0x25F, 3),                                               # channel_count STEREO (PARENT = OCTA in a Grid)
        u8(0x260, 0),                                               # atom: oversampling OS1X (relative)
        null(0x2FD1),                                               # preview_session
        null(0x2FD2),                                               # resource (the impulse)
        null(0x2FD3),                                               # playback_resource
        text(0x2FD4, "CONVOLUTION"),                                # preset_identifier
        text(0x2FD5, ""),                                           # resource_category_filter
        text(0x2FD6, ""),                                           # resource_creator_filter
        null(0x2FD7),                                               # browsing_session_state
        null(0x2FD8),                                               # engine_impulse
        flag(0x34DD, False),                                        # mono
        f64(0x3030, 0.0),                                           # tune (-12 .. 12)
        f64(0x3449, 1.0), f64(0x344A, 1.0), f64(0x344B, 1.0),       # start / mid / end level (0 .. 2)
        f64(0x34F5, 0.0), f64(0x344C, 0.5), f64(0x3476, 1.0),       # start / mid / end time (0 .. 1)
        ref(0x346F, tune) if tune else null(0x346F),                # tune_parameter: a decimal_value_atom
        *_links(env),                                               # start / mid / end level, start / mid / end time parameter
    ])


ENV_FIELDS = (("start_level", 0x3470), ("mid_level", 0x3471), ("end_level", 0x3479),
              ("start_time", 0x34F6), ("mid_time", 0x3472), ("end_time", 0x3473))


def _links(env):
    """The envelope / time-range parameter links (decimal_value_atoms, like tune_parameter), or none."""
    return [ref(fid, env[k]) if env and k in env else null(fid) for k, fid in ENV_FIELDS]


def convolution_item(atom, r, full=False):
    """convolution_panel_item (class 4259): panel_item + component_panel_item (data_model) + its own fields."""
    return Obj(0x10A3, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                        ref(0x184C, atom), u16(0x2FEA, INHERIT), flag(0x3517, full)])


def build() -> bytes:
    # The Grid packs 4 oversampled stereo frames as 8 channels; the convolution engine needs plain stereo:
    # Nitro down to one stereo frame per call, the engine as STEREO, Nitro back up.
    jack_in = input_jack("IN", "Signal In", 36, 220)
    predelay = knob("PREDELAY", "Pre-Delay", "Pre-Dly", 36, 120, 0.0, 0.5, 0.0, unit=U_SECONDS)
    wetgain = knob("VOLUME", "Volume", "Volume", 450, 120, 0.0, 1.0, 0.1 ** (1 / 3), domain=CUBE_ROOT, engine=LINEAR, unit=U_DB)   # stored as the cube root: -inf .. 0 dB, -20 dB default
    tune = knob("TUNE", "Tune", "Tune", 300, 120, -12.0, 12.0, 0.0, domain=PITCH, engine=PITCH, unit=U_SEMITONES, origin=ORIGIN_CENTER)
    # the display's S / M / E handles as knobs (automatable, modulatable), in the Inspector
    env = {
        "start_time": knob("START_TIME", "Start", "Start", 36, 320, 0.0, 1.0, 0.0, unit=U_PERCENT),
        "end_time": knob("END_TIME", "End", "End", 112, 320, 0.0, 1.0, 1.0, unit=U_PERCENT),
        "start_level": knob("START_LEVEL", "Start Level", "S Lvl", 188, 320, 0.0, 2.0, 1.0, unit=U_DB),
        "mid_level": knob("MID_LEVEL", "Mid Level", "M Lvl", 264, 320, 0.0, 2.0, 1.0, unit=U_DB),
        "end_level": knob("END_LEVEL", "End Level", "E Lvl", 340, 320, 0.0, 2.0, 1.0, unit=U_DB),
        "mid_time": knob("MID_TIME", "Mid Time", "M Time", 416, 320, 0.0, 1.0, 0.5, unit=U_PERCENT),
    }
    # the display's edit mode, as in the device: a panel-only boolean (boolean_panel_value, class 0x6D7)
    edit_env = Obj(0x6D7, [obj(0x1832, settings(550, 120)), text(0x18F3, "EDIT_ENVELOPE"), flag(0x18F2, False)])
    down = nitro_atom(150, 220, (HERE / "conv_down.nitro").read_text(encoding="utf-8"),
                      [("input", AUDIO4, jack_in, 0), ("predelay", SCALAR, predelay, 0),
                       ("wetgain", SCALAR, wetgain, 0)],
                      [("output", STEREO2), ("gain", SCALAR)])
    conv = convolution_atom(300, 220, down, 0, down, 1, tune=tune, env=env)
    up = nitro_atom(450, 220, (HERE / "conv_up.nitro").read_text(encoding="utf-8"),
                    [("wet", STEREO2, conv, 0)], [("output", AUDIO4)])
    jack_out = output_jack("OUT", "Signal Out", 640, 220, up, 0)

    W, H = PANEL
    # ---- the display, rebuilt from the Convolution device's own panel (read from a live instance in Bitwig):
    # impulse item, time-range layer (yellow S / E handles and lines), envelope layer (red line through
    # S / M / E points), bottom bar (mode buttons, channels, length)
    YEL, RED_C, BLUE_C, LGREY = 2, 0, 4, 8          # panel colour ids (RED 0, YELLOW 2, BLUE 4, LIGHT_GREY 8)
    BRIGHT_DISPLAY = 3
    def grid_box(children, r, brightness=BRIGHT_DISPLAY, border=0, corner=0):
        return Obj(0x691, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           lst(0x184D, children), text(0x29B9, ""), u8(0x1854, border), u8(0x27E4, corner),
                           flag(0x27E5, False), flag(0x27E6, False), text(0x1862, ""), flag(0x1863, False),
                           u16(0x197A, 6), u8(0x1865, brightness)])
    def display(children, r=None, y_max=1.0, y_domain=0, y_unit=0, y_min=0.0):
        return Obj(0x70C, [obj(0x1852, grid_rect(*r)) if r else null(0x1852), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           lst(0x184D, children), text(0x29B9, ""), u8(0x1854, 0), u8(0x27E4, 0),
                           flag(0x27E5, False), flag(0x27E6, False), text(0x1862, ""), flag(0x1863, False),
                           u16(0x197A, 6), u8(0x1865, BRIGHT_DISPLAY),
                           f64(0x1968, 0.0), f64(0x1969, 1.0), u8(0x196A, 0), u8(0x196B, 1),      # x 0..1 linear, %
                           f64(0x196C, y_min), f64(0x196D, y_max), u8(0x196E, y_domain), u8(0x196F, y_unit),
                           flag(0x1A51, False), flag(0x2831, True), flag(0x2832, True), flag(0x2833, True),
                           flag(0x2834, True), flag(0x378F, False), flag(0x3686, False), flag(0x368D, False),
                           flag(0x368E, False), flag(0x368F, False)])
    def point(color, label_, cx=None, cy=None, ox=0.0, oy=0.0, style=0, interactive=True, interp=0):
        return Obj(0x70E, [null(0x1852), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           flag(0x1963, interactive), flag(0x2B6D, False), u16(0x1976, color),
                           text(0x2A1B, ""), text(0x2A88, ""), text(0x1960, label_),
                           f64(0x1964, ox), f64(0x1965, oy),
                           ref(0x1970, cx) if cx else null(0x1970), ref(0x1971, cy) if cy else null(0x1971),
                           flag(0x1A4A, True), u8(0x1AED, interp), f64(0x1AEE, 0.0), f64(0x1B4F, 1.0), f64(0x1B50, 1.0),
                           u8(0x351A, style)])
    def vline(color):
        return Obj(0x70F, [null(0x1852), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           flag(0x1963, False), flag(0x2B6D, False), u16(0x1976, color),
                           text(0x2A1B, ""), text(0x2A88, ""), f64(0x1961, 0.0), null(0x1967), null(0x35E7),
                           flag(0x1962, True), f64(0x35E8, 1.2), flag(0x35E9, False)])
    def line_through(points, color):
        return Obj(0x719, [null(0x1852), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           lst(0x184D, points), text(0x29B9, ""), u8(0x1854, 0), u8(0x27E4, 0),
                           flag(0x27E5, False), flag(0x27E6, False), text(0x1862, ""), flag(0x1863, False),
                           u16(0x197A, 6), u8(0x1865, BRIGHT_DISPLAY),
                           u16(0x1989, color), f64(0x1C4B, 2.0), flag(0x2835, False), flag(0x2AF8, False),
                           flag(0x2A86, False), flag(0x1A4B, True)])
    def mode_button(icon, color, invert, r):
        return Obj(0x6A6, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           ref(0x184C, edit_env), u8(0x2B04, 255), text(0x1861, ""), text(0x185F, icon),
                           u8(0x1860, 5), u8(0x187B, 1), flag(0x1998, invert), u16(0x1D67, color)])
    def text_item(r, color, align):
        return Obj(0x693, [obj(0x1852, grid_rect(*r)), text(0x184B, ""), u16(0x1978, color),
                           u8(0x1900, align), u8(0x1901, 1), u8(0x1C14, FONT_SMALL)])

    DW, DH = 47, 29                      # display box
    LAYER = (0, 5, DW, 19)               # between the impulse name and the bottom bar
    conv_item = convolution_item(conv, (0, 0, DW, DH))
    line_s, line_e = vline(YEL), vline(YEL)
    COSINE = 5                           # point_interpolation (the device: S linear, M and E cosine)
    def env_curve(interactive=True):
        pts = [point(RED_C, "S", cy=env["start_level"], ox=0.0, interactive=interactive),
               point(RED_C, "M", cx=env["mid_time"], cy=env["mid_level"], interp=COSINE, interactive=interactive),
               point(RED_C, "E", cy=env["end_level"], ox=1.0, interp=COSINE, interactive=interactive)]
        return line_through(pts, RED_C), pts
    # the dB scale behind the envelope: a nested display in the cube-root / dB domain with only its y axis
    axes = Obj(0x70D, [null(0x1852), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                       flag(0x1AE8, False), flag(0x1AE9, True), flag(0x1AEA, True), flag(0x1AEB, True),
                       flag(0x1974, True), flag(0x1975, True), flag(0x1A3A, False)])
    # The device's scale is a cube-root / dB display (+10 … −60); its lower limit is ignored and at 2 cells
    # high −40 and −60 collide. Here: a DECIBEL-domain display (limits in dB) from −36 to +6 dB.
    db_scale = display([axes], None, y_max=6.0, y_domain=1, y_unit=2, y_min=-36.0)   # DECIBEL, DECIBEL
    env_line, env_pts = env_curve()
    envelope = display([db_scale, env_line], LAYER, y_max=2.0)
    bounds = display([line_s, line_e,
                      point(YEL, "S", cx=env["start_time"], oy=1.0, style=2),
                      point(YEL, "E", cx=env["end_time"], oy=1.0, style=3)], LAYER)
    b_bounds = mode_button("bounds.svg", YEL, True, (1, 0, 5, 5))
    b_env = mode_button("automation.svg", RED_C, False, (6, 0, 5, 5))
    env_dot = image("map_modulation_circle.svg", (9, 0, 3, 3), RED_C)
    t_ch = text_item((17, 0, 12, 5), LGREY, 1)
    t_len = text_item((29, 0, 17, 5), LGREY, 2)
    t_len_tuned = text_item((29, 0, 17, 5), BLUE_C, 2)
    bar = grid_box([b_bounds, b_env, env_dot, t_ch, t_len, t_len_tuned], (0, DH - 5, DW, 5))
    display_box = grid_box([conv_item, envelope, bounds, bar], (18, 4, DW, DH), corner=1)
    LENGTH = '((CONVOLUTION_DURATION * (END_TIME - START_TIME))/(TUNE/12.0).exp2).formatTime'
    display_expr = [
        expression("!EDIT_ENVELOPE&&CONVOLUTION_LOADED", bounds, 0x18A5),
        expression("EDIT_ENVELOPE&&CONVOLUTION_LOADED", envelope, 0x18A5),
        expression("!EDIT_ENVELOPE", conv_item, 0x3517),                 # show_full_range in time mode
        expression("START_TIME", line_s, 0x1961),
        expression("MID_TIME", env_pts[0], 0x2B6D),                     # as in the device
        expression("END_TIME", line_e, 0x1961),
        expression("CONVOLUTION_LOADED", bar, 0x18A5),
        expression("(START_LEVEL!=1||MID_LEVEL!=1||END_LEVEL!=1)", env_dot, 0x18A5),
        expression('CONVOLUTION_CHANNELS + " ch"', t_ch, 0x184B),
        expression(LENGTH + ' + (TUNE != 0 ? "*" : "")', t_len, 0x184B),
        expression(LENGTH + ' + (TUNE != 0 ? "*" : "")', t_len_tuned, 0x184B),
        expression("TUNE==0", t_len, 0x18A5),
        expression("TUNE!=0", t_len_tuned, 0x18A5),
    ]
    items = [
        port_item(jack_in, "Signal In", (0, 6, 5, 5)),
        display_box,
        port_item(jack_out, "Signal Out", (W - 5, 6, 5, 5)),
        # one column of small light knobs between the input port and the display, names right below (rows as bo Verb), so the
        # display gets the rest of the width: Bitwig's widget centres the impulse name and doesn't truncate it
        knob_item(tune, (7, 4, 7, 8), K_SMALL, S_LIGHTEST, tooltip="Tune: impulse pitch, semitones"),
        label("Tune", (5, 10, 11, 4), font=FONT_SMALL),
        knob_item(predelay, (7, 14, 7, 8), K_SMALL, S_LIGHTEST, tooltip="Pre-Delay"),
        label("Pre-Delay", (2, 20, 17, 4), font=FONT_SMALL),
        knob_item(wetgain, (7, 24, 7, 8), K_SMALL, S_LIGHTEST, tooltip="Volume: the engine's wet gain"),
        label("Volume", (5, 30, 11, 4), font=FONT_SMALL),
    ]
    root_item = Obj(0x691, [lst(0x184D, items), u8(0x1854, 1), flag(0x27E5, False), flag(0x27E6, False),
                            text(0x1862, NAME), flag(0x1863, True), u16(0x197A, INHERIT), u8(0x1865, 3)])
    panel = Obj(0x690, [text(0x1843, "Main"), obj(0x1844, root_item), u8(0x1858, W), u8(0x1859, H),
                        lst(0x1885, [expression("DEVICE_NAME", root_item, A_TITLE), *display_expr])])
    # Inspector, copied from the Convolution device's own Inspector panel (read from a live instance in Bitwig):
    # number fields in display style, times yellow with the time in ms as their text, levels red
    IW, IH = 39, 47
    YELLOW, RED_C, GREY_C = 2, 0, 13
    NF_IN_DISPLAY, ALIGN_LEFT, ALIGN_RIGHT = 1, 0, 2
    def field(atom, r, color):
        return Obj(0x6B1, [obj(0x1852, grid_rect(*r)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                           ref(0x184C, atom), u8(0x2B04, 255),
                           u8(0x198C, NF_IN_DISPLAY),    # style IN_DISPLAY
                           flag(0x19B5, False),          # show_value_bar
                           u16(0x1D66, color),
                           u8(0x272D, ALIGN_RIGHT),      # text_alignment
                           text(0x2732, ""),             # value_text (set by an expression for the times)
                           flag(0x279E, False), flag(0x2836, False)])   # multi, is_integer
    def lab(t, x, y, w, h, color):
        return Obj(0x693, [obj(0x1852, grid_rect(x, y, w, h)), text(0x184B, t), u16(0x1978, color),
                           u8(0x1900, ALIGN_LEFT), u8(0x1901, 1)])
    f_start = field(env["start_time"], (22, 6, 15, 5), YELLOW)
    f_end = field(env["end_time"], (22, 11, 15, 5), YELLOW)
    insp_items = [lab("Time Range", 2, 0, 23, 6, LIGHT_GREY),
                  lab("Start", 2, 6, 5, 5, GREY_C), f_start,
                  lab("End", 2, 11, 5, 5, GREY_C), f_end,
                  lab("Volume Envelope", 2, 17, 23, 6, LIGHT_GREY),
                  lab("Start", 2, 23, 5, 5, GREY_C), field(env["start_level"], (25, 23, 12, 5), RED_C),
                  lab("Mid", 2, 28, 5, 5, GREY_C), field(env["mid_time"], (13, 28, 12, 5), RED_C),
                  field(env["mid_level"], (25, 28, 12, 5), RED_C),
                  lab("End", 2, 33, 5, 5, GREY_C), field(env["end_level"], (25, 33, 12, 5), RED_C)]
    # Reduce to Stereo: a checkbox on the convolution atom's own "mono" field (attribute 0x34DD),
    # enabled only for impulses with more than 2 channels (as in the device)
    mono = Obj(0x6A6, [obj(0x1852, grid_rect(2, 40, 28, 5)), flag(0x18A5, True), flag(0x18A6, True), text(0x1AD3, ""),
                       ref(0x184C, conv), u16(0x2B04, 0x34DD), text(0x1861, "Reduce to Stereo"),
                       u8(0x1860, 4),            # style CHECKBOX
                       u8(0x187B, 0),            # label_style TEXT
                       u16(0x1D67, INHERIT)])
    insp_items.append(mono)
    insp_expr = [expression("(START_TIME*CONVOLUTION_DURATION).formatTime", f_start, 0x2732),
                 expression("(END_TIME*CONVOLUTION_DURATION).formatTime", f_end, 0x2732),
                 expression("CONVOLUTION_CHANNELS > 2", mono, 0x18A6)]
    insp_root = Obj(0x691, [lst(0x184D, insp_items), u8(0x1854, 1), flag(0x27E5, False), flag(0x27E6, False),
                            text(0x1862, ""), flag(0x1863, False), u16(0x197A, INHERIT), u8(0x1865, 3)])
    insp = Obj(0x690, [text(0x1843, "Inspector"), obj(0x1844, insp_root), u8(0x1858, IW), u8(0x1859, IH), lst(0x1885, insp_expr)])

    root = Obj(0x770, [
        null(0x1832), lst(0xAD, [jack_in, predelay, tune, wetgain, *env.values(), edit_env, down, conv, up, jack_out]),
        lst(0x1845, [panel, insp]), ref(0x265C, insp),   # inspector_panel lst(0xB1, []), lst(0xB2, []),
        u8(0x19A6, 0), u8(0x2B27, 11), u8(0x2B66, 1), u8(0x354F, REVISION),
        uuidf(0x18E1, UUID), text(0x18E2, NAME), text(0x18E3, DESCRIPTION), text(0x18E4, CREATOR),
        text(0x18E6, KEYWORDS), text(0x18E7, CATEGORY), flag(0x18E8, True), u8(0x2644, 0), u8(0x2803, 0),
    ])
    body = bwobj.write_body(root)
    meta = [
        ("application_version_name", "s", "6.1.7"), ("branch", "s", ""), ("comment", "s", ""),
        ("creator", "s", CREATOR), ("device_category", "s", CATEGORY), ("device_description", "s", DESCRIPTION),
        ("device_id", "s", f"module:{UUID}"), ("device_name", "s", NAME),
        ("revision_id", "s", hashlib.sha1(body).hexdigest()), ("tags", "s", KEYWORDS),
        ("type", "s", "application/bitwig-module"),
        ("device_uuid", "u", UUID), ("revision_no", "i", REVISION), ("sort_order", "u8", 0),
    ]
    return document(meta, body)


if __name__ == "__main__":
    out = HERE / "out" / f"{NAME}.bwmodule"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(build())
    print(out, out.stat().st_size, "bytes, uuid", UUID)
