"""Patch a copy of the supplied SWF with an embedded, regular-weight CJK font."""
import argparse
import math
import struct
import zlib
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from inspect_swf import unpack, rectlen, tags


def signed_bits(v):
    return max(1, v.bit_length() + 1 if v >= 0 else (~v).bit_length() + 1)


class Bits:
    def __init__(self):
        self.parts = []

    def put(self, value, width):
        self.parts.append(format(value & ((1 << width) - 1), f"0{width}b"))

    def finish(self):
        s = "".join(self.parts)
        s += "0" * (-len(s) % 8)
        return bytes(int(s[i:i+8], 2) for i in range(0, len(s), 8))


def rectangle(xmin, xmax, ymin, ymax):
    w = Bits()
    n = max(map(signed_bits, (xmin, xmax, ymin, ymax)))
    w.put(n, 5)
    for v in (xmin, xmax, ymin, ymax):
        w.put(v, n)
    return w.finish()


class ShapePen(BasePen):
    def __init__(self, glyphs, scale):
        super().__init__(glyphs)
        self.scale = scale
        self.w = Bits()
        self.w.put(1, 4)
        self.w.put(0, 4)
        self.pos = (0, 0)
        self.start = (0, 0)
        self.first = True

    def point(self, p):
        return (round(p[0] * self.scale), round(-p[1] * self.scale))

    def _moveTo(self, p):
        p = self.point(p)
        self.w.put(0, 1)
        self.w.put(5 if self.first else 1, 5)
        n = max(map(signed_bits, p))
        self.w.put(n, 5)
        for v in p:
            self.w.put(v, n)
        if self.first:
            self.w.put(1, 1)
        self.first = False
        self.pos = self.start = p

    def line(self, p):
        dx, dy = p[0] - self.pos[0], p[1] - self.pos[1]
        if dx or dy:
            n = max(2, signed_bits(dx), signed_bits(dy))
            self.w.put(3, 2)
            self.w.put(n - 2, 4)
            self.w.put(1, 1)
            self.w.put(dx, n)
            self.w.put(dy, n)
        self.pos = p

    def _lineTo(self, p):
        self.line(self.point(p))

    def _qCurveToOne(self, control, end):
        c, e = self.point(control), self.point(end)
        ds = (c[0]-self.pos[0], c[1]-self.pos[1], e[0]-c[0], e[1]-c[1])
        n = max(2, *map(signed_bits, ds))
        self.w.put(2, 2)
        self.w.put(n - 2, 4)
        for v in ds:
            self.w.put(v, n)
        self.pos = e

    def _closePath(self):
        self.line(self.start)

    def _endPath(self):
        pass

    def finish(self):
        self.w.put(0, 6)
        return self.w.finish()


def make_font(font_path, font_id):
    font = TTFont(font_path, fontNumber=0)
    if font["OS/2"].fsType & 0x0002:
        raise ValueError("Font disallows embedding")
    cmap = font.getBestCmap()
    chars = set(range(32, 127)) | set(range(0x3000, 0x3040)) | set(range(0xff00, 0xff60))
    for high in range(0xa1, 0xf8):
        for low in range(0xa1, 0xff):
            try:
                chars.add(ord(bytes((high, low)).decode("gb2312")))
            except UnicodeDecodeError:
                pass
    codes = sorted(c for c in chars if c in cmap)
    glyphs = font.getGlyphSet()
    scale = 20480 / font["head"].unitsPerEm
    shapes, advances, bounds = [], [], []
    for c in codes:
        glyph = glyphs[cmap[c]]
        pen = ShapePen(glyphs, scale)
        glyph.draw(pen)
        shapes.append(pen.finish())
        advances.append(round(glyph.width * scale))
        bp = BoundsPen(glyphs)
        glyph.draw(bp)
        if bp.bounds:
            x0, y0, x1, y1 = bp.bounds
            box = (math.floor(x0*scale), math.ceil(x1*scale),
                   math.floor(-y1*scale), math.ceil(-y0*scale))
        else:
            box = (0, 0, 0, 0)
        bounds.append(rectangle(*box))
    name = b"StarQ Readable"
    out = bytearray(struct.pack("<HBBB", font_id, 0x8c, 0, len(name)) + name)
    out += struct.pack("<H", len(codes))
    offset = (len(codes) + 1) * 4
    for shape in shapes:
        out += struct.pack("<I", offset)
        offset += len(shape)
    out += struct.pack("<I", offset)
    out += b"".join(shapes)
    out += struct.pack("<" + "H"*len(codes), *codes)
    hhea = font["hhea"]
    out += struct.pack("<HHh", round(hhea.ascent*scale), round(-hhea.descent*scale), 0)
    out += struct.pack("<" + "h"*len(advances), *advances)
    out += b"".join(bounds)
    out += struct.pack("<H", 0)
    return bytes(out), len(codes)


def tag_bytes(t, data):
    n = len(data)
    if n < 63:
        return struct.pack("<H", (t << 6) | n) + data
    return struct.pack("<HI", (t << 6) | 63, n) + data


def patch(source, dest, font_path):
    b = unpack(source)
    start = 8 + rectlen(b, 8) + 4
    font_id = 60000
    font, count = make_font(font_path, font_id)
    changed = 0

    def rewrite(lo, hi):
        nonlocal changed
        result = bytearray()
        for t, p, n in tags(b, lo, hi):
            data = b[p:p+n]
            if t == 39:
                data = data[:4] + rewrite(p+4, p+n)
            elif t == 37:
                q = 2 + rectlen(data, 2)
                flags = int.from_bytes(data[q:q+2], "little")
                if (flags & 1 and not flags & 0x100 and
                    int.from_bytes(data[q+2:q+4], "little") in
                    {1296, 1680, 2073, 2106, 3769, 3772}):
                    d = bytearray(data)
                    d[q+1] |= 1  # UseOutlines
                    d[q+2:q+4] = struct.pack("<H", font_id)
                    data = bytes(d)
                    changed += 1
            result += tag_bytes(t, data)
            if t == 75 and int.from_bytes(data[:2], "little") == 1296:
                result += tag_bytes(75, font)
        return bytes(result)

    body = b[8:start] + rewrite(start, len(b))
    output = b"CWS" + b[3:4] + struct.pack("<I", len(body)+8) + zlib.compress(body, 9)
    Path(dest).write_bytes(output)
    print(f"已更新 {changed} 个文本字段；嵌入 {count} 个字符。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("dest")
    parser.add_argument("--font", default=r"C:\Windows\Fonts\msyh.ttc")
    args = parser.parse_args()
    patch(args.source, args.dest, args.font)
