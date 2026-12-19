from pathlib import Path
import runpy, struct, zlib
from inspect_swf import unpack, rectlen, tags

root_dir=Path(__file__).parent
g=runpy.run_path(str(root_dir/"修复原生存档.py"))
push,var,member,call,set_member,grow=(g[k] for k in
    ("push","var","member","call","set_member","grow"))
def fn(body):
    head=b"\x00\x00\x00"+struct.pack("<H",len(body))
    return b"\x9b"+struct.pack("<H",len(head))+head+body
def invoke(obj,name,args=b"",n=0): return call(obj,name,args,n)+b"\x17"
def pos(obj,x,y):
    return set_member(obj,"_x",push(x))+set_member(obj,"_y",push(y))
def rect(obj,w,h,color):
    c=invoke(obj,"beginFill",push(100,color),2)
    for method,x,y in [("moveTo",0,0),("lineTo",w,0),("lineTo",w,h),
                       ("lineTo",0,h),("lineTo",0,0)]:
        c+=invoke(obj,method,push(y,x),2)
    return c+invoke(obj,"endFill")
def child(parent,name,depth):
    return invoke(parent,"createEmptyMovieClip",push(depth,name),2)
def field(parent,name,depth,x,y,w,h,text,color=0xffffff):
    c=invoke(parent,"createTextField",push(h,w,y,x,depth,name),6)
    f=member(parent,name)
    c+=set_member(f,"selectable",push(0))
    c+=set_member(f,"textColor",push(color))
    return c+set_member(f,"text",push(text))
def button(parent,name,depth,x,y,w,h,label,action,color=0x285777):
    obj=member(parent,name)
    c=child(parent,name,depth)+pos(obj,x,y)+rect(obj,w,h,color)
    c+=field(obj,"label",1,5,3,w-8,h-4,label)
    return c+set_member(obj,"onRelease",fn(action+b"\x00"))

root=var("_root")
hud=member(root,"__saveHud")
panel=member(hud,"panel")
status=member(panel,"status")
close=set_member(panel,"_visible",push(0))

# This helper only checks local data when the player clicks a button.
slot=push("dnf_")+var("id")+b"\x47"
so=call(var("SharedObject"),"getLocal",slot,1)
exists=member(member(so,"data"),"payload")+b"\x3e"
head=b"\x00"+struct.pack("<H",1)+b"id\x00"+struct.pack("<H",len(exists))
exists_fn=b"\x9b"+struct.pack("<H",len(head))+head+exists
def named_fn(args,body):
    head=b"\x00"+struct.pack("<H",len(args))+b"".join(a.encode()+b"\x00" for a in args)+struct.pack("<H",len(body))
    return b"\x9b"+struct.pack("<H",len(head))+head+body
local_so=call(var("SharedObject"),"getLocal",slot,1)
name_body=push("label")+member(member(local_so,"data"),"label")+b"\x3c"
name_body+=var("label")+b"\x12"
name_body+=b"\x9d\x02\x00\x00\x00"
name_branch=len(name_body)-5
name_body+=var("label")+b"\x3e"
name_default=len(name_body)
name_body+=push("存档 ")+var("id")+b"\x47\x3e"
name_body=bytearray(name_body)
name_body[name_branch+3:name_branch+5]=struct.pack("<h",name_default-name_branch-5)
rename=push("so")+local_so+b"\x3c"
rename+=set_member(member(var("so"),"data"),"label",var("label"))
rename+=call(var("so"),"flush")+b"\x3e"
init=set_member(root,"__localExists",exists_fn)
init+=set_member(root,"__localName",named_fn(["id"],bytes(name_body)))
init+=set_member(root,"__localRename",named_fn(["id","label"],rename))
init+=child(root,"__saveHud",1047900)
show=set_member(panel,"_visible",push(1))
show+=set_member(status,"text",push("编辑名称后可保存或改名"))
def refresh(i):
    inp=member(panel,"name"+str(i))
    mark=member(panel,"mark"+str(i))
    c=set_member(inp,"text",call(root,"__localName",push(i),1))
    c+=call(root,"__localExists",push(i),1)+b"\x12"
    branch=len(c)
    c+=b"\x9d\x02\x00\x00\x00"
    c+=set_member(mark,"text",push(str(i)+"  已保存"))
    skip=len(c)
    c+=b"\x99\x02\x00\x00\x00"
    empty=len(c)
    c+=set_member(mark,"text",push(str(i)+"  空位"))
    c=bytearray(c)
    c[branch+3:branch+5]=struct.pack("<h",empty-branch-5)
    c[skip+3:skip+5]=struct.pack("<h",len(c)-skip-5)
    return bytes(c)
for i in range(1,4): show+=refresh(i)
init+=button(hud,"open",1,510,35,120,26,"本地存档",show)
init+=set_member(member(hud,"open"),"_visible",push(0))
init+=child(hud,"panel",2)+pos(panel,105,90)+rect(panel,430,285,0x172633)
init+=field(panel,"title",1,15,8,280,27,"本地存档")
init+=field(panel,"status",2,15,248,390,28,"编辑名称后可保存或改名")
init+=button(panel,"close",3,375,8,45,24,"关闭",close,0x59404a)
for i in range(1,4):
    y=42+(i-1)*68
    inp=member(panel,"name"+str(i))
    init+=field(panel,"name"+str(i),10+i,15,y,185,29,"存档 "+str(i),0x172633)
    init+=set_member(inp,"type",push("input"))
    init+=set_member(inp,"selectable",push(1))
    init+=set_member(inp,"background",push(1))
    init+=set_member(inp,"backgroundColor",push(0xffffff))
    init+=set_member(inp,"border",push(1))
    init+=set_member(inp,"maxChars",push(18))
    init+=field(panel,"mark"+str(i),20+i,15,y+30,185,24,str(i)+"  空位")
    rename_call=invoke(root,"__localRename",member(inp,"text")+push(i),2)
    save=invoke(root,"__localSave",push(i),1)
    save+=rename_call+refresh(i)
    save+=set_member(status,"text",push("已保存至 "+str(i)+" 号位"))
    init+=button(panel,"save"+str(i),30+i*3,208,y,66,32,"保存",save)
    load=invoke(root,"__localLoad",push(i),1)
    load+=set_member(status,"text",push("已读取 "+str(i)+" 号位"))
    load+=close
    check=call(root,"__localExists",push(i),1)
    # A false result skips the load and displays a message.
    fail=set_member(status,"text",push("该存档位为空"))
    body=check+b"\x12"
    at=len(body)
    body+=b"\x9d\x02\x00"+struct.pack("<h",len(load)+5)
    body+=load+b"\x99\x02\x00"+struct.pack("<h",len(fail))+fail
    init+=button(panel,"load"+str(i),31+i*3,278,y,66,32,"读取",body,0x46576d)
    change=rename_call+refresh(i)+set_member(status,"text",push("名称已更新"))
    init+=button(panel,"rename"+str(i),32+i*3,348,y,66,32,"改名",change,0x59404a)
init+=close
init+=set_member(hud,"_visible",push(0))
# Visibility follows the game timeline. No save or load occurs on entry.
watch=member(root,"__saveHud")
condition=member(root,"_currentframe")+push(6)+b"\x48"
watch_code=bytearray(condition)
at=len(watch_code)
watch_code+=b"\x9d\x02\x00\x00\x00"
watch_code+=set_member(watch,"_visible",push(1))+b"\x00"
hidden=len(watch_code)
watch_code+=set_member(watch,"_visible",push(0))+b"\x00"
watch_code[at:at+5]=b"\x9d\x02\x00"+struct.pack("<h",hidden-at-5)
init+=set_member(hud,"onEnterFrame",fn(watch_code))

b=bytearray(unpack(root_dir/"save-fixed-candidate.swf"))
t,p,n=next(x for x in tags(b,8+rectlen(b,8)+4,len(b)) if x[0]==12 and x[1]==0x540)
assert int.from_bytes(b[p-6:p-4],"little")&63==63
b[p-4:p]=struct.pack("<I",n+len(init))
b[p:p]=init
b[4:8]=struct.pack("<I",len(b))
original=unpack(root_dir/"play.swf")
# The save statue is npc6 in both town layouts. Route its click directly
# to the local panel and suppress the old online SaveAndLoad attachment.
for offset in (0x100c41f,0x100a025):
    needle=original[offset:offset+8]
    assert needle[0]==0x96 and needle[-1]==0x4f and b.count(needle)==1
    at=b.index(needle)
    t,p,n,path=next(x for x in g["tree"](b,8+rectlen(b,8)+4,len(b))
                    if x[0]==12 and x[1]<=at<x[1]+x[2])
    end=p+n
    trampoline=end+5
    open_panel=invoke(member(hud,"open"),"onRelease")
    extra=push("attach","")+b"\x4f"
    extra+=set_member(var("npc6"),"onPress",fn(open_panel+b"\x00"))
    extra+=set_member(var("npc6"),"onRelease",b"\x96\x01\x00\x03")
    extra+=g["jump"](trampoline+len(extra),at+len(needle))
    guard=g["jump"](end,end+5+len(extra))
    b[at:at+len(needle)]=g["jump"](at,trampoline)+b"\x00"*(len(needle)-5)
    grow(b,((t,p,n),)+path,len(guard)+len(extra))
    b[end:end]=guard+extra
    b[4:8]=struct.pack("<I",len(b))
(root_dir/"game-save-statue-build.swf").write_bytes(b"CWS"+b[3:8]+zlib.compress(b[8:],9))
print("Created game-save-statue-build.swf")
