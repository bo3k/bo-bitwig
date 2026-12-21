"""bo LUFS without undo entries: its values reach bo Master through two of Bitwig's oscilloscopes
instead of four hidden readout parameters the DSP wrote every 100 ms (each write was an undoable
"change made by controller").

  - the Nitro code (stored as source) gets four audio outputs bm_a .. bm_d (ports 3 .. 6) carrying
    M, S, I and TP max + 1000 as steady signals, and no longer sends m_val .. tp_val;
  - two oscilloscope atoms (cloned from bo Scope's) take bm_a / bm_b and bm_c / bm_d as inputs A / B.
    Only A and B are taken over: bo Scope's own time base and trigger connections lead into bo Scope, so
    the clones' other inputs are left unconnected here. scope_wiring.py, the build's next and last step,
    connects them to bo LUFS's own sc_hz output and to a constant.

usage: lufs_scopes.py <bo LUFS.bwdevice> <bo Scope.bwdevice> <new nitro source> <out.bwdevice>
       lufs_scopes.py <bo LUFS.bwdevice> <bo Scope.bwdevice> - <out.bwdevice>
         (current sources: bo_lufs.nitro already has bm_a .. bm_d, so only the oscilloscopes are added)
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bwdevice import BwDevice  # noqa: E402
from bwobj import Ref, parse_body, write_body, walk, clone  # noqa: E402
from bwgen import connection  # noqa: E402

PORTS = [(3, 4), (5, 6)]           # bm_a, bm_b -> first oscilloscope; bm_c, bm_d -> second
# Bitwig numbers a Nitro atom's audio outputs first (out 0, ui_a 1, ui_b 2, bm_a .. bm_d 3 .. 6), then its
# value outputs (m_val .. tp_val 7 .. 10); an oscilloscope only connects to audio outputs.
READOUT_SHIFT = 4                    # the old readout atoms: m_val .. tp_val moved from 3 .. 6 to 7 .. 10


def main(lufs_path, scope_path, nitro_path, out_path):
    data = Path(lufs_path).read_bytes()
    dev = BwDevice(data)
    root = parse_body(bytes(dev.body))
    nitro = next(o for o in walk(root) if o.cls == 0x6B9)
    assert nitro.get(0x3918) == b"\x00", "expected Nitro stored as source"
    holder = next(o for o in walk(root) if o.get(0x3D8D, None) is not None)
    names = [o.get_str(0x216D) for o in holder.get(0x3D8D)]
    # sc_hz (since bo LUFS revision 3): the oscilloscopes' time base, connected by scope_wiring.py
    already = names in (["out", "ui_a", "ui_b", "bm_a", "bm_b", "bm_c", "bm_d", "m_val", "s_val", "i_val", "tp_val"],
                        ["out", "ui_a", "ui_b", "bm_a", "bm_b", "bm_c", "bm_d", "sc_hz", "m_val", "s_val", "i_val", "tp_val"])
    if not already:
        nitro.set(0x28B5, b"\x00" + Path(nitro_path).read_text().encode("utf-8"))
    scope_root = parse_body(bytes(BwDevice(Path(scope_path).read_bytes()).body))
    template = next(o for o in walk(scope_root) if o.cls == 0x676)
    atoms = root.get(0xAD)
    assert not any(getattr(a, "cls", None) == 0x676 for a in atoms), "already has oscilloscopes"
    for n, (pa, pb) in enumerate(PORTS):
        osc = clone(template)
        ins = osc.get(0x1832).get(0x266)
        for i in range(2, len(ins)):                          # only A and B are taken over (see above)
            ins[i] = connection(None)
        for conn, port in ((ins[0], pa), (ins[1], pb)):
            conn.field(0xF8).value = Ref(nitro)
            conn.field(0xF9).value = port.to_bytes(len(conn.field(0xF9).value), "big")
        pos = osc.get(0x1832).get(0x264)                      # where it sits in the device's editor
        pos.field(0x11).value = (1000 + 200 * n).to_bytes(len(pos.field(0x11).value), "big")
        atoms.append(osc)
    if already:                       # built from the current source: outputs and readouts are right
        return finish(dev, root, out_path)
    # the device graph's list of the Nitro atom's outputs (name, channels, number, kind), which Bitwig
    # wires by: it must match the code's order, or connections go to the wrong port or are dropped
    outs = holder.get(0x3D8D)
    by_name = {o.get_str(0x216D): o for o in outs}
    assert [o.get_str(0x216D) for o in outs] == ["out", "ui_a", "ui_b", "m_val", "s_val", "i_val", "tp_val"], "unexpected outputs"
    new_outs = [by_name["out"], by_name["ui_a"], by_name["ui_b"]]
    for name in ("bm_a", "bm_b", "bm_c", "bm_d"):
        d = clone(by_name["ui_a"])                          # an audio-rate output (kind 1)
        d.set_str(0x216D, name)
        d.field(0x216F).value = (1).to_bytes(len(d.field(0x216F).value), "big")   # one channel
        new_outs.append(d)
    new_outs += [by_name[n] for n in ("m_val", "s_val", "i_val", "tp_val")]
    for i, d in enumerate(new_outs):
        d.field(0x2170).value = i.to_bytes(len(d.field(0x2170).value), "big")
    outs[:] = new_outs
    for o in walk(root):
        if o.cls == 0x7F5:                                   # settable_decimal_value_atom: the old readouts
            for conn in o.get(0x1832).get(0x266):
                if conn.get(0xF8) is not None:
                    f = conn.field(0xF9)
                    f.value = (int.from_bytes(f.value, "big") + READOUT_SHIFT).to_bytes(len(f.value), "big")
    finish(dev, root, out_path)


def finish(dev, root, out_path):
    dev.body = bytearray(write_body(root))
    dev.set_meta("revision_id", hashlib.sha1(bytes(dev.body)).hexdigest())
    Path(out_path).write_bytes(dev.to_bytes())
    print(f"{out_path}: 2 oscilloscopes on ports {PORTS}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
