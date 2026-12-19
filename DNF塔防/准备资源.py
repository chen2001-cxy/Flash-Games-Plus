from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / ".tools"
TOOLS.mkdir(exist_ok=True)


def tags(body):
    pos = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
    while pos + 2 <= len(body):
        header = int.from_bytes(body[pos:pos + 2], "little")
        pos += 2
        kind, size = header >> 6, header & 63
        if size == 63:
            size = int.from_bytes(body[pos:pos + 4], "little")
            pos += 4
        yield kind, body[pos:pos + size]
        pos += size
        if kind == 0:
            break


def tag(kind, data):
    n = len(data)
    return (struct.pack("<H", kind << 6 | min(n, 63))
            + (struct.pack("<I", n) if n >= 63 else b"") + data)


original = (ROOT / "原始.swf").read_bytes()
assert original[:3] == b"CWS"
outer = zlib.decompress(original[8:])
payload = next(data[6:] for kind, data in tags(outer) if kind == 87)
key, step = payload[:2]
stride, size = struct.unpack_from(">II", payload, 2)
assert stride >= 2 and size <= len(payload) and step > 0
decoded = bytearray(payload[-size:])
i = 0
while i < size:
    for _ in range(0, step, 3):
        if i >= size:
            break
        decoded[i] ^= key
        i += 1
    i += stride - 2
container = zlib.decompress(decoded)
assert container[0] == 1
pos = 1
_, _, dummy_size = struct.unpack_from(">III", container, pos)
pos += 12 + dummy_size
code_size = int.from_bytes(container[pos:pos + 4], "big")
pos += 4
code = container[pos:pos + code_size]
assets = container[pos + code_size:]
assert code[:3] == b"FWS" and assets[:3] == b"CWS"
(TOOLS / "代码.swf").write_bytes(code)

# Remove the injected standalone-player termination script from the asset file.
body = zlib.decompress(assets[8:])
start = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
out = bytearray(body[:start])
for kind, data in tags(body):
    if kind in (82, 12):
        continue
    if kind == 69:
        data = struct.pack("<I", int.from_bytes(data, "little") | 8)
    out.extend(tag(kind, data))
(TOOLS / "素材.swf").write_bytes(
    b"CWS" + assets[3:4] + struct.pack("<I", len(out) + 8) + zlib.compress(out))
print("代码与素材已准备。")
