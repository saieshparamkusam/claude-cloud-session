"""Static font cuts + illustrated placeholder portraits (swap the PNGs for your own footage)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(H,'assets'); os.makedirs(A,exist_ok=True)
for n,w in(('Medium',500),('Bold',700)):
    f=TTFont(os.path.join(H,'../../fonts/Archivo-VF.ttf'))
    instancer.instantiateVariableFont(f,{'wght':w,'wdth':100},inplace=True); f.save(f'{A}/Archivo-{n}.ttf')
W,HT=800,1200
def portrait(path,wall,skin,shade,hair,top,glasses,beard,seed):
    random.seed(seed); im=Image.new('RGB',(W,HT),wall); d=ImageDraw.Draw(im)
    if glasses:
        d.rectangle((560,60,800,380),fill=(120,100,82)); d.rectangle((585,85,800,355),fill=(236,230,220)); d.rectangle((0,330,250,350),fill=(140,104,70)); d.rectangle((40,230,90,330),fill=(90,80,70)); d.rectangle((0,760,800,1200),fill=(150,122,96))
    else:
        d.rectangle((0,0,230,1200),fill=(214,222,222)); d.rectangle((110,0,150,1200),fill=(40,42,46)); d.rectangle((560,220,760,480),fill=(150,146,140)); d.ellipse((-60,560,200,860),fill=(58,104,66)); d.rectangle((560,640,800,1200),fill=(70,62,60))
    im=im.filter(ImageFilter.GaussianBlur(20))
    def soft(fn,b=2):
        nonlocal im
        l=Image.new('RGBA',(W,HT),(0,0,0,0)); fn(ImageDraw.Draw(l)); l=l.filter(ImageFilter.GaussianBlur(b)); im.paste(l.convert('RGB'),(0,0),l.split()[3]) if False else im.paste(Image.alpha_composite(im.convert('RGBA'),l).convert('RGB'))
    dark=tuple(int(c*.7) for c in top); hd=tuple(int(c*.65) for c in hair); hl=tuple(min(255,int(c*1.3)+12) for c in hair)
    soft(lambda d:(d.rounded_rectangle((90,790,710,1500),220,fill=top),))
    soft(lambda d:(d.rounded_rectangle((325,600,475,850),70,fill=shade),d.ellipse((310,760,490,880),fill=shade)))
    if beard: soft(lambda d:(d.polygon([(310,790),(400,890),(330,930),(262,820)],fill=dark),d.polygon([(490,790),(400,890),(470,930),(538,820)],fill=dark),d.line((400,890,400,1200),fill=dark,width=5)))
    soft(lambda d:[d.ellipse((x-62,y-62,x+62,y+62),fill=hd) for x,y in[(400+215*math.cos(a)*(.92 if beard else 1),400-190*math.sin(a)) for a in[math.pi*i/12 for i in range(-1,14)]]])
    soft(lambda d:(d.ellipse((238,455,290,550),fill=shade),d.ellipse((510,455,562,550),fill=shade),d.rounded_rectangle((258,290,542,690),142,fill=skin)))
    soft(lambda d:(d.ellipse((290,540,370,610),fill=(*shade,90)),d.ellipse((430,540,510,610),fill=(*shade,90))),18)
    if beard: soft(lambda d:(d.pieslice((258,440,542,720),0,180,fill=hair),d.ellipse((335,570,465,655),fill=hair)),5)
    def face(d):
        for x in(335,465):
            d.ellipse((x-27,470,x+27,500),fill=(250,246,240)); d.ellipse((x-14,469,x+14,499),fill=(62,44,34)); d.ellipse((x-3,474,x+4,481),fill=(255,255,255)); d.arc((x-30,464,x+30,512),190,350,fill=hd,width=6); d.arc((x-40,425,x+40,475),205,335,fill=hd,width=11)
        d.arc((375,520,425,570),25,155,fill=shade,width=7); d.chord((352,585,448,640),0,180,fill=(176,84,80)); d.line((356,612,444,612),fill=(120,50,50),width=4)
        if glasses:
            for x in(335,465): d.ellipse((x-52,435,x+52,535),outline=(120,90,50),width=6)
            d.arc((384,470,416,500),180,360,fill=(120,90,50),width=6)
        else: d.ellipse((240,560,268,600),outline=(214,170,80),width=6); d.ellipse((532,560,560,600),outline=(214,170,80),width=6); d.arc((310,740,490,900),20,160,fill=(214,170,80),width=3)
    soft(face,1)
    def curls(d):
        for i in range(95):
            a=random.uniform(.02,math.pi-.02); r=random.uniform(.62,1.12); x=400+190*r*math.cos(a); y=385-185*r*math.sin(a); s=random.uniform(24,44)
            d.ellipse((x-s,y-s,x+s,y+s),fill=random.choice([hair,hd,hair])); d.arc((x-s,y-s,x+s,y+s),200,320,fill=hl,width=5)
    soft(curls,1.5); im.save(path)
portrait(f'{A}/speaker_A.png',(128,124,122),(226,176,146),(196,142,114),(38,30,30),(24,24,28),False,False,3)
portrait(f'{A}/speaker_B.png',(196,180,160),(240,198,172),(214,164,138),(176,86,40),(214,202,184),True,True,8)
