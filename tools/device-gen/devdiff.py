"""devdiff.py A.bwdevice B.bwdevice: compare two devices object by object (meta + body tree).
Prints 'IDENTICAL' when the trees match. Full text, blobs and strings compared exactly."""
import sys, struct, difflib
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))  # this folder
from bwdevice import BwDevice
import bwobj

def fmt(f, full):
    t, v = f.type, f.value
    if isinstance(v, bwobj.Ref): return f'->#{v.target.oid+1} ({v.target.cls:#x})'
    if t == 8:
        s = bwobj.decode_str(v)
        return '"' + (s if full else s[:120]).replace('\n', '\\n') + '"'
    if t in (1, 2, 3): return str(int.from_bytes(v, 'big', signed=(t == 3)))
    if t == 5: return 'T' if v[0] else 'F'
    if t == 6: return f'{struct.unpack(">f", v)[0]!r}f'
    if t == 7: return f'{struct.unpack(">d", v)[0]!r}'
    if t == 0x16: return 'rgba' + str(struct.unpack(">4f", v))
    if t == 0x0a: return 'null'
    if t == 0x0d: return f'<blob {len(v)}B {hash(bytes(v)) & 0xffffffff:08x}>'
    if t == 0x15: return 'uuid:' + bytes(v).hex()
    return f't{t:#x}:{bytes(v).hex() if isinstance(v,(bytes,bytearray)) else v}'

def dump(o, d, out, full):
    out.append(f'{"  "*d}#{o.oid+1} cls {o.cls:#x}')
    for f in o.fields:
        v = f.value
        if isinstance(v, bwobj.Obj): out.append(f'{"  "*(d+1)}{f.fid:#x}:'); dump(v, d+2, out, full)
        elif isinstance(v, list):
            out.append(f'{"  "*(d+1)}{f.fid:#x}: [{len(v)}]')
            for x in v:
                if isinstance(x, bwobj.Obj): dump(x, d+2, out, full)
                else: out.append(f'{"  "*(d+2)}->#{x.target.oid+1} ({x.target.cls:#x})')
        elif v is None: out.append(f'{"  "*(d+1)}{f.fid:#x}: none')
        else: out.append(f'{"  "*(d+1)}{f.fid:#x} = {fmt(f, full)}')

def lines(path, full=True):
    dev = BwDevice(open(path, 'rb').read())
    root = bwobj.parse_body(bytes(dev.body)); bwobj.number(root)
    out = []
    meta = getattr(dev, 'meta', None)
    if meta is not None:
        for k, t, v in meta:
            if k not in ('revision_id',): out.append(f'META {k} = {v!r}')
    dump(root, 0, out, full); return out

if __name__ == '__main__':
    a, b = lines(sys.argv[1]), lines(sys.argv[2])
    if a == b: print('IDENTICAL'); sys.exit(0)
    d = list(difflib.unified_diff(a, b, 'A', 'B', n=2, lineterm=''))
    print(f'{sum(1 for x in d if x[:1] in "+-" and x[:3] not in ("+++","---"))} changed lines')
    print('\n'.join(d[:int(sys.argv[3]) if len(sys.argv) > 3 else 120]))
