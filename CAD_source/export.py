"""Exports STEP, STL and DXF files. usage: export.py <brep dir> <output dir> [job]   jobs: a group name | assembly | stl | dxf | (none = all, in parallel)"""
import sys, os, json, subprocess, glob
import cadquery as cq
from cadquery import Color, Assembly, exporters
FILES={'frame':'01_frame','z_axis':'02_z_axis','xy_gantry':'03_xy_gantry','toolhead':'04_toolhead','bed':'05_bed','electronics':'06_electronics','brackets':'07_brackets','enclosure':'08_enclosure'}
PLATES={'idler_plate_upper':1,'idler_plate_lower':1,'top_corner_plate_rear':1,'xy_motor_plate':1,'z_motor_plate':1,'front_corner_plate_bottom':1,'front_corner_plate_top':1,'gantry_idler_plate_upper':1,'gantry_idler_plate_lower':1,'gantry_plate':2,'gantry_spacer':3,'toolhead_plate':1,'deck_plate':1,'bed_carrier_plate':1}
PANELS=['panel_left','panel_right','panel_rear','door_front','bay_cover']
PRINT={'z_arm_left':180,'z_arm_right':180,'z_arm_rear':180,'hotend_mount':0,'hotend_clamp':0,'fan_shroud':0,'cooling_duct_left':180,'cooling_duct_right':180,'probe_arm':0,'belt_clamp':0,'belt_clamp_cap':0,'belt_tensioner_block_left':0,'belt_tensioner_block_right':0,'bay_cover_bracket_front_left':180,'bay_cover_bracket_front_right':180,'bay_cover_bracket_rear_left':180,'bay_cover_bracket_rear_right':180}
def colour(n):
    for k,c in [('belt_upper',(.85,.15,.1)),('belt_lower',(.1,.3,.9)),('belt_t',(.9,.55,.15)),('belt_c',(.9,.55,.15)),('motor_plate',(.75,.78,.8)),('motor',(.15,.15,.17)),('rail',(.8,.82,.85)),('carriage',(.35,.55,.75)),('beam',(.6,.62,.65)),('post',(.6,.62,.65)),('deck_bar',(.6,.62,.65)),('leadscrew',(.8,.7,.35)),('nut',(.8,.7,.35)),('z_arm',(.9,.55,.15)),('bed_heater',(.2,.2,.22)),('silicone',(.85,.3,.2)),('insulation',(.9,.9,.85)),('fuse',(.9,.9,.2)),('duct',(.3,.7,.4)),('shroud',(.9,.55,.15)),('mount',(.9,.55,.15)),('bracket',(.9,.55,.15)),('fan',(.2,.2,.24)),('controller',(.1,.5,.25)),('panel',(.6,.75,.85)),('door',(.6,.75,.85)),('lid',(.6,.75,.85)),('cover',(.6,.75,.85)),('heater',(.8,.3,.2)),('nozzle',(.85,.65,.2)),('plate',(.75,.78,.8))]:
        if k in n: return Color(*c, .35 if k in('panel','door','lid','cover') else 1)
    return Color(.7,.7,.7)
def asm(names,d,name,out):
    a=Assembly(name=name)
    for n in names: a.add(cq.Workplane(obj=cq.Shape.importBrep(os.path.join(d,n+'.brep'))),name=n,color=colour(n))
    a.export(out)
def best_face(s,t):
    f=[x for x in s.Faces() if x.geomType()=='PLANE']; bb=s.BoundingBox(); ax=min((bb.xlen,'x'),(bb.ylen,'y'),(bb.zlen,'z'))[1]
    f=[x for x in f if abs(getattr(x.normalAt(),ax))>.99]; return max(f,key=lambda x:x.Area()),ax
if __name__=='__main__':
    d,o=sys.argv[1:3]; G=json.load(open(os.path.join(d,'groups.json')))
    if len(sys.argv)==3:
        [os.makedirs(os.path.join(o,k),exist_ok=True) for k in('STL_print','DXF_cut_3mm_aluminium','DXF_panels')]; jobs=[*FILES,'assembly','stl','dxf']; ps=[subprocess.Popen([sys.executable,__file__,d,o,j]) for j in jobs]; sys.exit(max(p.wait() for p in ps))
    j=sys.argv[3]
    if j in FILES: asm([n for n in G if G[n]==j],d,j,os.path.join(o,FILES[j]+'.step'))
    elif j=='assembly': asm(list(G),d,'printer_v2',os.path.join(o,'printer_assembly_v2.step'))
    elif j=='stl':
        for n,r in PRINT.items():
            s=cq.Shape.importBrep(os.path.join(d,n+'.brep')); s=s.rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),r) if r else s; b=s.BoundingBox()
            s=s.moved(cq.Location(cq.Vector(-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin))); s.exportStl(os.path.join(o,'STL_print',n+'.stl'),.05,.2)
    elif j=='dxf':
        for n in sorted(G):
            k=next((k for k in sorted(PLATES,key=len,reverse=True) if n.startswith(k)),None)
            if not k and n not in PANELS: continue
            f,ax=best_face(cq.Shape.importBrep(os.path.join(d,n+'.brep')),3)
            if ax=='x': f=f.rotate(cq.Vector(0,0,0),cq.Vector(0,1,0),90)
            if ax=='y': f=f.rotate(cq.Vector(0,0,0),cq.Vector(1,0,0),90)
            b=f.BoundingBox(); f=f.moved(cq.Location(cq.Vector(-b.xmin,-b.ymin,-b.zmin)))
            exporters.exportDXF(cq.Workplane('XY').newObject([f]),os.path.join(o,'DXF_cut_3mm_aluminium',f'{n}__cut_{PLATES[k]}x.dxf') if k else os.path.join(o,'DXF_panels',n+'.dxf'))
    print(j,'done')
