"""Builds otter_recreation.blend: 25 s, 24 fps, 1920x1080.   blender -b -P build.py   (or python with bpy)"""
import bpy, math, os
from bpy_extras import anim_utils
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(H,'assets')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; FPS=24; sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=600
F=lambda t:round(t*FPS)+1
def lin(h,a=1):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return(*[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c],a)

# ---------- animation ----------
def key(o,path,ks,ease='BEZIER',idx=-1,d='EASE_OUT'):
    """ks = [(seconds,value),...]; works on objects and on datablocks owning node sockets / shape keys"""
    for t,v in ks:
        p,_,at=path.rpartition('.'); tgt=o.path_resolve(p) if p else o
        if idx>=0: getattr(tgt,at)[idx]=v
        else: setattr(tgt,at,v)
        o.keyframe_insert(path,index=idx,frame=F(t))
    ad=o.animation_data; bag=anim_utils.action_get_channelbag_for_slot(ad.action,ad.action_slot)
    fr={F(t) for t,_ in ks}
    for fc in bag.fcurves:
        if fc.data_path==path and(idx<0 or fc.array_index==idx):
            for k in fc.keyframe_points:
                if round(k.co.x) in fr: k.interpolation=ease; k.easing=d
def show(objs,a,b):
    for o in objs:
        for t,v in((0,True),(a,False),(b,True)):
            if v and t==0 and a==0: continue
            o.hide_render=v; o.keyframe_insert('hide_render',frame=F(t)); o.hide_viewport=v; o.keyframe_insert('hide_viewport',frame=F(t))
def S3(ks): return[(t,(v,)*3) for t,v in ks]

# ---------- materials ----------
def nt(name):
    m=bpy.data.materials.new(name); t=m.node_tree; t.nodes.clear(); return m,t
class N:
    def __init__(s,t): s.t=t
    def n(s,ty,**kw):
        x=s.t.nodes.new(ty)
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        elif v is not None: sock.default_value=v
    def m(s,op,a,b=None,c=None):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b,c)): s.put(x.inputs[i],v)
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('ShaderNodeMixRGB'); [s.put(x.inputs[i],v) for i,v in enumerate((f,a,b))]; return x.outputs[0]
    def sm(s,v,a,b,o0=0.,o1=1.):
        x=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); [s.put(x.inputs[i],q) for i,q in enumerate((v,a,b,o0,o1))]; return x.outputs[0]
    def val(s,name,v):
        x=s.n('ShaderNodeValue',name=name); x.outputs[0].default_value=v; return x.outputs[0]
    def dist(s,vec,p,sx=1,sy=1,sz=1):
        a=s.n('ShaderNodeVectorMath',operation='SUBTRACT'); s.put(a.inputs[0],vec); a.inputs[1].default_value=p
        b=s.n('ShaderNodeVectorMath',operation='MULTIPLY'); s.put(b.inputs[0],a.outputs[0]); b.inputs[1].default_value=(sx,sy,sz)
        c=s.n('ShaderNodeVectorMath',operation='LENGTH'); s.put(c.inputs[0],b.outputs[0]); return c.outputs['Value']
    def emit(s,col,alpha=None):
        e=s.n('ShaderNodeEmission'); s.put(e.inputs[0],col); r=e.outputs[0]
        if alpha is not None:
            tr=s.n('ShaderNodeBsdfTransparent'); x=s.n('ShaderNodeMixShader'); s.put(x.inputs[0],alpha); s.put(x.inputs[1],tr.outputs[0]); s.put(x.inputs[2],r); r=x.outputs[0]
        s.out(r)
    def out(s,r): s.put(s.n('ShaderNodeOutputMaterial').inputs[0],r)
def flat(name,hexc,alpha=None):
    m,t=nt(name); n=N(t); n.emit(lin(hexc),alpha); m.diffuse_color=lin(hexc); return m
def plastic(name,hexc,rough=.35,em=.25):
    m,t=nt(name); n=N(t); p=n.n('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=lin(hexc); p.inputs['Roughness'].default_value=rough
    p.inputs['Emission Color'].default_value=lin(hexc); p.inputs['Emission Strength'].default_value=em; n.out(p.outputs[0]); return m
def picture(name,file):
    m,t=nt(name); n=N(t); i=n.n('ShaderNodeTexImage'); i.image=bpy.data.images.load(f'{A}/{file}',check_existing=True); i.extension='EXTEND'; n.emit(i.outputs[0]); return m
WHITE=plastic('White soft','FFFFFF',.35,.12); INK=flat('Ink','17141F'); GREY=flat('Grey','8A849C'); PURPLE=flat('Purple','7B3FF2')
def glass():
    m,t=nt('Glass rim'); n=N(t); g=n.n('ShaderNodeBsdfGlossy'); g.inputs[0].default_value=(1,1,1,1); g.inputs['Roughness'].default_value=.08
    e=n.n('ShaderNodeEmission'); lw=n.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45
    n.put(e.inputs[0],n.mix(lw.outputs['Facing'],lin('F1ECFF'),lin('9C86E0'))); x=n.n('ShaderNodeMixShader'); x.inputs[0].default_value=.3
    n.put(x.inputs[1],e.outputs[0]); n.put(x.inputs[2],g.outputs[0]); tr=n.n('ShaderNodeBsdfTransparent'); y=n.n('ShaderNodeMixShader'); y.inputs[0].default_value=.85
    n.put(y.inputs[1],tr.outputs[0]); n.put(y.inputs[2],x.outputs[0]); n.out(y.outputs[0]); return m
GLASS=glass()

# ---------- geometry (panels live in XZ, facing -Y) ----------
def link(name,data,parent=None,loc=(0,0,0),mat=None):
    o=bpy.data.objects.new(name,data); sc.collection.objects.link(o); o.parent=parent; o.location=loc
    if mat: o.data.materials.append(mat)
    return o
def empty(name,loc=(0,0,0),parent=None): return link(name,None,parent,loc)
def loop(w,h,r,seg=10,side=14):
    r=min(r,w/2-1e-4,h/2-1e-4); P=[]; c=[(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]
    for i,(cx,cz,a0) in enumerate(c):
        arc=[(cx+r*math.cos(math.radians(a0+90*k/seg)),cz+r*math.sin(math.radians(a0+90*k/seg))) for k in range(seg+1)]; P+=arc
        nx,nz,na=c[(i+1)%4]; e=(nx+r*math.cos(math.radians(na)),nz+r*math.sin(math.radians(na))); s=arc[-1]
        P+=[(s[0]+(e[0]-s[0])*k/side,s[1]+(e[1]-s[1])*k/side) for k in range(1,side)]
    return P
WAVES=[lambda x,z:(.10*math.sin(z*2.1+.6),.45*math.sin(z*1.7+x*.8),.05*math.sin(x*2.4)),
       lambda x,z:(.08*math.cos(z*2.6),.35*math.cos(x*1.5-z*1.2),.07*math.cos(x*2+1))]
def waves(o,off=(0,0)):
    o.shape_key_add(name='Basis')
    for i,f in enumerate(WAVES):
        k=o.shape_key_add(name=f'wave{i+1}'); k.slider_min=-2; k.slider_max=2; k.value=0
        for j,v in enumerate(o.data.vertices):
            dx,dy,dz=f(v.co.x+off[0],v.co.z+off[1]); k.data[j].co=(v.co.x+dx,v.co.y+dy,v.co.z+dz)
def panel(name,w,h,r,mat,parent=None,loc=(0,0,0),aspect=None,wave=False,rings=12):
    L=loop(w,h,r); n=len(L); V=[(0,0,0)]+[(x*k/rings,0,z*k/rings) for k in range(1,rings+1) for x,z in L]
    Fc=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(k-1)*n+i,1+k*n+i,1+k*n+(i+1)%n,1+(k-1)*n+(i+1)%n) for k in range(1,rings) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); uv=me.uv_layers.new(); su=sv=1
    if aspect: a=w/h; su,sv=(1,aspect/a) if a>aspect else(a/aspect,1)
    for l in me.loops:
        x,_,z=V[l.vertex_index]; uv.data[l.index].uv=(.5+x/w*su,.5+z/h*sv+(1-sv)*.25)
    o=link(name,me,parent,loc,mat)
    if wave: waves(o,(loc[0],loc[2]))
    return o
def rim(name,w,h,r,th,mat,parent=None,loc=(0,0,0),wave=False,depth=1.6):
    L=loop(w,h,r); n=len(L); q=10; V=[]
    for i,(x,z) in enumerate(L):
        a,b=L[i-1],L[(i+1)%n]; tx,tz=b[0]-a[0],b[1]-a[1]; l=math.hypot(tx,tz) or 1; nx,nz=tz/l,-tx/l
        V+=[(x+nx*th*math.cos(2*math.pi*k/q),depth*th*math.sin(2*math.pi*k/q),z+nz*th*math.cos(2*math.pi*k/q)) for k in range(q)]
    Fc=[(i*q+k,((i+1)%n)*q+k,((i+1)%n)*q+(k+1)%q,i*q+(k+1)%q) for i in range(n) for k in range(q)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); me.shade_smooth(); o=link(name,me,parent,loc,mat)
    if wave: waves(o,(loc[0],loc[2]))
    return o
FONT={k:bpy.data.fonts.load(f'{A}/Archivo-{k}.ttf') for k in('Medium','Bold')}
def text(s,size,mat,parent=None,loc=(0,0,0),w='Medium',al='LEFT',ext=0):
    c=bpy.data.curves.new('T '+s[:16],'FONT'); c.body=s; c.font=FONT[w]; c.size=size; c.align_x=al; c.align_y='CENTER'; c.extrude=ext; c.space_line=1.25
    o=link(c.name,c,parent,loc,mat); o.rotation_euler=(math.pi/2,0,0); return o
def capsule(name,r,half,mat,parent,loc):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r); o=bpy.context.object; o.name=name; o.parent=parent; o.location=loc; o.data.shade_smooth(); o.data.materials.append(mat)
    o.shape_key_add(name='Basis'); k=o.shape_key_add(name='length'); k.slider_max=3
    for j,v in enumerate(o.data.vertices): k.data[j].co=(v.co.x,v.co.y,v.co.z+(half if v.co.z>.001 else -half if v.co.z<-.001 else 0))
    k.value=1; return o

# ---------- camera, light, background ----------
cam=link('Camera',bpy.data.cameras.new('Camera'),None,(0,-12,0)); cam.rotation_euler=(math.pi/2,0,0); cam.data.lens=50; sc.camera=cam
for n,loc,e,s,c in(('Key',(-4,-7,7),620,3,(1,1,1)),('Fill',(6,-6,-2),130,5,(.75,.6,1))):
    l=bpy.data.lights.new(n,'AREA'); l.energy=e; l.size=s; l.color=c; o=link(n,l,None,loc); t=o.constraints.new('TRACK_TO'); t.target=TGT if n!='Key' else globals().setdefault('TGT',empty('Light target'))
w=bpy.data.worlds.new('World'); sc.world=w; w.node_tree.nodes['Background'].inputs[0].default_value=lin('E6DEFB'); w.node_tree.nodes['Background'].inputs[1].default_value=.45
bgm,t=nt('Gradient background'); n=N(t); co=n.n('ShaderNodeTexCoord').outputs['Window']; dr=n.val('drift',0)
mp=n.n('ShaderNodeVectorMath',operation='ADD'); cb=n.n('ShaderNodeCombineXYZ'); n.put(mp.inputs[0],co)
n.put(cb.inputs[0],n.m('MULTIPLY',n.m('SINE',dr),.05)); n.put(cb.inputs[1],n.m('MULTIPLY',n.m('COSINE',n.m('MULTIPLY',dr,.8)),.06)); n.put(mp.inputs[1],cb.outputs[0]); v=mp.outputs[0]
c=lin('F5F2FB')
for p,sx,sy,r,hx,st in(((-.02,.5,0),1.25,1.,.5,'AE90F5',1.),((.5,-.05,0),1.,1.2,.48,'C4A4F6',1.),((1,.28,0),1.1,.9,.5,'A282F4',1.),((.22,1,0),1.,1.2,.45,'DCC8FB',.85)):
    c=n.mix(n.sm(n.dist(v,p,sx,sy),0.,r,st,0.),c,lin(hx))
sep=n.n('ShaderNodeSeparateXYZ'); n.put(sep.inputs[0],v); blue=n.mix(n.sm(n.m('ADD',sep.outputs[0],n.m('MULTIPLY',sep.outputs[1],-.7)),-.4,.9),lin('E3EAFC'),lin('6F8CF6'))
n.emit(n.mix(n.val('call_blue',0),c,blue)); bg=panel('Background',60,40,.1,bgm,None,(0,16,0),rings=1)
key(bgm.node_tree,'nodes["drift"].outputs[0].default_value',[(0,0),(25,9)],'LINEAR')
key(bgm.node_tree,'nodes["call_blue"].outputs[0].default_value',[(0,0),(3.6,0),(4.3,1),(8.6,1),(9.4,0)])

# ---------- orb + mark ----------
om,t=nt('Orb'); n=N(t); g=n.n('ShaderNodeTexCoord'); ns=n.n('ShaderNodeTexNoise',noise_dimensions='4D'); ns.inputs['Scale'].default_value=.75; ns.inputs['Detail'].default_value=0
n.put(ns.inputs['Vector'],g.outputs['Object']); flow=n.val('flow',0); n.put(ns.inputs['W'],flow)
a=n.n('ShaderNodeVectorMath',operation='SUBTRACT'); n.put(a.inputs[0],ns.outputs['Color']); a.inputs[1].default_value=(.5,.5,.5); b=n.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); n.put(b.inputs[0],a.outputs[0]); b.inputs[1].default_value=(.8,)*3; n.put(b.inputs[2],g.outputs['Object']); v=b.outputs[0]
c=lin('B45CF2')
for p,sx,sz,r,hx in(((-.25,-.8,.45),1,1,.9,'E29CFB'),((-.35,-.8,-.5),1,1,.7,'CB62F2'),((.75,-.5,.35),1,1,.7,'9A5CF6'),((.2,-.9,-.65),1.4,1,.75,'5A1FE6'),((.55,-.75,-.3),1.1,.85,.85,'0A84F2'),((-.45,-.6,.82),.8,1.4,.72,'4CC0FF'),((-.95,-.2,-.5),1.3,1,.7,'35B0FF'),((1,-.1,-.05),1.6,1,.55,'5FA8FF')):
    c=n.mix(n.sm(n.dist(v,p,sx,1,sz),0.,r,1.,0.),c,lin(hx))
lw=n.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; fc=lw.outputs['Facing']
n.emit(n.mix(n.sm(fc,.62,1.,0.,.55),c,lin('F0C8FF')),n.sm(fc,.8,.97,1.,0.)); key(om.node_tree,'nodes["flow"].outputs[0].default_value',[(0,0),(25,5)],'LINEAR')
orb=empty('ORB ctrl'); bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=1); ball=bpy.context.object; ball.name='Orb'; ball.data.shade_smooth(); ball.data.materials.append(om); ball.scale=(1.84,)*3; ball.parent=orb
mark=empty('Mark ctrl',(0,-1.95,0),orb); K=.0078
bpy.ops.mesh.primitive_torus_add(major_radius=42*K,minor_radius=14*K,major_segments=96,minor_segments=32,rotation=(math.pi/2,0,0)); O=bpy.context.object; O.name='Mark O'; O.data.shade_smooth(); O.data.materials.append(WHITE); O.parent=mark; O.location=(-102*K,0,0)
bars=[capsule(f'Mark bar {i+1}',14.5*K,h*K,WHITE,mark,(x*K,0,0)) for i,(x,h) in enumerate(((-15,41),(30,41),(76,7),(121,21)))]
def talk(a,b):
    for i,o in enumerate(bars):
        T=[a+k*.17 for k in range(int((b-a)/.17))]
        key(o.data.shape_keys,'key_blocks["length"].value',[(t,1+(.0 if k in(0,len(T)-1) else [.35,.3,1.7,.9][i]*math.sin(k*1.9+i*1.3)*(.5+.5*math.sin(k*.7)**2))) for k,t in enumerate(T)])
O.rotation_mode='XYZ'
for i,o in enumerate([O]+bars): key(o,'scale',S3([(0,.001),(.55+i*.08,.001),(1.15+i*.08,1)]),'BACK')
key(orb,'scale',S3([(0,.001),(.9,1)]),'BACK')
key(orb,'rotation_euler',[(0,-1.2),(1.4,0)],'EXPO',2)
key(orb,'scale',S3([(3.4,1.06)]),'SINE',d='EASE_IN_OUT'); key(orb,'scale',S3([(3.95,.001)]),'BACK'); 
key(orb,'scale',S3([(13.0,.001),(13.7,.5)]),'BACK'); key(orb,'scale',S3([(19,.5)]),'SINE'); key(orb,'scale',S3([(19.4,.001),(22.0,.001),(22.8,.74)]),'BACK')
key(orb,'location',[(0,(0,0,0)),(13,(0,0,0)),(16.2,(0,0,.06)),(19,(0,0,0)),(21.9,(0,0,.62)),(25,(0,0,.62))])
talk(1.9,3.4); talk(14,19); talk(23.2,25)
ORB=[ball,O]+bars; show(ORB,0,25.1)
for o in ORB:
    for t,v in((3.98,True),(13,False),(19.42,True),(22,False)):
        o.hide_render=o.hide_viewport=v; o.keyframe_insert('hide_render',frame=F(t)); o.keyframe_insert('hide_viewport',frame=F(t))
def pop(o,t0,t1=None,s=1,out=.35):
    key(o,'scale',S3([(max(0,t0),.001),(t0+.6,s)]),'BACK')
    if t1: key(o,'scale',S3([(t1-out,s)]),'BACK',d='EASE_IN'); key(o,'scale',S3([(t1,.001)]),'LINEAR')

# ---------- shot 2: call window ----------
cw=empty('CALL ctrl'); G=[]
black=flat('Call black','111113'); btn=flat('Button','2A2A2E'); red=flat('End call','E5173F'); icon=flat('Icon','FFFFFF')
PA,PB=picture('Speaker A','speaker_A.png'),picture('Speaker B','speaker_B.png')
G+=[panel('Call body',7.6,5.2,.18,black,cw,wave=True,rings=20),panel('Call tile A',2.75,3.4,.14,PA,cw,(-2.1,-.03,.62),2/3,True,18),panel('Call tile B',2.75,3.4,.14,PB,cw,(2.1,-.03,.62),2/3,True,18)]
WV=list(G)
def tri(p,parent,loc):
    me=bpy.data.meshes.new('tri'); me.from_pydata([(x,0,z) for x,z in p],[],[tuple(range(len(p)))]); return link('Icon tri',me,parent,loc,icon)
for i in range(6):
    e=empty(f'Button {i+1}',(-1.75+i*.7 if i<5 else 1.85,-.55,-1.7),cw); G.append(panel(f'Button face {i+1}',.72 if i==5 else .52,.52,.17,red if i==5 else btn,e,rings=2)); y=-.03
    P=lambda w,h,x=0,z=0,m=icon:G.append(panel('Icon',w,h,.05,m,e,(x,y,z),rings=1))
    if i==0: P(.26,.19,0,.02); G.append(tri([(-.08,-.06),(.02,-.06),(-.08,-.14)],e,(0,y,0)))
    if i==1: [P(.05,.05,x) for x in(-.09,0,.09)]
    if i==2: P(.2,.18,-.04); G.append(tri([(.08,0),(.16,.07),(.16,-.07)],e,(0,y,0)))
    if i==3: P(.27,.2); y=-.05; P(.07,.03,-.06,0,btn); P(.07,.03,.06,0,btn)
    if i==4: P(.1,.18,0,.04); P(.18,.03,0,-.08); P(.03,.08,0,-.1)
    if i==5: P(.34,.09,0,.03); P(.1,.12,-.13,-.02); P(.1,.12,.13,-.02)
    pop(e,4.35+i*.06)
key(cw,'scale',S3([(3.7,.001),(4.6,.86)]),'BACK'); key(cw,'rotation_euler',[(3.7,(.35,0,.5)),(4.9,(-.6,0,0)),(8,(-.45,0,-.03))],'CUBIC'); key(cw,'location',[(3.7,(0,2,-3)),(4.7,(0,0,-.3)),(8,(0,-.8,-.3))],'CUBIC')
for o in WV:
    key(o.data.shape_keys,'key_blocks["wave1"].value',[(3.7,1.6),(4.5,-.5),(5.2,.25),(6.3,.0),(6.8,.45),(7.4,-.2),(8,.1)]); key(o.data.shape_keys,'key_blocks["wave2"].value',[(3.7,-1.2),(4.8,.4),(5.8,0),(7,.4),(8,0)])
show(G,3.7,8.2)

# ---------- speech blob -> transcript wall (one animated mask drives blob and text) ----------
bg_=bpy.data.node_groups.new('BlobMask','ShaderNodeTree'); bg_.interface.new_socket('Alpha',in_out='OUTPUT',socket_type='NodeSocketFloat'); bg_.interface.new_socket('Edge',in_out='OUTPUT',socket_type='NodeSocketFloat')
n=N(bg_); pos=n.n('ShaderNodeNewGeometry').outputs['Position']; R=n.val('radius',0); W=n.val('churn',0); FD=n.val('fade',1)
def nse(sc_,): 
    x=n.n('ShaderNodeTexNoise',noise_dimensions='4D'); x.inputs['Scale'].default_value=sc_; x.inputs['Detail'].default_value=0; n.put(x.inputs['Vector'],pos); n.put(x.inputs['W'],W); return n.m('SUBTRACT',x.outputs[0],.5)
wob=n.m('MULTIPLY',n.m('ADD',n.m('MULTIPLY',nse(.9),1.05),n.m('MULTIPLY',nse(2.6),.42)),n.m('MINIMUM',R,1.)); D=n.m('SUBTRACT',n.m('ADD',R,wob),n.dist(pos,(0,0,0),1,0,1.05))
go=n.n('NodeGroupOutput'); n.put(go.inputs[0],n.m('MULTIPLY',n.sm(D,0.,.025),FD)); n.put(go.inputs[1],n.sm(D,0.,.13))
def masked(name,col,edge=None):
    m,t=nt(name); q=N(t); gn=q.n('ShaderNodeGroup'); gn.node_tree=bg_; q.emit(q.mix(gn.outputs[1],lin(edge),lin(col)) if edge else lin(col),gn.outputs[0]); return m
BM=masked('Speech blob','F6F4FE','B4A6F2'); BT=masked('Blob text','17141F'); BP=masked('Blob purple','7B3FF2'); BG=masked('Blob grey','8A849C')
B='nodes["radius"].outputs[0].default_value'
key(bg_,B,[(5.0,0),(5.6,1.25),(6.7,1.55)],'BACK'); key(bg_,B,[(7.6,8)],'CUBIC'); key(bg_,B,[(6.7,1.55)],'CUBIC',d='EASE_IN')
key(bg_,'nodes["churn"].outputs[0].default_value',[(5,0),(8,3.2)],'LINEAR'); key(bg_,'nodes["fade"].outputs[0].default_value',[(0,1),(9.7,1),(10.1,0)])
T=[panel('Speech blob',16,10,.1,BM,None,(0,-2.6,0),rings=1)]; tw=empty('TRANSCRIPT ctrl',(0,-2.7,0))
T+=[text("Hi! We'd be interested in exploring a\ncollaboration. Would you be open to\na quick call next week?",.4,BT,tw,(-2.55,0,-.05)),text('Speaker 1',.23,BP,tw,(-2.55,0,1.15),'Bold'),text('0:04',.2,BG,tw,(-1.35,0,1.15))]
hl=flat('Highlight','DCCBFF'); hp=panel('Highlight',1,.46,.02,hl,tw,(-2.6,.04,-.6),rings=1)
for v in hp.data.vertices: v.co.x+=.5
key(hp,'scale',[(0,(.001,1,1)),(8.1,(.001,1,1)),(8.8,(2.95,1,1))],'CUBIC'); key(tw,'location',[(5,(0,-2.7,0)),(7,(0,-2.7,0)),(10,(0,-3.1,.05))],'SINE')
show(T,5,10.15); show([hp],8.1,9.75)

# ---------- shot 4: "no manual notes, no replaying, just instant records" ----------
P4=[]; pw=flat('Pill','FFFFFF')
for i,(s,z,t0) in enumerate((('Manual notes',1.05,9.95),('Replaying recordings',0,10.75),('Instant written records',-1.05,11.55))):
    e=empty('PILL '+s,(0,0,z)); good=i==2; W_=2.3+.11*len(s); mm=PURPLE if good else pw
    P4+=[panel('Pill',W_,.82,.41,mm,e,rings=3),rim('Pill rim',W_,.82,.41,.035,GLASS,e),text(s,.36,icon if good else INK,e,(.22,-.05,0),'Medium','CENTER')]
    bx=-W_/2+.45; P4.append(panel('Badge',.44,.44,.22,icon if good else flat('No','F0597A'),e,(bx,-.05,0),rings=2))
    for w_,rot,dx,dz in(((.13,-.8,-.065,-.02),(.24,.85,.03,.01)) if good else((.24,.785,0,0),(.24,-.785,0,0))):
        k=panel('Mark',w_,.05,.025,PURPLE if good else icon,e,(bx+dx,-.1,dz),rings=1); k.rotation_euler=(0,-abs(rot) if rot>0 else abs(rot),0); P4.append(k)
    if not good:
        st=panel('Strike',1,.045,.02,flat('Strike','F0597A'),e,(.22-.063*len(s),-.09,0),rings=1)
        for v in st.data.vertices: v.co.x+=.5
        key(st,'scale',[(t0+.4,(.001,1,1)),(t0+.75,(.126*len(s),1,1))],'EXPO'); P4.append(st)
    pop(e,t0,13.05-.06*(2-i)); key(e,'rotation_euler',[(t0,.5*(-1)**i),(t0+.8,0)],'BACK',2)
show(P4,9.95,13.1)

# ---------- shot 5: glass cards ----------
C5=[]
for s,mat,nm in((-1,PA,'A'),(1,PB,'B')):
    e=empty(f'CARD {nm} ctrl',(s*2.35,0,0)); a=panel(f'Card {nm}',2.15,3.4,.13,mat,e,(0,0,0),2/3,True,22); b=rim(f'Card rim {nm}',2.24,3.49,.17,.05,GLASS,e,(0,0,0),True); C5+=[a,b]
    key(e,'location',[(13.0,(s*7.5,-1,-1)),(13.9,(s*2.2,0,0)),(19,(s*2.45,0,.02)),(19.6,(s*7.5,1,.5))],'CUBIC'); key(e,'location',[(13.9,(s*2.2,0,0))],'SINE'); key(e,'location',[(19,(s*2.45,0,.02))],'CUBIC',d='EASE_IN')
    key(e,'rotation_euler',[(13,(-.3,s*.5,s*1.3)),(14.1,(-.18,s*.09,s*-.22)),(16.5,(-.08,s*.12,s*.14)),(19,(-.14,s*.08,s*-.1)),(19.6,(0,s*.4,s*.9))])
    for o in(a,b):
        key(o.data.shape_keys,'key_blocks["wave1"].value',[(13,2*s),(13.7,-.9*s),(14.3,.75*s),(15.2,-.3*s),(16.4,.22*s),(17.6,-.12*s),(18.9,0),(19.6,1.5*s)]); key(o.data.shape_keys,'key_blocks["wave2"].value',[(13,-1.4),(14,.7),(15,-.35),(16.6,.2),(18.9,0),(19.6,1)])
show(C5,13,19.65)

# ---------- shot 6: live transcript with speaker labels ----------
C6=[]; tp=empty('LIVE ctrl'); C6+=[panel('Live panel',5.9,3.9,.26,flat('Panel','FCFBFF'),tp,(0,0,0),rings=4),rim('Live rim',5.98,3.98,.3,.05,GLASS,tp)]
C6+=[text('Live transcript',.29,INK,tp,(-2.6,-.05,1.55),'Bold'),panel('Live dot',.13,.13,.065,flat('Live','F0405F'),tp,(2.55,-.05,1.55),rings=1),text('REC',.15,GREY,tp,(2.4,-.05,1.55),'Bold','RIGHT')]
for i,(nm,tm,s,m,col) in enumerate((('Speaker 1','0:12','Can you walk us through the plan?',PA,'7B3FF2'),('Speaker 2','0:15','Sure, we launch the pilot in March.',PB,'0F86F0'),('Speaker 1','0:19',"Great, I'll share it with the team.",PA,'7B3FF2'))):
    t0=20.0+i*.42; r=empty(f'ROW {i+1}',(-2.6,-.06,.85-i*.95),tp); C6+=[panel('Avatar',.56,.56,.28,m,r,(.28,0,0),2/3,rings=5),text(nm,.21,flat('Label '+col,col),r,(.78,0,.17),'Bold'),text(tm,.18,GREY,r,(1.85,0,.17))]
    pop(r,t0); key(r,'location',[(t0,.85-i*.95-.5),(t0+.5,.85-i*.95)],'EXPO',2)
    m,t=nt(f'Typed {i+1}'); q=N(t); sp=q.n('ShaderNodeSeparateXYZ'); q.put(sp.inputs[0],q.n('ShaderNodeTexCoord').outputs['Object']); wp=q.val('wipe',0)
    q.emit(lin('17141F'),q.m('LESS_THAN',sp.outputs[0],wp)); key(m.node_tree,'nodes["wipe"].outputs[0].default_value',[(t0+.2,-.1),(t0+1.05,4.6)],'LINEAR'); C6.append(text(s,.33,m,r,(.78,0,-.14)))
key(tp,'scale',S3([(19.4,.001),(20.1,1)]),'BACK'); key(tp,'scale',S3([(21.95,1.04)]),'BACK',d='EASE_IN'); key(tp,'scale',S3([(22.25,.001)]),'LINEAR')
key(tp,'rotation_euler',[(19.4,(.3,0,-.7)),(20.4,(-.06,0,.14)),(22.2,(-.03,0,-.08))],'CUBIC'); show(C6,19.4,22.3)

# ---------- shot 7: call to action ----------
ca=empty('CTA ctrl',(0,-.5,-1.55)); C7=[panel('CTA',3.9,.82,.41,INK,ca,rings=3),text('Try Otter free today',.35,icon,ca,(0,-.05,0),'Bold','CENTER')]; pop(ca,22.75); show(C7,22.75,25.1)
key(cam,'location',[(0,(0,-12,0)),(3.6,(0,-11.5,0)),(4,(0,-12,0)),(13,(0,-12,0)),(19,(0,-11.4,0)),(20,(0,-12,0)),(25,(0,-11.6,0))],'SINE',d='EASE_IN_OUT')

# ---------- render ----------
r=sc.render; r.resolution_x=1920; r.resolution_y=1080; r.engine='CYCLES'; cy=sc.cycles; cy.samples=64; cy.use_denoising=True; cy.max_bounces=4; cy.transparent_max_bounces=12; cy.caustics_reflective=cy.caustics_refractive=False
sc.view_settings.view_transform='Standard'; r.filepath='//render/f_'; r.use_persistent_data=True
for n,t in(('Orb intro',0),('Call window',3.7),('Speech blob',5),('Transcript',7.6),('No manual notes',9.95),('Glass cards',13),('Speaker labels',19.4),('CTA',22)): sc.timeline_markers.new(n,frame=F(t))
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{H}/otter_recreation.blend',compress=True); print('SAVED')
