"""Standard parts: extrusions, rails, idlers, belts, motors. Bought parts that already existed in the v1 model are re-used from it."""
import math, os
import cadquery as cq
from params import *
V=cq.Vector
class Orig:
    """Loads a named part of the v1 assembly (cached BREP) and moves it."""
    def __init__(s,d): s.d=d
    def __call__(s,n,dx=0,dy=0,dz=0): return cq.Shape.importBrep(os.path.join(s.d,n+'.brep')).moved(cq.Location(V(dx,dy,dz)))
def box(x0,x1,y0,y1,z0,z1): return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cyl(x,y,z0,z1,r): return cq.Workplane('XY',origin=(x,y,z0)).circle(r).extrude(z1-z0)
def cylx(y,z,x0,x1,r): return cq.Workplane('YZ',origin=(x0,y,z)).circle(r).extrude(x1-x0)
def cyly(x,z,y0,y1,r): return cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0)
def slot_y(x,y0,y1,z0,z1,r): return box(x-r,x+r,y0,y1,z0,z1).union(cyl(x,y0,z0,z1,r)).union(cyl(x,y1,z0,z1,r))
def slot_x(y,x0,x1,z0,z1,r): return box(x0,x1,y-r,y+r,z0,z1).union(cyl(x0,y,z0,z1,r)).union(cyl(x1,y,z0,z1,r))
def one(w):
    s=w.val() if isinstance(w,cq.Workplane) else w
    so=s.Solids(); return so[0] if len(so)==1 else s
class Ext:
    """Generic 2020 slot-6 extrusion (joined corners, webs and core, 4.2 mm bore), any length, any direction.
    v1 drew the four corners detached from the core, so its profile could not be re-used."""
    def __init__(s,orig=None):
        w=cq.Workplane('XY').rect(20,20).extrude(1).edges('|Z').fillet(1.0)
        sl=cq.Workplane('XY').polyline([(-3.1,10.1),(-3.1,8.2),(-5.5,8.2),(-5.5,7.0),(-2.6,4.0),(2.6,4.0),(5.5,7.0),(5.5,8.2),(3.1,8.2),(3.1,10.1)]).close().extrude(1)
        for i in range(4): w=w.cut(sl.rotate((0,0,0),(0,0,1),90*i))
        w=w.cut(cq.Workplane('XY').circle(2.1).extrude(1))
        s.face=[f for f in w.val().Faces() if f.geomType()=='PLANE' and abs(f.normalAt().z)>.9 and abs(f.Center().z)<1e-6][0]
    def __call__(s,axis,x,y,z,L,access=()):
        """axis = direction; (x,y,z) = centre of the START end. access = [(axis,'pos')] holes for the hex key of a blind joint"""
        b=cq.Solid.extrudeLinear(s.face,V(0,0,L))
        if axis=='x': b=b.rotate(V(0,0,0),V(0,1,0),90)
        if axis=='y': b=b.rotate(V(0,0,0),V(1,0,0),-90)
        b=b.moved(cq.Location(V(x,y,z)))
        for a,hx,hy,hz in access:
            h={'z':lambda:cyl(hx,hy,hz-10.5,hz+10.5,2.6),'y':lambda:cyly(hx,hz,hy-10.5,hy+10.5,2.6),'x':lambda:cylx(hy,hz,hx-10.5,hx+10.5,2.6)}[a]()
            b=b.cut(h.val())
        return one(b)
def rail(L=RAIL):
    """MGN12 rail along X, base at z=0, centred, M3 counterbored holes every 25 mm (12.5 mm from the ends)."""
    r=cq.Workplane('YZ',origin=(-L/2,0,0)).polyline([(-6,0),(6,0),(6,2.6),(5.1,3.3),(5.1,5.2),(6,5.9),(6,7.5),(5.5,8),(-5.5,8),(-6,7.5),(-6,5.9),(-5.1,5.2),(-5.1,3.3),(-6,2.6)]).close().extrude(L)
    n=int(L//25)
    for i in range(n):
        x=-L/2+12.5+25*i; r=r.cut(cyl(x,0,-1,9,1.75)).cut(cyl(x,0,3.5,9,3.0))
    return r.val()
def lift(car,x0,y0,z0,nx,ny,nz):
    """Real MGN12H blocks ride 3 mm clear of the mounting face (catalogue H1 = 3 mm); v1 drew them touching it."""
    c=cq.Workplane(cq.Plane(origin=(x0,y0,z0),normal=(nx,ny,nz))).rect(200,200).extrude(3.0); return one(cq.Workplane(obj=car).cut(c))
def rail_holes(L=RAIL): return [-L/2+12.5+25*i for i in range(int(L//25))]
def f695_pair(x,y,zc):
    """Two F695 flanged bearings back to back: smooth 13 mm roller for the back of the belt."""
    r=cyl(x,y,zc-4,zc+4,6.5).union(cyl(x,y,zc-4,zc-3.2,7.5)).union(cyl(x,y,zc+3.2,zc+4,7.5)).cut(cyl(x,y,zc-5,zc+5,2.5)); return r.val()
def bolt(x,y,z0,z1,d=5,head='hex',up=True):
    """Bolt from z0 to z1. Head under z0 (up) or on top of z1."""
    b=cyl(x,y,z0,z1,d/2)
    h=0.65*d
    hz=(z0-h,z0) if up else (z1,z1+h)
    b=b.union(cyl(x,y,hz[0],hz[1],d*.85)); return b.val()
def nut(x,y,z0,d=5): return cq.Workplane('XY',origin=(x,y,z0)).polygon(6,1.8*d).extrude(.8*d).cut(cyl(x,y,z0-1,z0+9,d/2)).val()
# ---------------------------------------------------------------- belts
def belt(points,z,teeth_side,w=6.0):
    """Open GT2 belt. points = list of ('L',x,y) and ('A',cx,cy,r,a0,a1) (degrees, sign = direction) giving the PITCH line.
    teeth_side = +1 if teeth are on the left of travel, -1 if on the right."""
    P=[]; step=.5
    def add(x,y,tx,ty):
        if P and math.hypot(P[-1][0]-x,P[-1][1]-y)<1e-6: return
        P.append((x,y,tx,ty))
    cur=None
    for e in points:
        if e[0]=='L':
            if cur is None: cur=(e[1],e[2]); continue
            dx,dy=e[1]-cur[0],e[2]-cur[1]; n=math.hypot(dx,dy)
            if n>1e-9: add(cur[0],cur[1],dx/n,dy/n); add(e[1],e[2],dx/n,dy/n)
            cur=(e[1],e[2])
        else:
            _,cx,cy,r,a0,a1=e; k=max(4,int(abs(a1-a0)*math.pi/180*r/.6))
            for i in range(k+1):
                a=math.radians(a0+(a1-a0)*i/k); s=1 if a1>a0 else -1
                add(cx+r*math.cos(a),cy+r*math.sin(a),-s*math.sin(a),s*math.cos(a))
            a=math.radians(a1); cur=(cx+r*math.cos(a),cy+r*math.sin(a))
    d=[0]
    for a,b in zip(P,P[1:]): d.append(d[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    tot=d[-1]
    def at(s):
        import bisect
        i=min(max(bisect.bisect_right(d,s)-1,0),len(P)-2); f=0 if d[i+1]==d[i] else (s-d[i])/(d[i+1]-d[i])
        x=P[i][0]+f*(P[i+1][0]-P[i][0]); y=P[i][1]+f*(P[i+1][1]-P[i][1]); tx=P[i][2]+f*(P[i+1][2]-P[i][2]); ty=P[i][3]+f*(P[i+1][3]-P[i][3]); n=math.hypot(tx,ty) or 1
        return x,y,-ty/n,tx/n       # point and left normal
    def off(s,o): x,y,nx,ny=at(s); return (x+nx*o*teeth_side,y+ny*o*teeth_side)
    back=[off(s,-PL) for s in d]
    front=[]; n=int(tot//2)
    prof=[(.35,.25),(.6,.95),(1.4,.95),(1.65,.25)]     # tooth profile over one 2 mm pitch: (distance, height above pitch line)
    front.append(off(0,.25))
    marks=sorted([(2*i+a,h) for i in range(n) for a,h in prof]+[(s,None) for s in d[1:-1]])
    for s,h in marks:
        if h is None:
            m=s%2; h=.25 if (m<.35 or m>1.65) else .95 if .6<=m<=1.4 else .25+(.7*(m-.35)/.25 if m<.6 else .7*(1.65-m)/.25)
        q=off(s,h)
        if math.hypot(q[0]-front[-1][0],q[1]-front[-1][1])>.02: front.append(q)
    front.append(off(tot,.25))
    bk=[back[0]]
    for q in back[1:]:
        if math.hypot(q[0]-bk[-1][0],q[1]-bk[-1][1])>.02: bk.append(q)
    w_=cq.Workplane('XY',origin=(0,0,z-w/2)).polyline(front+bk[::-1]).close().extrude(w)
    return w_.val(),tot
