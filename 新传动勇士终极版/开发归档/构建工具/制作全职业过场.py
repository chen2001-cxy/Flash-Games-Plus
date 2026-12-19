from pathlib import Path
from io import BytesIO
import struct
import zlib
from PIL import Image, ImageDraw, ImageFont
from inspect_swf import unpack, rectlen, tags, walk

ROOT = Path(__file__).parent
GAME = ROOT.parent.parent / "游戏文件"
OUT = GAME / "opening-comics"
OUT.mkdir(exist_ok=True)
FILES = ["swordmanop.swf", "magaop.swf", "gunnerwop.swf", "gunnerop.swf",
         "fighterop.swf", "priestop.swf", "thiefop.swf", "fightermop.swf"]

def u16(n): return struct.pack("<H", n)
def tag(t, data):
    return (u16(t << 6 | len(data)) if len(data) < 63
            else struct.pack("<HI", t << 6 | 63, len(data))) + data
def push(*values):
    d = bytearray()
    for v in values:
        d += (b"\x07" + struct.pack("<i", v) if isinstance(v, int)
              else b"\x00" + v.encode("utf8") + b"\x00")
    return b"\x96" + u16(len(d)) + d
def var(s): return push(s) + b"\x1c"
def member(obj, key): return obj + push(key) + b"\x4e"
def call(obj, key, args=b"", count=0):
    return args + push(count) + obj + push(key) + b"\x52"
def jump(src, dst, op=0x99):
    return bytes([op, 2, 0]) + struct.pack("<h", dst - src - 5)
def function(body):
    return b"\x9b\x05\x00\x00\x00\x00" + u16(len(body)) + body

class Code:
    def __init__(self): self.b = bytearray(); self.labels = {}; self.fix = []
    def add(self, b): self.b.extend(b)
    def label(self, s): self.labels[s] = len(self.b)
    def branch(self, s, op=0x9d):
        self.fix.append((len(self.b), s, op)); self.b.extend(bytes([op,2,0,0,0]))
    def finish(self):
        for at, name, op in self.fix: self.b[at:at+5] = jump(at,self.labels[name],op)
        return bytes(self.b)

this = var("this")
mouse_x = member(this, "_xmouse")
mouse_y = member(this, "_ymouse")
handler = Code()
handler.add(mouse_y + push(70) + b"\x48")
handler.branch("top")
handler.branch("footer",0x99)
handler.label("top")
handler.add(mouse_x + push(520) + b"\x67")
handler.branch("close")
handler.label("footer")
handler.add(mouse_y + push(437) + b"\x48")
handler.branch("done")
handler.add(mouse_x + push(210) + b"\x48")
handler.branch("prev")
handler.add(mouse_x + push(430) + b"\x67")
handler.branch("next")
handler.branch("close", 0x99)
handler.label("prev")
handler.add(call(this,"prevFrame") + b"\x17")
handler.branch("done",0x99)
handler.label("next")
handler.add(member(this,"_currentframe") + member(this,"_totalframes") + b"\x48")
handler.branch("advance")
handler.branch("close",0x99)
handler.label("advance")
handler.add(call(this,"nextFrame") + b"\x17")
handler.branch("done",0x99)
handler.label("close")
handler.add(call(member(this,"__comicSound"),"stop") + b"\x17")
handler.add(call(this,"removeMovieClip") + b"\x17")
handler.label("done")
handler.add(b"\x00")
init = this + push("onRelease") + function(handler.finish()) + b"\x4f"

fade = Code()
fade.add(this + push("_alpha") + member(this,"_alpha") + push(25) + b"\x47\x4f")
fade.add(member(this,"_alpha") + push(99) + b"\x67")
fade.branch("stop")
fade.branch("end",0x99)
fade.label("stop")
fade.add(this + push("onEnterFrame") + b"\x96\x01\x00\x03\x4f")
fade.label("end")
fade.add(b"\x00")
fade_page = this + push("_alpha",0) + b"\x4f" + this + push("onEnterFrame") + function(fade.finish()) + b"\x4f"
sound_init = this + push("__comicSound") + this + push(1,"Sound") + b"\x40\x4f"
sound_init += call(member(this,"__comicSound"),"attachSound",push("comicBgm"),1) + b"\x17"
sound_init += call(member(this,"__comicSound"),"start",push(1,0),2) + b"\x17"
for number, filename in enumerate(FILES):
    b = unpack(GAME / filename)
    source = list(tags(b, 8 + rectlen(b,8) + 4, len(b)))
    pages = []
    for i, (t,p,n) in enumerate(source):
        if t not in (6,21): continue
        shape = next((b[q:q+m] for tt,q,m in source[i+1:] if tt in (2,6,21)), None)
        if shape is None or source[i+1][0] != 2: continue
        pages.append((b[p:p+n], shape))
    assert len(pages) >= 5
    body = bytearray(b[8:8+rectlen(b,8)] + u16(30*256) + u16(len(pages)))
    body += tag(8,b"")
    sound = next((b[p:p+n] for t,p,n in source if t==14),None)
    if sound:
        body += tag(14,u16(65000)+sound[2:])
        body += tag(56,u16(1)+u16(65000)+b"comicBgm\x00")
    for i,(bitmap,shape) in enumerate(pages):
        image = Image.open(BytesIO(bitmap[2:].replace(b"\xff\xd9\xff\xd8",b""))).convert("RGB")
        width,height=image.size
        sx,sy=width/640,height/480
        page_font=ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", round(20*sy))
        draw = ImageDraw.Draw(image)
        draw.rectangle((0,round(437*sy),width-1,height-1),fill=(20,24,34))
        draw.rectangle((round(550*sx),0,width-1,round(42*sy)),fill=(20,24,34))
        draw.text((round(560*sx),round(7*sy)),"跳过",font=page_font,fill="white")
        draw.text((round(20*sx),round(446*sy)),"上一页",font=page_font,fill="white")
        draw.text((round(286*sx),round(446*sy)),"跳过",font=page_font,fill="white")
        draw.text((round(458*sx),round(446*sy)),"进入游戏" if i == len(pages)-1 else "下一页",font=page_font,fill="white")
        buf=BytesIO(); image.save(buf,"JPEG",quality=95,subsampling=0)
        body += tag(21,bitmap[:2]+buf.getvalue())
        body += tag(2,shape)
        shape_id=shape[:2]
        body += tag(26,bytes([6 if i==0 else 7])+u16(1)+shape_id+b"\x00")
        body += tag(12,(init + (sound_init if sound else b"") if i==0 else b"")+fade_page+b"\x07\x00")
        body += tag(1,b"")
    body += tag(0,b"")
    (OUT / ("comic-%d.swf" % number)).write_bytes(
        b"CWS"+bytes([8])+struct.pack("<I",len(body)+8)+zlib.compress(body,9))
    print(number, filename, len(pages), "pages")

# Preserve the original game initialization. Show a high-depth movie clip
# while the usual new-character initialization continues underneath it.
b=bytearray(unpack(ROOT/"offline.swf"))
sig=bytes.fromhex("96 02 00 05 00 12 9d 02 00 59 03 24 9b 05 00 00 00 00 1c 03")
assert b.count(sig)==1
gate=b.index(sig)
original_target=gate+11+0x359
_,p,n=next((t,p,n) for t,p,n in walk(b,8+rectlen(b,8)+4,len(b))
           if t==12 and p <= gate < p+n)
assert b[p-6]&63==63
root=var("_root")
filename=push("opening-comics/comic-")+var("select_player")+b"\x47"+push(".swf")+b"\x47"
extra=root+push("__openingFile")+filename+b"\x4f"
extra+=var("skipB")+push("_visible",0)+b"\x4f"
extra+=call(root,"createEmptyMovieClip",push(1048000,"__openingComic"),2)+b"\x17"
extra+=call(member(root,"__openingComic"),"loadMovie",member(root,"__openingFile"),1)+b"\x17"
at=p+n
b[gate:gate+11]=jump(gate,at)+b"\x00"*6
extra+=jump(at+len(extra),original_target)
raw=b[:p-4]+struct.pack("<I",n+len(extra))+b[p:p+n]+extra+b[p+n:]
raw[4:8]=struct.pack("<I",len(raw))
def write_movie(name, data):
    (ROOT/name).write_bytes(b"CWS"+data[3:8]+zlib.compress(data[8:],9))
write_movie("full-opening.swf",raw)
# A separate test slot lets a new character be tested without touching saves.
assert raw.count(b"cd_dnf_slot_")==2
write_movie("full-opening-v3.swf",raw.replace(b"cd_dnf_slot_",b"cd_dnf_try3_"))
print("Created full-opening.swf and full-opening-v3.swf; hook",hex(gate),"resume",hex(original_target))
