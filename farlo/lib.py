"""Modelling, material and animation helpers for the Farlo film (Blender 5.x)."""
import bpy, bmesh, math, os, json, random
from mathutils import Vector
from bpy_extras.anim_utils import action_get_channelbag_for_slot
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=24; pi=math.pi
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
BLUE,YEL,WHITE,NAVY,SKY,CORAL,MINT='#1F4DFF','#FFCB05','#FBFCFF','#0C1A4D','#A9C6FF','#FF6F61','#35CFA0'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); _f.clear()
_m={}; _f={}
def mat(c,rough=.22,coat=.6,metal=0,trans=0,emit=0):
    k=(c,rough,coat,metal,trans,emit)
    if k in _m: return _m[k]
    m=bpy.data.materials.new(c); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=lin(c); b['Roughness'].default_value=rough; b['Coat Weight'].default_value=coat
    b['Coat Roughness'].default_value=.08; b['Metallic'].default_value=metal; b['Transmission Weight'].default_value=trans
    if emit: b['Emission Color'].default_value=lin(c); b['Emission Strength'].default_value=emit
    _m[k]=m; return m
def link(o,m=None,p=None,loc=(0,0,0),rot=(0,0,0),s=1):
    bpy.context.scene.collection.objects.link(o)
    if m: o.data.materials.append(m)
    o.parent=p; o.location=loc; o.rotation_euler=rot; o.scale=(s,)*3 if isinstance(s,(int,float)) else s
    return o
def empty(p=None,loc=(0,0,0),rot=(0,0,0),s=1,name='grp'):
    return link(bpy.data.objects.new(name,None),None,p,loc,rot,s)
def mesh(name,bm):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=True
    return bpy.data.objects.new(name,me)
def sphere(r,m,p=None,loc=(0,0,0),rot=(0,0,0),s=1):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=r); return link(mesh('ball',bm),m,p,loc,rot,s)
def lathe(prof,m,p=None,loc=(0,0,0),rot=(0,0,0),s=1,sub=2,n=32):
    bm=bmesh.new(); rings=[]
    for r,z in prof:
        rings.append([bm.verts.new((0,0,z))] if r==0 else [bm.verts.new((r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z)) for i in range(n)])
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n
            if len(a)==1: bm.faces.new((a[0],b[i],b[j]))
            elif len(b)==1: bm.faces.new((a[i],a[j],b[0]))
            else: bm.faces.new((a[i],a[j],b[j],b[i]))
    o=link(mesh('lathe',bm),m,p,loc,rot,s)
    if sub: x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=sub
    return o
def poly(pts,d,m,p=None,loc=(0,0,0),rot=(0,0,0),s=1,bev=.03):
    """2D outline in XZ, extruded along Y; the front faces -Y."""
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,-d/2,z)) for x,z in pts])
    r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,d,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
    o=link(mesh('poly',bm),m,p,loc,rot,s); b=o.modifiers.new('b','BEVEL'); b.width=min(bev,d*.45); b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.6; b.harden_normals=True
    return o
def rrect(w,h,r,n=10):
    r=min(r,w/2-1e-4,h/2-1e-4); out=[]
    for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,.5),(-w/2+r,-h/2+r,1),(w/2-r,-h/2+r,1.5)):
        out+=[(cx+r*math.cos(pi*(a0+.5*i/n)),cz+r*math.sin(pi*(a0+.5*i/n))) for i in range(n+1)]
    return out
def box(w,h,d,r,m,p=None,loc=(0,0,0),rot=(0,0,0),s=1,bev=.03): return poly(rrect(w,h,r),d,m,p,loc,rot,s,bev)
def text(t,size,m,p=None,loc=(0,0,0),rot=(0,0,0),d=.02,align='CENTER',font='Bold',s=1,bev=None):
    c=bpy.data.curves.new('txt','FONT'); c.body=t; c.size=size; c.extrude=d; c.bevel_depth=(d*.35 if d>.015 else 0) if bev is None else bev; c.bevel_resolution=2; c.offset=-c.bevel_depth*.8
    if font not in _f: _f[font]=bpy.data.fonts.load(f'{HERE}/assets/Archivo-{font}.ttf')
    c.font=_f[font]; c.align_x=align; c.align_y='CENTER'
    o=bpy.data.objects.new(t[:12],c); return link(o,m,p,loc,(rot[0]+pi/2,rot[1],rot[2]),s)
def tube(pts,r,m,p=None,loc=(0,0,0),rot=(0,0,0),s=1,cyc=False):
    c=bpy.data.curves.new('tube','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; c.use_fill_caps=True
    q=c.splines.new('BEZIER'); q.bezier_points.add(len(pts)-1); q.use_cyclic_u=cyc
    for b,v in zip(q.bezier_points,pts): b.co=v; b.handle_left_type=b.handle_right_type='AUTO'
    return link(bpy.data.objects.new('tube',c),m,p,loc,rot,s)
def word(t,size,m,p,loc=(0,0,0),d=.1):
    """One object per letter, spaced and kerned as the font intends, centred on loc."""
    def right(x):
        o=text(x,size,m,d=0,align='LEFT'); bpy.context.view_layer.update(); w=max(v[0] for v in o.bound_box); bpy.data.objects.remove(o); return w
    off=[right(t[:i]+'l')-right('l') for i in range(len(t))]; off=[x+i*size*.035 for i,x in enumerate(off)]; w=right(t)+(len(t)-1)*size*.035; return [text(c,size,m,p,(loc[0]+x-w/2,loc[1],loc[2]),d=d,align='LEFT') for c,x in zip(t,off)]
def cloud(p=None,loc=(0,0,0),s=1,seed=0,rot=(0,0,0)):
    key=('cloud',seed%4); me=bpy.data.meshes.get(f'cloud{seed%4}')
    if not me:
        rnd=random.Random(seed%4+5); bm=bmesh.new()
        for i in range(9):
            x=(i/8-.5)*2.6; r=.34+.42*(1-abs(x)/1.45)+rnd.uniform(-.05,.1)
            t=bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r); bmesh.ops.translate(bm,vec=(x,rnd.uniform(-.25,.25),r*.72+rnd.uniform(-.05,.12)),verts=t['verts'])
        me=bpy.data.meshes.new('raw'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o)
        a=o.modifiers.new('r','REMESH'); a.mode='VOXEL'; a.voxel_size=.05; a.use_smooth_shade=True
        b=o.modifiers.new('s','SMOOTH'); b.iterations=14; b.factor=.6
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name=f'cloud{seed%4}'; bpy.data.objects.remove(o)
        me.materials.clear(); me.materials.append(mat('#F4F7FF',.8,0,emit=.3))
    return link(bpy.data.objects.new('cloud',me),None,p,loc,rot,s)
# ---------- animation ----------
def key(o,path,ks,idx=-1):
    """ks: [(frame,value,interp,ease)]; the interp describes the move leaving that key."""
    for k in ks:
        v=k[1]
        if idx<0: setattr(o,path,v if not (path=='scale' and isinstance(v,(int,float))) else (v,)*3)
        else: getattr(o,path)[idx]=v
        o.keyframe_insert(path,index=idx,frame=k[0])
    ad=o.animation_data; bag=action_get_channelbag_for_slot(ad.action,ad.action_slot)
    for fc in bag.fcurves:
        if fc.data_path!=path or (idx>=0 and fc.array_index!=idx): continue
        for kp in fc.keyframe_points:
            for k in ks:
                if abs(kp.co[0]-k[0])<.01: kp.interpolation=k[2] if len(k)>2 else 'SINE'; kp.easing=k[3] if len(k)>3 else 'EASE_IN_OUT'
def pop(o,f,d=11,to=None):
    to=to or tuple(o.scale); key(o,'scale',[(f,(0,0,0),'BACK','EASE_OUT'),(f+d,to)])
def bob(o,n,amp=.06,per=60,ph=0,rot=.04):
    z=o.location.z; r=o.rotation_euler.y
    for f in range(1,n+13,6): 
        o.location.z=z+amp*math.sin(2*pi*(f/per+ph)); o.keyframe_insert('location',index=2,frame=f)
        o.rotation_euler.y=r+rot*math.sin(2*pi*(f/per+ph+.2)); o.keyframe_insert('rotation_euler',index=1,frame=f)
def scene(name,n,bg=('#CFE0FF','#EEF2FF','#FFE9BE')):
    reset(); sc=bpy.context.scene; sc.name=name; sc.frame_start=1; sc.frame_end=n; sc.render.fps=FPS
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1920,1080; r.use_persistent_data=True
    r.use_motion_blur=True; r.motion_blur_shutter=.45
    c=sc.cycles; c.device='CPU'; c.samples=8; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='BALANCED'; c.denoising_prefilter='FAST'
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=4; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=4
    sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.exposure=.22; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes; L=nt.links; N.clear()
    tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35
    rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=lin(bg[2]); e[0].position=.12; e[1].color=lin(bg[0]); e[1].position=1.1; q=e.new(.55); q.color=lin(bg[1])
    A=N.new('ShaderNodeBackground'); B=N.new('ShaderNodeBackground'); B.inputs[0].default_value=lin('#EAF0FF'); B.inputs[1].default_value=.75
    lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader'); out=N.new('ShaderNodeOutputWorld')
    L.new(tc.outputs['Window'],sp.inputs[0]); L.new(sp.outputs[0],ad.inputs[0]); L.new(sp.outputs[1],ad.inputs[2]); L.new(ad.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],A.inputs[0])
    L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); L.new(B.outputs[0],mx.inputs[1]); L.new(A.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs[0])
    for loc,size,e,col in (((-6,-6,8),5,620,'#FFF6E6'),((7,-3,4),4,220,'#BFD2FF'),((1,7,6),5,420,'#FFFFFF')):
        l=bpy.data.lights.new('area','AREA'); l.size=size; l.energy=e; l.color=lin(col)[:3]; o=bpy.data.objects.new('area',l); link(o,None,None,loc)
        o.rotation_euler=(Vector((0,0,1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return sc
def camera(ks,lens=60,fstop=1.2,focus=None):
    """ks: [(frame,cam_loc,target_loc,interp,ease)]"""
    c=bpy.data.cameras.new('cam'); c.lens=lens*.74; o=link(bpy.data.objects.new('cam',c)); t=empty(name='target')
    k=o.constraints.new('TRACK_TO'); k.target=t; k.track_axis='TRACK_NEGATIVE_Z'; k.up_axis='UP_Y'
    key(o,'location',[(a[0],a[1],*a[3:]) for a in ks]); key(t,'location',[(a[0],a[2],*a[3:]) for a in ks])
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_object=focus or t; bpy.context.scene.camera=o; return o
# ---------- props ----------
def plane_mark(size,m,p=None,loc=(0,0,0),d=.12,rot=(0,0,0)):
    g=empty(p,loc,rot,size)
    poly([(1,.9),(-1,.18),(-.3,-.12)],d/size,m,g,bev=.05); poly([(1,.9),(-.12,-.26),(.12,-1)],d/size,m,g,bev=.05); return g
def icon(size,p=None,loc=(0,0,0)):
    g=empty(p,loc,(0,0,0),size); box(2,2,.45,.5,mat(BLUE),g,bev=.12); plane_mark(.62,mat(YEL),g,(0,-.3,0),.16); return g
def person(c,p=None,loc=(0,0,0),s=1,hat=YEL,rot=0,pack=None):
    g=empty(p,loc,(0,0,rot),s); m=mat(c)
    lathe([(0,0),(.55,0),(.72,.1),(.73,.35),(.62,.8),(.42,1.08),(.18,1.18),(0,1.2)],m,g)
    h=empty(g,(0,0,1.62)); g['head']=h.name; sphere(.42,m,h)
    for x in (-.14,.14): sphere(.045,mat(NAVY),h,(x,-.4,.03),s=(1,.6,1.5))
    lathe([(0,.62),(.2,.6),(.33,.5),(.4,.22),(.42,.17),(.66,.05),(.66,.01),(.4,.12),(0,.14)],mat(hat),h,(0,0,.06),(-.12,.1,0))
    if pack: box(.8,.85,.4,.25,mat(pack),g,(0,.72,.62),bev=.15)
    return g
def suitcase(c,p=None,loc=(0,0,0),s=1,rot=(0,0,0)):
    g=empty(p,loc,rot,s); m=mat(c); box(1,1.35,.5,.2,m,g,(0,0,.85),bev=.12)
    for x in (-.3,-.1,.1,.3): box(.06,1.1,.06,.03,m,g,(x,-.25,.85),bev=.02)
    tube([(-.2,0,1.45),(-.2,0,1.95),(.2,0,1.95),(.2,0,1.45)],.035,mat(NAVY),g)
    for x in (-.35,.35): sphere(.09,mat(NAVY),g,(x,0,.1),s=(.6,1,1))
    return g
def window(c,p=None,loc=(0,0,0),rot=(0,0,0),s=1,v=0):
    g=empty(p,loc,rot,s); W=mat(WHITE); box(2,1.4,.12,.14,W,g); box(1.92,.24,.06,.1,mat(c),g,(0,-.06,.54),bev=.02)
    for i in range(3): sphere(.045,W,g,(-.82+i*.13,-.1,.54),s=(1,.4,1))
    if v%2: 
        box(.75,.75,.05,.08,mat(SKY),g,(-.5,-.07,-.1)); [box(w,.09,.04,.045,mat('#C9D3EE'),g,(.05+w/2,-.07,.18-i*.2)) for i,w in enumerate((.75,.6,.7))]
    else: [box(.52,.62,.05,.08,mat(q),g,(-.6+i*.6,-.07,-.08)) for i,q in enumerate((SKY,YEL,SKY))]
    return g
def bubble(t,c,p=None,loc=(0,0,0),rot=(0,0,0),s=1,flip=1,tc=WHITE):
    g=empty(p,loc,rot,s); w=max(.9,.17*len(t)+.42); box(w,.62,.2,.28,mat(c),g,bev=.08)
    poly([(flip*-.3,-.2),(flip*-.02,-.2),(flip*-.34,-.52)],.18,mat(c),g,bev=.04); text(t,.32,mat(tc),g,(0,-.11,0)); return g
def phone(p=None,loc=(0,0,0),rot=(0,0,0),s=1,screen='#F3F6FF'):
    g=empty(p,loc,rot,s); box(1.7,3.4,.2,.3,mat(NAVY,.18),g,bev=.07); box(1.56,3.26,.04,.24,mat(screen,.35,.3),g,(0,-.1,0),bev=.01)
    box(.42,.1,.03,.05,mat(NAVY),g,(0,-.125,1.48),bev=.01); return g
def pin(c,p=None,loc=(0,0,0),rot=(0,0,0),s=1):
    g=empty(p,loc,rot,s); lathe([(0,0),(.05,.03),(.2,.34),(.36,.62),(.4,.85),(.3,1.12),(.12,1.24),(0,1.25)],mat(c),g); sphere(.17,mat(WHITE),g,(0,-.3,.85)); return g
def jet(p=None,loc=(0,0,0),rot=(0,0,0),s=1):
    """Toy airliner pointing +X."""
    g=empty(p,loc,rot,s); W=mat(WHITE); B=mat(BLUE); Y=mat(YEL)
    lathe([(0,-1.75),(.12,-1.7),(.3,-1.2),(.5,-.6),(.55,0),(.55,.7),(.47,1.15),(.25,1.45),(0,1.52)],W,g,rot=(0,pi/2,0))
    flat=(-pi/2,0,0)
    poly([(.45,0),(-.35,0),(-.95,1.9),(-.6,1.95)],.13,B,g,(0,.3,-.12),(pi/2+pi,0,0),bev=.05)
    poly([(.45,0),(-.35,0),(-.95,-1.9),(-.6,-1.95)],.13,B,g,(0,-.3,-.12),(pi/2+pi,0,0),bev=.05)
    for q in (1,-1): poly([(-1.2,0),(-1.55,0),(-1.8,.72*q),(-1.6,.74*q)],.09,B,g,(0,.1*q,.12),(-pi/2,0,0),bev=.03)
    poly([(-1.0,.3),(-1.6,.15),(-1.85,1.05),(-1.6,1.08)],.12,Y,g,bev=.05)
    for q in (1,-1): lathe([(0,-.3),(.13,-.28),(.19,0),(.18,.25),(.13,.28),(0,.22)],Y,g,(.0,.95*q,-.32),(0,pi/2,0))
    for q in (1,-1):
        for i in range(6): sphere(.07,mat(NAVY),g,(.72-i*.27,.535*q,.13),s=(1,.3,1.15))
    return g
def palm(p=None,loc=(0,0,0),s=1):
    g=empty(p,loc,(0,0,0),s); tube([(0,0,0),(.08,0,.5),(.28,0,1.05)],.075,mat('#C98A4B',.5,.1),g)
    for i in range(7):
        a=2*pi*i/7; bm=bmesh.new(); rows=[]
        for j in range(7):
            u=j/6; w=.17*math.sin(pi*min(1,u*.93+.07))+.01; z=.22*math.sin(u*pi*.75)-.42*u*u; rows.append((bm.verts.new((u*.85,-w,z-.04)),bm.verts.new((u*.85,0,z)),bm.verts.new((u*.85,w,z-.04))))
        for q,r in zip(rows,rows[1:]): bm.faces.new((q[0],r[0],r[1],q[1])); bm.faces.new((q[1],r[1],r[2],q[2]))
        o=link(mesh('leaf',bm),mat(MINT),g,(.28,0,1.06),(0,0,a)); o.modifiers.new('t','SOLIDIFY').thickness=.04; x=o.modifiers.new('s','SUBSURF'); x.levels=x.render_levels=2
    for a in (0,2.1,4.2): sphere(.075,mat(YEL),g,(.28+.1*math.cos(a),.1*math.sin(a),.98))
    return g
def pedestal(r,p=None,loc=(0,0,0),c=WHITE):
    return lathe([(0,-.35),(r-.1,-.35),(r,-.3),(r,-.05),(r-.05,0),(r-.12,0),(0,0)],mat(c,.3,.4),p,loc,sub=2,n=64)
def globe(R,p=None):
    from shapely.geometry import shape, Polygon, Point; from shapely.prepared import prep; from shapely.strtree import STRtree
    T=json.load(open(f'{HERE}/assets/land-110m.json')); k,tr=T['transform']['scale'],T['transform']['translate']; arcs=[]
    for a in T['arcs']:
        x=y=0; o=[]
        for dx,dy in a: x+=dx; y+=dy; o.append((x*k[0]+tr[0],y*k[1]+tr[1]))
        arcs.append(o)
    ring=lambda r: sum(([*(arcs[i] if i>=0 else arcs[~i][::-1])] for i in r),[])
    P=[Polygon(ring(g[0]),[ring(h) for h in g[1:]]).buffer(0) for g in T['objects']['land']['geometries'][0]['arcs']]; P=[q for q in P if q.area>12 and not (q.bounds[2]-q.bounds[0]>300 and -25<q.centroid.y<-5) and q.centroid.y>-60 and (q.centroid.y<64 or q.area>300)]; tree=STRtree(P); PP=[prep(q) for q in P]
    g=empty(p); sphere(R,mat('#E9F0FF',.12,1),g)
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=7,radius=R*1.004); kill=[]
    for f in bm.faces:
        c=f.calc_center_median().normalized(); pt=Point(math.degrees(math.atan2(c.y,c.x)),math.degrees(math.asin(c.z)))
        if pt.y<-50 or not any(PP[i].contains(pt) for i in tree.query(pt)): kill.append(f)
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    o=link(mesh('land',bm),mat(BLUE),g); s=o.modifiers.new('sm','SMOOTH'); s.iterations=5; s.factor=.5
    d=o.modifiers.new('so','SOLIDIFY'); d.thickness=R*.045; d.offset=1; b=o.modifiers.new('s2','SMOOTH'); b.iterations=3; b.factor=.4
    return g
def ll(lon,lat,R): a,b=math.radians(lon),math.radians(lat); return Vector((R*math.cos(b)*math.cos(a),R*math.cos(b)*math.sin(a),R*math.sin(b)))
