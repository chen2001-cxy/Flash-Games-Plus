from pathlib import Path
import struct
import zlib
from inspect_swf import unpack, rectlen, tags

ROOT = Path(__file__).parent
def u16(n): return struct.pack("<H", n)
def push(*values):
    data = bytearray()
    for v in values:
        if isinstance(v, int): data += b"\x07" + struct.pack("<i", v)
        else: data += b"\x00" + v.encode() + b"\x00"
    return b"\x96" + u16(len(data)) + data
def var(name): return push(name) + b"\x1c"
def member(obj, name): return obj + push(name) + b"\x4e"
def call(obj, name, args=b"", count=0):
    return args + push(count) + obj + push(name) + b"\x52"
def reg(n): return b"\x96\x02\x00\x04" + bytes([n])
def assign(name, value): return push(name) + value + b"\x3c"
def jump(src, dst): return b"\x99\x02\x00" + struct.pack("<h", dst-src-5)
def function(arg, body):
    header = b"\x00" + u16(1) + arg.encode() + b"\x00" + u16(len(body))
    return b"\x9b" + u16(len(header)) + header + body
def set_member(obj, name, value):
    return obj + push(name) + value + b"\x4f"

root = var("_root")
slot = push("dnf_") + var("id") + b"\x47"
so = var("so")
data = member(so, "data")
save = assign("so", call(var("SharedObject"), "getLocal", slot, 1))
save += set_member(data, "payload", call(root, "saveData"))
save += set_member(data, "Gold", member(root, "Gold"))
save += set_member(data, "player_value", member(root, "player_value"))
save += set_member(data, "dat", push(0, "Date") + b"\x40")
save += call(so, "flush") + b"\x17\x00"
load = assign("so", call(var("SharedObject"), "getLocal", slot, 1))
load += assign("record", push(0, "Object") + b"\x40")
load += set_member(var("record"), "index", var("id"))
load += set_member(var("record"), "data", member(data, "payload"))
load += call(root, "loadData", var("record"), 1) + b"\x17\x00"
init = set_member(root, "__localSave", function("id", save))
init += set_member(root, "__localLoad", function("id", load))

def tree(b, start, end, path=()):
    for t,p,n in tags(b,start,end):
        yield t,p,n,path
        if t == 39:
            yield from tree(b,p+4,p+n,path+((t,p,n),))
def grow(b, positions, amount):
    for _,p,n in positions:
        assert int.from_bytes(b[p-6:p-4],"little") & 63 == 63
        b[p-4:p] = struct.pack("<I",n+amount)

original = unpack(ROOT/"play.swf")
b = bytearray(unpack(ROOT/"full-opening.swf"))
# Replace the slot callback as a whole. The original uses obfuscated
# branches and depends on its intermediate operand stack.
needle = original[0xa61e2b:0xa61e60]
assert b.count(needle)==1
fn = b.index(needle)
entries = list(tree(b,8+rectlen(b,8)+4,len(b)))
t,p,n,path = next(x for x in entries if x[0]==12 and x[1]<=fn<x[1]+x[2])
assert b[fn] == 0x8e
header_len = int.from_bytes(b[fn+1:fn+3],"little")
size_at = fn+3+header_len-2
body_at = size_at+2
size = int.from_bytes(b[size_at:body_at],"little")
end = body_at+size
assert end <= p+n
parent = member(var("This"),"_parent")
slot_id = member(reg(1),"id")
finish = b"\x96\x01\x00\x03\x3e"
callback = call(reg(1),"gotoAndStop",push(3),1) + b"\x17"
callback += set_member(parent,"SaveId",slot_id)
callback += var("Save")
branch = len(callback)
callback += b"\x9d\x02\x00\x00\x00"
callback += set_member(parent,"Gloaded",slot_id)
callback += call(root,"__localLoad",slot_id,1) + b"\x17"
callback += call(parent,"enter",push(4),1) + b"\x17" + finish
save_start = len(callback)
callback += call(root,"__localSave",slot_id,1) + b"\x17"
callback += call(parent,"nextFrame") + b"\x17" + finish
callback = bytearray(callback)
callback[branch:branch+5] = b"\x9d\x02\x00" + struct.pack("<h",save_start-branch-5)
assert len(callback) <= size
b[body_at:end] = callback + b"\x00"*(size-len(callback))

# Install helpers on the root before its original first action.
entries = list(tree(b,8+rectlen(b,8)+4,len(b)))
t,p,n,path = next(x for x in entries if x[0]==12 and x[1]==0x540 and not x[3])
grow(b,((t,p,n),),len(init))
b[p:p] = init
b[4:8] = struct.pack("<I",len(b))
def write(name, raw):
    (ROOT/name).write_bytes(b"CWS"+raw[3:8]+zlib.compress(raw[8:],9))
write("save-fixed-candidate.swf",b)
# Isolate the test slots from the native dnf_ slots.
assert b.count(b"dnf_\x00") == 3
test = b.replace(b"dnf_\x00",b"sv3_\x00")
write("save-test-v3.swf",test)
print("Created save-fixed-candidate.swf and save-test-v3.swf")
