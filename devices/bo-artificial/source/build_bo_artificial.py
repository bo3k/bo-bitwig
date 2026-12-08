"""bo Artificial (was bo ADT Advance; the plain one, without the advance, later): artificial double tracking (Abbey Road tape method).
Build: PYTHONPATH=<bitwig-nitro-tools>/src python3 build_bo_artificial.py
Writes out/bo Artificial.bwdevice and out/bo Artificial Btn.bwdevice; the DSP is bo_artificial.nitro, the drawings bo_artificial_*.sksl.
bo Artificial delays the source by ADVANCE samples and reports them to Bitwig, which delays the other
tracks to match: the doubles can play ahead of the source, up to 20 ms at 48 kHz. Plain bo ADT (advance 0,
no latency, doubles only lag) is the same code with ADVANCE_SAMPLES = 0."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
# bwgen: the repo layout (devices/bo-artificial/source -> tools/device-gen), else bo-device-tools (one level up)
for _gen in (HERE.parents[2] / "tools" / "device-gen", HERE.parents[1]):
    if (_gen / "bwgen.py").exists():
        sys.path.insert(0, str(_gen))
        break
from bwgen import Device, ButtonStyle, Origin, Domain  # noqa: E402


ADVANCE = 960      # samples: 20 ms at 48 kHz, 21.8 at 44.1, 10 at 96
# The shaders get screen pixels. Each drawing works out Bitwig's interface scale from its own view size:
# UI_SCALE in a shader becomes (iResolution.x / <the drawing's width in panel pixels at 100 %>), see ui_scale().


BUTTON_GREY = 0.24  # the patch behind buttons and button groups (the panel is 0.078)
DROP_GREY = 0.16    # the patch behind dropdowns


BG_TOP, BG_BOTTOM = 0.15, 0.035   # the panel's background: dark grey at the top to near black at the bottom


def png_without_c2pa(path):
    """The PNG's bytes without a C2PA provenance chunk (caBX), which some file transfers add: the device
    then embeds exactly the original picture."""
    import struct
    data = path.read_bytes()
    out, i = bytearray(data[:8]), 8
    while i < len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        if data[i + 4:i + 8] != b"caBX":
            out += data[i:i + 12 + n]
        i += 12 + n
    return bytes(out)


def shader(name):
    return (HERE / name).read_text() \
        .replace("BG_TOP", f"{BG_TOP:.3f}").replace("BG_BOTTOM", f"{BG_BOTTOM:.3f}")


def ui_scale(dev):
    """Every drawing follows Bitwig's interface scale (100 %, 125 %, 150 % ...): iResolution is the drawing's
    view size in screen pixels, its rect is in units of 4 panel pixels. (Until revision 2 the scale was fixed
    at 1.25 at build time, and the drawings were misplaced at any other scale.)"""
    for d_ in dev.displays:
        assert "UI_SCALE" in d_.shader, d_.id
        d_.shader = d_.shader.replace("UI_SCALE", f"(iResolution.x / {d_.rect[2] * 4}.)")


def bo_artificial(advance=ADVANCE, logo_button=False) -> Device:
    """logo_button: the layout is an on/off switch with a single button under the logo (test build "bo Artificial
    Btn", its own UUID); otherwise a Tape/Vari choice with a menu under the logo."""
    base = "bo Artificial" if advance else "bo ADT"   # (the plain one gets its name when it is derived)
    # The UUID is pinned here and never derived from the display name: dropping " Btn" from the name must not
    # give the button build the menu build's UUID (LAYOUT bool vs i32 under one UUID crashes Bitwig on load).
    uuid_key = "bo-devices/" + base.lower().replace(" ", "-") + ("-btn" if logo_button else "")
    name = base   # the logo-button layout is the bo Artificial (it was the "Btn" test build)
    dev = Device(
        name=name,
        creator="bo",
        uuid_key=uuid_key,
        nitro=(HERE / "bo_artificial.nitro").read_text().replace("ADVANCE_SAMPLES", str(int(advance)))
                  .replace("value_inport<bool> layout;", "value_inport<bool> layout;" if logo_button else "value_inport<i32> layout; "),
        description="Artificial double tracking, after the Abbey Road tape method: one or two doubles that drift "
                    "in time and pitch (varispeed, LFO free or tempo-synced, wow, flutter), drive, pan, bass mono",
        revision=3,           # 3: safety (NaN-proof input and knobs, history read only where written, reset, watchdog); 2: the drawings follow Bitwig's interface scale
        prevent_sleep=True,   # the large Varispeed and the displays follow the controls without audio
        tags="adt double tracking doubler tape varispeed chorus vocal width",
        panel_size=(138, 53),
    )
    dev.reported_latency = advance
    # background: near black, with the spool's left half at the right edge; a drawing under the controls
    # (not an overlay), turned by the DSP (ui_r)
    dev.display(shader("bo_artificial_spool.sksl"), rect=(0, 0, 138, 53), inputs=["ui_r"], id="BO_ARTIFICIAL_SPOOL")

    # Layout (units of 4 px), 138 x 53, on near black; the spool's left half takes x 114..138:
    #   Shape  Sync Cycle  mod     Source  Double   Varispeed Range Warp
    #   [modulation display]                        [   time display   ]
    #   speed wow flutter          Src Pan Dbl Pan  [1 Double|2 Doubles]       (spool)
    #                              Src Drv Dbl Drv  bass freq [In]   Output   (right edges with the display)
    #                              [Ø][M]  [Ø][M]   [Bass Mono]     [Mono]
    def toggle(*a, **k):   # every button in Bitwig's dark "display button" style (style 1)
        dev.toggle(*a, style=ButtonStyle.DISPLAY_BUTTON, **k)
    dev.knob_style = 1   # Bitwig's lighter (bright grey) knobs
    S = (10, 10)   # Source and Double knobs: a size smaller than the default 11 x 11
    BASE = 47      # the bottom row's baseline (buttons)

    # the modulation group, first: shape, tempo sync with its cycle, Mod (for a Bitwig modulator, shown only
    # in Modulator mode), its display, and the movement's small knobs
    M = 1
    dev.choice("shape", "Shape", ["Sine", "Triangle", "Random", "Modulator"], default=2, rect=(M, 2, 22, 4),
               tooltip="Movement of the doubles' delay over Range. Modulator: the Mod knob moves them; "
                       "put a Bitwig modulator on Mod")
    toggle("sync_on", "Sync", default=False, button=(M, 8, 9, 4), tooltip="Speed follows the project tempo")
    dev.choice("cycle", "Cycle", ["1/4 bar", "1/2 bar", "1 bar", "2 bars", "4 bars", "8 bars", "16 bars"], default=2,
               rect=(M + 10, 8, 12, 4), tooltip="With Sync: one full movement cycle (4/4)")
    dev.param("mod_in", "Mod", -100, 100, 0, unit_text="%", origin=Origin.CENTER, knob=(M + 23, 2, 11, 10), knob_size=1)
    msh = shader("bo_artificial_moddisplay.sksl")
    for j in range(3):   # three drawings side by side, 12 points each, as wide as Shape and Mod together
        dev.display(msh, rect=(M + 11 * j, 16, 11, 10), inputs=[f"ui_m{3 * j}", f"ui_m{3 * j + 1}", f"ui_m{3 * j + 2}"],
                    id=f"BO_ARTIFICIAL_MOD_{j}", overlay=True)
    dev.param("speed", "Speed", 0.02, 10, 0.3, unit_text="Hz", domain=Domain.CUBE_ROOT, knob=(M, 29, 11, 10), knob_size=1)
    dev.param("wow", "Wow", 0, 100, 25, unit_text="%", knob=(M + 10, 29, 11, 10), knob_size=1)
    dev.param("flutter", "Flutter", 0, 100, 15, unit_text="%", knob=(M + 20, 29, 11, 10), knob_size=1)

    # source and double
    X = 40
    dev.param("src_level", "Source", -60, 12, 0, unit_text="dB", knob=(X, 2) + S)
    dev.param("src_pan", "Src Pan", -100, 100, -40, unit_text="%", origin=Origin.CENTER, knob=(X, 17) + S)
    dev.param("src_drive", "Src Drive", 0, 24, 0, unit_text="dB", knob=(X, 32) + S)
    dev.param("dbl_level", "Double", -60, 12, -4, unit_text="dB", knob=(X + 14, 2) + S)
    dev.param("dbl_pan", "Dbl Pan", -100, 100, 40, unit_text="%", origin=Origin.CENTER, knob=(X + 14, 17) + S)
    dev.param("dbl_drive", "Dbl Drive", 0, 24, 3, unit_text="dB", knob=(X + 14, 32) + S)
    toggle("src_phase", "Ø", default=False, button=(X, BASE, 5, 4), tooltip="Source: invert polarity")
    toggle("src_mute", "M", default=False, button=(X + 6, BASE, 5, 4), tooltip="Source: mute")
    toggle("dbl_phase", "Ø", default=False, button=(X + 14, BASE, 5, 4), tooltip="Double: invert polarity (phasing when close to the source)")
    toggle("dbl_mute", "M", default=False, button=(X + 20, BASE, 5, 4), tooltip="Double: mute")

    # timing: varispeed, range, warp, the display of where the doubles sit in time, the doubles;
    # under them bass freq. with bass mono, and the output with the input choice and the mono check
    T = 72
    dev.param("varispeed", "Varispeed", -20 if advance else 0, 40, 15, unit_text="ms", knob=(T - 1, 2, 13, 11))  # wide enough for its label
    dev.param("depth_ms", "Range", 0, 20, 4, unit_text="ms", knob=(T + 14, 2))
    dev.param("warp", "Warp", -100, 100, 0, unit_text="%", origin=Origin.CENTER, knob=(T + 28, 2))
    dev.display(shader("bo_artificial_display.sksl").replace("DISPLAY_Y", "64."), rect=(T, 16, 39, 10), inputs=["ui_a"],
                id="BO_ARTIFICIAL_DISPLAY", overlay=True)
    dev.choice("doubles", "Doubles", ["1 Double", "2 Doubles"], default=0, rect=(T, 28, 39, 4), buttons=True,
               tooltip="Two doubles: the second moves on its own and sits at the opposite pan")
    dev.param("bass_freq", "Bass Freq.", 40, 400, 120, unit_text="Hz", domain=Domain.CUBE_ROOT,
              knob=(T + 1, 35, 13, 10), knob_size=1)
    toggle("bass_mono", "Bass Mono", default=False, button=(T, BASE, 16, 4),
               tooltip="Sums the lows below Bass Freq. to mono")
    dev.param("output", "Output", -24, 12, 0, unit_text="dB", origin=Origin.CENTER, knob=(T + 28, 35, 11, 10), knob_size=1)
    # the input: short, between bass and output; Stereo shows Bitwig's stereo icon
    dev.choice("input_mode", "Input", ["L+R", "L", "R", ("", "stereo.svg")], default=0, rect=(T + 17, 41, 10, 4),
               tooltip="Source: left and right summed to mono, one side, or stereo")
    toggle("mono_check", "Mono", default=False, button=(T + 28, BASE, 11, 4), tooltip="Mono check: hear the sum of left and right")

    # a margin on the left: everything but the spool one unit to the right
    for p_ in dev.params:
        if hasattr(p_, "knob"):
            p_.knob = (p_.knob[0] + 1,) + tuple(p_.knob[1:])
        elif hasattr(p_, "button"):
            p_.button = (p_.button[0] + 1,) + tuple(p_.button[1:])
        elif hasattr(p_, "rect"):
            p_.rect = (p_.rect[0] + 1,) + tuple(p_.rect[1:])
    for d_ in dev.displays:
        if d_.id != "BO_ARTIFICIAL_SPOOL":
            d_.rect = (d_.rect[0] + 1,) + tuple(d_.rect[1:])

    # lighter patches behind the buttons and dropdowns, drawn by the background shader (the dark "display"
    # styles let them show through): the shader gets their rectangles in panel pixels
    rects = []
    for p_ in dev.params:
        if hasattr(p_, "knob"):
            continue
        r_ = getattr(p_, "button", None) or getattr(p_, "rect", None)
        drop = hasattr(p_, "options") and not getattr(p_, "buttons", False)   # a dropdown (not a button group)
        rects.append((tuple(4 * v for v in r_[:4]), DROP_GREY if drop else BUTTON_GREY))
    code = "\n".join(f"    col = patch(fc, float4({x}., {y}., {w}., {h}.), float3({g:.3f}), col);"
                      for (x, y, w, h), g in rects)
    for d_ in dev.displays:
        if d_.id == "BO_ARTIFICIAL_SPOOL":
            d_.shader = d_.shader.replace("    // PATCHES", code)

    # ---- the Vari layout (Inspector: Layout = Vari): no spool, centred on a large Varispeed. Every control that
    # moves gets a second panel item bound to the same parameter; panel rules show the Tape items with
    # LAYOUT off and the Vari items with LAYOUT on (items at the same place in both stay shared).
    #   [Shape][Sync][Cycle] mod   Source  [1 Double|2 Doubles]  Double   Output
    #   [modulation display]               VARISPEED (large)              [Mono]
    #                                                                     [In]
    #   speed wow flutter          Src Pan  Range      Warp     Dbl Pan   bass freq
    #                              Src Drv  [ time display ]    Dbl Drv   [Bass Mono]
    #                              [Ø][M]                       [Ø][M]
    VARI = {   # id -> (x, y, w, h[, knob size])
        "DOUBLES": (55, 2, 39, 4), "VARISPEED": (64, 9, 20, 20, 3), "DEPTH_MS": (58, 30, 11, 10, 1),
        "WARP": (80, 30, 11, 10, 1), "BO_ARTIFICIAL_DISPLAY": (55, 41, 39, 10),
        "DBL_LEVEL": (97, 2, 10, 10), "DBL_PAN": (97, 17, 10, 10), "DBL_DRIVE": (97, 32, 10, 10),
        "DBL_PHASE": (97, 47, 5, 4), "DBL_MUTE": (103, 47, 5, 4),
        "OUTPUT": (119, 2, 11, 11, 2), "MONO_CHECK": (114, 16, 21, 4), "INPUT_MODE": (119, 21, 11, 4),
        "BASS_FREQ": (118, 32, 13, 10, 2), "BASS_MONO": (114, 47, 21, 4),
    }
    # the logo, bottom left, in both layouts (art/logo.png); pictures go above the background drawings
    import base64
    LOGO = (2, 47, 24, 4)
    lu = "data:image/png;base64," + base64.b64encode(png_without_c2pa(HERE / "art" / "logo.png")).decode()
    dev.images.append((f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="96" '
                       f'height="16" viewBox="0 0 96 16"><image x="0" y="0" width="96" height="16" href="{lu}" '
                       f'xlink:href="{lu}"/></svg>', LOGO, 1000, 1.0, 1.0))
    dev.images_above_controls = True

    # Layout: on = Vari (default), off = Tape; no Inspector control. A single button hidden under the logo switches
    # it (pictures go above the controls, so a click on the logo reaches the button). An earlier try with a switch
    # failed because some of its rules were written in forms Bitwig rejects ("LAYOUT==false", "LAYOUT<0.5"), and
    # one rejected rule seems to stop all the panel's rules; "LAYOUT" and "!LAYOUT" are both valid.
    if logo_button:
        dev.toggle("layout", "", default=True, button=LOGO, style=ButtonStyle.DISPLAY_BUTTON,
                   tooltip="Layout: Vari / Tape")
    else:    # a Tape / Vari menu under the logo: a click on the logo opens it
        dev.choice("layout", "Layout", ["Tape", "Vari"], default=1, rect=LOGO, tooltip="Layout: Vari / Tape")
    # the Vari layout's large Varispeed: drawn over Bitwig's knob (an overlay drawing, fed the value by the DSP),
    # which keeps the mouse; its label, free text under the drawing
    VK = VARI["VARISPEED"]
    vk = shader("bo_artificial_vknob.sksl").replace("KNOB_Y0", f"{VK[1] * 4}.") \
        .replace("KNOB_VMIN", f"{-20 if advance else 0}.").replace("KNOB_VMAX", "40.")
    dev.display(vk, rect=VK[:4], inputs=["ui_r"], id="BO_ARTIFICIAL_VKNOB", overlay=True)
    dev.labels.append(("Varispeed", (VK[0], 27, VK[2], 4), 6, 1))   # close under the disc (the drawing is clear outside its circle)
    vbg = shader("bo_artificial_bg.sksl")
    vrects = []
    for p_ in dev.params:
        if getattr(p_, "inspector", False) or hasattr(p_, "knob"):
            continue
        r_ = VARI.get(p_.id, getattr(p_, "button", None) or getattr(p_, "rect", None))
        drop = hasattr(p_, "options") and not getattr(p_, "buttons", False)
        vrects.append((tuple(4 * v for v in r_[:4]), DROP_GREY if drop else BUTTON_GREY))
    vbg = vbg.replace("    // PATCHES", "\n".join(f"    col = patch(fc, float4({x}., {y}., {w}., {h}.), float3({g:.3f}), col);"
                                                for (x, y, w, h), g in vrects))
    dev.display(vbg, rect=(0, 0, 138, 53), inputs=["ui_r"], id="BO_ARTIFICIAL_VARI_BG")

    def post(root):
        from bwgen import text, ref, u16, i32, flag, rect as grect
        from bwobj import Obj, Field, Ref
        panel = root.get(0x1845)[0]
        items = panel.get(0x1844).get(0x184D)

        def clone(w):
            fs = []
            for f in w.fields:
                v = f.value
                if isinstance(v, Obj):
                    v = Obj(v.cls, [Field(q.fid, q.type, q.value) for q in v.fields])
                elif isinstance(v, Ref):
                    v = Ref(v.target)
                fs.append(Field(f.fid, f.type, v))
            return Obj(w.cls, fs)

        def key(w):
            try:
                return w.get(0x184C).target.get_str(0x2BD)
            except Exception:
                return None

        # dropdowns and button groups in their dark style 1 (popup_chooser 0x187A, button group 0x1D7C)
        for w in items:
            if w.cls == 0x6B2:
                w.field(0x187A).value = (1).to_bytes(1, "big")
                if key(w) == "INPUT_MODE":
                    w.field(0x1876).value = (2).to_bytes(1, "big")      # label style: text and icon
            if w.cls == 0x6B0:
                w.field(0x1D7C).value = (1).to_bytes(1, "big")

        rules = list(panel.get(0x1885) or [])

        def show(w, expr):
            rules.append(Obj(0x6C0, [text(0x1882, expr), ref(0x1883, w), u16(0x18AC, 0x18A5)]))
            rules.append(Obj(0x6C0, [text(0x1882, expr), ref(0x1883, w), u16(0x18AC, 0x18A6)]))

        TAPE, VARI_ON = ("!LAYOUT", "LAYOUT") if logo_button else ("LAYOUT==0", "LAYOUT==1")
        for w in items:      # the large Varispeed's label: Vari only
            if w.cls == 0x693 and w.get_str(0x184B) == "Varispeed":
                show(w, VARI_ON)
        extra = []
        for w in list(items):
            k = key(w)
            if k is None:
                continue
            cond = " && SHAPE==3" if k == "MOD_IN" else ""      # Mod: only in Modulator mode
            if k == "BO_ARTIFICIAL_SPOOL":
                show(w, TAPE)
            elif k in ("BO_ARTIFICIAL_VARI_BG", "BO_ARTIFICIAL_VKNOB"):
                show(w, VARI_ON)
            elif k in VARI:
                v = VARI[k]
                c = clone(w)
                c.field(0x1852).value = grect(*v[:4])
                if len(v) > 4:
                    c.field(0x184F).value = (v[4]).to_bytes(1, "big")      # knob size
                if k == "VARISPEED":
                    c.field(0x1861).value = text(0x1861, "").value      # its label is the free text below
                extra.append(c)
                show(w, TAPE + cond)
                show(c, VARI_ON + cond)
            elif cond:
                show(w, cond[4:])
        items.extend(extra)
        # the large Varispeed's drawing goes last, over the Vari clone of Bitwig's knob (added just above)
        vk_ = next(w for w in items if key(w) == "BO_ARTIFICIAL_VKNOB")
        items.remove(vk_)
        items.append(vk_)
        panel.field(0x1885).value = rules
    ui_scale(dev)
    dev.post_graph = post
    return dev


if __name__ == "__main__":
    for lb in (True,):   # the logo-button layout is the one device now
        dev = bo_artificial(logo_button=lb)
        out = HERE / "out" / f"{dev.name}.bwdevice"
        out.parent.mkdir(exist_ok=True)
        data = dev.build()
        out.write_bytes(data)
        print(f"{out.name}: {len(data)} bytes")
