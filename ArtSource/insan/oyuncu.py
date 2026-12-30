"""KAOS oynanabilir karakterleri. Kaynak Insanlar'daki MIT Rocketbox rigleri.
blender -b --factory-startup -P ArtSource/insan/oyuncu.py -- Riza [Deniz Baran Halil]
Modeli sahnede bırakmak veya metrikleri almak için main yerine uret() çağrılabilir.
"""
import sys, bpy, bmesh, math, random
from pathlib import Path
from math import cos,sin,pi,exp,sqrt
from mathutils import Vector,Matrix,Quaternion
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from oyuncu_doku import bake,region,palette
K=D.parents[1]/"Assets/KAOS/Features/Insanlar"
MODELS=K/"Models"/"Oyuncular"
TEXTURES=K/"Textures"/"Oyuncular"
BASE={"Riza":"Business_Male_06","Deniz":"Female_Adult_11","Baran":"Male_Adult_04","Halil":"Business_Male_04"}
X,Y,Z=map(Vector,[(1,0,0),(0,1,0),(0,0,1)])
tau=pi*2

def mix(a,b,t):
    t=min(1,max(0,t))
    return {a:1-t,b:t}

def weights(p):
    x,y,z=p
    if z>1.48+dz:
        return mix("spine_03","neck_01",(z-dz-1.48)/.10)
    for a,b in (("spine_02","spine_03"),("spine_01","spine_02"),("pelvis","spine_01")):
        if z>J[a].z:return mix(a,b,(z-J[a].z)/(J[b].z-J[a].z))
    return "pelvis"

def put(p,w):
    p=Vector(p)
    if callable(w):w=w(p)
    if isinstance(w,str):w={w:1.}
    w=sorted(((k,a) for k,a in w.items() if a>.001),key=lambda v:-v[1])[:4]
    assert w and all(k in J for k,a in w), (p,w)
    sm=sum(a for k,a in w)
    WS.append({k:a/sm for k,a in w})
    P.append(p)
    return len(P)-1

def uv(k,u,v):
    if k=="face":return (u*.5,v*.5)
    if k=="hands":return (.75+.25*u,.25*v)
    x,y,w,h=UV[k]
    return ((x+u*w)/2048,(y+v*h)/2048)

def face(idx,k,q):
    F.append(tuple(idx)); U.extend(uv(k,u,v) for u,v in q)

def disk(r,k,sgn,offset=Vector((0,0,0))):
    c=sum((P[i] for i in r),Vector())/len(r)
    w={}
    for i in r:
        for b,a in WS[i].items():w[b]=w.get(b,0)+a
    mid=put(c+offset,w)
    # Kapakların normalleri dış yüzeye karışmasın. Kenar ağırlıkları birebir aynı.
    q=[put(P[i],WS[i]) for i in r[::sgn]]
    for j,i in enumerate(q):
        a,b=tau*j/len(r),tau*(j+1)/len(r)
        face([mid,i,q[(j+1)%len(q)]],k,[(.5,.5),(.5+.4*cos(a),.5+.4*sin(a)),(.5+.4*cos(b),.5+.4*sin(b))])

def skin(rows,k,cap=True,cuts=(),seg=None,cutcol='chocolate',record=None,skip=None,start=None,end=None):
    # Radyal yüzey şeritleri. Ön ve arka kesitler aynı eklem halkasını paylaşır.
    last=None
    for i,(ps,w,t) in enumerate(rows):
        r=start if i==0 and start is not None else end if i==len(rows)-1 and end is not None else [put(p,w) for p in ps]
        if record is not None:record.append(r)
        n=len(r)
        if last is not None:
            for j in range(n):
                if skip and skip(i-1,j):continue
                b=(j+1)%n
                m=k if not seg else seg(i-1,j,n)
                face((last[j],last[b],r[b],r[j]),m,[(j/n,v),((j+1)/n,v),((j+1)/n,t),(j/n,t)])
        elif cap and not start:disk(r,k if k not in ('pants','torso','arm') else cutcol,-1)
        if i in cuts:
            disk(r,cutcol,-1);disk(r,cutcol,1)
        last,v=r,t
    if cap and not end:disk(r,k if k not in ('pants','torso','arm') else cutcol,1)
    return r

def loop(c,u,v,n,warp=None):
    c,u,v=Vector(c),Vector(u),Vector(v)
    return [c+(u*sin(t)+v*(-cos(t)))*(warp(t) if warp else 1.) for t in (tau*j/n for j in range(n))]

def tube(path,r,k,w,n=7,cap=True,flat=1.,guide=None):
    line=list(map(Vector,path));rows=[]
    prev=Vector(guide) if guide else None
    for i,p in enumerate(line):
        a=(line[min(i+1,len(line)-1)]-line[max(i-1,0)]).normalized()
        if prev is None:prev=X if abs(a.x)<.9 else Y
        v=a.cross(prev).normalized();u=v.cross(a).normalized();prev=u
        rad=r[i] if isinstance(r,(tuple,list)) else r
        rows.append((loop(p,u*rad,v*(rad*flat),n),w,i/(len(line)-1)))
    skin(rows,k,cap)

def oval(c,r,k,w,n=10,l=6,rot=None):
    c=Vector(c);A=(rot or Matrix.Identity(3))@Matrix.Diagonal(Vector(r))
    rows=[]
    for i in range(l+1):
        a=pi*(i/l-.5)*.97
        rows.append((loop(c+A@Z*sin(a),A@X*cos(a),A@Y*cos(a),n),w,i/l))
    skin(rows,k)

def box(p,d,k,w,rot=None,edge=.12):
    c=Vector(p);A=rot or Matrix.Identity(3)
    a,b,h=[x*.5 for x in d];e=min(a,b,h)*edge
    rows=[]
    for t in (0,.12,.88,1):
        f=1 if t in (0,1) else 0
        x,y=a-e*f,b-e*f
        outline=((-x+e,-y),(x-e,-y),(x,-y+e),(x,y-e),(x-e,y),(-x+e,y),(-x,y-e),(-x,-y+e))
        rows.append(([c+A@Vector((i,j,h*(2*t-1))) for i,j in outline],w,t))
    skin(rows,k)

def patch(points,k,w):
    for s in (1,-1):
        l=[put(p,w) for p in points[::s]]
        for j in range(1,len(l)-1):face((l[0],l[j],l[j+1]),k,[(.1,.1),(.9,.2),(.65,.9)])

def torso_params(z):
    for a,b in zip(CHEST,CHEST[1:]):
        if z<=b[0]:
            t=max(0,(z-a[0])/(b[0]-a[0]))
            return [i*(1-t)+j*t for i,j in zip(a[1:],b[1:])]
    return CHEST[-1][1:]

def front(x,z,d=0):
    a,b,y=torso_params(z)
    return Vector((x,y-b*sqrt(max(0,1-(x/a)**2))-d,z))

def torso():
    global CHEST
    if AD=='Riza':
        CHEST=[(1.052,.177,.127,.009),(1.059,.181,.131,.008),(1.078,.19,.134,.005),(1.095,.196,.141,.004),(1.13,.19,.143,.003),(1.155,.185,.14,.002),(1.192,.192,.14,.005),(1.267,.211,.148,.013),(1.321,.223,.151,.013),(1.38,.233,.143,.015),(1.434,.236,.121,.021),(1.473,.203,.103,.023),(1.497,.168,.091,.02),(1.515,.102,.079,.015),(1.519,.07,.06,.013)]
    else:CHEST=other_chest()
    rows=[];n=40
    for i,(z,a,b,y) in enumerate(CHEST):
        v=(z-CHEST[0][0])/(CHEST[-1][0]-CHEST[0][0])
        def folds(t):
            return 1+(.009+.017*(1-v))*(sin(11*t+v*4)+.6*cos(19*t-4*v))*(.35+.65*abs(sin(t)))
        pts=loop((0,y,z),X*a,Y*b,n,folds)
        for j,p in enumerate(pts):
            t=tau*j/n
            p.z+=.005*sin(4*t+3*v)*(1-v)
            if AD=="Riza" and min(t,tau-t)<.46 and z>1.376:
                # Yakanın içine doğru yuvarlanan göğüs yüzeyi.
                p.y-=.009*exp(-((abs(p.x)-.041)/.029)**2-((z-1.434)/.068)**2)
                p.y+=.011*exp(-(p.x/.021)**2-((z-1.501)/.034)**2)
        rows.append((pts,weights,v))
    # Omuz açıklığının yirmi köşesi, kolun ilk halkasıyla aynı köşelerdir.
    global OMUZ
    grid=[];OMUZ={}
    lo={"Riza":8,"Deniz":8,"Baran":8,"Halil":7}[AD]
    def hole(i,j):return lo<=i<lo+4 and (7<=j<13 or 27<=j<33)
    skin(rows,'torso',True,cutcol='main',record=grid,skip=hole)
    for s,u in ((1,10),(-1,30)):
        seq=[(0,j) for j in range(4)]+[(i,3) for i in range(1,5)]
        seq+=[(4,j) for j in range(2,-4,-1)]+[(i,-3) for i in range(3,-1,-1)]+[(0,-2),(0,-1)]
        ring=[grid[lo+i][u+j] for i,j in seq]
        OMUZ[s]=ring
        for ix in ring:
            p=P[ix];f=min(1,max(0,(p.z-J['upperarm_l'].z+.11)/.195))
            WS[ix]=mix('spine_03','clavicle_l' if s>0 else 'clavicle_r',.15+.58*f)
    # Boyun ile gövdeyi örtüştüren iç parça, omuzlar açıldığında da gömleği kapalı tutar.
    rows=[]
    for z,rx,ry,y in [(1.415,.065,.07,.015),(1.467,.076,.076,.014),(1.514,.068,.067,.01),(1.539,.065,.065,.006),(1.566,.06,.057,.002),(1.60,.056,.049,.002)]:
        t=z+dz
        neck_scale={"Deniz":.85,"Baran":.87,"Halil":.905}.get(AD,1.)
        rows.append((loop((0,y+dy,t),X*rx*hs*neck_scale,Y*ry*hs*neck_scale,18),mix("spine_03","neck_01",(z-1.462)/.07),.5))
    skin(rows,'skin',cuts=(2,))
    if AD=='Riza':bowling()
    else:other_top()

def trim(z,a,b,y,k,w=weights,h=.009,n=32):
    skin([(loop((0,y,z+t*h),X*(a+q),Y*(b+q),n),w,t) for t,q in [(0,0),(.14,.0015),(.86,.0015),(1,0)]],k,False)

def bowling():
    # Sivri, biyeli kamp yaka, açık göğüs, kehribar gözlük, düğmeli pat.
    for s in (-1,1):
        neckbone=[front(s*x,z,.003) for x,z in ((.008,1.47),(.018,1.464),(.032,1.467),(.051,1.476))]
        tube(neckbone,[.0005,.002,.002,.0005],"skin",weights,7)
        p=[front(x*s,z,.011) for x,z in ((.012,1.389),(.025,1.459),(.067,1.506),(.122,1.459),(.09,1.379),(.047,1.423))]
        p[0].x=0;p[0].y-=.011;p[4].y-=.016;p[5].y-=.012;p[1].y-=.012;p[2].z+=.022;p[2].y-=.012
        patch(p[:3]+[p[5]],'edge',weights);patch([p[5],p[2],p[3],p[4]],'edge',weights)
        tube([p[3],p[4],p[5],p[0]],.0028,'gold',weights,5)
        neck=[(.067*s,-.058,1.511),(.084*s,.012,1.51),(.072*s,.067,1.51),(.04*s,.088,1.51),(0,.095,1.51)]
        tube(neck,.023,'main',weights,8,True,.34,Z)
        line=[front(s*.012,z,.005) for z in (1.056,1.097,1.13,1.16,1.19,1.26,1.32,1.36,1.389)]
        tube(line,.0019,'deep',weights,5)
    for z in (1.089,1.145,1.205,1.27,1.336,1.385):
        oval(front(.001,z,.007),(.005,.0022,.005),'ivory',weights,8,3)
    pocket=[front(x,z,.012) for x,z in ((.052,1.351),(.087,1.351),(.126,1.351),(.121,1.27),(.088,1.252),(.052,1.27))]
    patch(pocket,'main',weights)
    tube(pocket[:3],.003,'edge',weights,6)
    tube(pocket[2:]+[pocket[0]],.0012,'thread',weights,4)
    # Gözlük sapından yakaya asılır.
    path=[front(x,z,.021) for x,z in [(-.04,1.417),(-.018,1.424),(-.011,1.411),(-.022,1.32),(-.035,1.274)]]
    tube(path,.003,'gold',weights,6)
    for s in (-1,1):
        c=front(-.046+s*.008,1.32+s*.032,.027)
        R=Matrix.Rotation(.24,3,'Y')@Matrix.Rotation(-.12,3,'Z')
        rim=[c+R@Vector((.021*sin(t)*(1-.13*cos(t)),-.004,.029*cos(t))) for t in (tau*i/16 for i in range(17))]
        tube(rim,.0025,'gold',weights,5,False)
        oval(c,(.021,.005,.029),'amber',weights,14,5,R)
        tube([rim[0],rim[0]+X*.01+Z*.004],.0027,'dark',weights,6)
    tube([front(-.042,1.33,.032),front(-.046,1.31,.032)],.0025,'gold',weights,6)
    trim(1.052,.18,.130,.009,'main',h=.008)


def aktar(ob):
    # Parmakların ve kapakların orijinal ağırlıkları ve UV'leri korunur.
    me=ob.data
    me.calc_loop_triangles()
    src=me.uv_layers[0].data
    ids={}
    for tri in me.loop_triangles:
        head=tri.material_index==1
        if not head and (tri.material_index!=0 or any(abs(me.vertices[i].co.x)<abs(J['hand_r'].x)-.037 or me.vertices[i].co.z<1.21 for i in tri.vertices)):
            continue
        if not head:
            vmean=sum(src[j].uv.y for j in tri.loops)/3
            if vmean<.7 if AD=="Deniz" else vmean>.156:continue
        for i in tri.vertices:
            if i in ids:continue
            v=me.vertices[i];p=v.co.copy()
            ws={ob.vertex_groups[g.group].name:g.weight for g in v.groups}
            if head:
                x,y,z=p.x,p.y-dy,p.z-dz
                frontness=min(1,max(0,-(y+.028)/.073))
                jaw=exp(-((z-1.603)/.047)**2)
                cheek=exp(-((z-1.65)/.022)**2)
                nose=exp(-((z-1.653)/.022)**2-(x/.015)**2)
                a,b,c,d={"Riza":(.125,.053,.003,.006),"Deniz":(-.068,.094,-.003,.002),
                         "Baran":(.095,.031,-.002,.005),"Halil":(.082,-.032,.006,.003)}[AD]
                p.x*=1+frontness*(jaw*a+cheek*b)
                p.y-=frontness*(c*nose+d*jaw*exp(-(x/.04)**2))
                p.z-=frontness*jaw*d*.65
                if AD=="Baran":
                    # Eski afronun altında yeni kıvırcık siluet için pay bırak.
                    f=min(1,max(0,(z-1.69)/.048))
                    p.x*=1-.16*f
                    p.y=(p.y+.018)*(1-.13*f)-.018
                    p.z-=.025*f*min(1,max(0,(z-1.73)/.09))
                    if z<1.537:
                        m=min(1,(1.537-z)/.023)
                        p.x*=1-.12*m
                        p.y*=1-.15*m
            ids[i]=put(p,ws)
        face([ids[i] for i in tri.vertices],"face" if head else "hands",[src[j].uv for j in tri.loops])

def arms(s,q):
    upper,lower,hand,clav=[a+q for a in ("upperarm","lowerarm","hand","clavicle")]
    a,b,c=[J[k] for k in (upper,lower,hand)]
    def at(t):return a.lerp(b,t) if t<=1 else b.lerp(c,t-1)
    def weight(t):
        if t<.39:return mix(clav,upper,(t+.015)/.38)
        if t>1.8:return mix(lower,hand,(t-1.84)/.22)
        return mix(upper,lower,(t-.81)/.38)
    def section(t,r,h,fold=0,n=16):
        ps=loop(at(t),Y*(s*r*hs),Z*(h*hs),n,lambda u:1+fold*cos(7*u+2*t))
        return ps,weight(t),max(0,t/2)
    sleeve=[(-.28,.073,.049),(-.14,.092,.064),(0,.094,.077),(.18,.09,.082),(.38,.085,.08),(.53,.08,.074)]
    if AD=='Riza':
        sleeve.extend([(.6,.082,.078),(.624,.084,.079),(.69,.082,.076),(.712,.083,.078)])
        start=.54
    elif AD=='Halil':
        sleeve.extend([(.77,.077,.074),(.92,.08,.077),(1,.075,.072),(1.12,.075,.073),
                       (1.15,.082,.076),(1.23,.081,.079),(1.27,.078,.074)])
        start=1.12
    else:
        sleeve.extend([(.73,.073,.073),(.89,.071,.067),(1,.069,.067),(1.1,.073,.071),
                       (1.27,.07,.071),(1.55,.066,.063),(1.72,.06,.055),(1.82,.064,.062),
                       (1.87,.055,.052),(1.88,.042,.038),(2,.041,.036),(2.01,.038,.034)])
        if AD=="Baran":sleeve=[(t,r*.86,h*.87) for t,r,h in sleeve]
        start=1.85
    def mat(i,j,n):
        if AD=="Riza":return 'edge' if i==7 else 'deep' if i in (6,8) else 'arm'
        if AD=="Halil" and i>=10:return 'denim' if i<12 else 'edge'
        if i>=15:return 'deep'
        return 'arm'
    rows=[([],None,0)]
    # Omuzdaki dönüşü birkaç halkaya dağıt. Koltuk altı daha kısa, üst yay daha uzun.
    for frac in (.22,.50,.77,1.):
        pts=[]
        for j,ix in enumerate(OMUZ[s]):
            theta=tau*j/20
            target=at(.34)+Y*(s*hs*.084*sin(theta))-Z*(hs*.079*cos(theta))
            if AD=="Baran":target=at(.34)+(target-at(.34))*.87
            p=P[ix].lerp(target,frac)
            p.z+=.012*sin(pi*frac)*max(0,-cos(theta))
            p.y+=s*.005*sin(pi*frac)*sin(theta)
            pts.append(p)
        rows.append((pts,mix(clav,upper,frac**1.55),frac*.17))
    rows.extend(section(*row,.027,20) for row in sleeve[5:])
    skin(rows,"arm",cuts=[2]+[i for i,(t,*_) in enumerate(sleeve) if t==1],
         seg=mat,cutcol="sleeve",start=OMUZ[s])
    flesh=[(start,.037,.029) if AD=='Baran' else (start,.052,.047)]+[(t,r,h) for t,r,h in [(.72,.057,.056),(.88,.054,.051),(1,.051,.047),
           (1.14,.056,.054),(1.26,.058,.055),(1.42,.052,.047),(1.64,.043,.038),(1.86,.034,.029),
           (2,.034,.024),(2.08,.035,.024)] if t>start+.01]
    skin([section(*row) for row in flesh],"skin",cuts=[i for i,(t,*_) in enumerate(flesh) if t==1])
    if AD=="Baran":skin([section(t,.043,.034) for t in [1.92,1.974,2.04,2.10]],"deep",False,seg=lambda i,j,n:"edge" if i==1 else "deep")
    if AD=="Deniz":glove(s,q,hand)

def lower_body():
    # İki bacak aynı ağ çizgisinde birleşir. Ön / arka bel aynı 24 köşeyi kullanır.
    rows=[];grid=[]
    for z,a,b,y in [(.87,.183,.127,.012),(.895,.185,.136,.012),(.951,.18,.136,.012),
                    (.993,.174,.129,.012),(1.064,.167,.12,.012),(1.083,.159,.112,.01)]:
        if AD=="Deniz":a*=.94;b*=.83;y+=.02
        if AD=="Baran":a*=.89;b*=.85
        pts=loop((0,y,z),X*a,Y*b,24)
        rows.append((pts,weights,z-.06))
    skin(rows,"pants",False,record=grid)
    disk(grid[-1],"trouser",1)
    rim=grid[0]
    seam=[put(P[rim[12]].lerp(P[rim[0]],i/8)-Z*(.065*sin(pi*i/8)),"pelvis") for i in range(1,8)]
    if AD=="Riza":belt()
    for s,q in [(-1,"_r"),(1,"_l")]:
        thigh,calf,foot=[a+q for a in ("thigh","calf","foot")]
        a,b,c=[J[k] for k in (thigh,calf,foot)]
        def leg(z):
            if z>b.z:return a.lerp(b,max(0,(a.z-z)/(a.z-b.z)))
            return b.lerp(c,(b.z-z)/(b.z-c.z))
        def weight(z):
            if z>.72:return mix("pelvis",thigh,(.979-z)/.198)
            if z<.20:return mix(foot,calf,(z-.066)/.114)
            return mix(calf,thigh,(z-b.z+.076)/.152)
        profile=[(.081,.068,.077),(.093,.068,.078),(.112,.067,.076),(.142,.071,.079),(.172,.064,.065),
                 (.27,.067,.072),(.375,.072,.079),(.432,.071,.069),(.471,.078,.073),(b.z,.074,.076),
                 (.54,.076,.076),(.58,.077,.083),(.638,.082,.09),(.747,.091,.104),(.785,.094,.11),(.822,.096,.12),(.87,.097,.126)]
        rows=[]
        for z,rx,ry in profile:
            p=leg(z);p.z=z
            p.y+=.013*exp(-((z-.36)/.074)**2)+.011*exp(-((z-.875)/.08)**2)
            if AD=="Deniz":rx*=1.04;ry*=.97
            if AD=="Baran":rx*=.81;ry*=.83
            def pleat(t):
                fold=exp(-(min(t,tau-t)/.109)**2)+.4*exp(-((t-pi)/.128)**2)
                return 1+.021*sin(7*t+z*14)+(.056*fold if AD=="Riza" else .025*sin(9*t-z*9))
            ring=loop(p,X*rx,Y*ry,20,pleat)
            # Kaynak daireyi dış tarafta 12, ağ tarafında 8 kenara dağıt.
            top=[rim[(i*s)%24] for i in range(13)]+seam
            if s<0:top=top[::-1]
            shift=1 if s>0 else 0
            top=top[shift:]+top[:shift]
            if z>.78:
                for j,r in enumerate(ring):
                    t=min(1,(z-.78)/.09)
                    ring[j]=r.lerp(P[top[j]],t)
                    ring[j].z=z+(P[top[j]].z-.87)*t
            rows.append((ring,weight(z),(z-.08)/.91))
        skin(rows,"pants",cuts=(9,15),cutcol="trouser",end=top)
        if AD!="Riza":leg_extra(s,q,leg,weight)
        shoes(s,q)
        arms(s,q)

def belt():
    trim(.995,.177,.133,.012,"chocolate",h=.061)
    for sign in [-1,1]:
        braid=[(.179*sin(t),.012-.135*cos(t),1.026+.017*sign*cos(t*32)) for t in (tau*j/128 for j in range(129))]
        tube(braid,.006,"leather" if sign>0 else "thread",weights,4,False)
    box((0,-.129,1.024),(.083,.015,.057),"gold",weights)
    box((0,-.139,1.024),(.065,.007,.04),"leather",weights)
    box((.017,-.144,1.025),(.044,.005,.008),"gold",weights)
    for t in (.52,1.65,2.6,-.52,-1.65,-2.6):
        box((.181*sin(t),.012-.136*cos(t),1.025),(.022,.015,.075),"trouser",weights,Matrix.Rotation(t,3,"Z"))

def shoes(s,q):
    foot="foot"+q;ball="ball"+q
    pivot=J[foot].copy();pivot.z=0
    rot=Matrix.Rotation(.21*s,3,'Z')
    def at(p):return pivot+rot@Vector(p)*hs
    def weight(p):
        return mix(foot,ball,(-((rot.transposed()@(p-pivot)).y)/hs-.10)/.084)
    def shoe_loop(z,a,b,y):
        return [at((a*sin(t)*(1+.124*cos(t)),y-b*cos(t),z)) for t in (tau*i/20 for i in range(20))]
    rows=[(.004,.056,.145,-.064),(.01,.061,.151,-.064),(.025,.063,.152,-.064),
          (.031,.064,.153,-.064),(.037,.062,.15,-.064),(.05,.061,.148,-.064),
          (.062,.058,.14,-.06),(.072,.056,.117,-.042),(.1,.052,.082,-.009),(.127,.047,.052,.005)]
    if AD=="Halil":rows.append((.182,.054,.057,.004))
    def mat(i,j,n):
        if i<2:return "sole"
        if i==2:return "thread" if AD=="Riza" else "ivory"
        if i==3:return "leather" if AD in ('Riza','Halil') else 'deep'
        return "shoe"
    skin([(shoe_loop(*p),weight,.5) for p in rows],"shoe",seg=mat)
    if AD=="Riza":
        tube([at((.054*sin(t),-.08-.121*cos(t),.073-.01*cos(t))) for t in (i*pi/18 for i in range(-9,10))],.0028,"light",weight,5)
        tube([at((x,-.095,.098-.035*(x/.06)**2)) for x in (-.059,-.04,-.02,0,.02,.04,.059)],.012,"leather",weight,6,True,.44,Y)
        box(at((0,-.096,.105)),(.046,.018,.006),"gold",weight,rot)
    else:
        for i in range(4):
            y=-.119+.017*i;z=.085+.009*i
            tube([at((x,y,z-.022*(x/.044)**2)) for x in (-.044,-.025,0,.025,.044)],.003,"edge" if AD!="Halil" else "gold",weight,5)
        tube([at((s*.063,y,z)) for y,z in ((-.101,.047),(-.055,.068),(-.023,.056),(.015,.079))],.005,"edge",weight,5)

def biyik(renk):
    rng=random.Random(41)
    for s in (-1,1):
        def lip(t):
            return Vector((s*(t*.046-.001),-.142+.037*t**1.54,1.619+.003*sin(4*t)-.016*t*t))
        line=[lip(i/10) for i in range(11)]
        tube(line,[.006,.008,.009,.009,.009,.009,.008,.007,.006,.004,.0007],renk,"Head",8,True,.78,Z)
        for j in range(21):
            t=(j+rng.random())/22
            a=lip(t);b=lip(t+.022);c=lip(t+.072)
            tube([a+Z*.005-Y*.003,b-Y*(.007-.002*t),c-Z*(rng.uniform(.007,.012)-.003*t)-Y*.004],
                 [.0005,.0017,.00019],"high" if j%7==0 else renk,"Head",4,False)

def kaptan():
    biyik("hair")
    # Ense ve şakaklar kafa biçimini izler, üstte yana yatan ince dalgalar.
    rows=[]
    for t,a,b,y,z in [(0,.085,.102,-.005,1.679),(.17,.091,.111,-.004,1.701),(.39,.093,.115,-.008,1.728),
                      (.60,.084,.11,-.008,1.763),(.77,.067,.093,-.01,1.793),(.91,.048,.059,-.02,1.809),(1,.014,.019,-.024,1.819)]:
        pts=loop((-.011*t*t,y,z),X*a,Y*b,36,lambda u:1+.014*sin(9*u+t*6))
        for j,p in enumerate(pts):
            u=tau*j/len(pts)
            p.z+=(.067*cos(u)+.005*sin(5*u)-.007*cos(7*u)+.004*sin(12*u))*(1-t)**1.5
        rows.append((pts,"Head",t))
    skin(rows,"hair")
    rng=random.Random(306)
    for i in range(13):
        t=(i-6)/6;lift=rng.uniform(-.004,.004)
        line=[(.068,-.068+.012*t,1.721-.007*t),(.046+.018*t,-.107+.018*t,1.762+.012*t+lift),
              (.012+.016*t,-.114+.021*t,1.77+.019*t+lift),(-.024+.012*t,-.108+.022*t,1.774+.022*t+lift),
              (-.054+.011*t,-.086+.016*t,1.765+.027*t+lift),(-.079+.009*t,-.05+.019*t,1.74+.028*t),
              (-.087+.011*t,-.004,1.724+.033*t),(-.067+.013*t,.051,1.69+.047*t)]
        mid=[Vector(p) for p in line];path=[]
        for j in range(len(mid)-1):
            a,b,c,d=mid[max(j-1,0)],mid[j],mid[j+1],mid[min(len(mid)-1,j+2)]
            path.extend([b,(b+c)*.5625-(a+d)*.0625])
        path.append(mid[-1])
        for j,p in enumerate(path):
            p.z+=.003*sin(j*1.24+i*.61)
            p.y+=.002*cos(j*1.6+i*.72)
        tube(path,[.002,.005,.007,.008,.009,.01,.011,.013,.011,.011,.011,.01,.007,.004,.001],"hair","Head",6)
    for t in (-.8,-.3,.12,.51,.9):
        tube([(.058*t,-.068,1.77),(.064*t,-.098+.016*t*t,1.752),(.052*t-.01,-.112+.011*t*t,1.738+.005*t),(.039*t-.023,-.121+.009*t*t,1.731+.005*sin(t*8))],
             [.002,.008,.005,.0004],"hair","Head",6,False)
    for s in (-1,1):
        for k in range(8):
            d=k*.0021
            line=[(s*.079,-.046+d,1.65+.003*k),(s*.089,-.05+d,1.681+.002*k),
                  (s*.093,-.048+d,1.697+.001*k),(s*.091,-.028+d,1.716+.002*k)]
            tube(line,[.0003,.0018,.0013,.0002],"silver" if k%3==0 else "high","Head",4,False)
        tube([(s*.075,-.059,1.722),(s*.082,-.043,1.695),(s*.08,-.036,1.664),(s*.077,-.035,1.643)],
             [.018,.016,.013,.005],"hair","Head",7,True,.62,Y)
        for j in range(11):
            pts=[(s*(x+rng.uniform(-.001,.001)),y+.002*j,z+.003*j) for x,y,z in
                 ((.077,-.051,1.651),(.084,-.046,1.685),(.088,-.032,1.701),(.089,.002,1.705),(.082,.034,1.69),(.072,.054,1.665))]
            tube(pts,[.0003,.0017,.0029,.0025,.002,.0003],"silver" if j in (2,7) else "high" if j%2==0 else "hair","Head",5,False)

def other_chest():
    if AD=="Deniz":
        return [(.966,.162,.111,.035),(.985,.164,.112,.034),(1.01,.166,.116,.033),(1.035,.183,.125,.03),
                (1.068,.18,.129,.028),(1.11,.172,.128,.027),(1.17,.157,.121,.025),(1.253,.171,.133,.028),
                (1.306,.18,.145,.03),(1.353,.191,.137,.042),(1.382,.203,.12,.05),(1.412,.177,.103,.056),
                (1.437,.125,.088,.059),(1.455,.078,.079,.063)]
    if AD=="Baran":
        return [(.817,.204,.161,.006),(.838,.206,.165,.006),(.903,.201,.156,.005),(.966,.19,.143,.006),
                (1.019,.177,.135,.008),(1.046,.181,.133,.009),(1.092,.174,.125,.011),(1.21,.186,.126,.01),
                (1.289,.203,.135,.02),(1.373,.222,.142,.017),(1.429,.226,.113,.018),(1.46,.205,.103,.02),
                (1.49,.16,.089,.017),(1.514,.094,.08,.011),(1.516,.065,.065,.011)]
    return [(.972,.183,.139,.004),(1.011,.188,.142,.007),(1.034,.193,.145,.005),(1.096,.205,.154,.002),
            (1.132,.199,.153,.001),(1.172,.196,.148,.002),(1.222,.204,.148,.005),(1.299,.22,.152,.014),
            (1.36,.233,.145,.015),(1.426,.24,.122,.018),(1.472,.207,.103,.022),(1.503,.143,.089,.018),
            (1.515,.096,.079,.013),(1.52,.066,.061,.009)]

def other_top():
    if AD in ("Baran","Halil"):
        # Ensede V yakanın arka dikişini örten, ön tarafa doğru alçalan pervaz.
        rows=[]
        for z,a,b in [(1.474,.092,.096),(1.494,.089,.093),(1.521,.085,.086),(1.528,.084,.083),(1.53,.076,.076),(1.522,.063,.066)]:
            pts=loop((0,.008,z),X*a,Y*b,28)
            for p in pts:p.z+=.33*p.y
            rows.append((pts,weights,.5))
        col="denim" if AD=="Halil" else "sleeve"
        skin(rows,col,False,seg=lambda i,j,n:"edge" if i==2 and AD=="Baran" else col)
    if AD=="Deniz":mont()
    elif AD=="Baran":forma()
    else:tulum()

def glove(s,q,hand):
    origin=J[hand];rows=[]
    for x,r,b,z,y in [(-.036,.04,.032,0,0),(-.03,.041,.034,0,0),(-.008,.038,.031,0,0),
                    (.014,.042,.031,-.006,0),(.038,.048,.029,-.009,-.002),(.063,.05,.028,-.01,-.004),(.081,.047,.025,-.009,-.003)]:
        rows.append((loop(origin+Vector((s*x,y,z)),Y*(s*r),Z*b,12),hand,.5))
    skin(rows,"deep",seg=lambda i,j,n:"ocean" if i==1 else "dark" if i>3 else "deep")
    box(origin+Vector((s*.039,0,.019)),(.04,.047,.006),"ocean",hand)
    for n in (0,1,2):
        box(origin+Vector((s*(.031+n*.009),0,.023)),(.004,.027,.003),"ivory",hand)
    for f in ('middle','index','ring','pinky','thumb'):
        a,b=f+"_01"+q,f+"_02"+q
        t=.013 if f!="thumb" else .017
        tube([J[a].lerp(J[b],d) for d in (-.2,.25,.62)],[t*1.04,t,t*.98],"deep",a,7)

def mont():
    # Büzgülü etek, çift kat dik yaka, sırtta toplanmış kapüşon.
    trim(.963,.17,.122,.033,"deep",h=.046)
    trim(.974,.173,.125,.033,"edge",h=.005)
    hood=[(-.016,.199,1.302),(.067,.188,1.323),(.126,.143,1.373),(.124,.081,1.408),
          (.086,.032,1.439),(.061,-.014,1.44),(.022,-.047,1.401)]
    for s in (-1,1):
        path=[(s*x,y,z) for x,y,z in hood]
        tube(path,[.043,.048,.041,.042,.038,.033,.022],"main",weights,10)
        tube([(s*x,y+.023,z+.024) for x,y,z in hood],.006,"edge",weights,6)
        line=[front(s*(.014+max(0,z-1.37)*.72),z,.007) for z,*_ in CHEST]
        tube(line,.007,"deep",weights,6)
        tube([front(s*.006,z,.009) for z,*_ in CHEST if z<1.41],.003,"steel",weights,5)
        tip=front(s*.057,1.234+.045*s,.015)
        tube([front(s*x,z,.017) for x,z in ((.039,1.415),(.047,1.367),(.052,1.307))]+[tip],.003,"ivory",weights,5)
        tube([tip,tip-Z*.019],.0042,"deep",weights,6)
        pocket=[front(s*x,z,.012) for x,z in ((.068,1.133),(.096,1.088),(.118,1.049),(.134,1.022))]
        tube(pocket,.012,"deep",weights,7,True,.42,X)
        tube([p-Y*.005 for p in pocket],.002,"edge",weights,5)
    box(front(0,1.377,.02),(.021,.014,.036),"steel",weights)
    box(front(0,1.363,.029),(.012,.004,.029),"ocean",weights)

def leg_extra(s,q,leg,weight):
    if AD=="Baran":
        basket_leg(s,q,leg,weight)
        return
    def w(p):return weight(p.z)
    c=leg(.68);c.x+=s*(.095 if AD=="Deniz" else .087)
    c.y+=.001
    if AD=="Deniz" or s<0:
        box(c,(.043,.152,.16),"trouser",w,edge=.45)
        box(c+X*s*.018+Z*.053,(.024,.158,.058),"deep",w)
        box(c+X*s*.029+Z*.059,(.008,.154,.044),"trouser",w)
        for y in (-.048,.048):
            box(c+Vector((s*.035,y,.05)),(.008,.023,.05),"edge",w)
        for z in (.585,.775):
            skin([(loop(leg(t),X*(.099 if z<.7 else .104),Y*(.106 if z<.7 else .13),16),w,.5) for t in (z,z+.014)],"deep",False)
    for z,r in ([(.114,.076),(.143,.076)] if AD=="Deniz" else [(.167,.075)]):
        skin([(loop(leg(t),X*r,Y*(r+.006),16),w,.5) for t in (z,z+.021)],"deep",False)
    if AD=="Halil":
        box(leg(.496)-Y*.068,(.113,.027,.149),"deep",w,edge=.65)
        for z in (.438,.56):box(leg(z)-Y*.083,(.101,.004,.005),"thread",w)

def other_head():
    if AD=="Deniz":sac_orgusu()
    if AD=="Baran":bandana()
    if AD=="Halil":bere()

def sac_orgusu():
    # Üç tutam enseye bağlı, omuzdan sonra göğsü izler.
    for s in (-1,1):
        for i in range(5):
            t=i/4
            path=[(.003*s,.021+.035*t,1.711+.02*t),(.028*s,.008+.028*t,1.704+.024*t),(.054*s,.009+.03*t,1.684+.03*t),
                  (.078*s,.044,1.659+.038*t),(.075*s,.116,1.627+.045*t),
                  (.04*s,.163,1.612+.039*t),(.005*s,.19,1.621+.029*t)]
            tube(path,[.002,.005,.008,.009,.01,.013,.01],"hair" if i!=2 else "high","Head",7)
        tube([(.07*s,.013,1.657),(.078*s,.01,1.616),(.072*s,.016,1.577),(.074*s,.027,1.556)],
             [.006,.005,.004,.001],"hair","Head",6)
        oval((s*.08,.043,1.577),(.007,.006,.01),"gold","Head",8,4)
    oval((.002,.19,1.63),(.057,.053,.06),"hair","Head",14,8)
    tube([(-.043,.173,1.618),(-.053,.17,1.611)],.031,"ocean","Head",12)
    def anchor(p):
        if p.z>1.49:return mix("neck_01","Head",(p.z-1.49)/.092)
        return mix("spine_03","neck_01",(p.z-1.416)/.074)
    control=[(-.022,.18,1.628),(-.075,.156,1.593),(-.101,.104,1.56),(-.107,.056,1.522),
             (-.116,.005,1.495),(-.116,-.046,1.459),(-.105,-.082,1.397),(-.107,-.11,1.327),(-.13,-.093,1.257)]
    pts=[]
    for a,b in zip(control,control[1:]):
        count=round((Vector(a)-Vector(b)).length/.012)
        for j in range(count):pts.append(Vector(a).lerp(Vector(b),j/count))
    pts.append(Vector(control[-1]))
    for j in range(3):
        line=[];sizes=[]
        for i,p in enumerate(pts):
            wave=i*.91+j*tau/3;scale=1-.5*i/len(pts)
            tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
            line.append(p+scale*(X*.021*sin(wave)+tangent.cross(X)*.013*sin(wave*2)))
            sizes.append(scale*.0175)
        tube(line,sizes,("hair","high","hair")[j],anchor,6)
    tube([pts[-2],pts[-1]-Z*.005],.021,"edge",anchor,9)
    tube([pts[-1],pts[-1]-Z*.021,pts[-1]-Z*.05-X*.012],[.012,.019,.004],"hair",anchor,8)

def forma():
    # V yaka, iç tişört, çift sıra biye ve serbest forma eteği.
    for s in (-1,1):
        pts=[front(s*x,z,.014) for x,z in ((0,1.404),(.044,1.445),(.069,1.482),(.083,1.503))]
        tube(pts,.015,'edge',weights,8,True,.48,Z)
        tube([p-Y*.008+Z*.004 for p in pts],.003,'ivory',weights,5)
        path=[(s*.076,-.05,1.506),(s*.08,.004,1.509),(s*.062,.067,1.504),(0,.088,1.501)]
        tube(path,.012,"edge",weights,7,True,.8,Z)
        band=OMUZ[s]
        # Fitil doğrudan kol evinin ağırlıklarını alır.
        pts=[P[i]+Vector((s*.004,.003*(P[i].y-.02)/.1,.004*(P[i].z-1.4)/.1)) for i in band]
        def attach(p):return WS[min(band,key=lambda i:(P[i]-p).length_squared)]
        tube(pts+pts[:1],.011,"edge",attach,7,False)
    trim(.814,.209,.168,.006,"deep",h=.032)
    trim(.82,.211,.171,.006,"edge",h=.008)
    # Küçük takım amblemi.
    c=front(.106,1.356,.009)
    oval(c,(.028,.007,.028),"edge",weights,10,5)
    tube([c+Vector((x,-.007,z)) for x,z in ((-.019,0),(-.008,.012),(.003,-.009),(.017,.007))],.003,"ivory",weights,5)

def basket_leg(s,q,leg,weight):
    def w(p):return weight(p.z)
    rows=[]
    for z,x,y in ((.552,.094,.094),(.559,.099,.099),(.58,.101,.101),(.599,.098,.098),
                  (.675,.096,.102),(.766,.101,.115),(.849,.089,.118),(.891,.08,.113)):
        p=leg(z);p.x+=s*.003
        rows.append((loop(p,X*x,Y*y,20,lambda t:1+.03*sin(9*t+z*9)),w,(z-.55)/.35))
    def stripe(i,j,n):
        if i==1 or j in ((4,5) if s>0 else (14,15)):return "edge"
        if i==2:return "deep"
        return "pants"
    skin(rows,"pants",seg=stripe,cutcol="trouser")
    for z,r,h,col in ((.405,.066,.128,"dark"),(.418,.068,.011,"edge"),(.511,.069,.01,"deep"),(.077,.063,.124,"ivory"),(.171,.065,.014,"edge")):
        skin([(loop(leg(zz),X*r,Y*(r+.009),16),w,.5) for zz in (z,z+h*.33,z+h)],col,False)
    oval(leg(.474)-Y*.055,(.066,.035,.077),"deep",w,12,7)
    for z in (.447,.479,.511):
        tube([leg(z)+Vector((x,-.091+.019*(x/.045)**2,0)) for x in (-.047,-.023,0,.023,.047)],.006,"dark",w,6)

def bandana():
    # Alın bandı kıvrımın altından geçer.
    rows=[]
    for z,x,y in [(1.706,.108,.115),(1.712,.11,.119),(1.719,.114,.121),(1.736,.115,.122),(1.741,.114,.12)]:
        pts=loop((0,-.006,z),X*x,Y*y,30)
        for p in pts:p.z-=.06*p.x+.055*(p.y+.10)
        rows.append((pts,"Head",.5))
    skin(rows,"edge",False,seg=lambda i,j,n:"ivory" if i==1 else "edge")
    box((.014,-.131,1.725),(.054,.009,.026),"deep","Head",Matrix.Rotation(.055,3,'Y'))
    for j in range(3):
        box((.002+.012*j,-.137,1.723),(.006,.004,.012+j*.002),"edge","Head",Matrix.Rotation(.35,3,"Y"))
    rng=random.Random(417)
    for k,(height,a,b,n) in enumerate(((1.751,.099,.107,18),(1.78,.093,.097,16),(1.805,.073,.082,14),(1.821,.049,.055,10),(1.828,.021,.024,5))):
        for i in range(n):
            t=tau*(i+.31*k)/n
            r=rng.uniform(.021,.027)
            oval((a*sin(t),-.012-b*cos(t),height+rng.uniform(-.007,.008)),(r,r*1.07,r*.98),
                 'hair' if i%11 else 'high',"Head",7,4)
def tulum():
    # Takviyeli bel, mat tokalar ve göğüste alet cebi.
    trim(.982,.198,.154,.007,"deep",h=.053)
    trim(.989,.201,.157,.007,"thread",h=.004)
    box((0,-.146,1.009),(.072,.016,.044),"nickel",weights)
    box((0,-.156,1.01),(.048,.006,.026),"deep",weights)
    for s in (-1,1):
        neck=[front(s*x,z,.012) for x,z in [(.003,1.397),(.07,1.51),(.138,1.461),(.091,1.385),(.056,1.426)]]
        patch(neck[:3]+[neck[-1]],"denim",weights)
        patch(neck[1:],"denim",weights)
        tube(neck[2:],.003,"thread",weights,5)
        line=[front(s*.007,z,.009) for z,*_ in CHEST if z<1.45]
        tube(line,.004,"deep",weights,6)
        tube([front(s*x,z,.015) for x,z in [(.079,1.19),(.119,1.213),(.133,1.302),(.142,1.394),(.153,1.466)]]+
             [(s*.144,.015,1.51),(s*.146,.09,1.47),(s*.132,.119,1.418),(s*.127,.146,1.36),(s*.082,.158,1.27),(s*.015,.166,1.202)],
             .029,"deep",weights,8,True,.26,X)
        box(front(.127*s,1.334,.021),(.062,.018,.052),"nickel",weights,Matrix.Rotation(s*.34,3,"Z"))
        box(front(.127*s,1.334,.032),(.05,.012,.029),"denim",weights,Matrix.Rotation(s*.34,3,"Z"))
        box((s*.115,-.116,1.01),(.028,.023,.079),"denim",weights,Matrix.Rotation(s*.48,3,"Z"))
    box((0,.167,1.2),(.062,.018,.055),"nickel",weights)
    tube([(0,.159,1.205),(0,.157,1.11),(0,.15,1.015)],.033,"deep",weights,8,True,.29,X)
    box(front(0,1.365,.017),(.02,.014,.036),"nickel",weights)
    for z in (1.079,1.169,1.261,1.331):
        oval(front(0,z,.012),(.005,.003,.005),"steel",weights,7,4)
    # Cep içinden çıkan açık ağız anahtar.
    c=front(.063,1.309,.027)
    R=Matrix.Rotation(.23,3,'Y')
    box(c,(.022,.009,.138),"nickel",weights,R)
    box(c-Y*.005,(.008,.004,.118),"steel",weights,R)
    tip=c+R@Z*.082
    tube([tip+R@Vector((.025*sin(t),0,-.024*cos(t))) for t in (i*pi/13 for i in range(-10,11))],.009,"steel",weights,7,True,.65,Y)
    box(front(.069,1.227,.039),(.112,.028,.128),"denim",weights,edge=.6)
    box(front(.069,1.284,.052),(.116,.012,.017),"edge",weights)
    box(front(-.068,1.272,.029),(.113,.024,.102),"deep",weights,Matrix.Rotation(-.22,3,'Z'))
    box(front(-.069,1.311,.039),(.117,.022,.04),"denim",weights,Matrix.Rotation(-.22,3,'Z'))
    oval(front(-.069,1.303,.056),(.008,.004,.008),"edge",weights,8,4)
    for s in (-1,1):
        for z in (.995,1.025):
            oval((s*.117,-.128,z),(.005,.005,.005),"steel",weights,7,3)

def bere():
    # Örgü bere ve kıvrık lastik.
    rows=[]
    for z,a,b,y in [(1.704,.09,.101,-.014),(1.716,.094,.109,-.014),(1.751,.096,.11,-.013),
                    (1.777,.095,.109,-.009),(1.802,.083,.094,-.001),(1.823,.066,.075,.009),
                    (1.833,.042,.054,.018),(1.835,.015,.02,.021)]:
        pts=loop((-.18*(z-1.705),y,z),X*a,Y*b,32,lambda t:1+.023*sin(t*9+z*19))
        for p in pts:p.z-=.11*p.y
        rows.append((pts,"Head",.5))
    skin(rows,"deep")
    ring=[]
    for z,a,b in [(1.687,.096,.109),(1.694,.103,.118),(1.73,.106,.119),(1.738,.103,.117),(1.74,.097,.111)]:
        pts=loop((0,-.015,z),X*a,Y*b,48)
        for p in pts:p.z-=.21*p.y
        ring.append((pts,"Head",.5))
    skin(ring,"denim")
    for j in range(46):
        t=tau*j/46
        tube([(a*sin(t),-.015+b*cos(t),z-.21*(-.015+b*cos(t))) for z,a,b in
             [(1.69,.098,.112),(1.697,.104,.119),(1.728,.106,.12),(1.736,.102,.115)]],.003,"denim","Head",5,False)
    box((-.056,-.117,1.738),(.042,.009,.042),"edge","Head",Matrix.Rotation(-.52,3,"Z"))
    tube([(-.068,-.114,1.744),(-.057,-.124,1.731),(-.046,-.129,1.746)],.0035,"deep","Head",6)
    # Sakal yanakların yüzeyini izleyip çeneyi sarar.
    rng=random.Random(55)
    side=[Vector(p) for p in ((0,-.124,1.569),(.022,-.12,1.569),(.043,-.107,1.579),(.061,-.085,1.595),(.073,-.061,1.616),(.079,-.044,1.64),(.079,-.035,1.674))]
    radii=[.026,.026,.024,.022,.017,.013,.006]
    path=[Vector((-p.x,p.y,p.z)) for p in side[:0:-1]]+side
    tube(path,radii[:0:-1]+radii,"silver","Head",12)
    for s in (-1,1):
        for i in range(33):
            t=(i+rng.random())/33*5.95;j=int(t);a=t-j
            p=side[j].lerp(side[j+1],a)
            p.x*=s
            n=Vector((s*sin(.247*t),-cos(.247*t),0))
            r=radii[j]*(1-a)+radii[j+1]*a
            start=p+n*(r*.56)+Z*(r*.83)
            mid=p+n*(r*1.04)
            end=p+n*(r*.73)-Z*(r*rng.uniform(.85,1.23))
            tube([start,mid,end],[.001,.0045,.0002],"high" if i%4 else "silver","Head",5,False)
    biyik("high")
    tube([(0,-.128,1.597),(0,-.137,1.586),(0,-.14,1.572)], [.011,.014,.009],"silver","Head",8)
def uret(ad):
    global AD,P,F,U,WS,J,UV,hs,dz,dy
    AD=ad;P,F,U,WS=[],[],[],[]
    UV={k:region(k,ad) for k in list(palette(ad))+["pants","arm","torso"]}
    hs,dz,dy=(.87,-.065,.065) if ad=="Deniz" else (1.,0.,0.)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MODELS.mkdir(exist_ok=True);TEXTURES.mkdir(exist_ok=True)
    bpy.ops.import_scene.fbx(filepath=str(K/"Models"/(BASE[ad]+".fbx")))
    ob=next(o for o in bpy.context.scene.objects if o.type=="MESH")
    rig=ob.parent
    J={b.name:b.head_local.copy() for b in rig.data.bones}
    assert len(J)==57
    aktar(ob)
    bpy.data.objects.remove(ob,do_unlink=True)
    torso()
    lower_body()
    if ad=="Riza":kaptan()
    else:other_head()
    print(ad,'ucgen',len(U)-len(F)*2,'kemik',len(J),flush=True)
    name='Oyuncu_'+ad
    me=bpy.data.meshes.new('Insan_LOD0')
    me.from_pydata(P,[],F);me.update()
    import numpy as np
    me.uv_layers.new(name="UVMap").data.foreach_set('uv',np.array(U,'f').ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    me.update()
    assert len(me.vertices)==len(WS)
    mat=bpy.data.materials.new(name+'_body')
    me.materials.append(mat)
    main=bpy.data.objects.new('Insan_LOD0',me)
    main.parent=rig
    bpy.context.collection.objects.link(main)
    for k in J:main.vertex_groups.new(name=k)
    for i,w in enumerate(WS):
        for k,v in w.items():main.vertex_groups[k].add([i],v,'REPLACE')
    if ad=="Baran":
        scale=Matrix.Scale(1.055,4);me.transform(scale);rig.data.transform(scale)
    objs=[main]
    for i,ratio in [(1,.46),(2,.20)]:
        o=main.copy();o.data=me.copy()
        o.name=o.data.name='Insan_LOD'+str(i)
        bpy.context.collection.objects.link(o);objs.append(o)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
        bpy.context.view_layer.objects.active=o
        mod=o.modifiers.new("Sadelestir","DECIMATE")
        mod.ratio=ratio;mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
        bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    for o in objs:
        o.modifiers.new("Rig","ARMATURE").object=rig
        o.select_set(True)
        tris=sum(len(p.vertices)-2 for p in o.data.polygons)
        print(o.name,tris)
        assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.002 for v in o.data.vertices)
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    bake(ad,BASE[ad],K/"Textures",TEXTURES/(name+"_body_color.png"))
    bpy.ops.export_scene.fbx(filepath=str(MODELS/(name+".fbx")),use_selection=True,axis_forward="-Z",axis_up="Y",
        apply_scale_options="FBX_SCALE_ALL",mesh_smooth_type="OFF",bake_anim=False,add_leaf_bones=False,bake_space_transform=False)
    return rig,objs

if __name__=="__main__":
    for ad in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or BASE:uret(ad)
