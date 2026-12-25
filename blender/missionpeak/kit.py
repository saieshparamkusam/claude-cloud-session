"""Shared helpers: keyframes, materials, rounded panels, glass rims, text."""
import bpy, math, os
from bpy_extras import anim_utils
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(H,'assets')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; FPS=24; sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=720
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
    n.put(e.inputs[0],n.mix(lw.outputs['Facing'],lin('F2FFFB'),lin('2FB9A8'))); x=n.n('ShaderNodeMixShader'); x.inputs[0].default_value=.3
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
FAM=os.environ.get('MP_FONT','Poppins')
FONT={k:bpy.data.fonts.load(f'{A}/{FAM}-{k}.ttf') for k in('Bold','Black')}
def _cap(font):
    c=bpy.data.curves.new('m','FONT'); c.body='H'; c.font=font; o=link('m',c); bpy.context.view_layer.update(); h=o.dimensions.y; bpy.data.objects.remove(o); return h
_ref=bpy.data.fonts.load(f'{A}/Nunito-Black.ttf'); REF=_cap(_ref); SC=REF/_cap(FONT['Black']); bpy.data.fonts.remove(_ref)   # keep cap height equal whatever the font
print('font scale',SC,'cap',REF)
def text(s,size,mat,parent=None,loc=(0,0,0),w='Bold',al='LEFT',ext=0):
    c=bpy.data.curves.new('T '+s[:16],'FONT'); c.body=s; c.font=FONT[w]; c.size=size*(1+(SC-1)*.75); c.align_x=al; c.align_y='CENTER'; c.extrude=ext; c.space_line=1.25
    o=link(c.name,c,parent,loc,mat); o.rotation_euler=(math.pi/2,0,0); return o
def capsule(name,r,half,mat,parent,loc):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r); o=bpy.context.object; o.name=name; o.parent=parent; o.location=loc; o.data.shade_smooth(); o.data.materials.append(mat)
    o.shape_key_add(name='Basis'); k=o.shape_key_add(name='length'); k.slider_max=3
    for j,v in enumerate(o.data.vertices): k.data[j].co=(v.co.x,v.co.y,v.co.z+(half if v.co.z>.001 else -half if v.co.z<-.001 else 0))
    k.value=1; return o

