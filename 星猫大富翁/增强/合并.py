"""Insert the compiled AS2 action into root frame 6 without rewriting game scripts."""
import argparse
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parent.parent
DONOR = ROOT / "增强" / "构建" / "compiled.swf"
SOURCE = ROOT / "备份" / "存档_20261219_020009" / "play.swf"
OUTPUT = ROOT / "游戏文件" / "play.swf"

def unpack(path):
    data = path.read_bytes()
    if data[:3] == b"CWS":
        return data[:8] + zlib.decompress(data[8:])
    if data[:3] == b"FWS":
        return data
    raise ValueError("Unsupported SWF compression")

def start(data):
    return 8 + (5 + 4 * (data[8] >> 3) + 7) // 8 + 4

def tags(data):
    p = start(data)
    while p < len(data):
        begin = p
        head = int.from_bytes(data[p:p+2], "little")
        p += 2
        kind, size = head >> 6, head & 63
        if size == 63:
            size = int.from_bytes(data[p:p+4], "little")
            p += 4
        end = p + size
        if end > len(data):
            raise ValueError("Invalid tag size")
        yield kind, begin, p, end
        p = end
        if kind == 0:
            break

def action_tag(payload):
    if len(payload) < 63:
        return struct.pack("<H", (12 << 6) | len(payload)) + payload
    return struct.pack("<HI", (12 << 6) | 63, len(payload)) + payload

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE, help="仅修复过文字的主文件")
    parser.add_argument("--output", type=Path, default=OUTPUT, help="增强版输出位置")
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("请为增强版指定独立的输出位置")
    donor = unpack(DONOR)
    actions = [donor[p:e] for k, _, p, e in tags(donor) if k == 12]
    if len(actions) != 1 or len(actions[0]) < 1000:
        raise ValueError("Compiled action missing or too small")
    data = unpack(args.source)
    frame = 1
    insertion = None
    for kind, begin, _, _ in tags(data):
        if kind == 1:
            if frame == 6:
                insertion = begin
                break
            frame += 1
    if insertion is None:
        raise ValueError("Root frame 6 not found")
    result = data[:insertion] + action_tag(actions[0]) + data[insertion:]
    body = result[8:]
    args.output.write_bytes(b"CWS" + data[3:4] + struct.pack("<I", len(result)) + zlib.compress(body, 9))
    print(args.output, len(actions[0]), "action bytes")

if __name__ == "__main__":
    main()
