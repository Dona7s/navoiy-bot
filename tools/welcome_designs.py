"""Kirish rasmi uchun 3 xil dizayn (A — Saroy, B — Ravoq, C — Bolalar). Shriftlar: Google Fonts (OFL)."""
import math
from PIL import Image, ImageDraw, ImageFont
FD = str(__import__("pathlib").Path(__file__).resolve().parent / "fonts") + "/"
EMOJI="/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
def font(name,size,w=None):
    f=ImageFont.truetype(FD+name,size)
    if w: f.set_variation_by_axes([w])
    return f
LAPIS=(14,38,86); NAVY=(8,22,52); GOLD=(214,174,96); GOLD2=(240,212,150); TURQ=(32,160,170); CREAM=(250,245,234); SAND=(243,233,214)
W,H=1280,720

def star_pts(cx,cy,r,inner=0.62,n=8,rot=0):
    pts=[]
    for i in range(2*n):
        rr=r if i%2==0 else r*inner
        a=math.pi/n*i-math.pi/2+rot
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    return pts

def ctext(d,y,t,f,fill,cx=W/2,spacing=0):
    if spacing:
        total=sum(d.textlength(c,font=f) for c in t)+spacing*(len(t)-1); x=cx-total/2
        for c in t: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+spacing
    else:
        d.text((cx-d.textlength(t,font=f)/2,y),t,font=f,fill=fill)

def ltext(d,x,y,t,f,fill,spacing=0):
    for c in t: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+spacing

def gradient(w,h,c1,c2,radial=False):
    img=Image.new("RGB",(w,h)); px=img.load()
    for y in range(h):
        for x in range(0,w):
            t=(math.hypot((x-w*0.3)/w,(y-h/2)/h)*1.3) if radial else y/h
            t=min(1,t); px[x,y]=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))
    return img

def medallion(d,cx,cy,R):
    d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=GOLD,width=3)
    d.ellipse([cx-R+14,cy-R+14,cx+R-14,cy+R-14],outline=(GOLD[0],GOLD[1],GOLD[2]),width=1)
    for k in range(16):
        a=2*math.pi*k/16
        d.polygon(star_pts(cx+(R-34)*math.cos(a),cy+(R-34)*math.sin(a),13),fill=GOLD if k%2 else TURQ)
    d.polygon(star_pts(cx,cy,R*0.72,0.70),outline=GOLD,width=3)
    d.polygon(star_pts(cx,cy,R*0.72,0.70,rot=math.pi/8),outline=GOLD,width=2)
    d.polygon(star_pts(cx,cy,R*0.46,0.62),fill=TURQ)
    d.polygon(star_pts(cx,cy,R*0.40,0.62),fill=NAVY)
    d.polygon(star_pts(cx,cy,R*0.22,0.55),fill=GOLD)
    for k in range(8):
        a=2*math.pi*k/8+math.pi/8
        x,y=cx+R*0.58*math.cos(a),cy+R*0.58*math.sin(a)
        d.ellipse([x-6,y-6,x+6,y+6],fill=GOLD2)

def design_a():
    img=gradient(W,H,(28,62,128),NAVY,radial=True); d=ImageDraw.Draw(img)
    # yengil naqsh fon
    for x in range(0,W+80,80):
        for y in range(0,H+80,80):
            d.polygon(star_pts(x,y,22,0.6),outline=(30,58,110))
    medallion(d,330,360,230)
    x0=600
    ltext(d,x0,170,"ALISHER NAVOIY NOMIDAGI",font("Montserrat[wght].ttf",22,600),GOLD,spacing=4)
    d.text((x0-4,205),"Navoi Zentrum",font=font("PlayfairDisplay[wght].ttf",82,700),fill=CREAM)
    d.text((x0,300),"Berlin",font=font("PlayfairDisplay-Italic[wght].ttf",64,500),fill=GOLD)
    d.line([x0,412,x0+120,412],fill=GOLD,width=3)
    d.text((x0,435),"Ta'lim va madaniyat markazi",font=font("Montserrat[wght].ttf",30,500),fill=(210,222,240))
    f=font("Montserrat[wght].ttf",21,600); x=x0; y=520
    for tag in ["O'ZBEK TILI","ADABIYOT","MADANIYAT"]:
        tw=d.textlength(tag,font=f)+3*len(tag)
        d.rounded_rectangle([x,y,x+tw+36,y+44],radius=22,outline=GOLD,width=2)
        ltext(d,x+18,y+10,tag,f,GOLD2,spacing=3); x+=tw+52
    d.text((x0,600),"6–15 yoshli bolalar uchun",font=font("Montserrat[wght].ttf",24,400),fill=(170,190,220))
    return img

def arch(d,x0,x1,ytop,yspring,ybot,fill=None,outline=None,width=1):
    cx=(x0+x1)/2; pts=[(x0,ybot),(x0,yspring)]
    for i in range(1,31):
        t=i/30; c=(x0,ytop+(yspring-ytop)*0.15)
        bx=(1-t)**2*x0+2*(1-t)*t*c[0]+t*t*cx; by=(1-t)**2*yspring+2*(1-t)*t*c[1]+t*t*ytop; pts.append((bx,by))
    for i in range(1,31):
        t=i/30; c=(x1,ytop+(yspring-ytop)*0.15)
        bx=(1-t)**2*cx+2*(1-t)*t*c[0]+t*t*x1; by=(1-t)**2*ytop+2*(1-t)*t*c[1]+t*t*yspring; pts.append((bx,by))
    pts.append((x1,ybot))
    d.polygon(pts,fill=fill,outline=outline,width=width)

def design_b():
    img=Image.new("RGB",(W,H),SAND); d=ImageDraw.Draw(img)
    for x in range(0,W+60,60):
        for y in range(0,H+60,60):
            d.polygon(star_pts(x+(30 if (y//60)%2 else 0),y,16,0.6),outline=(226,212,186))
    # pishtoq (portal)
    px0,px1=300,980
    d.rectangle([px0-30,40,px1+30,H],fill=LAPIS)
    # portal ramkasi: naqshli lenta
    for y in range(60,H,36):
        for x in (px0-15,px1+15):
            d.polygon(star_pts(x,y,11),fill=GOLD if (y//36)%2 else TURQ)
    for x in range(px0-15,px1+30,36):
        d.polygon(star_pts(x,60,11),fill=GOLD if (x//36)%2 else TURQ)
    arch(d,px0+30,px1-30,95,330,H,fill=(244,238,224))
    arch(d,px0+30,px1-30,95,330,H,outline=GOLD,width=4)
    arch(d,px0+50,px1-50,125,340,H,outline=TURQ,width=2)
    cx=W/2
    d.polygon(star_pts(cx,205,34,0.6),fill=GOLD); d.polygon(star_pts(cx,205,16,0.6),fill=LAPIS)
    ctext(d,262,"ALISHER NAVOIY NOMIDAGI",font("Montserrat[wght].ttf",20,700),TURQ,spacing=4)
    ctext(d,292,"Ta'lim va madaniyat markazi",font("CormorantGaramond[wght].ttf",40,600),LAPIS)
    ctext(d,355,"Navoi Zentrum",font("PlayfairDisplay[wght].ttf",72,800),NAVY)
    ctext(d,448,"B E R L I N",font("Montserrat[wght].ttf",30,600),GOLD)
    d.line([cx-150,505,cx+150,505],fill=GOLD,width=2)
    ctext(d,525,"O'zbek tili  ·  Adabiyot  ·  Madaniyat",font("CormorantGaramond-Italic[wght].ttf",36,600),LAPIS)
    ctext(d,585,"6–15 yoshli bolalar uchun",font("Montserrat[wght].ttf",22,500),(110,110,120))
    return img

def emoji(ch,size):
    f=ImageFont.truetype(EMOJI,109); t=Image.new("RGBA",(170,170)); ImageDraw.Draw(t).text((10,10),ch,font=f,embedded_color=True)
    t=t.crop(t.getbbox()); r=size/max(t.size); return t.resize((int(t.width*r),int(t.height*r)),Image.LANCZOS)

def design_c():
    img=Image.new("RGB",(W,H),(255,251,243)); d=ImageDraw.Draw(img)
    for (x,y,r,c) in [(1150,80,170,(255,214,102)),(1220,640,220,(120,200,205)),(-10,720,120,(255,170,140)),(120,60,90,(170,200,255))]:
        d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    for e,x,y,s in [("📚",930,250,150),("✏️",1100,430,110),("🌟",860,470,90),("🇺🇿",1060,170,90),("🎨",780,300,80)]:
        im=emoji(e,s); img.paste(im,(int(x-im.width/2),int(y-im.height/2)),im)
    fp=font("Nunito[wght].ttf",22,800); pw=sum(d.textlength(c,font=fp)+1 for c in "NAVOI ZENTRUM BERLIN")
    d.rounded_rectangle([90,120,90+pw+44,170],radius=25,fill=TURQ)
    ltext(d,112,131,"NAVOI ZENTRUM BERLIN",fp,(255,255,255),spacing=1)
    f=font("Nunito[wght].ttf",76,900)
    d.text((90,195),"O'zbek tilini",font=f,fill=LAPIS)
    d.text((90,285),"birga o'rganamiz!",font=f,fill=(232,96,60))
    d.text((92,395),"6–15 yoshli bolalar uchun darslar",font=font("Nunito[wght].ttf",34,700),fill=(70,80,100))
    fx=font("Nunito[wght].ttf",26,800); x=92
    for t,c in [("🗣 So'zlashuv",(255,214,102)),("📖 O'qish",(150,215,220)),("🎭 Madaniyat",(255,185,160))]:
        label=t.split(" ",1)[1]; tw=d.textlength(label,font=fx)
        d.rounded_rectangle([x,470,x+tw+40,520],radius=25,fill=c); d.text((x+20,478),label,font=fx,fill=NAVY); x+=tw+60
    d.text((92,575),"Alisher Navoiy nomidagi ta'lim va madaniyat markazi",font=font("Nunito[wght].ttf",24,600),fill=(120,120,135))
    return img

