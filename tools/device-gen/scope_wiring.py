"""A defined time base and trigger for Bitwig's oscilloscopes in bo Scope and bo LUFS: their last build step.

    python scope_wiring.py <in.bwdevice> <out.bwdevice>

bo Master reads the oscilloscopes' columns as samples: bo Scope's as L/R pairs for its goniometer, bo LUFS's
as the four values of its meter. That is right only when a column is one sample, and it needs new blocks
whatever the signal does.

Bitwig's oscilloscope component (class 0x676) has eleven inputs: 0 Input A, 1 Input B, 2 Frequency, 3 ScaleA,
4 ScaleB (signals), 5 Trigger Index (a whole number: A = 0, B = 1, Free = 2, Note = 3), 6 Trigger Level,
7 Trigger Hold off (signals), 8 Trigger Slope, 9 Show B (whole numbers), 10 Note Trigger (notes). The generator
connects A and B. What the others do was measured with a test device at 48 kHz, on Windows (x64, Bitwig 6.1.7)
and on macOS (Apple Silicon), in December 2026:
  - Two periods of Frequency are spread over the 675 columns, never less than one sample a column. From
    sample rate / 337.5 up a column is one sample.
  - Frequency left unconnected reads 0. On x64 the oscilloscope then records one sample a column, which is
    why the devices worked there without this step. On Apple Silicon a column then takes 8,388,608 samples,
    175 seconds at 48 kHz, and bo Master's goniometer and LUFS meter stayed empty.
  - A column's length is fixed when the column begins: one moment at 0 costs those 175 seconds.
  - Trigger source A (what "unconnected" gives): a recording starts when input A crosses zero upwards, and
    without that nothing new arrives (so a signal on the right channel alone would draw no goniometer).
  - Free: a block is always the newest 675 columns.

So, for every oscilloscope of the device:
  - Frequency <- the code's output "sc_hz": sample rate / 100, written on every sample (a signal, as the
    sources of A and B are);
  - Trigger Index <- one component holding 2 (Free), shared by the device's oscilloscopes: a
    constant_integer_value_atom (class 0x12A; fields from Bitwig's own definition: channel_count 0x25F,
    oversampling 0x260, constant_value 0x2D0). It is not a parameter: nothing shows up for automation and
    nothing is saved with a project.
The seven other inputs stay unconnected. Connect only what ran: an earlier attempt to put values on these
inputs stopped the audio engine; a signal on Frequency and a whole-number source on Trigger Index run.
Nothing else in the device changes.
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bwdevice import BwDevice  # noqa: E402
from bwobj import Obj, Ref, parse_body, walk, write_body  # noqa: E402
from bwgen import connection, editor_state, obj, u8  # noqa: E402

FREQUENCY, TRIGGER_INDEX, FREE = 2, 5, 2
TIME_BASE = "sc_hz"


def main(src, dst):
    dev = BwDevice(Path(src).read_bytes())
    root = parse_body(bytes(dev.body))
    children = root.get(0xAD)
    where = [i for i, a in enumerate(children) if getattr(a, "cls", None) == 0x676]
    assert where, "no oscilloscope in this device"
    scopes = [children[i] for i in where]
    nitro = next(o for o in walk(root) if o.cls == 0x6B9)
    outs = [d.get_str(0x216D) for d in next(o for o in walk(root) if o.get(0x3D8D, None) is not None).get(0x3D8D)]
    assert TIME_BASE in outs, f"the code has no {TIME_BASE} output"
    hz = outs.index(TIME_BASE)
    trig = Obj(0x12A, [obj(0x1832, editor_state(1320, 180)), u8(0x25F, 0), u8(0x260, 0), u8(0x2D0, FREE)])
    children[where[0]:where[0]] = [trig]                 # a component of its own, ahead of the oscilloscopes
    for osc in scopes:
        slots = osc.get(0x1832).get(0x266)
        assert len(slots) == 11, f"expected 11 inputs, found {len(slots)}"
        for i in (FREQUENCY, TRIGGER_INDEX):
            assert slots[i].field(0xF8).type == 0x0A, f"input {i} is already connected (0x0A: no source yet)"
        slots[FREQUENCY] = connection(Ref(nitro), hz)
        slots[TRIGGER_INDEX] = connection(Ref(trig), 0)
    dev.body = bytearray(write_body(root))
    dev.set_meta("revision_id", hashlib.sha1(bytes(dev.body)).hexdigest())
    Path(dst).write_bytes(dev.to_bytes())
    print(f"{Path(dst).name}: {len(scopes)} oscilloscope(s): Frequency <- {TIME_BASE} (output {hz}), Trigger Index <- Free (constant)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
