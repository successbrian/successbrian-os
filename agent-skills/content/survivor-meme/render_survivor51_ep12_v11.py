from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import math, random
W=H=1600
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(sz): return ImageFont.truetype(FONT,sz)
def gradient(w,h,c1,c2,vertical=True):
    im=Image.new('RGB',(w,h))
    px=im.load()
    for y in range(h):
        for x in range(w):
            t=(y/(h-1) if vertical else x/(w-1))
            px[x,y]=tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))
    return im

canvas=Image.new('RGB',(W,H),(246,229,190))
# ---------- TOP BANNER 0-150 ----------
canvas.paste(gradient(W,150,(24,48,38),(54,30,16),True),(0,0))
d=ImageDraw.Draw(canvas,'RGBA')
# palm fronds from top corners
def frond(x,y,flip=1):
    for a in range(-12,74,12):
        rad=math.radians(a)
        length=118
        x2=x+flip*length*math.cos(rad); y2=y+length*math.sin(rad)*0.52
        d.line([x,y,x2,y2],fill=(10,84,58,210),width=7)
        # leaflets
        for t in (0.35,0.55,0.75):
            lx=x+(x2-x)*t; ly=y+(y2-y)*t
            d.line([lx,ly,lx+flip*18,ly+16],fill=(16,112,72,180),width=3)
frond(8,0,1); frond(W-8,0,-1)
# torches
def torch(cx):
    # glow
    d.ellipse([cx-34,0,cx+34,84],fill=(255,120,0,55))
    d.rectangle([cx-7,76,cx+7,126],fill=(116,65,25))
    d.polygon([(cx,2),(cx-22,48),(cx-15,78),(cx+15,78),(cx+22,48)],fill=(255,126,0))
    d.polygon([(cx,24),(cx-11,54),(cx-7,74),(cx+7,74),(cx+11,54)],fill=(255,216,64))
torch(92); torch(W-92)
def fit_font(text,max_w,start):
    sz=start
    while sz>14:
        f=font(sz); b=d.textbbox((0,0),text,font=f)
        if b[2]-b[0]<=max_w: return f
        sz-=2
    return font(sz)
def centered(text,y,sz,fill,shadow=None,shadow_off=3):
    f=fit_font(text,W-36,sz); b=d.textbbox((0,0),text,font=f); tw=b[2]-b[0]; x=(W-tw)/2
    if shadow: d.text((x+shadow_off,y+shadow_off),text,font=f,fill=shadow)
    d.text((x,y),text,font=f,fill=fill)
centered('SURVIVOR',5,82,(255,166,28),shadow=(0,0,0,150))
centered('SEASON 51',88,36,'white',shadow=(0,0,0,140),shadow_off=2)
# tribal trim
for x in range(0,W,50):
    d.polygon([(x,150),(x+25,122),(x+50,150)],fill=(224,119,20))
    d.polygon([(x+12,150),(x+25,133),(x+38,150)],fill=(0,139,140))
# ---------- HEADLINE 150-340 ----------
canvas.paste(gradient(W,190,(255,222,38),(255,157,0),True),(0,150))
d=ImageDraw.Draw(canvas,'RGBA')
centered('WHO IS YOUR FAVORITE',170,84,(20,20,20))
centered('TO WIN SEASON 51?',256,84,(20,20,20))
# wave divider at bottom of headline
for x in range(0,W,16):
    yy=334+4*math.sin(x/42)
    d.ellipse([x,yy,x+10,yy+5],fill=(0,121,134,180))
# ---------- HERO 340-900 ----------
canvas.paste(gradient(W,560,(7,67,62),(18,39,27),True),(0,340))
d=ImageDraw.Draw(canvas,'RGBA')
# subtle tribal diamonds in hero background
for yy in range(374,884,96):
    for xx in range(668,1252,96):
        d.polygon([(xx,yy),(xx+7,yy+7),(xx,yy+14),(xx-7,yy+7)],outline=(255,190,64,22),width=1)
# photo enhancement
def enhance(im):
    im=ImageEnhance.Color(im).enhance(1.22)
    im=ImageEnhance.Contrast(im).enhance(1.13)
    im=ImageEnhance.Brightness(im).enhance(1.04)
    im=ImageEnhance.Sharpness(im).enhance(1.55)
    return im
face=Image.open('/home/hatch/workspace/survivor51-refs/real/thienan-parade.jpg').convert('RGB')
face=enhance(face.crop((230,40,1900,1547)).resize((620,560)))
canvas.paste(face,(0,340))
beach=Image.open('/home/hatch/workspace/survivor51-refs/real/thienan-beach.jpg').convert('RGB')
beach=enhance(beach.crop((330,20,768,838)).resize((300,560)))
canvas.paste(beach,(1300,340))
d=ImageDraw.Draw(canvas,'RGBA')
# gold frames around hero photos
for box in [(0,340,620,900),(1300,340,1600,900)]:
    d.rectangle(box,outline=(255,183,28),width=7)
# middle panel sheen / inset border
# (photos already cover sides; panel is 620-1300)
d.rectangle([628,348,1292,892],outline=(255,190,64,105),width=3)
# hibiscus accents in middle panel corners
def hibiscus(cx,cy,s=16):
    for ang in range(0,360,72):
        rad=math.radians(ang); x=cx+s*1.05*math.cos(rad); y=cy+s*1.05*math.sin(rad)
        d.ellipse([x-s,y-s*0.72,x+s,y+s*0.72],fill=(239,73,92,225))
    d.ellipse([cx-6,cy-6,cx+6,cy+6],fill=(255,205,45))
hibiscus(662,382,15); hibiscus(1258,382,15); hibiscus(662,858,15); hibiscus(1258,858,15)
# middle text with shadows
cx=960
def mid_center(text,y,sz,fill,gap):
    f=fit_font(text,610,sz); b=d.textbbox((0,0),text,font=f); tw=b[2]-b[0]
    d.text((cx-tw/2+3,y+3),text,font=f,fill=(0,0,0,165))
    d.text((cx-tw/2,y),text,font=f,fill=fill)
    return y+sz+gap
y=362
y=mid_center('THIEN AN',y,72,'white',10)
y=mid_center('VOTED OUT 4-2',y,54,(255,205,0),24)
for line in ['She got to see her','dad Chi tonight -','then got the','Purple Kelly edit.','Eric got the','deleted scene.','She got no story.']:
    y=mid_center(line,y,40,'white',12)
# ---------- EPISODE STRIP 900-980: ocean Fiji ----------
canvas.paste(gradient(W,80,(0,137,150),(0,82,105),True),(0,900))
d=ImageDraw.Draw(canvas,'RGBA')
for row,off in [(912,0),(958,24)]:
    for x in range(-20+off,W,72):
        d.arc([x,row,x+46,row+22],0,180,fill=(255,255,255,125),width=3)
centered('EPISODE 12  -  MIKE WON IMMUNITY  -  DEVIN PROMISED HER FINAL FIVE',921,38,'white',shadow=(0,45,58,180),shadow_off=2)
# ---------- FINAL FIVE HEADER 980-1042 ----------
d.rectangle([0,980,W,1042],fill=(246,229,190))
# little palm marks at sides
centered('THE FINAL FIVE - DEC 16 FINALE',992,50,(54,31,12))
# ---------- PHOTOS 1042-1386 ----------
photos_y=1042; col=W//5
people=[('mike',190,'MIKE'),('eric',200,'ERIC'),('devin',240,'DEVIN'),('jelly',235,'JELLY'),('sharonda',235,'SHARONDA')]
for i,(name,face_x,label) in enumerate(people):
    im=Image.open(f'/home/hatch/workspace/survivor51-refs/real/{name}.jpg').convert('RGB')
    cw,ch=368,416; x0=max(0,min(im.width-cw, face_x-cw//2))
    c=enhance(im.crop((x0,12,x0+cw,12+ch)).resize((col-16,344)))
    canvas.paste(c,(i*col+8,photos_y))
    d=ImageDraw.Draw(canvas,'RGBA')
    border=(0,139,140) if i%2==0 else (232,119,20)
    d.rectangle([i*col+8,photos_y,i*col+col-8,photos_y+344],outline=border,width=6)
# ---------- LABELS / SAND 1386-1480 ----------
random.seed(51)
for _ in range(260):
    x=random.randrange(0,W); yy=random.randrange(1392,1474); r=random.choice([1,2])
    d.ellipse([x,yy,x+r,yy+r],fill=(202,164,105,90))
for i,(name,face_x,label) in enumerate(people):
    f=fit_font(label,col-12,50); b=d.textbbox((0,0),label,font=f); tw=b[2]-b[0]
    d.text((i*col+(col-tw)/2+2,1398+2),label,font=f,fill=(255,255,255,170))
    d.text((i*col+(col-tw)/2,1398),label,font=f,fill=(44,27,10))
# ---------- BOTTOM 1480-1600 ----------
d.rectangle([0,1480,W,1600],fill=(9,9,9))
d.rectangle([0,1480,W,1492],fill=(255,145,0))
for x in range(0,W,50):
    d.polygon([(x,1492),(x+25,1478),(x+50,1492)],fill=(0,139,140))
domain='success'+'brian'+'hub'+'.substack.com'; assert domain=='successbrianhub.substack.com'
text=f'Read {domain} for details'
f=fit_font(text,W-40,56); b=d.textbbox((0,0),text,font=f); tw=b[2]-b[0]
d.text(((W-tw)/2+3,1515+3),text,font=f,fill=(0,0,0))
d.text(((W-tw)/2,1515),text,font=f,fill='white')
out='/home/hatch/workspace/imagine_media/survivor-51-meme-v11-fiji-pop.png'
canvas.save(out)
print(out,'hero text ends',y)
