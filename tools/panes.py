"""List every layout pane tree in the running game, with the texts.
Research; reads memory only. Usage: python -I tools/panes.py"""
import os,sys,re,struct
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','mod'))
import system
from retroaccess.memory import LiveMemory
from collections import Counter
ra=system.SYSTEM.connect(); m=LiveMemory(ra.read); b,n=system.SYSTEM.regions['heap']; d=ra.read(b,n)
def name(a): return m.bytes(a+0x80,0x18).split(b'\0')[0].decode('latin1')
panes={}
for mm in re.finditer(rb'[TPNWBLR][A-Za-z0-9_]{2,15}\0',d):
    a=b+mm.start()-0x80
    if a%4==0 and a>=b:
        v=m.u32(a)
        if 0x4F0000<=v<0x500000: panes[a]=v
print(len(panes),Counter(hex(v) for v in panes.values()))
def s(a):
    p=m.pointer(a+0xA4)
    if not p: return ''
    t=m.bytes(p,200).decode('utf-16le','replace').split('\0')[0]; return repr(t)
def par(a): return m.u32(a+0xC)
roots={}
for a in panes:
    x=a; 
    for _ in range(30):
        p=par(x)
        if p==0 or p not in panes and not m.pointer(a+0xC): break
        if p<b or p>=b+n: break
        x=p
    roots.setdefault(x,[]).append(a)
for r,l in roots.items():
    print('ROOT %08X %s vt %X flags %08X panes %d'%(r,name(r),m.u32(r),m.u32(r+0x44),len(l)))
    for a in sorted(l):
        if panes[a]==0x4F820C: print('   %08X %-18s flags %08X pos %s %s'%(a,name(a),m.u32(a+0x44),struct.unpack('<2f',m.bytes(a+0x20,8)),s(a)))
