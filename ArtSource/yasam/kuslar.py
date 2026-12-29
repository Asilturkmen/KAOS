"""Blender -b -P ArtSource/yasam/kuslar.py -- <çalışma klasörü>
Kuşlar tek atlaslıdır. Köşe renkleri lineer, R kanat, G baş ağırlığı.
"""
import sys
from pathlib import Path
from math import sin,cos,tau
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from yasam import deri

klasor=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)


def kus(ad,ucan,uzak):
    karga=ad=="Karga"
    boy=1.41 if karga else 1
    tur=ad+("Ucan" if ucan else "Duran")
    isim=tur+("Uzak" if uzak else "")
    P,F,M,C=[],[],[],[]

    def parca(kisim,halkalar,agirlik=None):
        # Dışa doğru bakmaları için her kapalı hacmin yönünü ayrı hesapla.
        off=len(P)
        n=len(halkalar[0])
        f=[]
        for i,halka in enumerate(halkalar):
            for j,v in enumerate(halka):
                P.append(tuple(a*boy for a in v))
                C.append((*agirlik(i,v),0,1) if agirlik else (0,0,0,1))
                if i:
                    a=off+(i-1)*n+j
                    b=off+(i-1)*n+(j+1)%n
                    f.extend([(a,b,b+n),(a,b+n,a+n)])
        son=len(P)-n
        for i in range(1,n-1):
            f.extend([(off,off+i+1,off+i),(son,son+i,son+i+1)])
        a,b,c=np.array(P)[np.asarray(f)].transpose(1,0,2)
        if (a*np.cross(b,c)).sum()<0:
            f=[q[::-1] for q in f]
        F.extend(f)
        M.extend([kisim]*len(f))

    def kesit(kisim,satir,n,agirlik=None,eksen=1):
        # Merkez ve iki yarıçap. Yatay veya dikey kesitler.
        def nokta(s,t):
            x,y,z,r,h=s
            u,v=r*cos(t),h*sin(t)
            return ((x,y+u,z+v),(x+u,y,z+v),(x+u,y+v,z))[eksen]
        parca(kisim,[[nokta(s,tau*j/n) for j in range(n)] for s in satir],agirlik)

    def bas(i,v):
        return 0,1

    def kanat(i,v):
        return max(0,min(1,(abs(v[0])-.042)/(.336-.042))),0

    # Göğüsten boyun tabanına. Uçan kuşun kökü kanat hizasında, duran kuşunki zeminde.
    sy,sz=(.117,.019) if ucan else (.074,.195)
    govde=[(-.107,.005,.016,.014),(-.092,.002,.027,.022),(-.056,-.002,.042,.037),
           (-.022,-.004,.05,.045),(.014,-.003,.054,.052),(.041,.002,.049,.051),
           (.062,.012,.042,.042),(.078,.015,.036,.034),(.096,.019,.026,.027),(.11,.021,.022,.020)]
    if not ucan:
        govde=[(-.109,.101,.017,.013),(-.086,.099,.031,.026),(-.051,.096,.044,.044),
               (-.017,.096,.055,.054),(.014,.102,.055,.061),(.043,.111,.051,.062),
               (.060,.128,.045,.057),(.074,.139,.038,.047),(.086,.143,.029,.035),(.095,.142,.018,.018)]
    rows=[(0,y,z,r,h) for y,z,r,h in govde]
    def boyun(i,v):
        x,y,z=v
        k=(y-.052)/.06 if ucan else (z-.128)/.06
        return 0,max(0,min(1,k))
    kesit("Govde",rows if not uzak else rows[::2],4 if uzak else 9,boyun)
    r=1.035 if karga else .938
    rows=[(0,sy+y*r,sz+z,r*w,r*h*(.93 if karga else 1)) for y,z,w,h in [
        (-.038,-.007,.012,.017),(-.027,-.004,.026,.028),(-.01,0,.032,.033),
        (.009,0,.032,.031),(.024,-.002,.025,.024),(.034,-.003,.013,.013)]]
    kesit("Bas",rows if not uzak else [rows[0],rows[2],rows[-1]],4 if uzak else 8,bas)
    gaga=.081 if karga else .058
    rows=[(0,sy+.021,sz-.007,.015,.012),(0,sy+.048 if karga else sy+.040,sz-.005,.012 if karga else .007,.010),
          (0,sy+gaga,sz-.016,.001,.0015)]
    kesit("Gaga",rows[::2] if uzak else rows,3 if uzak else 6,bas)
    if not uzak:
        for s in (-1,1):
            kesit("Goz",[(s*r*.026,sy+.012,sz+.003,.006,.006),
                          (s*r*.032,sy+.012,sz+.003,.0047,.0047)],6,bas,0)
    h=.0 if ucan else .097
    kesit("Kuyruk",[(0,-.190,h-(.024 if not ucan else .006),.063 if ucan else .035,.004),
                   (0,-.069,h,.029,.013)],4 if uzak else 8)
    for s in (-1,1):
        if ucan:
            # Hafif kamburlu taşıyıcı kanat ve ayrık el telekleri.
            rows=[(.021,-.005,.011,.052,.023),(.064,-.001,.022,.066,.017),
                  (.105,-.003,.033,.070,.014),(.153,.012,.044,.078,.010),
                  (.199,.011,.042,.081,.008),(.253,-.009,.031,.069,.006),
                  (.296,-.040,.020,.037,.004),(.337,-.067,.009,.004,.002)]
            if karga and not uzak:
                rows[5:]=[(.227,.003,.037,.077,.007),(.248,-.003,.031,.065,.005),(.264,-.013,.027,.037,.003)]
            kesit("Kanat",[(s*x,y,z,w,t) for x,y,z,w,t in (rows if not uzak else [rows[0],rows[4],rows[-1]])],
                  4 if uzak else 6,kanat,0)
            if not uzak and karga:
                for j in range(5):
                    x=.221
                    y=.056-.028*j
                    u=[.303,.327,.338,.328,.303][j]
                    v=.057-.037*j
                    kesit("Telek",[(s*x,y,.037,.017,.0035),
                                   (s*(u-.027),v*.93,.016,.014,.003),
                                   (s*u,v,.017,.003,.0015)],3,kanat,0)
        else:
            if not uzak:
                kesit("Kapali",[(s*x,y,z,w,t) for x,y,z,w,t in [
                    (.022,-.163,.093,.004,.003),(.032,-.110,.104,.011,.012),
                    (.041,-.071,.105,.016,.026),(.047,-.035,.106,.018,.039),
                    (.048,.006,.117,.017,.038),(.040,.037,.128,.009,.019)]],8)
            x=s*.019
            rows=[(x,.008,.004,.0035,.003),(x,-.017,.033,.0045,.004),(x,.0,.074,.013,.014)]
            kesit("Ayak",rows[::2] if uzak else rows,3 if uzak else 4,eksen=2)
            if not uzak:
                for i in (-1,0,1):
                    kesit("Ayak",[(x,.004,.004,.003,.003),(x+i*.016,.041-.011*abs(i),.0014,.0012,.0014)],3)

    me=bpy.data.meshes.new(isim)
    me.from_pydata(P,[],F)
    me.update()
    for m in dict.fromkeys(M):
        n=tur+"_"+m
        me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
    for p,m in zip(me.polygons,M):
        p.material_index=me.materials.find(tur+"_"+m)
        p.use_smooth=m not in ("Gaga","Ayak","Telek")
    c=me.color_attributes.new(name="Hareket",type="FLOAT_COLOR",domain="POINT")
    c.data.foreach_set("color",np.asarray(C,dtype=np.float32).ravel())
    me.color_attributes.active_color=c
    o=bpy.data.objects.new(isim,me)
    bpy.context.collection.objects.link(o)
    print(isim,len(F),o.dimensions[:])
    assert len(F)<=(120 if uzak else 700)
    return o


objs=[kus(a,k,u) for a in ("Guvercin","Karga") for k in (False,True) for u in (False,True)]
deri.atlas(objs,klasor/"Kuslar.npz",[1,.38,1,.38,.71,.27,.71,.27],pay=.0027)
m=bpy.data.materials.new("Kuslar")
for o in objs:
    o.data.materials.clear()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.material_index=0
deri.aktar("Kuslar",klasor,objs)
