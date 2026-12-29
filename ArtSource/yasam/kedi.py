"""Kıbrıs sokak kedisi, metre. Blender -b -P ArtSource/yasam/kedi.py -- <çalışma klasörü>"""
from pathlib import Path
import sys
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from yontu import *
from yasam import deri

klasor=Path(sys.argv[sys.argv.index('--')+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
kuyruk=[(0,-.173,.233,.019),(.007,-.230,.226,.017),(.017,-.281,.205,.016),
        (.033,-.328,.184,.015),(.047,-.375,.158,.014),(.054,-.421,.143,.014),
        (.053,-.462,.155,.013),(.047,-.492,.184,.010)]


def govde(p):
    q=mirror(p)
    d=ellipsoid(p,(0,.063,.191),(.068,.126,.077))
    d=smin(d,ellipsoid(p,(0,-.067,.197),(.064,.12,.065)),.042)
    d=smin(d,ellipsoid(p,(0,-.135,.202),(.062,.074,.069)),.028)
    d=smin(d,tube(p,[(0,.111,.199,.066),(0,.155,.239,.050),(0,.183,.273,.047)],3),.021)
    # Dalgalı sırt ve kürek kemiği
    d=smin(d,ellipsoid(q,(.041,.112,.2),(.027,.047,.062)),.02)
    d=smin(d,tube(q,[(.041,.116,.207,.029),(.043,.087,.129,.024),
         (.044,.115,.047,.014),(.044,.122,.018,.014)],3),.016)
    d=smin(d,ellipsoid(q,(.041,-.132,.173),(.035,.055,.076)),.027)
    d=smin(d,tube(q,[(.041,-.133,.18,.046),(.046,-.089,.123,.029),(.045,-.167,.066,.016),
         (.044,-.149,.018,.013)],3,(.78,1,1)),.015)
    for y in (.135,-.136):
        paw=ellipsoid(q,(.044,y,.016),(.020,.029,.016))
        for i in (-.011,0,.011):
            paw=smin(paw,ellipsoid(q,(.044+i,y+.017-abs(i)*.4,.012),(.008,.014,.011)),.003)
        d=smin(d,paw,.008)
    d=smin(d,tube(p,kuyruk,3),.012)
    return d


def kafa(p):
    q=mirror(p)
    h=ellipsoid(p,(0,.194,.285),(.055,.052,.054))
    h=smin(h,ellipsoid(q,(.025,.212,.269),(.032,.034,.028)),.014)
    h=smin(h,ellipsoid(p,(0,.236,.284),(.016,.020,.020)),.01)
    h=smin(h,ellipsoid(q,(.011,.246,.268),(.016,.017,.014)),.006)
    h=smin(h,ellipsoid(p,(0,.239,.254),(.019,.017,.011)),.008)
    h=smin(h,tube(q,[(.011,.235,.307,.007),(.029,.228,.306,.010),(.042,.21,.301,.006)],3),.005)
    h=smax(h,-ellipsoid(q,(.024,.24,.291),(.014,.016,.011)),.004)
    return h


def kulak(p):
    x,y,z=p[...,0],p[...,1],p[...,2]
    k=clamp((z-.302)/.064)
    u=x-.035-.015*k
    w=.026*(1-k**1.29)+.0025
    r=y-.195+.011*k+.34*u-.013*(u/.026)**2
    return smax(smax(abs(u)-w,abs(r)-(.009-.006*k),.005),np.maximum(.297-z,z-.366),.004)


def burun(p):
    q=mirror(p)
    return smin(ellipsoid(q,(.004,.260,.277),(.006,.005,.004)),
                ellipsoid(p,(0,.261,.274),(.004,.004,.004)),.002)


def goz(p):
    q=p.copy()
    q[...,2]-=.16*(q[...,0]-.024)
    q[...,1]+=.27*(q[...,0]-.024)
    return ellipsoid(q,(.024,.235,.291),(.013,.011,.009))


parts=[
    ("Gövde","Post",govde,(-.102,-.53,-.01),(.115,.25,.34),.0038,4250,"deri",False),
    ("Yüz","Yuz",kafa,(-.08,.11,.21),(.08,.291,.365),.0019,1300,"Kafa",False),
    ("Kulak","Kulak",kulak,(.0,.133,.275),(.09,.24,.387),.0014,335,"Kulak",True),
    ("Burun","Burun",burun,(-.018,.25,.261),(.018,.27,.29),.00075,120,"Kafa",False),
    ("Göz","Goz",goz,(.003,.21,.271),(.05,.256,.314),.00085,225,"Kafa",True)]
objs=sculpt(parts,deri.malzemeler(parts),str(klasor/'kedi'),globals())

def biyik():
    pts,faces=[],[]
    for sign in (-1,1):
        for i in (-2,-1,0,1,2):
            bas=len(pts)
            for x,y,z,r in [(.017,.256,.267+i*.002,.00054),(.051,.266,.266+i*.006,.00037)]:
                for a in range(3):
                    t=a*math.tau/3
                    pts.append((sign*x,y+math.cos(t)*r,z+math.sin(t)*r))
            pts.append((sign*(.091-.004*abs(i)),.255+i*.003,.254+i*.011))
            for j in range(3):
                a,b=bas+j,bas+(j+1)%3
                for f in ((a,b,b+3,a+3),(a+3,b+3,bas+6)):
                    faces.append(f if sign>0 else f[::-1])
    me=bpy.data.meshes.new("Biyik")
    me.from_pydata(pts,[],faces)
    me.update()
    me.materials.append(bpy.data.materials.new("Biyik"))
    o=bpy.data.objects.new("Biyik",me)
    bpy.context.collection.objects.link(o)
    o["bag"]="Kafa"
    return o


objs.append(biyik())

B={}
ust={}
def ek(ad,a,b,parent):
    B[ad]=(np.array(a),np.array(b))
    ust[ad]=parent


ek("Kok",(0,0,0),(0,0,.04),None)
ek("Bel",(0,-.133,.201),(0,.0,.207),"Kok")
ek("Gogus",B["Bel"][1],(0,.116,.207),"Bel")
ek("Boyun",B["Gogus"][1],(0,.181,.279),"Gogus")
ek("Kafa",B["Boyun"][1],(0,.251,.279),"Boyun")
for t,k in enumerate(kuyruk[:-1]):
    ek("Kuyruk"+str(t),k[:3],kuyruk[t+1][:3],"Kuyruk"+str(t-1) if t else "Bel")
for yon,sg in (("_r",1),("_l",-1)):
    for n,root,row in (("On","Gogus",[(.116,.207),(.087,.129),(.122,.019),(.160,.019)]),
                       ("Arka","Bel",[(-.133,.192),(-.089,.123),(-.167,.066),(-.149,.019),(-.108,.019)])):
        for a,(y,z),(y1,z1) in zip(["Ust","Alt"]+(["Bilek"] if n=="Arka" else [])+["Pati"],row,row[1:]):
            name=n+a+yon
            ek(name,(sg*.044,y,z),(sg*.044,y1,z1),root)
            root=name
    ek("Kulak"+yon,(sg*.034,.195,.311),(sg*.050,.184,.366),"Kafa")


def agirlik(ad,bag,p):
    if bag=="Kulak":
        return {"Kulak"+("_r" if p[:,0].mean()>0 else "_l"):np.ones(len(p))}
    if bag!="deri":
        return {bag:np.ones(len(p))}
    w={}
    x,y,z=p.T
    for n,(a,b) in B.items():
        if n.startswith(("Kok","Kulak","Kafa")):
            continue
        ab=b-a
        t=np.clip(((p-a)@ab)/(ab@ab),0,1)
        d=np.linalg.norm(p-a-t[:,None]*ab,axis=1)
        if n.endswith(("_l","_r")):
            d+=np.maximum(0,.006-x*(1 if n.endswith("_r") else -1))*4
            d+=smooth(.104,.193,z)*.062
            d+=.117*(smooth(.092,.038,y) if n.startswith("On") else smooth(-.107,-.052,y))
            d+=smooth(.032,.017,abs(x))*.041
            d+=smooth(-.18,-.219,y)*.1
        elif n.startswith("Kuyruk"):
            d+=smooth(-.218,-.167,y)*.043
            d+=smooth(.207,.159,z)*smooth(-.266,-.211,y)*.072
        else:
            d-=.013
            d+=smooth(-.179,-.217,y)*.096
            d+=smooth(.117,.083,z)*.063
        w[n]=d
    d0=np.minimum.reduce(list(w.values()))
    return {n:np.exp(-(d-d0)/.008) for n,d in w.items()}


hedef={"Biyik":(0,0),"Gövde":(1350,350),"Yüz":(329,78),"Kulak":(74,26),"Göz":(55,0),"Burun":(40,0)}
rig=deri.iskelet("Kedi",B,ust)
modeller=deri.modeller("Kedi",rig,objs,agirlik,hedef,(7000,2000,500),{"Gövde":(4,2,1)})
deri.atlas(modeller,klasor/"Kedi.npz",[1,.42,.23],{"Biyik":2.1,"Goz":1.85,"Burun":1.8,"Yuz":1.44,"Kulak":1.2})
for o in modeller:
    o.data.materials.clear()
    if not bpy.data.materials.get("Kedi"):
        bpy.data.materials.new("Kedi")
    o.data.materials.append(bpy.data.materials["Kedi"])
    for p in o.data.polygons:
        p.material_index=0


# Tek take, 30 fps. Her aralığın ilk ve son pozu aynı.
KLIP=[("Yuru",0,24),("Kos",25,39),("Otur",40,130),("Yalan",131,203),
      ("Uzan",204,294),("Bakin",295,415)]


def eklem(a,b,l1,l2,sign):
    d=b-a
    t=min(l1+l2-.0001,max(abs(l1-l2)+.0001,d.length))
    n=d.normalized()
    ort=(t*t+l1*l1-l2*l2)/(2*t)
    return a+ort*n+Vector((0,-n.z,n.y))*(sign*math.sqrt(max(0,l1*l1-ort*ort)))


def poz(ad,t):
    from math import sin,cos,pi
    A=math.tau*t
    kos=ad=="Kos"
    adim=kos or ad=="Yuru"
    yala=ad=="Yalan"
    otur=ad=="Otur" or yala
    yat=ad=="Uzan"
    bak=ad=="Bakin"
    dinlen=otur or yat
    # Dönüşümler bağ pozundan dünya uzayına. Kalça ve omuz bağımsız salınır.
    M={"Kok":Matrix.Identity(4)}
    def don(n,a,r):
        M[n]=Matrix.Translation(a)@r.to_4x4()@Matrix.Translation(-Vector(B[n][0]))
    def uydur(n,a,b):
        d=Vector(B[n][1]-B[n][0])
        don(n,a,d.rotation_difference(b-a).to_matrix())
    def R(f,k="X"):
        return Matrix.Rotation(f,3,k)
    def yer(n):
        return M[ust[n]]@Vector(B[n][0])
    pelvis=Vector((0,-.133,.201))
    aci=.0
    if otur:
        pelvis=Vector((0,-.098,.088))
        aci=.49
    elif yat:
        pelvis=Vector((0,-.13,.091))
        aci=-.011
    elif adim:
        pelvis.z+=.016*sin(A) if kos else .004*cos(2*A)
        aci=(-.115*sin(A+.33) if kos else -.019*cos(2*A))
    else:
        pelvis.z+=.0016*sin(A)
    don("Bel",pelvis,R(aci))
    u=aci+.018*sin(A) if not adim else aci
    don("Gogus",yer("Gogus"),R(u))
    k=-.22-.55*(.5+.5*sin(A*3)) if yala else .04*sin(A) if not adim else (-.14 if kos else -.054)
    yaw=.71*sin(A)*(.7+.3*cos(3*A)) if bak else -.3 if yala else .18*sin(A) if dinlen else .02*sin(A)
    don("Boyun",yer("Boyun"),R(yaw*.37,"Z")@R(k))
    pitch=(-.78-.29*sin(A*3+.4) if yala else .10*sin(A*2) if bak else -.13 if yat else -.02+.043*cos(A))
    don("Kafa",yer("Kafa"),R(yaw,"Z")@R(pitch)@R(.11*sin(2*A),"Y"))
    for yon,sg in (("_r",1),("_l",-1)):
        n="Kulak"+yon
        don(n,yer(n),M["Kafa"].to_3x3()@R(sg*(.09+.27*max(0,sin(A+sg))**12),"Z"))
        for f in ("On","Arka"):
            on=f=="On"
            ustad,altad,pati,bilek=[f+q+yon for q in ("Ust","Alt","Pati","Bilek")]
            omuz=yer(ustad)
            p=Vector(B[pati][0])
            p.z-=.0005
            bas=0
            if adim:
                # Destek boyunca doğrusal zemin hızı, dönüşte yükselip yumuşak iniş.
                faz=(t+(0 if sg>0 else (.14 if kos else .5))+(0 if on else (.48 if kos else .66)))%1
                sure=.375 if kos else .62
                yol=.189 if kos else .129
                if faz<sure:
                    p.y+=yol*(.5-faz/sure)
                else:
                    e=(faz-sure)/(1-sure)
                    p.y-=yol*.5*cos(pi*e)
                    p.z+=(.071 if kos else .041)*sin(pi*e)**1.4
                    bas=-.58*sin(math.tau*e)*sin(math.pi*e)
            elif otur:
                p.y=.124 if on else -.034
                if yala and on and sg>0:
                    p=Vector((.039,.236,.157-.007*sin(A*3)))
                    bas=1.12
            elif yat:
                p.y=.201 if on else -.047
                if on:
                    p.z+=.0045
                else:
                    p.x*=1.38
                    p.z+=.007
            l1,l2=[float(np.linalg.norm(B[i][1]-B[i][0])) for i in (ustad,altad)]
            if on:
                b=p
            else:
                e=(-1.45 if dinlen else -.37 + (.31*sin(A+.4) if adim else 0))
                b=p+Vector((0,math.sin(e),math.cos(e)))*.0503
                if dinlen:
                    b.x*=1.35
                uydur(bilek,b,p)
            diz=eklem(omuz,b,l1,l2,-1 if on else 1)
            if on and yat:
                diz.z=.045
                diz.y=.070
            if not on and dinlen:
                diz.x+=.026*sg
            uydur(ustad,omuz,diz)
            uydur(altad,diz,b)
            don(pati,p,R(bas))
    tail=yer("Kuyruk0")
    for i in range(len(kuyruk)-1):
        n="Kuyruk"+str(i)
        if dinlen:
            v=Vector((sin(.48+i*.44+.14*sin(A+i*.37)),-cos(.48+i*.44+.14*sin(A+i*.37)),0))
            v.z=max(-1.8,min(.4,(.021-tail.z)*30))+.04*sin(A+i*.7)
        elif kos:
            v=Vector((.17*sin(A-i*.5),-1,-.21+.3*sin(A-i*.49)))
        else:
            v=Vector((.19+.35*sin(A-.37*i),-.84+.13*i,.5+.64*sin(.5*i)-.26*(i==6)))
        tip=tail+v.normalized()*float(np.linalg.norm(B[n][1]-B[n][0]))
        uydur(n,tail,tip)
        tail=tip
    return M


def klip(rig):
    sc=bpy.context.scene
    sc.render.fps=30
    sc.frame_start=0
    sc.frame_end=KLIP[-1][2]
    don=Matrix.Rotation(math.pi,4,'Z')
    ters=don.inverted()
    once={}
    for ad,ilk,son in KLIP:
        sc.timeline_markers.new(ad,frame=ilk)
        for i in range(ilk,son+1):
            co=poz(ad,(i-ilk)/(son-ilk))
            hareket={a:don@m@ters for a,m in co.items()}
            for pb in rig.pose.bones:
                n=pb.name
                if n=="Kok":
                    continue
                b=pb.bone.matrix_local
                local=b.inverted()@hareket[ust[n]].inverted()@hareket[n]@b
                q=local.to_quaternion()
                if n in once and q.dot(once[n])<0:
                    q.negate()
                once[n]=q
                pb.rotation_mode='QUATERNION'
                pb.rotation_quaternion=q
                pb.location=local.translation
                pb.keyframe_insert(data_path='location',frame=i)
                pb.keyframe_insert(data_path='rotation_quaternion',frame=i)
        print(ad,ilk,son)
    rig.animation_data.action.name="KediKlipleri"
    sc.frame_set(0)


deri.aktar("Kedi",klasor,modeller,rig,klip)
