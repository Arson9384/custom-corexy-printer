"""Builds every part of the v2 printer. usage: python build.py <v1 brep dir> <out dir> [yb xt zb]
yb = X-beam centre, xt = toolhead x, zb = height already printed (bed drop). Writes one .brep per part + parts.json (group of each part)."""
import sys, os, json, math
import cadquery as cq
from params import *
from lib import *

def build(orig, yb=6.0, xt=0.0, zb=100.0):
    P={}                                   # name -> (group, shape)
    def add(g,n,s): P[n]=(g,one(s))
    ext=Ext(orig); LR=(('left',-1),('right',1))
    # ================= FRAME =================
    for yn,sy in (('front',-1),('rear',1)):
        for zn,z in (('bottom',10),('top',T-10)):
            acc=[('z',sx*(W/2-10),sy*(D/2-10),z) for sx in(-1,1)]+[('y',sx*(W/2-10),sy*(D/2-10),z) for sx in(-1,1)]
            if yn=='rear': acc.append(('z',0,D/2-10,z))
            if yn=='rear' and zn=='top': acc+=[('y',sx*XID,D/2-10,z) for sx in(-1,1)]      # belt tension screws
            add('frame',f'{zn}_{yn}_beam',ext('x',-W/2,sy*(D/2-10),z,W,acc))
    for n,s in LR:
        for zn,z in (('bottom',10),('top',T-10)):
            acc=[('z',s*(W/2-10),JOINTS['left'][1],z)]
            if zn=='bottom': acc+=[('x',s*(W/2-10),y,z) for y in (-120,40)]
            add('frame',f'{zn}_{n}_beam',ext('y',s*(W/2-10),YF,z,D-2*E,acc))
        for yn,sy in (('front',-1),('rear',1)): add('frame',f'post_{yn}_{n}',ext('z',s*(W/2-10),sy*(D/2-10),E,T-2*E))
        add('frame',f'z_post_{n}',ext('z',s*(W/2-10),JOINTS['left'][1],E,T-2*E))
    add('frame','z_post_rear',ext('z',0,D/2-10,E,T-2*E))
    for n,y in (('front',-120),('rear',40)): add('frame',f'deck_bar_{n}',ext('x',-XI,y,10,2*XI))
    # ================= XY PLATES =================
    m5=2.75
    for n,s in LR:
        def pl(pts,z0,z1): return cq.Workplane('XY',origin=(0,0,z0)).polyline([(s*x,y) for x,y in pts]).close().extrude(z1-z0)
        up=pl([(126,-D/2),(W/2,-D/2),(W/2,-150),(153,-150),(153,-159),(139,-159),(139,-176),(126,-176)],T,T+S)
        lo=pl([(126,-D/2),(XI-.5,-D/2),(XI-.5,YF+.5),(W/2,YF+.5),(W/2,-150),(153,-150),(153,-159),(139,-159),(139,-176),(126,-176)],T-E-S,T-E)
        for w,(z0,z1),nm in ((up,(T,T+S),'upper'),(lo,(T-E-S,T-E),'lower')):
            for x,y in ((133,-190),(160,-190),(180,-172),(180,-157)): w=w.cut(cyl(s*x,y,z0-1,z1+1,m5))
            w=w.cut(cyl(s*XID,YCI,z0-1,z1+1,2.55)); add('brackets',f'idler_plate_{nm}_{n}',w)
        rr=pl([(126,D/2),(W/2,D/2),(W/2,160.5),(168,160.5),(168,177),(126,177)],T,T+S)
        for x,y in ((133,190),(160,190),(180,170)): rr=rr.cut(cyl(s*x,y,T-1,T+S+1,m5))
        add('brackets',f'top_corner_plate_rear_{n}',rr)
        mp=pl([(126,YMOT-21.5),(W/2,YMOT-21.5),(W/2,175.5),(XI-.5,175.5),(XI-.5,196),(126,196)],T-E-S,T-E)
        mp=mp.cut(cyl(s*XID,YMOT,T-E-S-1,T-E+1,11.6))
        for dx in(-15.5,15.5):
            for dy in(-15.5,15.5): mp=mp.cut(cyl(s*(XID+dx),YMOT+dy,T-E-S-1,T-E+1,1.7))
        for x,y in ((132,190),(163.5,190),(180,138),(180,165)): mp=mp.cut(slot_y(s*x,y-4,y+2,T-E-S-1,T-E+1,m5))
        for dx in(-5,5): mp=mp.cut(cyl(s*(XID+dx),169,T-E-S-1,T-E+1,1.7))
        add('brackets',f'xy_motor_plate_{n}',mp)
        tb=box(s*XID-8,s*XID+8,160.5,172.5,T-E,T-3).cut(cyly(s*XID,T-10,150,190,2.2)).cut(box(s*XID-3.6,s*XID+3.6,163,166.4,T-13.6,T-2))
        for dx in(-5,5): tb=tb.cut(cyl(s*XID+dx,169,T-E-1,T-E+6,1.3))
        add('brackets',f'belt_tensioner_block_{n}',tb)
        ts=cyly(s*XID,T-10,161,D/2,2).union(cyly(s*XID,T-10,D/2,D/2+4,3.5)); add('xy_gantry',f'belt_tension_screw_{n}',ts)
    # ================= XY MOTION =================
    for n,s in LR:
        r=rail().rotate(V(0,0,0),V(0,0,1),90).moved(cq.Location(V(s*(W/2-10),6.5,T))); add('xy_gantry',f'y_rail_{n}',r)
        add('xy_gantry',f'y_carriage_{n}',lift(orig(f'y_carriage_{n}',s*33.5,yb-25,T-520),s*(W/2-10),yb,T,0,0,1))
        add('xy_gantry',f'xy_motor_{n}',orig(f'xy_motor_{n}',s*30,YMOT-154,T-E-S-495))
        add('xy_gantry',f'motor_shaft_{n}',cyl(s*XID,YMOT,T-E-S,T-E-S+24,2.5))
        low = (n=='right')                                   # left motor drives the upper belt, right motor the lower belt
        zc=Z_LOW if low else Z_HIGH
        # v1 pulleys: tooth centre at 516 (left, hub down) / 506 (right, hub up)
        src='drive_pulley_left' if not low else 'drive_pulley_right'
        b=orig(src); add('xy_gantry',f'drive_pulley_{n}',orig(src,s*30,YMOT-154,zc-(516 if not low else 506)))
        for lv,z in (('low',Z_LOW),('high',Z_HIGH)):
            add('xy_gantry',f'corner_idler_{lv}_{n}',orig('corner_idler_low_left',s*XID+118,YCI+146,z-506))
            toothed=(lv=='low')==(n=='left')
            if toothed: add('xy_gantry',f'gantry_idler_{lv}_{n}',orig('corner_idler_low_left',s*XID+118,yb+DY_T+146,z-506))
            else: add('xy_gantry',f'gantry_idler_{lv}_{n}',f695_pair(s*XSM,yb,z))
        add('xy_gantry',f'corner_idler_bolt_{n}',bolt(s*XID,YCI,T-E-S-5,T+S,5,up=False))
        add('xy_gantry',f'corner_idler_nut_{n}',nut(s*XID,YCI,T-E-S-4))
        # sandwich plates at the gantry: smooth idler bolt runs up into the X-beam slot, toothed idler bolt is countersunk
        gu=cq.Workplane('XY',origin=(0,0,T-1)).polyline([(s*x,yb+y) for x,y in ((127.5,-8.5),(136.5,-8.5),(136.5,-20),(157,-20),(157,8.5),(127.5,8.5))]).close().extrude(S)
        gl=cq.Workplane('XY',origin=(0,0,T-E-S)).polyline([(s*x,yb+y) for x,y in ((127.5,-20),(157,-20),(157,8.5),(127.5,8.5))]).close().extrude(S)
        for x,y in ((XSM,0),(XID,DY_T)): gu=gu.cut(cyl(s*x,yb+y,T-5,T+5,2.55)); gl=gl.cut(cyl(s*x,yb+y,T-30,T,2.55))
        csk=cq.Workplane('XY',origin=(s*XID,yb+DY_T,T+2)).circle(5).workplane(offset=-2.45).circle(2.55).loft(ruled=True); gu=gu.cut(csk)
        c2=cq.Workplane('XY',origin=(s*151,yb,T-1)).circle(5).workplane(offset=2.45).circle(2.55).loft(ruled=True); gu=gu.cut(cyl(s*151,yb,T-3,T+4,2.55)).cut(c2)
        add('brackets',f'gantry_idler_plate_upper_{n}',gu); add('brackets',f'gantry_idler_plate_lower_{n}',gl)
        add('xy_gantry',f'gantry_idler_bolt_smooth_{n}',bolt(s*XSM,yb,T-E-S,T+6.5,5,up=True))
        tbt=cyl(s*XID,yb+DY_T,T-E-S-5,T+1.9,2.5).union(cq.Workplane('XY',origin=(s*XID,yb+DY_T,T+1.95)).circle(4.9).workplane(offset=-2.4).circle(2.5).loft(ruled=True))
        add('xy_gantry',f'gantry_idler_bolt_toothed_{n}',tbt); add('xy_gantry',f'gantry_idler_nut_{n}',nut(s*XID,yb+DY_T,T-E-S-4))
        sp=box(min(s*166.5,s*193.5),max(s*166.5,s*193.5),yb-20,yb+20,T+13,T+22); gp=box(min(s*138,s*193.5),max(s*138,s*193.5),yb-20,yb+20,T+22,T+28)
        for dx in(-10,10):
            for dy in(-10,10): sp=sp.cut(cyl(s*180+dx,yb+dy,T,T+40,1.7)); gp=gp.cut(cyl(s*180+dx,yb+dy,T,T+40,1.7))
        for x in(146,159): gp=gp.cut(cyl(s*x,yb,T,T+40,m5))
        add('brackets',f'gantry_spacer_{n}',sp); add('brackets',f'gantry_plate_{n}',gp)
    add('xy_gantry','x_beam',ext('x',-165,yb,RAILX_Z,330))
    add('xy_gantry','x_rail',rail().rotate(V(0,0,0),V(1,0,0),90).moved(cq.Location(V(0,yb-10,RAILX_Z))))
    add('xy_gantry','x_carriage',lift(orig('x_carriage',xt,yb-25,RAILX_Z-558),xt,yb-10,RAILX_Z,0,-1,0))
    # belts (pitch line), upper = left motor; lower = mirror image
    yr=yb-(R_S+PL); lens={}
    for nm,m,z in (('belt_upper',1,Z_HIGH),('belt_lower',-1,Z_LOW)):
        xs=m*xt
        path=[('L',xs-1.5,yr),('L',-XSM,yr),('A',-XSM,yb,R_S+PL,-90,-180),('L',-(XID-R_T),YMOT),('A',-XID,YMOT,R_T,0,180),('L',-(XID+R_T),YCI),('A',-XID,YCI,R_T,180,270),
              ('L',XID,YCI-R_T),('A',XID,YCI,R_T,270,360),('L',XID+R_T,yb+DY_T),('A',XID,yb+DY_T,R_T,0,90),('L',xs+1.5,yr)]
        b,tot=belt(path,z,1); lens[nm]=round(tot,1)
        if m<0: b=b.mirror('YZ')
        add('xy_gantry',nm,b)
    # ================= TOOLHEAD =================
    yp=yb-26; yn=yb+NOZ_DY; X=lambda w:w.translate((xt,0,0)); mz=T+52.5
    tp=box(-27,27,yp,yp+S,T-20.5,T+28).union(box(-26,26,yp,yp+S,T+28,T+71)).union(box(27,41,yp,yp+S,T,T+20))
    for dx in(-10,10):
        for dz in(-10,10): tp=tp.cut(cyly(dx,RAILX_Z+dz,yp-1,yp+S+1,1.7)); tp=tp.cut(cq.Workplane('XZ',origin=(dx,yp,RAILX_Z+dz)).circle(3.1).workplane(offset=-1.7).circle(1.6).loft(ruled=True))
    for dx in(-15.5,15.5):
        for dz in(-15.5,15.5): tp=tp.cut(box(dx-5,dx+5,yp-1,yp+S+1,mz+dz-1.7,mz+dz+1.7)).cut(cyly(dx-5,mz+dz,yp-1,yp+S+1,1.7)).cut(cyly(dx+5,mz+dz,yp-1,yp+S+1,1.7))
    tp=tp.cut(box(-5,5,yp-1,yp+S+1,mz-11.6,mz+11.6)).cut(cyly(-5,mz,yp-1,yp+S+1,11.6)).cut(cyly(5,mz,yp-1,yp+S+1,11.6))
    for x,z in ((-9,T-10.6),(9,T-10.6),(-22,T+16),(22,T+16),(-22,T+24.5),(22,T+24.5),(33,T+14),(38,T+14)): tp=tp.cut(cyly(x,z,yp-1,yp+S+1,1.7))
    add('toolhead','toolhead_plate',X(tp))
    add('toolhead','extruder_motor',orig('extruder_motor',xt+EXT_DX,yp+S+27,mz-535))
    eb=box(-21,21,yp-27,yp,mz-21,mz+21).cut(cyly(EXT_DX,mz,yp-4,yp+1,11.6)).cut(cyl(0,yn,mz-30,mz+30,1.0)).cut(cyly(EXT_DX,mz,yp-22,yp+1,3)).union(box(21,26,yp-22,yp-8,mz-14,mz+18))
    add('toolhead','extruder_body',X(eb))
    add('toolhead','extruder_drive_gear',X(cyly(-6.5,mz,yn-4,yn+4,5).cut(cyly(-6.5,mz,yn-5,yn+5,1.5))) if False else X(cyl(0,yn,mz+21,mz+31,3).cut(cyl(0,yn,mz+20,mz+32,1.0))))
    P['filament_inlet_fitting']=P.pop('extruder_drive_gear')
    # hotend: V6 / TZ-V6 envelope, 62.3 mm long, 22 mm diameter
    z0=NOZ_Z
    prof=[(1.0,z0+25)]
    hs=cyl(0,yn,z0+23,z0+49,5).union(cyl(0,yn,z0+49,z0+52.6,8)).union(cyl(0,yn,z0+52.6,z0+58.6,6)).union(cyl(0,yn,z0+58.6,z0+62.3,8))
    for i in range(11): hs=hs.union(cyl(0,yn,z0+23+2.4*i,z0+24.2+2.4*i,11))
    add('toolhead','heatsink',X(hs.cut(cyl(0,yn,z0,z0+70,1.0))))
    add('toolhead','heater_block',X(cyl(0,yn,z0+5,z0+19,8).union(cyl(0,yn,z0+19,z0+23,2.6)).cut(cyl(0,yn,z0,z0+70,1.0)).cut(cyl(0,yn,z0,z0+9,3))))
    noz=cq.Workplane('XZ',origin=(xt,yn,0)).polyline([(0.2,z0),(0.9,z0),(3.5,z0+2.6),(3.5,z0+5),(3,z0+5),(3,z0+9),(1,z0+9),(1,z0+1),(0.2,z0+.4)]).close().revolve(360,(0,0,0),(0,1,0)); add('toolhead','nozzle',noz)
    # groove-mount: rear half bolted to the plate, front half clamps the hotend
    neck=cyl(0,yn,z0+52.6,z0+58.6,6.1).union(cyl(0,yn,z0+45,z0+52.6,8.2)).union(cyl(0,yn,z0+58.6,z0+63,8.2))
    hm=box(-16,16,yn,yp,z0+50.5,z0+62).union(box(-26.5,26.5,yp-2,yp,z0+53,z0+67)).cut(neck).cut(box(-8.2,8.2,yn-1,yn+8.5,z0+62,z0+70))
    hc=box(-16,16,yn-12,yn-.4,z0+50.5,z0+62).cut(neck)
    for x in(-12,12): hm=hm.cut(cyly(x,z0+56,yn-20,yp+1,1.6)); hc=hc.cut(cyly(x,z0+56,yn-20,yp+1,1.7))
    for x,z in ((-22,T+16),(22,T+16),(-22,T+24.5),(22,T+24.5)): hm=hm.cut(cyly(x,z,yp-10,yp+1,1.7))
    # keep clear of the blowers
    clr=box(16.3,40,yp-60,yp-2,T-30,T+32).union(box(-40,-16.3,yp-60,yp-2,T-30,T+32)); hm=hm.cut(clr)
    hm=hm.cut(box(-16.1,16.1,yn-20,yp-2,z0+58.7,z0+70)); hc=hc.cut(box(-17,17,yn-20,yp,z0+58.7,z0+70)); add('toolhead','hotend_mount',X(hm)); add('toolhead','hotend_clamp',X(hc))
    sh=box(-16.2,16.2,yn-17,yp,z0+23,z0+50.4).cut(cyl(0,yn,z0+20,z0+55,12)).cut(cyly(0,z0+36,yn-20,yn,13.2)).cut(box(-9,9,yn,yp+1,z0+26,z0+47))
    for dx in(-12,12):
        for dz in(-12,12): sh=sh.cut(cyly(dx,z0+36+dz,yn-18,yn-10,1.3))
    add('toolhead','fan_shroud',X(sh))
    add('toolhead','heatsink_fan',orig('heatsink_fan',xt,yn-17+31,z0+36-495))
    for n,s in LR:
        a,b_=sorted((s*16.4,s*26.7))
        bl=box(a,b_,yn-28,yn+12,T-9.2,T+30.8).edges('|X').fillet(6).union(box(a,b_,yn-15,yn+9,T-22,T-4)).cut(box(a+1,b_-1,yn-14,yn+8,T-23,T-6))
        bl=bl.cut(cylx(yn-8,T+11,a+1,b_-1,16.5)).cut(cylx(yn-8,T+11,min(s*25,s*28),max(s*25,s*28),13)).union(cylx(yn-8,T+11,min(s*17,s*25.6),max(s*17,s*25.6),12).cut(cylx(yn-8,T+11,min(s*18.6,s*30),max(s*18.6,s*30),9))).union(cylx(yn-8,T+11,min(s*17,s*25.6),max(s*17,s*25.6),5))
        add('toolhead',f'part_fan_{n}',X(bl))
        def loft(o): return cq.Workplane('XY',origin=(s*21.55,yn-3,T-22)).rect(10.3+2*o,24+2*o).workplane(offset=-15.5).center(-s*8.05,3).rect(3.4+2*o,14+2*o).loft(ruled=True)
        du=loft(1.2).union(box(a-1.2,b_+1.2,yn-16.2,yn+10.2,T-22,T-17.2).cut(box(a-.1,b_+.1,yn-15.1,yn+9.1,T-22,T-17))).cut(loft(0))
        du=du.cut(cyl(0,yn,z0,z0+20,9.2)); add('toolhead',f'cooling_duct_{n}',X(du))
    pa=box(28.6,41,yp-3,yp,T+4,T+19).union(box(28.6,41,yn-13.5,yp,T+4,T+8))
    for x in(33,38): pa=pa.cut(cyly(x,T+14,yp-5,yp+1,1.7))
    for dy in(-9,9): pa=pa.cut(cyl(34.8,yn+dy,T,T+10,1.6))
    pa=pa.cut(cyl(34.8,yn,T,T+10,2.2)); add('toolhead','probe_arm',X(pa))
    pr=box(29.05,40.55,yn-6.5,yn+6.5,T-31.7,T+1.7).union(box(30.8,38.8,yn-13,yn+13,T+1.7,T+4)).union(cyl(34.8,yn,T-35,T-31.7,1.0)); add('toolhead','probe',X(pr))
    # belt clamp: toothed body bolted to the back of the plate, cap behind the belts
    bc=box(-13,13,yp+S,yr-.3,T-20,T-1.7); cap=box(-13,13,yr+PL+.05,yr+PL+3.05,T-20,T-1.7)
    for zc,m,ln in ((Z_HIGH,1,lens['belt_upper']),(Z_LOW,-1,lens['belt_lower'])):
        for i in range(7):
            for x in (-1.5-(1+2*i),1.5+(ln-2*int(ln//2))+1+2*i):
                if abs(x)<13: bc=bc.cut(box(m*x-.62,m*x+.62,yr-1.1,yr,zc-3.2,zc+3.2))
    for x in(-9,9): bc=bc.cut(cyly(x,T-10.6,yp,yr+2,1.55)); cap=cap.cut(cyly(x,T-10.6,yp,yr+9,1.55))
    add('toolhead','belt_clamp',X(bc)); add('toolhead','belt_clamp_cap',X(cap))
    # ================= Z AXIS =================
    zs=NOZ_Z-zb; zk=zs-22.0; za=zk-HB_GAP; zc=zk-22.0      # zk = top of the carriage block of a Z arm, za = top of its beam (the bed joint pins), zc = carriage centre
    from_x=lambda w,k: w if k=='left' else w.mirror('YZ')
    railz=(121.5,421.5); zr=sum(railz)/2; ys=JOINTS['left'][1]
    rz=rail().rotate(V(0,0,0),V(0,1,0),90)         # rail along Z, base normal -> +X
    add('z_axis','z_rail_left',rz.moved(cq.Location(V(-XI,ys,zr)))); add('z_axis','z_rail_right',rz.mirror('YZ').moved(cq.Location(V(XI,ys,zr))))
    add('z_axis','z_rail_rear',rz.rotate(V(0,0,0),V(0,0,1),-90).moved(cq.Location(V(0,YR,zr))))
    zcar=lift(orig('z_carriage_left',140,-170,-315),0,0,0,1,0,0)
    add('z_axis','z_carriage_left',zcar.moved(cq.Location(V(-XI,ys,zc)))); add('z_axis','z_carriage_right',zcar.mirror('YZ').moved(cq.Location(V(XI,ys,zc))))
    add('z_axis','z_carriage_rear',zcar.rotate(V(0,0,0),V(0,0,1),-90).moved(cq.Location(V(0,YR,zc))))
    th=[(0,44)]
    ring=[(0,44),(3.2,44)]; z=45.
    while z<433: ring+=[(3.2,z),(4,z+.4),(4,z+1.0),(3.2,z+1.4)]; z+=2
    ring+=[(3.2,434),(0,434)]
    screw=cq.Workplane('XZ').polyline(ring).close().revolve(360,(0,0,0),(0,1,0)).val()
    AW=17.0                                        # half width of a Z arm: the webs stand outside the heads of the carriage screws
    def arm(L,js,ang,rib):
        """arm along +X from the carriage face at x=0; screw at js, bed joint at L. The beam sits HB_GAP below the top of the carriage block."""
        a=box(0,7,-AW,AW,zk-42,zk).union(box(7,L+11,-AW,AW,za-10,za))
        lo=cq.Workplane('XZ',origin=(0,AW,0)).polyline([(7,za-10),(L+11,za-10),(L+11,za-rib),(7,zk-42)]).close().extrude(3.4)       # web under the beam
        up=cq.Workplane('XZ',origin=(0,AW,0)).polyline([(7,za),(L-13,za),(7,zk)]).close().extrude(3.4)                              # web above the beam, ends before the bed
        for w in(lo,up): a=a.union(w).union(w.translate((0,3.4-2*AW,0)))
        a=a.cut(cyl(js,0,za-60,za+1,5.6))
        for k in range(4):
            t=math.radians(45+90*k); a=a.cut(cyl(js+8*math.cos(t),8*math.sin(t),za-11,za+1,1.7))
        for dy in(-10,10):
            for dz in(-10,10): a=a.cut(cylx(dy,zc+dz,-1,8,1.7)).cut(cylx(dy,zc+dz,4,8,3.1))
        g=cylx(3.5,za,-8,8,2.0).union(cylx(-3.5,za,-8,8,2.0)).union(cyl(0,0,za-4,za+1,4.2)).rotate((0,0,0),(0,0,1),ang).translate((L,0,0)); a=a.cut(g)
        pins=[cylx(o,za,-8,8,2.0).rotate((0,0,0),(0,0,1),ang).translate((L,0,0)) for o in (3.5,-3.5)]
        return a,pins
    face=13.0; Ls=XI-face-JR; As=math.degrees(math.atan2(54,JR))
    a,pins=arm(Ls,XI-face-abs(SCREW['left'][0]),As,16)
    base=lambda w: w.translate((-XI+face,ys,0))
    for k in('left','right'):
        add('z_axis',f'z_arm_{k}',from_x(base(a),k))
        for i,p in enumerate(pins): add('z_axis',f'bed_joint_pin_{k}_{i+1}',from_x(base(p),k))
    a,pins=arm(YR-face-JOINTS['rear'][1],YR-face-SCREW['rear'][1],0,18)
    rr=lambda w: w.rotate((0,0,0),(0,0,1),-90).translate((0,YR-face,0))
    add('z_axis','z_arm_rear',rr(a))
    for i,p in enumerate(pins): add('z_axis',f'bed_joint_pin_rear_{i+1}',rr(p))
    zm=orig('xy_motor_left',118,-154,-495)
    for k,(x,y) in SCREW.items():
        add('z_axis',f'leadscrew_{k}',screw.moved(cq.Location(V(x,y,0))))
        add('z_axis',f'z_nut_{k}',orig('z_nut_left',x+70,y-125,za-10-325).rotate(V(x,y,0),V(x,y,1),0))
        add('z_axis',f'z_motor_{k}',zm.moved(cq.Location(V(x,y,E)))); 
        add('z_axis',f'z_motor_shaft_{k}',cyl(x,y,E,44,2.5))
        add('z_axis',f'z_coupler_{k}',cyl(x,y,31.5,56.5,9).cut(cyl(x,y,31,44,2.5)).cut(cyl(x,y,44,57,4)))
    for k,s in LR:
        x=SCREW[k][0]; q=box(min(s*116,s*W/2),max(s*116,s*W/2),ys-32,ys+32,E,E+S).cut(box(min(s*(XI-.2),s*200),max(s*(XI-.2),s*200),ys-10.5,ys+10.5,E-1,E+S+1)).cut(cyl(x,ys,E-1,E+S+1,11.6))
        for dx in(-15.5,15.5):
            for dy in(-15.5,15.5): q=q.cut(cyl(x+dx,ys+dy,E-1,E+S+1,1.7))
        for dy in(-22,22): q=q.cut(cyl(s*(W/2-10),ys+dy,E-1,E+S+1,m5))
        add('brackets',f'z_motor_plate_{k}',q)
    yz=SCREW['rear'][1]; q=box(-32,32,yz-22,D/2,E,E+S).cut(box(-10.5,10.5,YR-.2,D/2+1,E-1,E+S+1)).cut(cyl(0,yz,E-1,E+S+1,11.6))
    for dx in(-15.5,15.5):
        for dy in(-15.5,15.5): q=q.cut(cyl(dx,yz+dy,E-1,E+S+1,1.7))
    for dx in(-22,22): q=q.cut(cyl(dx,D/2-10,E-1,E+S+1,m5))
    add('brackets','z_motor_plate_rear',q)
    # ================= BED =================
    # from the top: PEI sheet, magnetic base, bought heated plate, four silicone columns, laser-cut carrier plate on the three bed joints
    h=BED/2; pt=zs-1.2; hb=pt-HB_T; ct=hb-HB_GAP; cb=ct-S
    cp=box(-h,h,BYC-h,BYC+h,cb,ct).edges('|Z').chamfer(4)
    for k,(x,y) in JOINTS.items():
        cp=cp.cut(cyl(x,y,cb-1,ct+1,m5))
        sc=cyl(x,y,ct-12,ct,2.5).union(cyl(x,y,ct,ct+1.5,4.6)); add('bed',f'bed_joint_screw_{k}',sc)          # M5 x 12 low-profile screw, head on top of the carrier
        tip=cb-14.0
        dn=cq.Workplane('XY',origin=(x,y,cb-4)).polygon(6,9.2).extrude(4).union(cq.Workplane('XY',origin=(x,y,tip+5.5)).polygon(6,9.2).extrude(cb-4-tip-5.5)).union(cyl(x,y,tip+3.75,tip+5.6,3.75)).union(cq.Workplane('XY',origin=(x,y,tip+3.75)).sphere(3.75))
        add('bed',f'bed_joint_dome_nut_{k}',dn.cut(cyl(x,y,ct-12.01,ct,2.5)))
    # the solder pads of the heated plate are at its rear edge, left end; the terminal block and the cable tie sit under them on the carrier
    tbx,tby=-52.0,BYC+h-16
    for sx in(-1,1): cp=cp.cut(slot_x(tby,tbx+sx*19-4,tbx+sx*19+4,cb-1,ct+1,1.7))                           # slots for the two M3 screws of the terminal block: 30 to 46 mm apart
    for x in(-86,-98): cp=cp.cut(cyl(x,BYC+h-10,cb-1,ct+1,2.0))                                             # two holes for the cable tie that holds the bed cable
    add('bed','bed_terminal_block',box(tbx-25.25,tbx+25.25,tby-14,tby+14,cb-19,cb))                           # TB-2503: 50.5 x 28 x 19 mm
    hp=box(-h,h,BYC-h,BYC+h,hb,pt).edges('|Z').fillet(3)
    ins=box(-110,110,BYC-110,BYC+110,hb-10,hb).cut(box(-15,15,BYC-8,BYC+8,hb-11,hb+1)).cut(box(-111,-80,BYC+98,BYC+111,hb-11,hb+1))
    for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
        x,y=sx*HB_HOLE/2,BYC+sy*HB_HOLE/2; n=i+1
        hp=hp.cut(cyl(x,y,hb-1,pt+1,2.05)).cut(cq.Workplane('XY',origin=(x,y,pt)).circle(4.2).workplane(offset=-2.15).circle(2.05).loft(ruled=True))
        cp=cp.cut(cyl(x,y,cb-1,ct+1,2.5)); ins=ins.cut(cyl(x,y,hb-11,hb+1,11))
        sc=cyl(x,y,pt-30,pt-2.1,1.95).union(cq.Workplane('XY',origin=(x,y,pt-.05)).circle(4.1).workplane(offset=-2.15).circle(1.95).loft(ruled=True))
        add('bed',f'bed_plate_screw_{n}',sc)                                                                # M4 x 30 countersunk
        add('bed',f'bed_silicone_column_{n}',cyl(x,y,ct,hb,8).cut(cyl(x,y,ct-1,hb+1,2.3)))                   # 18 mm column pressed to HB_GAP
        add('bed',f'bed_plate_washer_{n}',cyl(x,y,cb-.8,cb,4.5).cut(cyl(x,y,cb-2,cb+1,2.2)))
        add('bed',f'bed_plate_lock_nut_{n}',cq.Workplane('XY',origin=(x,y,cb-5.8)).polygon(6,8.08).extrude(5).cut(cyl(x,y,cb-7,cb,1.95)))
    add('bed','bed_carrier_plate',cp); add('bed','bed_heater_plate',hp); add('bed','bed_insulation',ins)
    add('bed','bed_thermal_fuse_1',box(-12,12,BYC-7,BYC-2,hb-4,hb)); add('bed','bed_thermal_fuse_2',box(-12,12,BYC-1,BYC+4,hb-4,hb)); add('bed','bed_thermistor',box(-3,3,BYC+5,BYC+7.5,hb-2,hb))
    add('bed','magnetic_base_sheet',box(-h,h,BYC-h,BYC+h,pt,pt+.7)); add('bed','pei_spring_steel_sheet',box(-h,h,BYC-h,BYC+h,pt+.7,pt+1.2))
    # ================= ELECTRONICS =================
    dk=box(-112,112,-172,72,E,E+S)
    for x in(-100,100):
        for y in(-120,40): dk=dk.cut(cyl(x,y,E-1,E+S+1,m5))
    for i in range(9): dk=dk.cut(slot_x(-158+10*i,-60,60,E-1,E+S+1,2.5)) if abs(-158+10*i+120)>14 else dk
    for a in(0,1):
        for c in(0,1):
            dk=dk.cut(cyl(BRD_X+4.5+a*BRD_HX,BRD_Y+4.0+c*BRD_HY,E-1,E+S+1,1.7))                              # four 3.4 mm holes for the control board
            dk=dk.cut(cyl(MOD_X+(a-.5)*MOD_HX,MOD_Y+(c-.5)*MOD_HY,E-1,E+S+1,1.7))                             # four 3.4 mm holes for the bed power module
    add('electronics','deck_plate',dk)
    add('electronics','power_supply',orig('power_supply',0,-8,0))
    # control board: BTT SKR Pro V1.2. Outline and hole spacing from the maker's dimension drawing; the blocks on it are for looks only
    bx,by=BRD_X,BRD_Y; bz=E+S+BRD_SP; bt=bz+1.6
    BH=[(bx+4.5+a*BRD_HX,by+4.0+c*BRD_HY) for c in(0,1) for a in(0,1)]
    b=box(bx,bx+BRD_W,by,by+BRD_D,bz,bt)
    for k in range(6): b=b.union(box(bx+26+17.2*k,bx+41.3+17.2*k,by+62,by+82.5,bt,bt+20))                    # six driver sockets with drivers and heat sinks
    b=b.union(box(bx+1,bx+12,by+12,by+74,bt,bt+12)).union(box(bx+34,bx+70,by+1,by+10,bt,bt+10))               # power and bed terminals, heater terminals
    b=b.union(box(bx+75.5,bx+91.6,by,by+16,bt,bt+11)).union(box(bx+112,bx+128,by+1,by+16,bt,bt+2)).union(box(bx+80,bx+94,by+36,by+50,bt,bt+1.8))   # USB, card slot, processor
    for n,(x,y) in enumerate(BH,1):
        b=b.cut(cyl(x,y,bz-1,bt+1,1.6))
        add('electronics',f'board_spacer_{n}',cq.Workplane('XY',origin=(x,y,E+S)).polygon(6,6.35).extrude(BRD_SP).cut(cyl(x,y,E+S-1,bz+1,1.5)))   # M3 plastic spacer, 10 mm
        add('electronics',f'board_screw_{n}',cyl(x,y,bt-20,bt,1.45).union(cyl(x,y,bt,bt+3,2.75)))            # M3 x 20 socket head, from the top
        add('electronics',f'board_washer_{n}',cyl(x,y,E-.5,E,3.5).cut(cyl(x,y,E-1,E+1,1.6)))
        add('electronics',f'board_lock_nut_{n}',cq.Workplane('XY',origin=(x,y,E-4.5)).polygon(6,6.35).extrude(4).cut(cyl(x,y,E-5,E,1.5)))
    add('electronics','controller_board',b)
    # bed power module (MOSFET, 25 A): outline and hole spacing from the shop's listing; the blocks on it are for looks only
    mx,my=MOD_X-MOD_W/2,MOD_Y-MOD_L/2
    m=box(mx,mx+MOD_W,my,my+MOD_L,bz,bt).union(box(mx+26,mx+41,my+14,my+56,bt,bt+15)).union(box(mx+3,mx+23,my+34,my+58,bt,bz+MOD_H)).union(box(mx+8,mx+16,my+18,my+24,bt,bt+7))   # terminal strip, heat sink, control plug
    for n,(x,y) in enumerate([(MOD_X+(a-.5)*MOD_HX,MOD_Y+(c-.5)*MOD_HY) for c in(0,1) for a in(0,1)],1):
        m=m.cut(cyl(x,y,bz-1,bt+1,1.6))
        add('electronics',f'bed_module_spacer_{n}',cq.Workplane('XY',origin=(x,y,E+S)).polygon(6,6.35).extrude(BRD_SP).cut(cyl(x,y,E+S-1,bz+1,1.5)))
        add('electronics',f'bed_module_screw_{n}',cyl(x,y,bt-20,bt,1.45).union(cyl(x,y,bt,bt+3,2.75)))      # M3 x 20 socket head, from the top
        add('electronics',f'bed_module_washer_{n}',cyl(x,y,E-.5,E,3.5).cut(cyl(x,y,E-1,E+1,1.6)))
        add('electronics',f'bed_module_lock_nut_{n}',cq.Workplane('XY',origin=(x,y,E-4.5)).polygon(6,6.35).extrude(4).cut(cyl(x,y,E-5,E,1.5)))
    add('electronics','bed_power_module',m)
    add('electronics','mains_inlet_c14',orig('mains_inlet_c14',0,15.5,0))
    add('electronics','ground_stud',cyl(110,D/2-10,E,E+14,2).union(cq.Workplane('XY',origin=(110,D/2-10,E)).polygon(6,9).extrude(3)))
    xe=box(-153,-143.2,yb-29,yb-19,T+5,T+19).union(box(-164,-150.2,yb-19,yb-10,T+5,T+19)).union(box(-164,-153,yb-20,yb-10,T+5,T+19)).cut(cyly(-158.5,T+12,yb-30,yb-9,1.6))
    add('electronics','x_endstop',xe)
    ye=box(158,XI,YB_MAX+OVER+22.7,YB_MAX+OVER+34.7,T-16,T+4).union(box(158,XI,YB_MAX+OVER+22.7,YB_MAX+OVER+28.7,T+4,T+13)).cut(cylx(YB_MAX+OVER+29,T-10,150,175,2.7)); add('electronics','y_endstop',ye)
    # ================= BRACKETS / ENCLOSURE =================
    for zn,z,m in (('bottom',0,1),('top',T,-1)):
        for n,s in LR:
            q=cq.Workplane('XZ',origin=(0,-D/2,0)).polyline([(s*(W/2-80),z),(s*W/2,z),(s*W/2,z+m*80),(s*(W/2-20),z+m*80),(s*(W/2-20),z+m*45),(s*(W/2-45),z+m*20),(s*(W/2-80),z+m*20)]).close().extrude(S)
            for x,zz in ((W/2-70,10),(W/2-35,10),(W/2-10,35),(W/2-10,70)): q=q.cut(cyly(s*x,z+m*zz,-D/2-5,-D/2+5,m5))
            add('brackets',f'front_corner_plate_{zn}_{n}',q)
    cov=box(-W/2+1,W/2-1,YF+.5,YR-.5,108,111)
    for k,(x,y) in SCREW.items(): cov=cov.cut(cyl(x,y,100,120,7))
    for s in(-1,1): cov=cov.cut(box(min(s*(XI-.5),s*200),max(s*(XI-.5),s*200),ys-10.5,ys+10.5,100,120))
    for n,s in LR:
        for yn_,sy in (('front',-1),('rear',1)):
            x0,x1=sorted((s*172,s*188)); y0,y1=sorted((sy*180,sy*160))
            c=box(x0,x1,y0,y1,104,108).union(box(x0,x1,*sorted((sy*180,sy*176)),88,104)).cut(cyly(s*180,96,-200,200,m5)).cut(cyl(s*180,sy*168,100,112,1.6)); cov=cov.cut(cyl(s*180,sy*168,100,112,1.7))
            add('brackets',f'bay_cover_bracket_{yn_}_{n}',c)
            add('frame',f'foot_{yn_}_{n}',cyl(s*150,sy*190,-32,0,15))
    add('enclosure','bay_cover',cov)
    H=T-1; m4=2.2
    for n,s in LR:
        x0,x1=sorted((s*W/2,s*(W/2+3))); q=box(x0,x1,-D/2,D/2,0,H)
        for z in (10,T-10):
            for y in(-140,-50,50,140): q=q.cut(cylx(y,z,x0-1,x1+1,m4))
        for y in(-190,190):
            for z in(70,160,250,340,410): q=q.cut(cylx(y,z,x0-1,x1+1,m4))
        for z in(70,160,250,340,410): q=q.cut(cylx(ys,z,x0-1,x1+1,m4))
        if n=='left': q=q.cut(cylx(63,66,x0-1,x1+1,37))
        else:
            for i in range(7): q=q.cut(box(x0-1,x1+1,20,100,36+9*i,40+9*i))
        add('enclosure',f'panel_{n}',q)
    q=box(-W/2-3,W/2+3,D/2,D/2+3,0,H).cut(box(52.5,75.5,D/2-1,D/2+4,35,52)).cut(cyly(44,43.5,D/2-1,D/2+4,1.7)).cut(cyly(84,43.5,D/2-1,D/2+4,1.7))
    for z in(10,T-10):
        for x in(-120,-40,40,120): q=q.cut(cyly(x,z,D/2-1,D/2+4,m4))
    for x in(-180,0,180):
        for z in(70,160,250,340,410): q=q.cut(cyly(x,z,D/2-1,D/2+4,m4))
    for s in(-1,1): q=q.cut(cyly(s*XID,T-10,D/2-1,D/2+4,5))
    add('enclosure','panel_rear',q)
    add('enclosure','door_front',box(-W/2-3,W/2+3,-D/2-6.1,-D/2-3.1,0,H-12))
    add('enclosure','door_handle',box(164,174,-D/2-26,-D/2-6.1,200,212).union(box(164,174,-D/2-26,-D/2-6.1,308,320)).union(box(164,174,-D/2-32,-D/2-26,200,320)))
    lid=box(-198,198,-210,207,T-10,T+103).cut(box(-195,195,-207,204,T-11,T+100)).union(box(-120,120,-207,-186,T,T+3)).union(box(-120,120,186,204,T,T+3))
    for x in(-90,90):
        for y in(-190,190): lid=lid.cut(cyl(x,y,T-1,T+4,2.2))
    lid=lid.cut(cyl(0,150,T+99,T+104,5)); add('enclosure','top_hat_lid',lid)
    add('enclosure','lid_handle',box(-60,-50,-6,6,T+103,T+125).union(box(50,60,-6,6,T+103,T+125)).union(box(-60,60,-6,6,T+125,T+131)))
    add('enclosure','enclosure_exhaust_fan',orig('enclosure_exhaust_fan',-30,165,2))
    return P,lens

if __name__=='__main__':
    src,out=sys.argv[1:3]; pose=[float(v) for v in sys.argv[3:6]] or [6.0,0.0,100.0]
    os.makedirs(out,exist_ok=True)
    for f in os.listdir(out):
        if f.endswith('.brep'): os.remove(os.path.join(out,f))      # only our own generated part files
    P,lens=build(Orig(src),*pose)
    for n,(g,s) in P.items(): s.exportBrep(os.path.join(out,n+'.brep'))
    json.dump({n:g for n,(g,s) in P.items()},open(os.path.join(out,'groups.json'),'w'),indent=1)
    multi=[n for n,(g,s) in P.items() if len(s.Solids())!=1]
    print(len(P),'parts; belts',lens,'; parts with more than one solid:',multi)
