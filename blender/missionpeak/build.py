"""MissionPeak, 30 s vertical (1080x1920, 24 fps, 120 BPM: 1 beat = 0.5 s).   blender -b -P build.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import json, random
from mathutils import Vector
from fontTools.ttLib import TTFont
random.seed(4); EV=[]                                   # sound cues, exported for audio.py
def cue(t,k,v=1.): EV.append((round(t,3),k,v))
TEAL,DEEP,FOREST,CREAM,MINT,INKC,ORANGE='14B8A6','01475A','245744','FAF9F5','D3F7EE','173C33','F2935C'

# ---------- materials ----------
def clay(name,hx,em=.12,rough=.38,coat=.25):
    m=plastic(name,hx,rough,em); p=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.15; return m
PUFF=clay('Puffy white','FFFFFF',.07,.3,.4); PEND=clay('Puffy white end','FFFFFF',.2,.3,.4); CT=clay('Clay teal',TEAL); CD=clay('Clay deep',DEEP,.25); CF=clay('Clay forest',FOREST,.2); CC=clay('Clay cream',CREAM); CM=clay('Clay mint','A9EBDD'); CO=clay('Clay orange',ORANGE); CB=clay('Clay sky','7CCBDA')
SK=[clay('Skin 1','F0C3A0'),clay('Skin 2','A8704C'),clay('Skin 3','6E4630'),clay('Skin 4','DDA37C')]
CARD=flat('Card',CREAM); INK=flat('Ink',INKC); GREY=flat('Muted','6C8078'); TRACK=flat('Track','DCE4DA'); FILL=flat('Fill',TEAL); FFOR=flat('Forest flat',FOREST); FW=flat('White flat','FFFFFF'); FMINT=flat('Mint flat',MINT)

# ---------- geometry ----------
def slab(name,pts,mat,parent=None,loc=(0,0,0),ext=.1,bev=.05,r=.08):
    """rounded polygon in XZ, extruded and bevelled"""
    P=[Vector(p) for p in pts]; Q=[]; n=len(P)
    for i,p in enumerate(P):
        a,b=P[i-1]-p,P[(i+1)%n]-p; k=min(r,a.length*.45,b.length*.45); s,e=p+a.normalized()*k,p+b.normalized()*k
        Q+=[s*(1-t)**2+p*2*t*(1-t)+e*t*t for t in[j/12 for j in range(13)]]
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext/SC; c.bevel_depth=bev/SC; c.bevel_resolution=4; c.offset=-bev*.8
    sp=c.splines.new('POLY'); sp.points.add(len(Q)-1); sp.use_cyclic_u=True
    for q,v in zip(sp.points,Q): q.co=(v.x,v.y,0,1)
    o=link(name,c,parent,loc,mat); o.rotation_euler=(math.pi/2,0,0); return o
def bar(name,x0,z0,x1,z1,w,mat,parent,y,**k):
    d=Vector((x1-x0,z1-z0)); n=Vector((-d.y,d.x)).normalized()*w/2; u=d.normalized()*w/2
    return slab(name,[(x0+n.x-u.x,z0+n.y-u.y),(x1+n.x+u.x,z1+n.y+u.y),(x1-n.x+u.x,z1-n.y+u.y),(x0-n.x-u.x,z0-n.y-u.y)],mat,parent,(0,y,0),r=w/2,**k)
def rect(w,h): return[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
def lathe(name,prof,mat,parent=None,loc=(0,0,0),q=40):
    V=[(r*math.cos(2*math.pi*k/q),r*math.sin(2*math.pi*k/q),z) for r,z in prof for k in range(q)]; m=len(prof)
    Fc=[(i*q+k,i*q+(k+1)%q,(i+1)*q+(k+1)%q,(i+1)*q+k) for i in range(m-1) for k in range(q)]+[tuple(range(q))[::-1],tuple((m-1)*q+k for k in range(q))]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); me.shade_smooth(); return link(name,me,parent,loc,mat)
def ball(name,r,mat,parent=None,loc=(0,0,0)): return lathe(name,[(max(.001,r*math.sin(math.pi*i/24)),-r*math.cos(math.pi*i/24)) for i in range(25)],mat,parent,loc,48)
def person(i,parent,loc,s=1):
    e=empty(f'Person {i}',loc,parent); e.scale=(s,)*3; top=[CT,CO,CC,CF,CB][i%5]
    a=lathe('Body',[(.001,-.02),(.30,0),(.34,.06),(.33,.3),(.27,.58),(.17,.74),(.08,.8),(.001,.81)],top,e); b=ball('Head',.24,SK[i%4],e,(0,0,.98)); h=lathe('Hair',[(.262*math.sin(a_),.262*math.cos(a_)) for a_ in[math.pi*.47*(1-j/14)+.002 for j in range(15)]],[CD,CF,CO,CD][(i*3)%4],e,(0,.03,1.0)); h.rotation_euler=(-.55,0,0)
    return e,[a,b,h]
def tree(parent,loc,s=1):
    e=empty('Tree',loc,parent); e.scale=(s,)*3; return e,[lathe('Trunk',[(.07,0),(.07,.3)],CO,e)]+[lathe('Leaves',[(.001,z),(r,z+.01),(r*1.03,z+.06),(r*.93,z+.12),(.07,z+h),(.001,z+h+.03)],CF,e) for r,z,h in((.42,.25,.55),(.33,.6,.5),(.23,.95,.45))]
def mountain(parent,loc,s):
    e=empty('Mountain',loc,parent); e.scale=(s,)*3
    return e,[slab('Peak back',[(-1.55,0),(0,2.3),(1.55,0)],CD,e,(0,.3,0),.22,.12,.2),slab('Snow',[(-.52,1.5),(0,2.27),(.52,1.5),(.26,1.66),(.05,1.42),(-.2,1.7)],PUFF,e,(0,.04,0),.1,.07,.1),slab('Peak left',[(-2.2,0),(-1.35,1.2),(-.4,0)],CT,e,(0,-.2,0),.18,.1,.16),slab('Peak right',[(.35,0),(1.4,1.45),(2.4,0)],CF,e,(0,-.12,0),.18,.1,.16),slab('Snow R',[(1.12,1.03),(1.4,1.42),(1.68,1.03),(1.4,1.16)],PUFF,e,(0,-.36,0),.05,.04,.06)]

# ---------- bevelled letters ----------
FT=TTFont(f'{A}/{FAM}-Black.ttf'); CM_,HM=FT.getBestCmap(),FT['hmtx']; adv=lambda ch:HM[CM_[ord(ch)]][0]
CH={}
def glyph(ch,mat,bev=.058,ext=.1):
    k=(ch,mat.name,bev)
    if k not in CH:
        c=bpy.data.curves.new('L '+ch,'FONT'); c.body=ch; c.font=FONT['Black']; c.size=1; c.align_x='CENTER'; c.extrude=ext/SC; c.bevel_depth=bev/SC; c.bevel_resolution=5; c.resolution_u=6; c.offset=-.03/SC; c.materials.append(mat); CH[k]=c
    return CH[k]
def _w(b):
    c=bpy.data.curves.new('m','FONT'); c.body=b; c.font=FONT['Black']; o=link('m',c); bpy.context.view_layer.update(); w=o.dimensions.x; bpy.data.objects.remove(o); return w
UNIT=(_w('H'*11)-_w('H'))/10/adv('H')
def word(s,size,z,t0,t1,style='pop',x=0,y=-.6,mat=None,st=.045,snd=True):
    """each letter is its own bevelled object; `size` is the em size, or a max width when given as ('w',width)"""
    if t0 in(4,7,11,13,15,19,21,23): t0-=.17
    tr=.05; W=sum(adv(c)*UNIT+tr for c in s)-tr
    if isinstance(size,tuple): size=min(size[1]*.94/W,size[2]*SC)
    e=empty('WORD '+s,(x,y,z)); cx=-W*size/2; L=[]
    for i,ch in enumerate(s):
        w=adv(ch)*UNIT; px=cx+w*size/2; cx+=(w+tr)*size
        if ch==' ': continue
        o=link(f'{s}·{ch}',glyph(ch,mat or PUFF),e,(px,0,-REF/SC/2*size)); L.append(o); t=t0+i*st; B=math.pi/2; q=t1-.42+i*.018
        if style=='pop': key(o,'scale',S3([(t,.001),(t+.5,size)]),'BACK'); key(o,'rotation_euler',[(t,(B,.9*(-1)**i,0)),(t+.55,(B,0,0))],'BACK')
        else:
            o.scale=(size,)*3
            if style=='drop': key(o,'location',[(t,(px,-1.5,6)),(t+.6,(px,0,-REF/SC/2*size))],'BOUNCE'); key(o,'rotation_euler',[(t,(B-1.4,0,.5*(-1)**i)),(t+.6,(B,0,0))],'CUBIC')
            if style=='flip': key(o,'rotation_euler',[(t,(B-3.3,0,0)),(t+.6,(B,0,0))],'BACK'); key(o,'location',[(t,(px,3,-6)),(t+.5,(px,0,-REF/SC/2*size))],'CUBIC')
            if style=='spin': key(o,'rotation_euler',[(t,(B,0,math.pi)),(t+.65,(B,0,0))],'BACK'); key(o,'location',[(t,(px+7,0,-REF/SC/2*size)),(t+.55,(px,0,-REF/SC/2*size))],'CUBIC')
            key(o,'scale',S3([(t0,size)]),'LINEAR')
        # squash on the beat, then exit
        if t1<30:
            key(o,'scale',S3([(q,size)]),'BACK',d='EASE_IN'); key(o,'scale',S3([(q+.3,.001)]),'LINEAR'); key(o,'rotation_euler',[(q,(B,0,0)),(q+.3,(B,0,1.2*(-1)**i))],'CUBIC',d='EASE_IN')
        if snd and i%2==0: cue(t+.12,'pop',i/len(s))
    key(e,'rotation_euler',[(t0,(.10,0,-.24)),(t1,(-.06,0,.2))],'SINE',d='EASE_IN_OUT'); show(L,t0,min(t1,30.1)); return e
def pop(o,t0,t1=None,s=1,snd=True):
    key(o,'scale',S3([(max(0,t0),.001),(t0+.55,s)]),'BACK')
    if t1 and t1<30: key(o,'scale',S3([(t1-.35,s)]),'BACK',d='EASE_IN'); key(o,'scale',S3([(t1-.02,.001)]),'LINEAR')
    if snd: cue(t0+.1,'pop',.5)
def sway(o,t0,t1,a=.18,idx=2,base=0): key(o,'rotation_euler',[(t0,base-a),((t0+t1)/2,base+a),(t1,base-a*.4)],'SINE',idx,'EASE_IN_OUT')
def hop(o,t0,t1,h=.35,ph=0):
    z=o.location.z; t=t0+ph; ks=[]
    while t+.5<=t1: key(o,'location',[(t,z),(t+.25,z+h)],'QUAD',2); key(o,'location',[(t+.25,z+h)],'QUAD',2,'EASE_IN'); key(o,'location',[(t+.5,z)],'QUAD',2); t+=.5

# ---------- camera, light, background ----------
cam=link('Camera',bpy.data.cameras.new('Camera'),None,(0,-12,0)); cam.rotation_euler=(math.pi/2,0,0); cam.data.lens=50; sc.camera=cam; TGT=empty('Light target')
for n_,loc,e_,s_,c_ in(('Key',(-4,-9,5.5),680,2.2,(1,.97,.92)),('Fill',(6,-7,-1),110,5,(.65,1,.93)),('Rim',(3,5,6),500,3,(.6,1,.95))):
    l=bpy.data.lights.new(n_,'AREA'); l.energy=e_; l.size=s_; l.color=c_; link(n_,l,None,loc).constraints.new('TRACK_TO').target=TGT
w=bpy.data.worlds.new('World'); sc.world=w; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin('8FDDD0'); b.inputs[1].default_value=.42
bgm,t=nt('Gradient background'); n=N(t); co=n.n('ShaderNodeTexCoord').outputs['Window']; dr=n.val('drift',0); wm=n.val('warm',0)
mp=n.n('ShaderNodeVectorMath',operation='ADD'); cb=n.n('ShaderNodeCombineXYZ'); n.put(mp.inputs[0],co)
n.put(cb.inputs[0],n.m('MULTIPLY',n.m('SINE',dr),.14)); n.put(cb.inputs[1],n.m('MULTIPLY',n.m('COSINE',n.m('MULTIPLY',dr,.7)),.09)); n.put(mp.inputs[1],cb.outputs[0]); v=mp.outputs[0]
c=lin('2BB5A6')
for p,sx,sy,r,hx,st in(((.05,.95,0),.8,1.1,.62,'0A6F7C',.95),((1,.62,0),1.,1.4,.6,'7FE3D0',.9),((-.05,.42,0),1.,1.5,.55,'01566A',.9),((.95,.12,0),.9,1.2,.6,'1F6B55',.9),((.3,.02,0),.9,1.5,.42,'BDF3E4',.75)):
    c=n.mix(n.sm(n.dist(v,p,sx,sy),0.,r,st,0.),c,lin(hx))
c=n.mix(n.m('MULTIPLY',wm,n.sm(n.dist(v,(.5,.45,0),.9,1.1),0.,.6,1.,0.)),c,lin('F4F3E6')); n.emit(c); panel('Background',60,60,.1,bgm,None,(0,18,0),rings=1)
key(bgm.node_tree,'nodes["drift"].outputs[0].default_value',[(0,0),(30,15)],'LINEAR'); key(bgm.node_tree,'nodes["warm"].outputs[0].default_value',[(0,0),(23,0),(24,0),(30,0)])
CUTS=[4,7,11,15,19,23,26]
for a in CUTS: cue(a-.25,'whoosh'); key(cam,'location',[(a-3 if a==7 else a-3.6,-12),(a-.25,-11.6),(a,-12.9),(a+.4,-12)],'SINE',1,'EASE_IN_OUT')

# ---------- the glowing orb (a sun that travels through the whole film) ----------
om,t=nt('Orb'); n=N(t); g=n.n('ShaderNodeTexCoord').outputs['Object']; c=lin('12BDB0')
for p,r,hx in(((-.4,-.7,.6),1.1,'8FF5E2'),((.7,-.5,-.6),1.1,'01637A'),((.8,-.5,.5),.8,'38D6D9'),((-.7,-.5,-.6),.8,'1E8F6E')): c=n.mix(n.sm(n.dist(g,p),0.,r,1.,0.),c,lin(hx))
lw=n.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f_=lw.outputs['Facing']; n.emit(n.mix(n.sm(f_,.55,1.,0.,.7),c,lin('D9FFF6')),n.sm(f_,.86,.98,1.,0.))
orb=ball('Orb sun',1,om)
key(orb,'location',[(0,(0,3.8,-5.5)),(1.6,(0,3.8,-.8)),(3.6,(0,3.8,-.65)),(4.3,(0,4,-1.3)),(6.6,(0,4,-1.1)),(7.3,(0,4,9))],'CUBIC',d='EASE_IN_OUT'); key(orb,'scale',S3([(0,1.65),(3.6,1.7),(4.3,2.0),(6.6,2.05)]),'SINE')
key(orb,'location',[(11,(0,4,9)),(11.7,(0,4,.9)),(14.7,(0,4,.6)),(15.3,(0,3,-10)),(19,(0,3,-10)),(19.8,(0,5,-1.6)),(22.7,(0,5,-1.4)),(23.6,(0,3.8,-.85)),(25.6,(0,3.8,-.7)),(26.1,(0,3.8,-11))],'CUBIC',d='EASE_IN_OUT'); key(orb,'scale',S3([(11,1.7),(15,1.7),(19,2.2),(22.7,2.2),(23.6,1.7)]),'SINE')

# ---------- 1  FIND YOUR MOTIVATION (0-4) ----------
word('FIND',('w',4.2,1.5),3.0,.15,4,'drop'); word('YOUR',('w',4.2,1.05),1.95,1.0,4,'pop'); word('MOTIVATION',('w',4.2,1.5),1.05,1.5,4,'flip',st=.05)
def scenery(t0,t1,z=-3.7,s=.92):
    r=empty('SCENERY',(0,.6,z)); m,G=mountain(r,(0,0,0),s)
    for i,(x,y,k) in enumerate(((-1.75,-.9,.75),(-1.2,-1.2,.55),(1.8,-1,.8),(1.25,-1.3,.5))): e,g=tree(r,(x,y,-.1),k); G+=g; pop(e,t0+.7+i*.12,t1,k)
    G.append(ball('Hill',1,CT,r,(0,.2,-1.15))); G[-1].scale=(3.6,1.7,1.25)
    key(r,'location',[(t0,z-4.5),(t0+.9,z)],'BACK',2); key(r,'location',[(t1-.45,z)],'BACK',2,'EASE_IN'); key(r,'location',[(t1,z-5)],'LINEAR',2); key(r,'rotation_euler',[(t0,-.28),(t1,.22)],'SINE',2,'EASE_IN_OUT'); show(G,t0,t1); return r
scenery(0,4)

# ---------- 2  BRING YOUR PEOPLE (4-7) ----------
word('BRING',('w',4.1,1.35),3.0,4,7,'spin'); word('YOUR',('w',4.1,1.0),1.98,4.5,7,'pop'); word('PEOPLE',('w',4.2,1.4),1.0,5,7,'pop')
def crowd(t0,t1,spots,h=.35):
    for i,(x,y,z,s) in enumerate(spots):
        e,g=person(i,None,(x,y,z)); pop(e,t0+i*.13,t1,s); hop(e,t0+.6,t1-.3,h,(i%2)*.25); key(e,'rotation_euler',[(t0,-.5+.2*i),(t1,.5-.2*i)],'SINE',2); show(g,t0,t1)
crowd(4.2,7,[(-1.55,.3,-2.7,1.15),(1.55,.3,-2.7,1.15),(-.78,-.2,-3.1,1.3),(.8,-.2,-3.1,1.3),(0,-.8,-3.35,1.45)])

# ---------- cards ----------
def card(name,w_,h_,z,t0,t1,tilt=.12):
    e=empty('CARD '+name,(0,-.3,z)); G=[panel(name,w_,h_,.24,CARD,e,wave=True,rings=14),rim(name+' rim',w_+.09,h_+.09,.28,.055,GLASS,e,wave=True)]
    for o in G: key(o.data.shape_keys,'key_blocks["wave1"].value',[(t0,.8),(t0+.6,-.22),(t0+1.1,.07),(t0+1.8,0)])
    key(e,'location',[(t0,-6.5),(t0+.7,z)],'BACK',2); key(e,'location',[(t1-.4,z)],'BACK',2,'EASE_IN'); key(e,'location',[(t1,-7)],'LINEAR',2); key(e,'rotation_euler',[(t0,(-.7,0,.5)),(t0+.9,(-.05,0,-tilt)),(t1,(.03,0,tilt))],'SINE',d='EASE_IN_OUT'); return e,G
def flag(parent,loc,s,mat=CO):
    e=empty('Flag',loc,parent); e.scale=(s,)*3; return e,[lathe('Pole',[(.045,0),(.045,1.5),(.07,1.52),(.07,1.62),(.001,1.65)],CC,e),slab('Cloth',[(.05,.85),(1.0,1.13),(.05,1.45)],mat,e,(0,0,0),.05,.05,.1),lathe('Base',[(.001,-.02),(.3,0),(.3,.06),(.05,.14)],CC,e)]

# ---------- 3  SET A GOAL (7-11): the site's own example challenge ----------
word('SET A',('w',4.1,1.2),3.05,7,11,'flip'); word('GOAL',('w',4.2,1.75),1.8,7.5,11,'spin',st=.1)
e,G=card('Goal card',4.0,2.7,-2.15,7.7,11); Y=-.17
G+=[text('The 500 mi together',.32,INK,e,(-1.7,Y,.93),'Black'),text('challenge',.32,INK,e,(-1.7,Y,.55),'Black'),panel('Track',3.4,.26,.13,TRACK,e,(0,Y,-.02),rings=2),text('320 mi / 500 mi',.23,GREY,e,(-1.7,Y,-.42)),text('64%',.27,FFOR,e,(1.7,Y,-.42),'Black','RIGHT'),text('Every contribution counts.',.23,GREY,e,(-1.7,Y,-.92))]
pb=panel('Progress',3.4*.64,.26,.13,FILL,e,(-1.7,Y-.02,-.02),rings=4)
for q in pb.data.vertices: q.co.x+=1.7*.64
key(pb,'scale',[(8.5,(.02,1,1)),(9.9,(1,1,1))],'CUBIC'); G.append(pb); cue(8.5,'rise')
k=ball('Knob',.2,CO,e,(0,Y-.15,-.02)); key(k,'location',[(8.5,-1.7),(9.9,-1.7+3.4*.64)],'CUBIC',0); G.append(k); show(G,7.7,11)
fe,fg=flag(None,(1.25,-.7,-.55),.95); pop(fe,8.6,11,.95); sway(fe,8.6,11,.35); show(fg,8.6,11)

# ---------- 4  COMPETE / OR TEAM UP (11-15) ----------
word('COMPETE',('w',4.25,1.5),2.9,11,13,'spin'); word('OR',('w',4,.95),3.35,13,15,'pop'); word('TEAM UP',('w',4.25,1.5),2.3,13.2,15,'flip')
tr=empty('Trophy',(0,-.4,.75)); TG=[lathe('Cup',[(.001,.0),(.12,.02),(.3,.16),(.44,.45),(.48,.85),(.52,.9),(.5,.95),(.44,.92),(.4,.5),(.2,.25),(.001,.2)],CO,tr),lathe('Stem',[(.1,-.3),(.07,-.12),(.12,.05)],CO,tr),lathe('Plinth',[(.001,-.55),(.36,-.54),(.38,-.5),(.36,-.34),(.1,-.28)],CD,tr)]
for s in(-1,1):
    bpy.ops.mesh.primitive_torus_add(major_radius=.21,minor_radius=.055,major_segments=40,minor_segments=14,rotation=(math.pi/2,0,0)); o=bpy.context.object; o.name='Handle'; o.data.shade_smooth(); o.data.materials.append(CO); o.parent=tr; o.location=(s*.5,0,.62); TG.append(o)
pop(tr,11.4,13,1.15); key(tr,'rotation_euler',[(11.4,-3),(13,1.2)],'CUBIC',2); show(TG,11.4,13)
crowd(13.3,15,[(-1.3,.2,-.3,1.),(1.3,.2,-.3,1.),(0,-.2,-.35,1.12)],.2)
e,G=card('Leaderboard',4.0,3.1,-2.15,11.3,15); G+=[text('Walking challenge',.3,INK,e,(-1.7,Y,1.18),'Black')]
for i,(nm,mi,cl) in enumerate((('Alex','44 mi',CO),('You','40 mi',CT),('Sam','34 mi',CB))):
    r=empty(f'Rank {i+1}',(0,Y,.52-i*.72),e); pop(r,11.75+i*.2,None); hi=i==1
    G+=[panel('Row',3.6,.6,.16,FMINT if hi else flat('Row','F0F1E9'),r,rings=3),text(str(i+1),.28,FFOR,r,(-1.58,-.03,0),'Black'),ball('Avatar',.19,cl,r,(-1.08,-.12,0)),text(nm,.27,INK,r,(-.72,-.03,0),'Black' if hi else 'Bold'),text(mi,.27,INK,r,(1.6,-.03,0),'Black','RIGHT')]
show(G,11.3,15)

# ---------- 5  EVERY MILE COUNTS (15-19) ----------
word('EVERY',('w',4.1,1.15),3.15,15,19,'pop'); word('MILE',('w',4.2,1.7),2.0,15.5,19,'spin',st=.1); word('COUNTS',('w',4.2,1.4),.85,16,19,'flip')
tp=empty('TRAIL',(0,.9,0)); mt,G=mountain(tp,(0,.8,-4.15),1.28); pts=[(-1.9,-.9,-3.95),(-.5,-1.1,-3.55),(1.3,-1.0,-3.2),(1.0,-.8,-2.55),(-.7,-.7,-2.35),(-.9,-.6,-1.75),(.0,-.4,-1.3)]
cv=bpy.data.curves.new('Trail path','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.085; cv.bevel_resolution=5; cv.resolution_u=24; cv.use_fill_caps=True; sp=cv.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
for b_,p in zip(sp.bezier_points,pts): b_.co=p; b_.handle_left_type=b_.handle_right_type='AUTO'
to=link('Trail path',cv,tp,mat=CC); G.append(to); key(cv,'bevel_factor_end',[(15.9,0),(18.2,1)],'LINEAR'); cv.bevel_factor_mapping_end='SPLINE'
bpy.context.view_layer.update(); from mathutils.geometry import interpolate_bezier as ib
SM=[p for a,b_ in zip(sp.bezier_points,sp.bezier_points[1:]) for p in ib(a.co,a.handle_right,b_.handle_left,b_.co,40)]; D=[0]
for a,b_ in zip(SM,SM[1:]): D.append(D[-1]+(b_-a).length)
def at(u): 
    d=u*D[-1]; i=next(i for i,q in enumerate(D) if q>=d-1e-6); return SM[i]
hk,hg=person(1,tp,at(0)); pop(hk,15.5,19,.55); nK=28
for i in range(nK+1): p=at(i/nK); key(hk,'location',[(15.9+2.3*i/nK,(p.x,p.y-.1,p.z+.05+(.13 if i%2 and i<nK else 0)))],'SINE',d='EASE_IN_OUT')
G+=hg; fe,fg=flag(tp,(.25,-.45,-1.35),.75); pop(fe,17.9,19,.75); G+=fg; show(fg,17.9,19); cue(18.2,'ding')
for s,x,z,t0,mt_ in(('+2 mi',-1.2,-2.75,16.4,CD),('+11 mi',1.25,-1.55,17.1,CO),('+4 mi',-1.2,-1.0,17.8,CF)):
    e=empty('CHIP '+s,(x,-1.0,z)); g=[slab('Chip',rect(1.35,.56),mt_,e,(0,0,0),.05,.07,.28)]; tx=text(s,.36,FW,e,(0,-.17,0),'Black','CENTER'); g.append(tx); pop(e,t0,19); sway(e,t0,19,.2); show(g,t0,19); cue(t0+.1,'ding',.6)
key(tp,'location',[(15,-6),(15.8,0)],'BACK',2); key(tp,'location',[(18.55,0)],'BACK',2,'EASE_IN'); key(tp,'location',[(19,-6)],'LINEAR',2); key(tp,'rotation_euler',[(15,.18),(19,-.15)],'SINE',2); show([o for o in G if o not in fg],15,19)

# ---------- 6  HUDDLES + CARPOOLS (19-23) ----------
word('HUDDLES',('w',4.25,1.5),2.7,19,21,'pop'); word('CARPOOLS',('w',4.25,1.5),2.7,21,23,'spin')
crowd(19.3,21,[(0,1.1,-1.9,1.05),(-1.35,.4,-2.3,1.12),(1.35,.4,-2.3,1.12),(-.75,-.5,-2.85,1.2),(.75,-.5,-2.85,1.2)],.3)
pn=empty('Pin',(0,-.2,.45)); PG=[lathe('Pin body',[(.001,-.75),(.05,-.7),(.2,-.38),(.4,0),(.47,.2),(.46,.4),(.38,.58),(.22,.7),(.001,.74)],CO,pn),ball('Pin dot',.2,PUFF,pn,(0,-.36,.24))]
pop(pn,19.6,21); hop(pn,20.1,20.7,.25); sway(pn,19.6,21,.3); show(PG,19.6,21)
car=empty('CAR',(0,-.2,-2.2)); cb_=empty('Car body',(0,0,0),car); CG=[slab('Hull',[(-1.75,.25),(1.75,.25),(1.72,.85),(1.15,1.0),(-1.6,1.05),(-1.78,.8)],CT,cb_,(0,0,0),.62,.14,.25),slab('Cabin',[(-1.3,.95),(.95,.95),(.5,1.75),(-1.05,1.75)],CC,cb_,(0,0,0),.5,.12,.22)]
for x0,x1,y0,y1 in((-1.02,-.22,1.08,1.6),(-.08,.6,1.08,1.6)): CG.append(slab('Window',[(x0,y0),(x1,y0),(x1-(.26 if x1>0 else 0),y1),(x0+(.08 if x0<-1 else 0),y1)],CD,cb_,(0,-.6,0),.02,.03,.08))
for i,x in enumerate((-.62,.22)): h_=ball('Passenger',.17,SK[i],cb_,(x,-.68,1.3)); h_.scale=(1,.35,1); CG.append(h_)
CG+=[slab('Rack',rect(1.5,.09),CD,cb_,(-.27,0,1.98),.4,.03,.04),slab('Bag',rect(.75,.36),CO,cb_,(-.55,0,2.24),.28,.08,.12),slab('Bag 2',rect(.5,.28),CF,cb_,(.15,0,2.2),.25,.07,.1),ball('Lamp',.12,PUFF,cb_,(1.8,-.45,.68))]
WH=[]
for x in(-1.05,1.08):
    for y in(-.72,.72):
        q=empty('Wheel',(x,y,.22),car); a=lathe('Tyre',[(.001,-.14),(.33,-.14),(.4,-.08),(.4,.08),(.33,.14),(.001,.14)],CD,q); a.rotation_euler=(math.pi/2,0,0); b2=lathe('Hub',[(.001,-.17),(.18,-.17),(.2,-.13),(.2,.13),(.18,.17),(.001,.17)],CC,q); b2.rotation_euler=(math.pi/2,0,0); CG+=[a,b2,bar('Spoke',0,-.1,0,.1,.06,CO,q,-.19,ext=.01,bev=.01)]; WH.append(q)
for q in WH: key(q,'rotation_euler',[(21,-9),(22.0,0),(22.55,0),(23,9)],'SINE',1,'EASE_IN_OUT')
key(car,'location',[(21,(-6.5,-.2,-2.4)),(21.9,(0,-.2,-2.4))],'BACK'); key(car,'location',[(22.5,(.1,-.2,-2.4))],'BACK',d='EASE_IN'); key(car,'location',[(23,(7,-.2,-2.4))],'LINEAR'); car.rotation_euler=(.12,0,.42); car.scale=(.98,)*3
for k_ in range(8): t=21+k_*.25; key(cb_,'location',[(t,0 if k_%2 else .09)],'SINE',2,'EASE_IN_OUT')
show(CG,21,23); cue(21.1,'drive')
rd=slab('Road',rect(7,.14),CF,None,(0,.2,-2.62),.95,.05,.05); rd.rotation_euler=(math.pi/2+.12,0,0); key(rd,'scale',[(21,(.001,1,1)),(21.5,(1,1,1)),(22.7,(1,1,1)),(23,(.001,1,1))],'CUBIC'); show([rd],21,22.88)

# ---------- 7  MORE OUTSIDE. MORE TOGETHER. (23-26) ----------
word('MORE',('w',4,.95),3.45,23,26,'pop'); word('OUTSIDE.',('w',4.25,1.4),2.6,23.2,26,'spin'); word('MORE',('w',4,.95),1.7,24.1,26,'pop'); word('TOGETHER.',('w',4.25,1.4),.95,24.3,26,'flip')
scenery(23,26); crowd(23.9,26,[(-1.0,-1.6,-3.55,.72),(-.35,-1.8,-3.7,.78),(.35,-1.8,-3.7,.78),(1.0,-1.6,-3.55,.72)],.22)

# ---------- 8  logo (26-30), traced from the App Store icon ----------
lg=empty('LOGO',(0,-.2,1.55)); K=.0043; X=lambda p:((p[0]-450)*K,(450-p[1])*K); G=[]
def ls(nm,pts,mat,y,ext=.05,bev=.02,r=.012): o=slab(nm,[X(p) for p in pts],mat,None,(0,0,0),ext,bev,r); g=empty('L '+nm,(0,y,0),lg); o.parent=g; G.append(o); return g
tile=empty('Icon tile',(0,0,0),lg); G.append(slab('Icon tile',rect(870*K,870*K),clay('Tile mint','C9F3EA',.3),tile,(0,.3,0),.12,.1,.85)); pop(tile,25.85,None,1,False)
sun=empty('Logo sun',(0,.02,(450-314)*K),lg); so=lathe('Logo sun disc',[(.001,-.05),(148*K,-.05),(152*K,-.03),(152*K,.05),(.001,.05)],CT,sun,q=72); so.rotation_euler=(math.pi/2,0,0); G.append(so); key(sun,'location',[(26.4,(450-560)*K),(27.1,(450-314)*K)],'BACK',2); key(sun,'scale',S3([(26.35,.001),(26.9,1)]),'BACK')
dk=ls('Logo mountain',[(148,659),(255,502),(274,528),(450,262),(622,520),(645,504),(752,659)],CD,-.12)
lt=ls('Logo face',[(450,308),(604,530),(626,524),(645,543),(710,634),(520,634),(472,562),(452,556)],clay('Logo light','DFFAF4',.3),-.19)
bl=empty('Logo strokes',(0,0,0),lg)
for a in((450,378,552,543,22),(598,588,643,524,22)): G.append(bar('Stroke',*X(a[:2]),*X(a[2:4]),a[4]*K,CD,bl,-.27,ext=.03,bev=.015))
for p in([(450,312),(450,352),(376,466),(358,432)],[(250,552),(252,588),(219,638),(191,638)],[(271,517),(283,506),(305,546),(295,558)]): o=slab('Facet',[X(q) for q in p],CB,bl,(0,-.2,0),.03,.012,.01); G.append(o)
G.append(bar('Facet line',*X((412,460)),*X((357,538)),7*K,CB,bl,-.2,ext=.02,bev=.008))
for i,g_ in enumerate((dk,lt,bl)): key(g_,'scale',[(26.5+i*.14,(1,1,.001)),(27.05+i*.14,(1,1,1))],'BACK'); key(g_,'location',[(26.5+i*.14,(450-659)*K),(27.05+i*.14,0)],'BACK',2)
i=0
for a,b_,z in((277,316,186),(231,288,230),(232,274,283),(192,212,283),(239,278,337),(199,219,337),(237,257,391),(274,294,391)):
    for s in(0,1):
        x=(a+b_)/2; x=900-x if s else x; q=empty('Ray',((x-450)*K,-.05,(450-z)*K),lg); G.append(slab('Ray',rect(max(b_-a,20)*K,19*K),CD,q,(0,0,0),.04,.015,9*K)); pop(q,27.1+i*.02,None,1,False); i+=1
key(lg,'rotation_euler',[(25.85,(.1,0,-1.5)),(27.1,(0,0,.12))],'BACK'); key(lg,'rotation_euler',[(27.1,(0,0,.12))],'SINE',d='EASE_IN_OUT'); key(lg,'rotation_euler',[(28.6,(0,0,-.13)),(30,(0,0,.05))],'SINE',d='EASE_IN_OUT'); show(G,25.85,30.1); cue(26.5,'impact')
word('MISSION',('w',4.15,1.5),-1.05,27,31,'pop',mat=PEND); word('PEAK',('w',4.15,1.13),-1.9,27.3,31,'pop',mat=PEND)
u=empty('URL',(0,-.6,-2.85)); g=[slab('URL pill',rect(3.5,.6),CD,u,(0,0,0),.05,.07,.3)]; tx=text('missionpeak.app',.4,FW,u,(0,-.16,.02),'Black','CENTER'); g.append(tx); pop(u,28); g2=text('On iPhone, Android and web',.27,FW,None,(0,-.6,-3.42),'Bold','CENTER'); pop(g2,28.4,None,1,False); show(g+[g2],28,30.1); cue(28.1,'ding')

# ---------- render settings, sound, save ----------
r=sc.render; r.resolution_x=1080; r.resolution_y=1920; r.engine='CYCLES'; cy=sc.cycles; cy.samples=64; cy.use_denoising=True; cy.denoising_prefilter='FAST'; cy.max_bounces=4; cy.diffuse_bounces=2; cy.transparent_max_bounces=12; cy.caustics_reflective=cy.caustics_refractive=False
sc.view_settings.view_transform='Standard'; r.filepath='//render/f_'; r.use_persistent_data=True
for nm,t in(('Find your motivation',0),('Bring your people',4),('Set a goal',7),('Compete / team up',11),('Every mile counts',15),('Huddles',19),('Carpools',21),('More outside',23),('Logo',26)): sc.timeline_markers.new(nm,frame=F(t))
json.dump(sorted(EV),open(f'{H}/cues.json','w'))
wav=f'{H}/soundtrack.wav'
if os.path.exists(wav): se=sc.sequence_editor_create(); se.strips.new_sound('Soundtrack',wav,1,1); r.use_sequencer=False
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('MP_OUT',f'{H}/missionpeak.blend'),compress=True); print('SAVED')
