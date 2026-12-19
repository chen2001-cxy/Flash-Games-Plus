from pathlib import Path
import struct
import zlib
from inspect_swf import unpack, rectlen, tags

ROOT = Path(__file__).parent
# Reuse the existing save panel and its save/load callbacks, before the NPC patch.
source = (ROOT / "制作本地存档界面.py").read_text(encoding="utf8")
assert source.count("range(1,4)")==2
source=source.replace("range(1,4)","range(1,5)")
source=source.replace("pos(panel,105,90)+rect(panel,430,285,",
                      "pos(panel,105,55)+rect(panel,430,355,")
source=source.replace('"status",2,15,248,','"status",2,15,318,')
prefix = source.split('b=bytearray(unpack(root_dir/"save-fixed-candidate.swf"))')[0]
exec(compile(prefix, "save-panel-builder", "exec"), globals())

def tree(b, start, end, path=()):
    for t,p,n in tags(b,start,end):
        yield t,p,n,path
        if t==39: yield from tree(b,p+4,p+n,path+((t,p,n),))
def grow(b, items, size):
    for _,p,n in items:
        assert int.from_bytes(b[p-6:p-4],"little") & 63 == 63
        b[p-4:p] = struct.pack("<I",n+size)
def finish(b):
    b[4:8]=struct.pack("<I",len(b))
    return b"CWS"+b[3:8]+zlib.compress(b[8:],9)
def add_at(b, at, data, entry):
    t,p,n,path=entry
    grow(b,((t,p,n),)+path,len(data))
    b[at:at]=data

b=bytearray(unpack(root_dir/"save-fixed-candidate.swf"))
# Keep the save panel available without a permanent on-screen button.
init+=set_member(hud,"onEnterFrame",fn(b"\x00"))
init+=set_member(hud,"_visible",push(1))
init+=set_member(member(hud,"open"),"_visible",push(0))
open_save=invoke(member(hud,"open"),"onRelease")
init+=set_member(root,"__openLocalSave",fn(open_save+b"\x00"))

# The original name button opens a separate editor. The game owns the name
# in player_name and copies it into player_perty[3] when initializing.
editor=member(hud,"nameEditor")
input_field=member(editor,"input")
hide_editor=set_member(editor,"_visible",push(0))
def branch_if_skip(condition, block):
    return condition+b"\x12\x9d\x02\x00"+struct.pack("<h",len(block))+block
show_editor=push("current")+member(root,"player_name")+b"\x3c"
default=push("current")+member(member(root,"player_perty"),"3")+b"\x1d"
show_editor+=branch_if_skip(var("current")+b"\x12",default)
show_editor+=set_member(input_field,"text",var("current"))
show_editor+=set_member(editor,"_visible",push(1))
init+=set_member(root,"__openName",fn(show_editor+b"\x00"))
init+=child(hud,"nameEditor",4)+pos(editor,145,135)+rect(editor,350,150,0x233849)
init+=field(editor,"title",1,15,10,280,25,"更改角色名称")
init+=field(editor,"input",2,15,43,315,30,"",0x172633)
for prop,value in [("type","input"),("selectable",1),("background",1),
                   ("backgroundColor",0xffffff),("textColor",0x172633),
                   ("border",1),("maxChars",18)]:
    init+=set_member(input_field,prop,push(value))
value=member(input_field,"text")
confirm=set_member(root,"player_name",value)
confirm+=set_member(member(root,"player_perty"),"3",value)
name_clip=member(root,"__nameDisplay")
confirm+=branch_if_skip(name_clip,set_member(name_clip,"text",value))
confirm+=hide_editor
confirm=branch_if_skip(value,confirm)
init+=button(editor,"confirm",3,95,91,70,30,"确定",confirm)
init+=button(editor,"cancel",4,183,91,70,30,"取消",hide_editor)
init+=hide_editor

# A transparent stage-level button follows the statue. It receives the click
# before the NPC can enter its dialogue/walking state.
hit=member(hud,"statueHit")
statue=member(root,"__saveStatue")
bounds=var("bounds")
init+=child(hud,"statueHit",0)
init+=invoke(hit,"beginFill",push(0,0),2)
for method,x,y in [("moveTo",0,0),("lineTo",1,0),("lineTo",1,1),
                   ("lineTo",0,1),("lineTo",0,0)]:
    init+=invoke(hit,method,push(y,x),2)
init+=invoke(hit,"endFill")
init+=set_member(hit,"_visible",push(0))
init+=set_member(hit,"onPress",fn(invoke(root,"__openLocalSave")+b"\x00"))
watch=set_member(hit,"_visible",push(0))
watch+=push("bounds")+call(statue,"getBounds",root,1)+b"\x3c"
watch+=set_member(hit,"_x",member(bounds,"xMin"))
watch+=set_member(hit,"_y",member(bounds,"yMin"))
watch+=set_member(hit,"_width",member(bounds,"xMax")+member(bounds,"xMin")+b"\x0b")
watch+=set_member(hit,"_height",member(bounds,"yMax")+member(bounds,"yMin")+b"\x0b")
watch+=set_member(hit,"_visible",push(1))
watch=branch_if_skip(member(statue,"_parent"),watch)
watch=branch_if_skip(statue,watch)+b"\x00"
init+=set_member(hud,"onEnterFrame",fn(watch))

t,p,n,path=next(x for x in tree(b,8+rectlen(b,8)+4,len(b))
                 if x[0]==12 and x[1]==0x540 and not x[3])
add_at(b,p,init,(t,p,n,path))
original=unpack(root_dir/"play.swf")

# Remember the statue after the town initializes it in each layout.
remember_statue=set_member(root,"__saveStatue",var("npc6"))
for offset in (0x100a02d,0x100c427):
    needle=original[offset:offset+20]
    assert b.count(needle)==1
    at=b.index(needle)
    entries=list(tree(b,8+rectlen(b,8)+4,len(b)))
    entry=next(x for x in entries if x[0]==12 and x[1]<=at<x[1]+x[2])
    _,p,n,_=entry
    # Relocate timeline branches that cross the insertion.
    for q in range(p,p+n-4):
        if b[q] not in (0x99,0x9d) or b[q+1:q+3]!=b"\x02\x00": continue
        dest=q+5+int.from_bytes(b[q+3:q+5],"little",signed=True)
        if not p<=dest<=p+n: continue
        delta=(len(remember_statue) if q<at<=dest else
               -len(remember_statue) if dest<at<=q else 0)
        if delta:
            rel=dest-q-5+delta
            b[q+3:q+5]=struct.pack("<h",rel)
    add_at(b,at,remember_statue,entry)

# Remember the actual name display returned by the game's attachMovie call.
# The scene's GameMc is local to its timeline, so retain the clip itself.
header=original[0x9bdfc:0x9be1b]
assert b.count(header)==1
at=b.index(header)
header_len=int.from_bytes(b[at+1:at+3],"little")
size_at=at+3+header_len-2
size=int.from_bytes(b[size_at:size_at+2],"little")
needle=original[0x9be37:0x9be3c]  # StoreRegister 2, Pop
body_at=at+(0x9be3c-0x9bdfc)
assert b[body_at-len(needle):body_at]==needle
entries=list(tree(b,8+rectlen(b,8)+4,len(b)))
entry=next(x for x in entries if x[0]==12 and x[1]<=at<x[1]+x[2])
_,p,n,_=entry
remember=set_member(root,"__nameDisplay",b"\x96\x02\x00\x04\x02")
for q in range(p,p+n-4):
    if b[q] not in (0x99,0x9d) or b[q+1:q+3]!=b"\x02\x00": continue
    dest=q+5+int.from_bytes(b[q+3:q+5],"little",signed=True)
    if not p<=dest<=p+n: continue
    delta=(len(remember) if q<body_at<=dest else
           -len(remember) if dest<body_at<=q else 0)
    if delta: b[q+3:q+5]=struct.pack("<h",dest-q-5+delta)
b[size_at:size_at+2]=struct.pack("<H",size+len(remember))
add_at(b,body_at,remember,entry)

# Replace only the name button's original callback body.
needle=original[0x1019896:0x10198a1]
assert b.count(needle)==1
at=b.index(needle)
header_len=int.from_bytes(b[at+1:at+3],"little")
size_at=at+3+header_len-2
size=int.from_bytes(b[size_at:size_at+2],"little")
body_at=size_at+2
replacement=invoke(root,"__openName")+b"\x96\x01\x00\x03\x3e"
assert len(replacement)<=size
b[body_at:body_at+size]=replacement+b"\x00"*(size-len(replacement))

# The status panel's original callback reads an uninitialized namT.
# Initialize it from the selected class, independently of the editable name.
needle=original[0x1a983a:0x1a984d]
assert b.count(needle)==1
at=b.index(needle)
assert b[at]==0x9b
header_len=int.from_bytes(b[at+1:at+3],"little")
size_at=at+3+header_len-2
size=int.from_bytes(b[size_at:size_at+2],"little")
body_at=size_at+2
classes=["鬼剑士","魔法师","神枪手","神枪手","格斗家","圣职者","盗贼","格斗家"]
array=b"".join(push(s) for s in reversed(classes))+push(len(classes))+b"\x42"
extra=push("namT")+array+member(root,"select_player")+b"\x4e\x3c"
entries=list(tree(b,8+rectlen(b,8)+4,len(b)))
entry=next(x for x in entries if x[0]==12 and x[1]<=at<x[1]+x[2])
b[size_at:size_at+2]=struct.pack("<H",size+len(extra))
add_at(b,body_at,extra,entry)
(ROOT/"game-interaction-build.swf").write_bytes(finish(b))
print("Created game-interaction-build.swf")
