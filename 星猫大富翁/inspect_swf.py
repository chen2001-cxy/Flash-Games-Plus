import struct,zlib,collections,sys
from pathlib import Path
def unpack(path):
 b=Path(path).read_bytes()
 return b[:8]+zlib.decompress(b[8:]) if b[:3]==b'CWS' else b
def rectlen(b,p): return (5+4*(b[p]>>3)+7)//8
def tags(b,start,end):
 p=start
 while p+2<=end:
  h=int.from_bytes(b[p:p+2],'little'); p+=2
  t=h>>6;n=h&63
  if n==63: n=int.from_bytes(b[p:p+4],'little');p+=4
  yield t,p,n
  p+=n
  if t==0: break
def walk(b,start,end):
 for t,p,n in tags(b,start,end):
  yield t,p,n
  if t==39: yield from walk(b,p+4,p+n)
def main(path):
 b=unpack(path); s=8+rectlen(b,8)+4
 ts=list(walk(b,s,len(b)))
 print('tags',collections.Counter(t for t,p,n in ts))
 for t,p,n in ts:
  if t in (10,48,75,91):
   d=b[p:p+n]; print('FONT',t,int.from_bytes(d[:2],'little'),repr(d[5:5+d[4]].decode('utf8','replace')) if t in (48,75) else '', 'flags',hex(d[2]) if t in (48,75) else '')
  if t==37:
   q=p+2; q+=rectlen(b,q); flags=int.from_bytes(b[q:q+2],'big'); q+=2
   if flags&0x100: pass
   # flag byte order as UI16 little
   flags=int.from_bytes(b[q-2:q],'little')
   font=None
   if flags&1: font=int.from_bytes(b[q:q+2],'little');q+=2
   if flags&0x80: q=b.index(0,q)+1
   if flags&1: q+=2
   if flags&4:q+=4
   if flags&2:q+=2
   if flags&0x2000:q+=9
   nameend=b.index(0,q); name=b[q:nameend].decode('utf8','replace');q=nameend+1
   txt=b[q:p+n].rstrip(b'\0').decode('utf8','replace') if flags&0x80 else ''
   if name or txt: print('EDIT',int.from_bytes(b[p:p+2],'little'),hex(flags),font,repr(name),repr(txt[:50]))
if __name__=='__main__':main(sys.argv[1])

