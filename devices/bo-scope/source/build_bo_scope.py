"""Build "BO Scope.bwdevice": a pass-through device holding Bitwig's own oscilloscope (L on A, R on B).

    python build_bo_scope.py      -> out/BO Scope.bwdevice
    then tools/device-gen: theme_greys.py scope, scope_wiring.py (BUILDING.md)

Master Bo finds it by name and reads the oscilloscope's two sample buffers for its goniometer and
correlation meter.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools" / "device-gen"))  # bwgen, the device generator

from bwgen import Device  # noqa: E402
from bwobj import Obj  # noqa: E402
from bwgen import text, ref, u16  # noqa: E402

FONT_BOLD = 1


def bo_scope() -> Device:
    dev = Device(
        name="bo Scope",
        creator="bo",
        uuid_key="bo-devices/bo-scope",
        nitro=(HERE / "scope" / "bo_scope.nitro").read_text(),
        description="Goniometer source for Master Bo: passes the audio through and feeds L and R to Bitwig's own oscilloscope",
        tags="goniometer scope lissajous phase correlation stereo master",
        panel_size=(34, 53),
        prevent_sleep=True,
        revision=5,          # 2: the Stereo Tree (Mode Gonio / Tree); 3: analysers for bo Master's tree; 4: NaN-proof measurement, redesign on a sample-rate change, theme red; 5: the oscilloscope's time base and trigger are set (bo Master's goniometer on Apple Silicon)
        fft_order=13,        # the analysers: 8192-point FFT (5.9 Hz bins at 48 kHz)
    )
    # the oscilloscope's 11 inputs: A and B here. Frequency (<- sc_hz) and Trigger Index (<- Free) are
    # connected by scope_wiring.py after the build; ScaleA, ScaleB, Trigger Level, Hold off, Slope,
    # Show B and Note Trigger stay unconnected
    dev.scopes.append(["sc_l", "sc_r"] + [None] * 9)
    # Bitwig's spectrum analysers for bo Master's Stereo Tree, in this order: L, R, mid, side
    # (the oscilloscope's buffers hold its display's columns, not consecutive samples: no good for an FFT)
    for port in ("an_l", "an_r", "an_m", "an_s"):
        dev.spectra.append((port, None, 4.5))
    # its own panel: the goniometer's outline and the correlation (128 x 168 px at 100 %: plot, 22 px strip)
    dev.display((HERE / "scope" / "bo_scope_gonio.sksl").read_text(), rect=(1, 1, 32, 42),
                inputs=["ui_a", "ui_b", "ui_c"], id="BO_SCOPE_GONIO")
    # Gonio's labels (MODE==0) and the Stereo Tree's (MODE==1): L C R over the plot, frequencies at its left.
    # The drawing's tree plot (at 100 %): x 14 .. 124 px, y 18 .. 143 px of its 128 x 168 (20 Hz at the bottom)
    gonio_labels = [(t, (x, 1, 4, 4)) for t, x in (("L", 2), ("R", 28), ("M", 15))]
    tree_labels = [(t, (x, 1, 4, 4)) for t, x in (("L", 3), ("C", 16), ("R", 28))]
    import math
    for hz, t in ((100, "100"), (1000, "1k"), (10000, "10k")):
        px = 143 - 125 * math.log10(hz / 20) / 3
        tree_labels.append((t, (0, round(1 + px / 4 - 2), 5, 4)))
    for t, r in gonio_labels + tree_labels:
        dev.labels.append((t, r, 6, 1, FONT_BOLD))
    for t, x in (("-1", 1), ("0", 15), ("+1", 28)):
        dev.labels.append((t, (x, 43, 5, 4), 6, 1, FONT_BOLD))
    dev.toggle("show", "Display", default=True, button=(1, 47, 14, 5),
               tooltip="Draw here. Off: only this panel stops; bo Master's display goes on")
    dev.choice("mode", "Mode", ["Gonio", "Tree"], default=0, rect=(16, 47, 17, 5), buttons=True,
               tooltip="Gonio: the goniometer. Tree: the Stereo Tree, where each frequency sits between L and R and how wide it is")

    def rules(root):
        panel = root.get(0x1845)[0]
        items = panel.get(0x1844).get(0x184D)

        def label_at(t, r):
            for w in items:
                if w.cls == 0x693 and w.get_str(0x184B) == t:
                    rr = w.get(0x1852)
                    if tuple(rr.get_int(f) for f in (0x1847, 0x1848, 0x1849, 0x184A)) == tuple(r):
                        return w
            raise KeyError((t, r))
        exprs = list(panel.get(0x1885) or [])
        for group, n in ((gonio_labels, 0), (tree_labels, 1)):
            for t, r in group:
                exprs.append(Obj(0x6C0, [text(0x1882, f"MODE=={n}"), ref(0x1883, label_at(t, r)), u16(0x18AC, 0x18A5)]))
        panel.field(0x1885).value = exprs
        print(f"  mode: {len(exprs)} label rules")
    dev.post_graph = rules
    return dev


if __name__ == "__main__":
    out = HERE / "out" / "bo Scope.bwdevice"
    out.parent.mkdir(exist_ok=True)
    data = bo_scope().build()
    out.write_bytes(data)
    print(f"{out.name}: {len(data)} bytes")
