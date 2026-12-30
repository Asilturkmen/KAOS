"""Oyuncuların UV atlası. Alanlar alttan yukarı, sRGB renklerle çalışır.
KAOS'a çevrilmiş MIT Rocketbox yüz ve el malzemeleri aynı UV'leri kullanır.
Kumaş, dikişler, logolar, dökümlerdeki tonlar ve aksesuarlar prosedüreldir.
"""
import bpy
import numpy as np
from math import pi

def rgb(s):
    return np.array(list(bytes.fromhex(s)), dtype=np.float32)

# Ana kumaş, pantolon, kol, açık/koyu kenar, ten, saç, parlak saç, ayakkabı.
renkler = {
    "Riza":  "7A1B2E E7D5B4 7A1B2E F6E2BB 4D1223 CA815C 291B19 4C3932 AC6236",
    "Deniz": "E4A127 155455 E5A933 FFE3AB 223737 BD8064 2B2020 563C30 E7DDC6",
    "Baran": "632D96 4D257A A1A3AA FF892B 291C4B 915634 251F26 42343A F7EFD6",
    "Halil": "223959 233851 304763 CC9457 142239 B47B5C 797674 B8B4AE 653F2D",
}
def palette(ad):
    return dict(zip("main trouser sleeve edge deep skin hair high shoe".split(),renkler[ad].split())) | {
        "gold":"D79743","steel":"B5C1C7","dark":"211D24","sole":"38252A","ivory":"F4E8D5",
        "thread":"BA8A59","white":"FAF5E8","red":"AE3832","chocolate":"593127","leather":"804024",
        "amber":"B84915","night":"111422","ocean":"167D84","sun":"FFBA32","denim":"2B4665",
        "silver":"9E9491","blue":"304582","light":"EEE0BD","ink":"121624","green":"64836A",
        "nickel":"76767B","glow":"FAC674","rust":"91431C",
    }

def region(k,ad):
    if k=="torso":return (7,1031,1522,1010)
    if k=="pants":return (1031,7,498,1010)
    if k=="arm":return (1543,1031,498,1010)
    i=list(palette(ad)).index(k)
    return (1541+i%8*64,517+i//8*128,54,118)

def bake(ad,src,tex,dest):
    # Atlas doğrusal uzaya yüklenmeden önce renkleri sRGB olarak hesapla.
    pal=palette(ad)
    rng=np.random.default_rng(410+list(renkler).index(ad))
    atlas=np.zeros((2048,2048,4),np.float32)
    atlas[:,:,3]=1
    def source(part):
        im=bpy.data.images.load(str(tex/f"{src}_{part}_color.jpg"),check_existing=False)
        im.colorspace_settings.name="Non-Color"
        z=np.empty(len(im.pixels),np.float32)
        im.pixels.foreach_get(z)
        bpy.data.images.remove(im)
        return z.reshape(1024,1024,4)[:,:,:3]*255
    # Farklı ten alt tonu, güneş yanığı, gözenek ve çiller için pigment katmanı.
    base=source("head")
    tone=np.array({"Riza":(1,.915,.82),"Deniz":(1.03,.93,.93),"Baran":(.97,.915,.84),"Halil":(1,.94,.89)}[ad])
    m=base.mean(2,keepdims=True)
    density=rng.normal(0,1.9,(1024,1024,1))
    patina=np.clip((base[:,:,0:1]-base[:,:,2:3])*.019,0,1)
    atlas[:1024,:1024,:3]=np.clip((base*1.07-m*.07)*tone+density+patina*(rgb("100707")-10),1,255)
    hand=source("body").reshape(512,2,512,2,3).mean((1,3))
    atlas[:512,1536:,:3]=np.clip(hand*tone,0,255)
    def kuma(k,base):
        x,y,w,h=region(k,ad)
        pad=7 if k in ("pants","torso","arm") else 5
        a=atlas[y-pad:y+h+pad,x-pad:x+w+pad,:3]
        H,W=a.shape[:2]
        v,u=np.mgrid[-pad:h+pad,-pad:w+pad].astype(np.float32)
        gx,gy=u.copy(),v.copy()
        u=(u+.5)/w;v=(v+.5)/h
        a[:]=rgb(base)
        def paint(test,col,mix=1):
            a[test]=a[test]*(1-mix)+rgb(pal.get(col,col))*mix
        def line(x1,y1,x2,y2,r,col):
            dx,dy=x2-x1,y2-y1
            t=np.clip(((u-x1)*dx+(v-y1)*dy)/(dx*dx+dy*dy+1.e-12),0,1)
            paint(((u-x1-t*dx)*1.53)**2+(v-y1-t*dy)**2<r*r,col)
        def curve(cx,cy,rx,ry,th,col,tepe=2):
            d=((u-cx)/rx)**2+((v-cy)/ry)**2
            paint((abs(d-1)<th)&(v<tepe),col)
        if k in ("torso","pants","arm"):
            # İnce çapraz dokuma, hacimli kumaş kırışıkları ve çift dikiş.
            z=.89+.11*np.maximum(0,np.sin(pi*np.clip(v,0,1)))**.38
            if k=="torso":
                f=np.minimum(u,1-u)
                if ad=="Riza":
                    d=np.minimum(abs(u-.25),abs(u-.75))
                    s=.101-.024*v+.009*np.sin(v*3)
                    paint(d<s,"edge")
                    paint((d>s+.004)&(d<s+.008),"DBAB62")
                    paint((d>s+.011)&(d<s+.0125),"E8CC9C")
                    paint(f<.017,"6F152A")
                    paint((abs(f-.015)<.0012)&(gy%8<5),"thread")
                    paint(abs(v-.817)<.002,"deep",.55)
                    paint((v>.72)&(f<.37*(v-.72)),"skin")
                    z-=.22*np.exp(-((v-.927)/.065)**2-(f/.022)**2)
                    z-=.09*np.exp(-((v-.802)/.103)**2-(f/.009)**2)
                    z+=.075*np.exp(-((v-.862)/.052)**2-((f-.035)/.026)**2)
                    # Sırtta iki renk iplikle çapa, yaprak ve limon.
                    cx=.5;cy=.71
                    for radius,col in ((.008,"deep"),(.0047,"ivory")):
                        line(cx,cy-.069,cx,cy+.043,radius,col)
                        curve(cx,cy+.056,.009,.014,radius*120,col)
                        line(cx-.026,cy+.024,cx+.026,cy+.024,radius,col)
                        curve(cx,cy+.003,.044,.067,radius*31,col,cy-.026)
                        for d0 in [-1,1]:
                            line(cx+.041*d0,cy-.021,cx+.044*d0,cy-.046,radius,col)
                            line(cx+.041*d0,cy-.021,cx+.027*d0,cy-.030,radius,col)
                    p=(u-.521)*1.5;q=v-.002-cy
                    paint(((p+.58*q)/.024)**2+((q-.58*p)/.034)**2<1,'sun')
                    paint(((p+.58*q+.006)/.008)**2+((q-.58*p-.009)/.012)**2<1,'FFE679')
                    paint(((p-q+.010)/.025)**2+((p+q-.032)/.010)**2<1,'green')
                    for sign in [-1,1]:
                        for j in range(3):
                            line(.5+sign*.057,cy-.002+j*.010,.5+sign*(.085-abs(j-1)*.010),cy+.003+j*.012,.00175,'gold')
                elif ad=="Deniz":
                    level=.49+.18*np.cos(u*2*pi)
                    paint(v>level,"EEB638")
                    paint(abs(v-level)<.042,"deep")
                    paint(abs(v-level+.054)<.008,"ivory")
                    paint((f<.055)&(f>.023)&(v>.72)&(v<.788),"ocean")
                    for i in range(3):paint((f>.027+i*.008)&(f<.030+i*.008)&(v>.735)&(v<.75+i*.012),"ivory")
                elif ad=="Baran":
                    d=np.minimum(abs(u-.25),abs(u-.75))
                    paint(d<.070-.032*v,"deep")
                    paint(d<.025+.011*np.sin(v*6),"edge")
                    paint(abs(d-.04-.011*np.sin(v*6))<.004,"white")
                    for center,cy,sz in [(.5,.51,.30),(0,.50,.235),(1,.50,.235)]:
                        for radius,col in ((.027,'deep'),(.019,'edge'),(.011,'white')):
                            for x1,y1,x2,y2 in ((-.09,.5,-.26,-.09),(-.26,-.09,-.015,-.09),(-.08,.42,-.08,-.48),(.09,.38,.19,.5),(.19,.5,.19,-.48),(.10,-.48,.28,-.48)):
                                line(center+x1*sz,cy+y1*sz,center+x2*sz,cy+y2*sz,radius*sz/.30,col)
                    paint((gx%7<2)&(gy%8<3),"ink",.22)
                    paint((v>.835)&(f<.49*(v-.835)),"sleeve")
                else:
                    paint((v>.75)&(v<.785),"denim")
                    paint((v>.782)&(f<.33*(v-.782)),"dark")
                    paint((v>.738)&(v<.742),"thread")
                    paint((abs(u-.5)<.095)&(v>.64)&(v<.66),"edge")
            elif k=="arm":
                if ad=="Deniz":
                    paint(abs(v-.52)<.078,"deep")
                    paint(abs(v-.431)<.012,"white")
                if ad=="Halil":
                    paint(abs(v-.468)<.036,"edge")
                    paint(abs(v-.417)<.009,"nickel")
            else:
                paint((abs(u-.25)<.004)|(abs(u-.75)<.004),"deep",.35)
                if ad=='Riza':
                    for d in (.06,.112):
                        p=abs(np.minimum(u,1-u)-d)
                        z-=np.exp(-(p/.012)**2)*np.clip((v-.61)*.45,0,.13)*np.clip(abs(v-.857)*11,0,1)
            for i in range(22):
                cx,cy=rng.random(2)
                length=rng.uniform(.045,.18)
                x0=(u-cx)/length
                y0=(v-cy+x0*rng.uniform(-.045,.045)+x0*x0*.021)/rng.uniform(.006,.025)
                z+=.13*np.exp(-x0*x0)*(np.exp(-(y0-1)**2)-1.7*np.exp(-y0*y0))
            if ad=="Halil":
                for i in range(20):
                    cx,cy=rng.random(2)
                    r2=((u-cx)/rng.uniform(.007,.05))**2+((v-cy)/rng.uniform(.006,.052))**2
                    z-=np.exp(-r2)*(.4+.10*np.sin(gx*.29)*np.sin(gy*.37))
            a[:]*=np.maximum(.38,z)[:,:,None]
        elif k in ("hair","high","silver","leather","chocolate"):
            a[:]*=(.97+.12*np.sin(gx*1.9+np.sin(gy*.12))+.05*np.cos(gx*.9))[:,:,None]
        elif k=="amber":
            a[:]*=(.55+v*.72+.36*(abs(v-u*.32-.57)<.065))[:,:,None]
        elif k in ("gold","steel","nickel"):
            a[:]*=(.90+.20*np.sin(7*v)+.32*np.exp(-((v-.57)/.06)**2))[:,:,None]
        a[:]+=((np.sin((gx+gy)*1.9)+np.cos(gy*2.8))*2.2+rng.normal(0,3.7,(H,W)))[:,:,None]
    for k,c in pal.items():kuma(k,c)
    for k,c in [('torso','main'),('pants','trouser'),('arm','sleeve')]:kuma(k,pal[c])
    im=bpy.data.images.new("Oyuncu_"+ad,2048,2048,alpha=False)
    im.colorspace_settings.name="Non-Color"
    atlas[:,:,:3]=np.clip(atlas[:,:,:3]/255,0,1)
    im.pixels.foreach_set(atlas.ravel())
    im.filepath_raw=str(dest);im.file_format="PNG";im.save()
    bpy.data.images.remove(im)
