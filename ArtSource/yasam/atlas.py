"""Python atlas.py çalışma_klasörü Kopek|Kedi|Kuslar. Blender'ın UV'lerine metre uzayında desen işler."""
import sys
from pathlib import Path
import numpy as np
import cv2


def doldur(d,n):
    uv=d["uv"]*n-.5
    pos=d["pos"]
    ix,metin=np.unique(d["mat"],return_inverse=True)
    yer=np.zeros((n,n,3),np.float32)
    tur=np.full((n,n),-1,np.int16)
    for k in range(0,len(uv),256):
        t=uv[k:k+256]
        a=np.maximum(np.ceil(t.min(1)).astype(int),0)
        b=np.minimum(np.floor(t.max(1)).astype(int),n-1)
        w,h=np.maximum(0,b-a+1).T
        alan=w*h
        i=np.repeat(np.arange(len(t)),alan)
        s=np.arange(len(i))-(alan.cumsum()-alan)[i]
        x=a[i,0]+s%w[i]
        y=a[i,1]+s//w[i]
        u,v=t[:,1]-t[:,0],t[:,2]-t[:,0]
        det=u[:,0]*v[:,1]-v[:,0]*u[:,1]
        dx,dy=x-t[i,0,0],y-t[i,0,1]
        with np.errstate(divide='ignore',invalid='ignore'):
            f=(dx*v[i,1]-dy*v[i,0])/det[i]
            g=(dy*u[i,0]-dx*u[i,1])/det[i]
            m=(f>=0)&(g>=0)&(f+g<=1)
        x,y,j=x[m],y[m],i[m]+k
        yer[y,x]=pos[j,0]+(pos[j,1]-pos[j,0])*f[m,None]+(pos[j,2]-pos[j,0])*g[m,None]
        tur[y,x]=metin[j]
    return yer,tur,ix


def s(a,b,u):
    t=np.clip((u-a)/(b-a),0,1)
    return t*t*(3-2*t)


def kar(c,d,f):
    return c+(np.asarray(d,np.float32)-c)*np.asarray(f,np.float32)[...,None]


def ben(x,y,z,a,b,c,i,j,k):
    return np.exp(-(((x-a)/i)**2+((y-b)/j)**2+((z-c)/k)**2))


rng=np.random.default_rng(527)
grid=rng.normal(size=(96,96,96)).astype(np.float32)


def gur(x,y,z):
    a,b,c=[np.floor(p).astype(np.int32) for p in (x,y,z)]
    f,g,h=x-a,y-b,z-c
    out=np.zeros_like(x)
    for i in (0,1):
        for j in (0,1):
            for k in (0,1):
                out+=grid[(a+i)%96,(b+j)%96,(c+k)%96]*(f if i else 1-f)*(g if j else 1-g)*(h if k else 1-h)
    return out


def tuy(p,cat=False):
    # Sırtta omurgaya paralel, yanakta geriye doğru, bacaklarda aşağı yönlü lifler.
    x,y,z=p.T*(2.65 if cat else 1)
    a=gur(x*23,y*13,z*22)
    b=gur(x*54,y*21,z*50)
    kat=s(.52,.31,z)
    u=x+.0016*a+.00054*b
    v=z-y*(.24-.17*s(.6,.82,z))+.0013*b+.0017*a
    w=y-z*.06+.0015*b
    def tel(i,j):
        return (1-kat)*gur(u*i,y*j,v*i)+kat*gur(u*i,w*i,z*j)
    t=tel(178,33)*.55+tel(431,71)+.54*tel(714,98)
    return a,b,t


def kopek(p,m):
    xx,y,z=p.T
    x=abs(xx)
    a,b,t=tuy(p)
    c=np.zeros_like(p)
    h=np.zeros_like(x)
    parlak=np.full_like(x,.19)
    metal=np.zeros_like(x)
    isik=np.zeros_like(x)
    def boya(etiket,renk,par,derin=0):
        k=m==etiket
        c[k]=np.broadcast_to(renk,p.shape)[k]
        parlak[k]=np.broadcast_to(par,x.shape)[k]
        h[k]=np.broadcast_to(derin,x.shape)[k]
    if m in ("KopekKurk","KopekKrem","KopekMaske"):
        tel=t*10+b*4+a*3
        j=.008*a+.004*b+.003*t
        krem=s(.193,.064,z-j*2)
        krem=np.maximum(krem,s(.119,.038,x+j)*s(.35,.433,y+j)*s(.866,.68,z))
        krem=np.maximum(krem,s(.635,.494,z+j)*s(.40,.28,abs(y+.04))*s(.143,.075,x+j))
        krem=np.maximum(krem,ben(x,y,z,.058,.56,.847,.088,.164,.12))
        omurga=s(.663,.84,z+j)*s(.51,.21,y)*s(-.68,-.41,y)*s(1.06,.842,z)
        c=kar(np.array([187,146,101],np.float32),[223,201,163],s(.79,.355,z)*.67)
        c=kar(c,[118,92,72],omurga*.72)
        c=kar(c,[238,223,193],krem)
        yanak=ben(x,y,z,.102,.677,.966,.068,.072,.065)
        c=kar(c,[226,202,163],yanak*.88)
        maske=s(.711,.803,y+j*1.4)*s(1.107,1.016,z)
        maske=np.maximum(maske,ben(x,y,z,.068,.739,1.024,.067,.089,.041)*1.30)
        maske=np.maximum(maske,ben(x,y,z,.044,.808,.926,.105,.172,.080))
        maske=np.maximum(maske,s(-.547,-.374,y+j)*s(-.24,-.37,y)*s(.884,.963,z))
        if m=="KopekMaske":
            maske=.94+.055*a
        if m=="KopekKrem":
            maske=s(.648,.763,y+j)*.89
        c=kar(c,[53,44,40],np.clip(maske,0,1))
        if m=="KopekKurk":
            c=kar(c,[28,24,25],s(.884,.936,y)*s(1.025,.95,z))
            c=kar(c,[16,13,12],s(.034,.019,np.sqrt((x-.067)**2+(y-.744)**2+(z-1.024)**2)))
            c=kar(c,[200,160,112],ben(x,y,z,.075,.731,1.063,.036,.039,.014)*.73)
            # Dudak çizgisi ve bıyık kökleri
            for i in range(4):
                for j in range(3):
                    c=kar(c,[14,13,12],ben(x,y,z,.070,.82+.018*i+.004*(j%2),.921+.011*j,.015,.003,.003)*.94)
            levre=s(.714,.765,y)*s(.937,.915,z+.025*s(.753,.864,y))
            c=kar(c,[22,18,19],levre)
        if m=="KopekKrem":
            c=kar(c,[166,146,127],s(.888,.858,z)*.68)
            ic=s(.046,.038,x)*s(.705,.765,y)*s(.898,.908,z+.007*s(.818,.895,y))
            c=kar(c,[95,36,37],ic)
        c+=tel[:,None]*(.42+.58*s(30,145,c[:,0,None]))
        h=(.00054*t+.00023*b)*(1-.45*s(.63,.79,y))
        parlak=.18+.04*t
    elif m=="KopekBurun":
        k=gur(xx*655,y*655,z*655)
        c=kar(np.array([14,13,15]),[42,39,39],s(.945,.99,z)+k*.13)
        c=kar(c,[4,4,5],ben(x,y,z,.024,.947,.965,.012,.012,.008))
        c=kar(c,[21,18,16],s(.003,.001,x))
        h=k*.00031
        parlak=.66+.04*k
    elif m=="KopekGoz":
        u=(x-.071)*.944-(y-.751)*.33
        v=z-1.024
        r=np.hypot(u,v)
        c=kar(np.array([91,49,21]),[164,99,41],s(.003,-.011,v)+.14*t)
        c=kar(c,[17,12,10],s(.0098,.013,r))
        c=kar(c,[5,4,5],s(.0085,.0064,r))
        c=kar(c,[21,14,12],s(.004,.010,v))
        c=kar(c,[225,234,240],s(.0023,.0007,np.hypot(u+.003,v-.005)))
        parlak[:]=.90
        isik=s(.011,.009,r)*s(.006,.008,r)
    else:
        boya("KopekDis",[220,208,183],.47)
        boya("KopekEt",kar(np.array([90,26,29]),[174,81,83],s(.734,.902,y)),.60,.00021*t)
        boya("KopekTasma",kar(np.array([59,33,22]),[170,111,56],
            s(.0017,.0008,abs(abs((y-.462)*.724+(z-.888)*.69)-.015))),.34,.00034*t)
        boya("KopekMetal",[180,157,108],.67)
        if m=="KopekMetal":
            metal[:]=.88
    return [c],h,parlak,metal,isik

def kedi(p,m):
    xx,y,z=p.T
    x=abs(xx)
    a,b,t=tuy(p,True)
    f=t*9+b*3+a*4
    j=.002*a+.001*b+.0008*t
    h=.00040*t+.00016*b
    parlak=.18+.027*t
    metal=np.zeros_like(x)
    isik=np.zeros_like(x)
    if m=="Goz":
        k=(x-.026)*.96-(y-.245)*.26
        l=z-.291-.13*(x-.024)
        r=np.hypot(k,l)
        c=kar(np.array([100,109,54]),[188,180,93],s(.006,-.008,l)+.15*b)
        c=kar(c,[24,21,12],s(.0087,.012,r))
        c=kar(c,[6,7,8],s(1.1,.81,np.hypot(k/.0039,l/.0086)))
        c=kar(c,[251,247,229],s(.0015,.0005,np.hypot(k+.003,l-.003)))
        parlak[:]=.87
        h[:]=0
        return [c,c,kar(c,[176,128,64],s(.005,.008,r)*s(.011,.008,r)*.48)],h,parlak,metal,isik
    if m=="Burun":
        c=kar(np.array([145,73,65]),[218,131,118],s(.270,.281,z)+t*.062)
        c=kar(c,[49,26,29],s(.002,.0009,np.hypot(x-.0045,z-.276)))
        parlak[:]=.49
        return [c,c,c],h*.33,parlak,metal,isik
    if m=="Biyik":
        return [np.full_like(p,228)]*3,h*0,parlak,metal,isik

    # Enine çizgiler sırttan kaburgaya doğru dallanır, bacak ve kuyrukta halka olur.
    dal=gur(x*15,y*27,z*12)
    dolgu=np.cos(177*y+3.3*np.sin(z*33+y*10)+21*x+.92*a+.36*b+1.57*dal)
    serit=s(-.08,.87,dolgu+.26*dal)*s(.12,.20,z)*s(.156,.093,y)*(.75+.22*dal)
    serit=np.maximum(serit,s(.033,.008,x+j)*s(.206,.248,z)*s(.16,.11,y)*.82)
    bacak=s(.21,.104,z)*s(.045,.1,z)*s(.061,.096,abs(y))
    serit=kar(serit[:,None],s(.24,.91,np.cos(246*z+35*y+42*x+a*.74))[:,None]*.78,bacak)[:,0]
    halka=s(-.173,-.228,y)
    serit=np.maximum(serit,halka*np.maximum(s(-.451,-.48,y),s(-.1,.65,np.cos(y*133-z*19+.5*a))))
    beyaz=s(.059,.025,z+j)+s(.102,.028,abs(y-.153))*s(.064,.022,x+j)*s(.266,.207,z)
    beyaz=np.maximum(beyaz,s(.162,.110,z+j)*s(.144,.090,abs(y))*s(.055,.031,x))
    frak=np.maximum(beyaz,s(.04,.058,z)*s(.101,.159,y+j+.008*dal)*s(.064,.031,x+j))
    if m=="Yuz":
        yanak=s(.65,.93,np.cos(430*z+147*y+.46*a+75*x))*s(.02,.04,x)*s(.305,.286,z)
        m_izi=np.cos(402*x+2*np.cos(120*x)+73*z+.6*a+48*y)
        serit=np.maximum(yanak,s(.33,.85,m_izi)*s(.289,.310,z))
        beyaz=np.maximum(s(.275,.259,z+j),ben(x,y,z,.013,.248,.268,.022,.026,.014))
        frak=np.maximum(beyaz,s(.030,.014,x+.58*(z-.269)+j)*s(.328,.307,z)*s(.208,.229,y))
    if m=="Kulak":
        serit=s(.345,.363,z+j)*.8
        beyaz=frak=np.zeros_like(x)
    out=[]
    for i,(acik,koyu) in enumerate([([226,156,77],[142,62,25]),([34,35,40],[19,19,22]),([157,147,132],[45,42,40])]):
        c=kar(np.array(acik),koyu,np.clip(serit+.075*a+.075*dal,0,1))
        c=kar(c,[239,229,210] if i!=1 else [239,238,230],np.clip(frak if i==1 else beyaz,0,1))
        if m=="Kulak":
            u=x-.035-.015*((z-.302)/.064)
            ic=s(.197,.204,y+.34*u+.011*((z-.302)/.064))*s(.021,.009,abs(u)+.2*(z-.317)+j)
            c=kar(c,[186,114,106],ic*s(.305,.323,z))
        if m=="Yuz":
            r=np.hypot((x-.024)*.88,z-.291-.16*(x-.024))
            c=kar(c,[231,211,172],s(.021,.014,r)*s(.211,.231,y)*(.15 if i==1 else .42))
            c=kar(c,[26,20,20],s(.0137,.010,r)*s(.21,.231,y))
            # Dudak, burun çizgisi ve bıyık kökleri
            agiz=np.maximum(s(.0016,.00045,abs(z-.260+.002*np.sin(x*167)))*s(.023,.016,x),
                             s(.0015,.00045,x)*s(.259,.263,z)*s(.278,.267,z))
            for u in (.010,.015,.020):
                for v in (.265,.269):
                    agiz=np.maximum(agiz,.8*s(.0013,.00042,np.hypot(x-u,z-v-.0008*np.sin(u*520))))
            c=kar(c,[61,36,33],agiz*s(.246,.254,y))
        c+=f[:,None]*(.52+.48*s(60,130,c[:,0,None]))
        out.append(c)
    return out,h,parlak,metal,isik


def kus(p,m):
    tur,bolge=m.split("_")
    karga=tur.startswith("Karga")
    ucan="Ucan" in tur
    xx,y,z=p.T/(1.41 if karga else 1)
    x=abs(xx)
    a=gur(xx*83,y*147,z*104)
    b=gur(xx*340,y*231,z*316)
    c=np.zeros_like(p)
    sy,sz=(.117,.019) if ucan else (.074,.195)
    if bolge=="Govde" or bolge=="Bas":
        boyun=s(.027,.094,y) if ucan else s(.107,.173,z)
        if bolge=="Bas":
            boyun=np.ones_like(x)
        acik=s(.028,-.047,z) if ucan else s(.133,.061,z)
        # Göğüs ve boyundaki döner renkli tüylerin ton geçişi.
        if karga:
            c=kar(np.array([36,41,49]),[18,21,26],boyun)
            c=kar(c,[54,57,70],.46*acik)
            c+=np.sin(y*240+x*280+4*a)[:,None]*2
        else:
            c=kar(np.array([137,144,154]),[206,209,205],acik)
            c=kar(c,[53,63,81],boyun)
            halka=(np.sin(64*(y if ucan else z)+31*x+.32*b)*.5+.5)
            c=kar(c,kar(np.array([112,61,109]),[30,97,90],halka),
                  np.exp(-((boyun-.637)/.239)**2)*.91)
            c=kar(c,[143,148,159],s(.75,.93,boyun)*s(.0,.034,z-sz)*.48)
        if bolge=="Bas":
            c=kar(c,[21,23,26] if karga else [196,130,72],
                s(.0075,.004,np.hypot(y-sy-.012,z-sz-.003)))
        c+=a[:,None]*5+b[:,None]*6
    elif bolge in ("Kanat","Telek","Kapali","Kuyruk"):
        if bolge=="Kuyruk":
            u=x/(.093-y)
            v=-y
            t=72*u
            uc=s(.131,.15,v)
        elif bolge=="Kapali":
            t=405*z+128*y
            v=-y+.2*(z-.11)
            uc=s(.066,.132,v)
        else:
            t=x*193-y*114+1.5*np.sin(y*24)
            v=x-y*.45
            uc=s(.152,.279,v)
        ince=np.cos(t+.29*a)
        d=s(.76,1,ince)
        if karga:
            c=kar(np.array([43,50,68]),[21,23,33],uc)
            c+=((1-uc)*6*np.sin(33*y+41*x)+4*ince-d*10+2*b)[:,None]
        else:
            c=kar(np.array([160,167,181]),[60,67,79],uc)
            if bolge=="Kuyruk":
                c=kar(c,[40,44,51],s(.151,.159,v)*s(.187,.181,v))
            else:
                # Telek deseni ve iki kanat bandı.
                u=v if ucan else 2*v+.018
                c=kar(c,[42,46,54],np.maximum(s(.014,.008,abs(u-.107)),s(.018,.011,abs(u-.155))))
            c+=((8+5*uc)*ince-23*d+4*b+4*a)[:,None]
    elif bolge=="Goz":
        r=np.hypot(y-sy-.012,z-sz-.003)
        c=kar(np.array([6,7,9]),[28,33,39] if karga else [229,126,28],s(.003,.0042,r))
        c=kar(c,[218,226,236],s(.0019,.0005,np.hypot(y-sy-.014,z-sz-.005)))
    elif bolge=="Gaga":
        c=kar(np.array([24,22,24]),[64,61,60],s(-.014,.001,z-sz))
        if not karga:
            c=kar(c,[218,212,201],s(.047,.033,y-sy)*s(-.009,-.003,z-sz))
        c*=1-.68*s(.0016,.0008,abs(z-sz+.007+.13*(y-sy-.029)))[:,None]
    else:
        c=kar(np.array([33,34,37]) if karga else np.array([167,67,70]),[45,44,50],s(.030,.026,z)*.18)
        c+=4*a[:,None]
    return [c],0,0,0,0


def uret(klasor,ad,desen,renkler,n):
    yer,tur,adlar=doldur(np.load(klasor/(ad+".npz")),n)
    renk=[np.zeros((n,n,3),np.uint8) for _ in renkler]
    yuk=np.zeros((n,n),np.float32)
    ms=np.zeros((n,n,4),np.uint8)
    em=np.zeros((n,n),np.uint8)
    for j,m in enumerate(adlar):
        v,u=np.where(tur==j)
        for k in range(0,len(v),180000):
            ix=(v[k:k+180000],u[k:k+180000])
            cs,h,par,metal,isik=desen(yer[ix],m)
            for buf,c in zip(renk,cs):
                buf[ix]=np.clip(c,0,255)
            yuk[ix]=h
            ms[ix[0],ix[1],0]=np.clip(metal*255,0,255)
            ms[ix[0],ix[1],3]=np.clip(par*255,0,255)
            em[ix]=np.clip(isik*255,0,255)
    # En yakın adadan kenar taşırma. UV artan V yönü yukarı, normal haritası +Y.
    bos=(tur<0).astype(np.uint8)
    dist,ind=cv2.distanceTransformWithLabels(bos,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    fill=np.where((dist>0)&(dist<30))
    en=np.where(tur>=0)
    kaynak=tuple(a[ind[fill]-1] for a in en)
    def yaz(dosya,d):
        d[fill]=d[kaynak]
        if d.ndim==3:
            d=d[:,:,[2,1,0,3] if d.shape[2]==4 else [2,1,0]]
        assert cv2.imwrite(str(klasor/(dosya+".png")),d[::-1])
    for k,d in zip(renkler,renk):
        yaz(k,d)
    if ad!="Kuslar":
        nor=np.empty_like(renk[0])
        for ax in (0,1):
            grad=cv2.Sobel(yuk,cv2.CV_32F,1-ax,ax,ksize=3,scale=-119)
            grad[cv2.erode(1-bos,np.ones((3,3),np.uint8))==0]=0
            nor[:,:,ax]=np.clip(127.5+grad*127.5,38,218)
        nor[:,:,2]=np.sqrt(np.maximum(0,127.5**2-np.sum((nor[:,:,:2].astype(np.float32)-127.5)**2,axis=2)))+127.5
        yaz(ad+'Normal',nor)
        yaz(ad+'Parlak',ms)
    if ad=="Kopek":
        yaz(ad+"Isik",em)
    print(ad,n,round(len(en[0])/n**2,3),adlar)


if __name__=="__main__":
    klasor,ad=Path(sys.argv[1]),sys.argv[2]
    if ad=="Kopek":
        uret(klasor,ad,kopek,["KopekRenk"],2048)
    if ad=="Kedi":
        uret(klasor,ad,kedi,["KediSari","KediSiyahBeyaz","KediGri"],2048)
    if ad=="Kuslar":
        uret(klasor,ad,kus,["Kuslar"],1024)
