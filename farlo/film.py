"""Farlo film. usage: film.py SHOT OUTDIR [frames a,b,c | all] [scale%]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mathutils import Euler, Matrix
DUR=[60,120,92,84,96,84,76,108]   # frames per shot at 24 fps = 30.0 s
def clouds(L,n,drift=.25):
    for i,(x,y,z,s) in enumerate(L):
        c=cloud(None,(x,y,z),s,i,(0,0,i*.7)); key(c,'location',[(1,(x,y,z),'LINEAR'),(n,(x+drift*(1 if i%2 else -1),y,z))])
def s1(n):
    scene('dream',n); clouds([(-4.2,3,-.4,1.3),(4.6,4,-.2,1.6),(-2.6,-3.4,-1.0,.7),(3,-3,-1.0,.7),(0,8,-.6,2.6),(-6,8,2.6,1.6),(6.5,9,3.2,1.6)],n)
    pedestal(1.7); a=person(BLUE,None,(-.45,0,0),rot=.25); h=bpy.data.objects[a['head']]; key(h,'rotation_euler',[(1,(0,0,0)),(16,(0,0,0)),(28,(-.28,.12,.35))])
    suitcase(YEL,None,(.85,-.1,0),.62,(0,0,-.2))
    d=empty(None,(1.8,.3,2.2)); 
    cloud(d,(0,.35,-.75),(.95,.7,1),1); isl=empty(d,(0,-.25,.1)); lathe([(0,-.18),(.4,-.16),(.72,-.02),(.6,.08),(.3,.17),(0,.2)],mat('#FFE0A0',.6,0),isl); palm(isl,(-.12,0,.12),.85); sphere(.17,mat(YEL,emit=.3),d,(.62,.05,.85)); pop(d,18,13)
    for i,(x,z,r) in enumerate(((.3,2.0,.07),(.55,2.12,.11))): b=sphere(r,mat('#F4F7FF',.8,0,emit=.12),None,(x,-.05,z)); pop(b,13+i*3,8)
    camera([(1,(-1.2,-10,2.2),(.4,0,1.5),'SINE','EASE_OUT'),(n,(.6,-9.2,2.0),(.6,0,1.75))],62,.35)
def s2(n):
    scene('clutter',n,('#D9DEF5','#EDEFFB','#FFE3C9')); clouds([(-5,5,-.6,1.6),(5,5,-.6,1.6),(0,9,-.6,2.6)],n)
    pedestal(1.7); a=person(BLUE,None,(0,0,0)); h=bpy.data.objects[a['head']]
    key(h,'rotation_euler',[(f,(0.05,0,v)) for f,v in ((1,0),(16,.6),(28,-.6),(40,.5),(52,-.5),(66,.15),(n,.1))]); key(a,'scale',[(1,1),(72,1),(90,(1.07,1.07,.86)),(n,(1.07,1.07,.86))])
    R=random.Random(4); T=['dates??','cheaper?','ugh','sold out','link?','hmm','later?','???','budget!']; cols=(BLUE,CORAL,YEL)
    spots=[(-1.75,-.1,2.5),(1.8,.1,2.35),(-1.95,-.5,1.25),(1.95,-.4,1.05),(0,.4,3.05),(-1.2,-1.0,.35),(1.25,-1.1,.3),(-2.9,.4,3.1),(2.95,.5,3.0),(-3.1,0,1.9),(3.15,0,1.75),(-2.9,-.4,.5),(2.95,-.4,.4),(-1.3,.7,3.75),(1.4,.7,3.7),(-.6,-1.3,-.25),(.7,.6,2.55),(-.9,.6,1.9),(.15,-1.5,.35),(3.9,1,3.9),(-3.9,1,3.9),(0,.9,4.2)]
    for i,q in enumerate(spots):
        f=int(10+i*2.9); rot=(R.uniform(-.12,.12),R.uniform(-.2,.2),R.uniform(-.25,.25)-q[0]*.09)
        g=window((BLUE,YEL,CORAL)[i%3],None,q,rot,.8,i) if i%5 in(0,2,4) else bubble(T.pop(0),cols[i%3],None,q,rot,.95,1 if q[0]>0 else -1,NAVY if cols[i%3]==YEL else WHITE)
        v=Vector(q); far=Vector((v.x*2.6+(.4 if v.x>=0 else -.4),v.y-3.5,(v.z-1.4)*2.6+1.4)); pop(g,f,9)
        key(g,'location',[(f,tuple(v*1.25),'EXPO','EASE_OUT'),(f+12,q),(n-13,q,'CUBIC','EASE_IN'),(n,tuple(far))])
    camera([(1,(0,-10.5,2.2),(0,0,1.7),'SINE'),(n-14,(0,-8.8,1.9),(0,0,1.75),'CUBIC','EASE_IN'),(n,(0,-7.6,1.8),(0,0,1.7))],52,.5)
def ui_home(p):
    text('Hi, traveler',.15,mat(NAVY),p,(-.62,-.13,1.2),align='LEFT',d=.008); box(1.36,.3,.05,.14,mat(WHITE),p,(0,-.13,.9)); text('Where to?',.12,mat('#8794BD'),p,(-.52,-.17,.9),align='LEFT',d=.005,font='Semi')
def s3(n):
    scene('reveal',n); clouds([(-3.4,1.6,-1.5,1.5),(3.5,1.8,-1.4,1.5),(0,-1.5,-2.2,1.3),(-2.3,-2.4,-2.2,.9),(2.5,-2.2,-2.2,.9),(-6,7,2,1.8),(6,8,1,2.2),(0,9,-1,3)],n)
    g=empty(None,(0,0,-4)); key(g,'location',[(1,(0,0,-4.5),'BACK','EASE_OUT'),(30,(-1.75,0,.55),'SINE'),(n,(-1.75,0,.62))]); key(g,'rotation_euler',[(1,(0,0,-5.2),'QUART','EASE_OUT'),(40,(0.02,.05,.3),'SINE'),(n,(.02,.05,.18))])
    ph=phone(g,screen=BLUE); m=plane_mark(.48,mat(YEL),ph,(0,-.24,.1),.16); pop(m,24,13)
    t=empty(None,(1.35,0,.85)); 
    for i,o in enumerate(word('Farlo',1.3,mat(BLUE),t,d=.12)): pop(o,30+i*2,12)
    s=text('Your whole trip, in one app',.27,mat(NAVY),t,(-.05,-.05,-.95),d=.02); pop(s,46,11)
    for i,(x,y,z,q) in enumerate(((-3.5,.6,1.6,0),(-3.4,-.6,-.6,1),(3.25,.8,2.0,2),(3.0,-.4,-.95,3))):
        e=empty(None,(x,y,z),(0,0,.3)); w=[lambda:pin(CORAL,e,(0,0,-.4),s=.7),lambda:suitcase(YEL,e,(0,0,-.5),.55,(0,.2,0)),lambda:jet(e,s=.4,rot=(0,-.3,.2)),lambda:palm(e,(0,0,-.4),.75)][q](); pop(w,34+i*4); bob(e,n,.09,64,i*.25)
    camera([(1,(0,-10,-.6),(0,0,.1),'CUBIC','EASE_OUT'),(40,(0,-9.2,.7),(0,0,.45),'SINE'),(n,(.25,-8.7,.8),(0,0,.45))],55,.5)
def s4(n):
    scene('globe',n); clouds([(-4.4,2,-1.9,1.5),(4.4,2.4,-1.6,1.6),(-2.6,-2.6,-2.3,.8),(2.9,-2.4,-2.3,.8),(-6,8,3,1.8),(6.5,8,2.6,1.8)],n)
    R=1.75; tilt=empty(None,(0,0,.2),(.42,0,0)); sp=empty(tilt); globe(R,sp); a,b=(12.5,41.9),(100.5,13.7)
    f0=-pi/2-math.radians(57); key(sp,'rotation_euler',[(1,f0-3.4,'QUART','EASE_OUT'),(38,f0-.12,'SINE'),(n,f0+.12)],2)
    def put(c,la,f,col,s):
        v=ll(*la,R*1.04); h=empty(sp,v); up=Euler((.42,0,0)).to_quaternion()@Euler((0,0,f0)).to_quaternion(); h.rotation_mode='QUATERNION'; h.rotation_quaternion=v.to_track_quat('Z','Y').slerp(up.inverted(),.72); q=pin(col,h,s=s); key(q,'location',[(f,(0,0,2.4),'BOUNCE','EASE_OUT'),(f+14,(0,0,0))]); key(q,'scale',[(f,0,'SINE'),(f+4,s)]); return v
    va=put(0,a,26,YEL,.62); vb=put(0,b,36,CORAL,.75)
    arc=[]; 
    for i in range(23):
        t=i/22; q=va.normalized().slerp(vb.normalized(),t)*(R*1.06+.62*math.sin(pi*t)); arc.append(q)
    for i,q in enumerate(arc[1:-1]): o=sphere(.035,mat(NAVY),sp,q); pop(o,44+int(i*.9),5)
    j=empty(sp,s=.19); jet(j)
    for i,q in enumerate(arc):
        t=(arc[min(i+1,22)]-arc[max(i-1,0)]).normalized(); up=q.normalized(); y=up.cross(t).normalized(); up=t.cross(y)
        M=Matrix((t,y,up)).transposed(); f=44+i*1.25
        if i>20: break
        j.location=q+up*.08; j.rotation_mode='QUATERNION'; qq=M.to_quaternion()
        if i and qq.dot(last)<0: qq.negate()
        last=qq; j.rotation_quaternion=qq; j.keyframe_insert('location',frame=f); j.keyframe_insert('rotation_quaternion',frame=f)
    key(j,'scale',[(41,0,'BACK','EASE_OUT'),(47,.19)])
    foc=empty(None,(0,-1.7,.6)); camera([(1,(-1.6,-9.5,1.2),(0,0,.3),'CUBIC','EASE_OUT'),(40,(0,-8.9,1.5),(0,0,.4),'SINE'),(n,(.6,-8.2,1.6),(.05,0,.45))],55,.5,foc)
def card(p,z,day,what,c,kind):
    g=empty(p,(0,-.3,z)); box(2.15,.72,.12,.2,mat(WHITE),g,bev=.04); i=empty(g,(-.76,-.1,0)); box(.48,.48,.08,.14,mat(c),i,bev=.03)
    if kind==0: sphere(.13,mat(WHITE),i,(0,-.08,0),s=(1,.5,1))
    elif kind==1: poly([(-.17,-.12),(.17,-.12),(.03,.15),(-.04,.06)],.07,mat(WHITE),i,(0,-.06,0),bev=.02)
    else:
        poly([(.17*math.cos(pi+pi*q/12),-.01+.16*math.sin(pi+pi*q/12)) for q in range(13)],.07,mat(WHITE),i,(0,-.06,0),bev=.015)
        for x in (.0,.07): box(.022,.24,.04,.01,mat(WHITE),i,(x+.03,-.05,.08),(0,.5,0),bev=.008)
    text(day,.2,mat(NAVY),g,(-.4,-.068,.12),align='LEFT',d=.01); text(what,.145,mat('#6E7CA8'),g,(-.4,-.066,-.14),align='LEFT',d=.006,font='Semi'); return g
def s5(n):
    scene('plan',n); clouds([(-4.6,3,-1.6,1.5),(4.8,3,-1.5,1.6),(-3,-2.6,-2.2,.8),(3.2,-2.4,-2.2,.8),(-5.5,8,2.4,1.8),(6,8,2.8,1.8)],n)
    g=empty(None,(.0,0,.3)); key(g,'rotation_euler',[(1,(0,.22,-.9),'QUART','EASE_OUT'),(26,(.03,.07,-.32),'SINE'),(n,(.02,.04,-.1))]); ph=phone(g,s=1.12)
    text('Bangkok',.24,mat(NAVY),ph,(-.6,-.128,1.16),align='LEFT',d=.01); text('3-day plan',.12,mat(BLUE),ph,(-.6,-.126,.93),align='LEFT',d=.006,font='Semi')
    for i,(d,w,c) in enumerate((('Day 1','River and temples',BLUE),('Day 2','Hike and views',MINT),('Day 3','Street food tour',YEL))):
        k=card(ph,.42-i*.82,d,w,c,i); f=16+i*9; z=.42-i*.82; key(k,'location',[(f,(3.4 if i%2 else -3.4,-2.2,z+1.2),'QUART','EASE_OUT'),(f+18,(0,-.32,z))]); key(k,'rotation_euler',[(f,(.5,.6,1.2 if i%2 else -1.2),'QUART','EASE_OUT'),(f+18,(0,0,0))]); key(k,'scale',[(f,0,'SINE'),(f+6,1)])
        t=empty(k,(.86,-.1,0)); sphere(.14,mat(MINT),t,s=(1,.4,1)); tube([(-.06,-.07,0),(-.015,-.07,-.05),(.07,-.07,.055)],.018,mat(WHITE),t); pop(t,52+i*5,8)
    for i,(x,y,z,q) in enumerate(((-2.7,.4,1.5,0),(2.7,.3,1.45,1),(-2.75,-.2,-.75,2),(2.75,-.3,-.75,3))):
        e=empty(None,(x,y,z),(0,0,-x*.1))
        if q==0:
            w=empty(e); box(1.15,1.15,.3,.24,mat(YEL),w,bev=.08); box(.92,.66,.08,.14,mat(WHITE),w,(0,-.16,-.12)); text('14',.55,mat(NAVY),w,(0,-.22,-.12),d=.03); [box(.1,.3,.1,.045,mat(NAVY),w,(xx,-.05,.56)) for xx in(-.28,.28)]
        elif q==1: w=palm(e,(-.2,0,-.6),1.0)
        elif q==2: w=suitcase(CORAL,e,(0,0,-.75),.75,(0,-.15,0))
        else:
            w=empty(e,rot=(0,.25,0)); box(1.45,.72,.1,.12,mat(BLUE),w); box(.03,.6,.05,.014,mat(WHITE),w,(.35,-.05,0)); plane_mark(.2,mat(YEL),w,(-.2,-.09,0),.05)
        pop(w,30+i*5); bob(e,n,.08,60,i*.27)
    camera([(1,(1.8,-10,1.6),(0,0,.2),'CUBIC','EASE_OUT'),(34,(.4,-8.6,.8),(0,0,.25),'SINE'),(n,(-.4,-8.0,.6),(0,0,.25))],55,.6,empty(None,(0,-.35,.3)))
def s6(n):
    scene('share',n); clouds([(-5,3.4,-.7,1.6),(5.2,3.4,-.6,1.6),(-3.3,-3,-1.2,.7),(3.4,-3,-1.2,.7),(0,8,-.4,2.8),(-6.5,9,3.2,1.6),(6.5,9,3.4,1.6)],n)
    pedestal(1.25,None,(0,-.3,.2)); pedestal(1.1,None,(-2.45,.3,0)); pedestal(1.1,None,(2.45,.3,0))
    P=[]
    for i,(x,y,z,c,h,s,r) in enumerate(((0,-.3,.2,BLUE,YEL,1,0),(-2.5,.3,0,CORAL,BLUE,.92,.3),(2.5,.3,0,YEL,CORAL,.92,-.3))):
        a=person(c,None,(x,y,z),s,h,r); P.append(a); pop(a,(1,10,16)[i],12)
        for f in (34+i*5,56+i*4): key(a,'location',[(f,z,'QUAD','EASE_OUT'),(f+5,z+.32,'QUAD','EASE_IN'),(f+10,z)],2)
    for i,(x,y,z,c) in enumerate(((.92,-.75,.2,YEL),(-3.25,-.1,0,BLUE),(3.25,-.1,0,CORAL))): q=suitcase(c,None,(x,y,z),.5,(0,0,-.2)); pop(q,20+i*4)
    for i,(t,x,z,c,tc,fl) in enumerate((("Trip's ready!",0,3.4,BLUE,WHITE,1),("I'm in!",-2.35,2.85,WHITE,NAVY,-1),('Let\'s go!',2.4,2.85,WHITE,NAVY,1))):
        e=empty(None,(x,-.1,z)); b=bubble(t,c,e,flip=fl,tc=tc,s=.95 if i else 1.1); pop(b,(20,36,43)[i]); bob(e,n,.04,50,i*.3)
    camera([(1,(0,-8.2,1.9),(0,0,1.55),'CUBIC','EASE_OUT'),(24,(-.5,-9.8,2.2),(0,0,1.75),'SINE'),(n,(.6,-9.4,2.1),(0,0,1.8))],55,.5,empty(None,(0,-.5,1.5)))
def s7(n):
    scene('go',n); R=random.Random(8)
    for i in range(22):
        near=i%5==0; x=-7+i*1.35; y=R.uniform(-3.6,-2.6) if near else R.uniform(1.5,9); z=R.choice((-1.9,-1.6,-2.1)) if near else R.uniform(-3,3.4); v=.24 if near else .16*(1-y/18)
        c=cloud(None,(x,y,z),R.uniform(.5,.7) if near else R.uniform(.9,1.8),i,(0,0,i)); key(c,'location',[(1,(x+2,y,z),'LINEAR'),(n,(x+2-v*n,y,z))])
    g=empty(None,s=1.12); jet(g)
    key(g,'location',[(1,(-9,1,-1.5),'CUBIC','EASE_OUT'),(26,(-.2,0,.1),'SINE'),(56,(.4,-.2,.3),'CUBIC','EASE_IN'),(n,(8,-3.5,3))])
    key(g,'rotation_euler',[(1,(-.5,-.35,.1),'SINE'),(26,(.38,-.1,-.42),'SINE'),(56,(.28,-.14,-.36),'SINE','EASE_IN'),(n,(-.1,-.4,-.3))])
    for i,(dx,dy,dz,q) in enumerate(((-3.0,.6,.7,0),(-3.4,-.3,-.7,1),(-4.4,.3,.25,2))):
        e=empty(g,(dx,dy,dz)); w=[lambda:suitcase(CORAL,e,(0,0,-.45),.5),lambda:suitcase(YEL,e,(0,0,-.45),.5),lambda:palm(e,(0,0,-.4),.8)][q]()
        key(e,'rotation_euler',[(1,(0,0,0),'LINEAR'),(n,(1.5+i,3+i,2))])
    camera([(1,(-1,-9.6,.4),(-.6,0,.1),'SINE'),(n,(.4,-8.8,.2),(-.3,0,.25))],48,.7)
def s8(n):
    scene('logo',n); clouds([(-4.6,1.6,-1.9,1.4),(4.7,1.6,-1.8,1.5),(-3.4,-2.2,-2.75,.8),(3.6,-2.2,-2.75,.8),(0,2.5,-3.3,1.7),(-6,8,2.8,1.8),(6.5,8,2.6,1.8)],n)
    ic=icon(.62,None,(-1.85,0,.75)); key(ic,'rotation_euler',[(4,(0,0,-4.5),'QUART','EASE_OUT'),(34,(0,0,.12),'SINE'),(n,(0,0,-.05))]); pop(ic,4,14)
    t=empty(None,(.85,0,.75))
    for i,o in enumerate(word('Farlo',1.5,mat(BLUE),t,d=.14)): pop(o,12+i*2,12)
    s=text('Go far. Go easy.',.42,mat(NAVY),None,(0,0,-.42),d=.03); pop(s,34,11)
    b=empty(None,(0,0,-1.2)); box(2.3,.58,.2,.28,mat(YEL),b,bev=.07); text('Start your trip',.25,mat(NAVY),b,(0,-.12,0),d=.012); key(b,'scale',[(46,0,'BACK','EASE_OUT'),(57,1,'SINE'),(76,1,'SINE'),(81,.92,'BACK','EASE_OUT'),(90,1)])
    j=empty(None,s=.3); jet(j)
    for i in range(41):
        a=-pi*.9+i/40*pi*2.1; q=Vector((3.6*math.cos(a),2.2*math.sin(a),1.15+.75*math.sin(a*.8+1))); f=8+i*2.2; j.location=q; j.rotation_euler=(-.35,-.1,a+pi/2); j.keyframe_insert('location',frame=f); j.keyframe_insert('rotation_euler',frame=f)
    camera([(1,(-.8,-8.6,.2),(0,0,.1),'CUBIC','EASE_OUT'),(40,(0,-9.2,.45),(0,0,.12),'SINE'),(n,(.15,-8.7,.45),(0,0,.12))],55,.7,empty(None,(0,-.1,.3)))
S=[s1,s2,s3,s4,s5,s6,s7,s8]
if __name__=='__main__':
    import time; i=int(sys.argv[1]); out=os.path.abspath(sys.argv[2]); n=DUR[i-1]; S[i-1](n); sc=bpy.context.scene; r=sc.render
    if os.environ.get('SPP'): sc.cycles.samples=int(os.environ['SPP'])
    if len(sys.argv)>4: r.resolution_percentage=int(sys.argv[4])
    if sys.argv[3]=='blend': bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{out}/shot{i}.blend',compress=True); sys.exit()
    fr=range(1,n+1) if sys.argv[3]=='all' else map(int,sys.argv[3].split(','))
    for f in fr:
        p=f'{out}/s{i}_{f:03d}.jpg'
        if os.path.exists(p): continue
        t=time.time(); sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print('T',i,f,round(time.time()-t,1),flush=True)
