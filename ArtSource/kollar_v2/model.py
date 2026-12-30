"""KAOS yeni birinci şahıs modeli. Uzunluklar bileğe göre milimetre.
blender -b --factory-startup --python-exit-code 1 -P ArtSource/kollar_v2/model.py
"""
from pathlib import Path
import bpy,bmesh,math,sys
from mathutils import Vector,Matrix
from math import sin,cos,exp,sqrt,pi
D=Path(__file__).resolve().parents[2]
K=D/'Assets/KAOS/Features/Kollar'
OUT=K/'Models/KollarV2.fbx'
names=['index','middle','ring','pinky','thumb']
X,Y,Z=map(Vector,[(1,0,0),(0,1,0),(0,0,1)])
tau=2*pi
def sat(a):return max(0,min(1,a))
def smooth(a):
    a=sat(a)
    return a*a*(3-2*a)
def G(d):return exp(-d*d)
def sp(v,a):return math.copysign(abs(v)**a,v)
def lerp(a,b,t):return a+(b-a)*t
def ws(a,b,t):
    t=sat(t)
    return {a:1-t,b:t}
def blend(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
def arm_weight(x):
    if x< -242:return ws('upperarm','lowerarm',smooth((x+310)/68))
    if x< -135.46:return ws('lowerarm','burma_1',(x+242)/106.54)
    w=ws('burma_1','burma_2',(x+135.46)/118)
    return blend(w,{'hand':1},smooth((x+33)/66))
def put(p,w=None):
    if w is None:w=arm_weight(p[0])
    if callable(w):w=w(Vector(p))
    if isinstance(w,str):w={w:1}
    pairs=sorted(((k,a) for k,a in w.items() if a>.0001),key=lambda t:(-t[1],t[0]))[:4]
    total=sum(a for k,a in pairs)
    assert total>.0001
    pos.append(Vector(p));weights.append({k:a/total for k,a in pairs})
    return len(pos)-1
def uv(k,u,v):
    if k=='arm':return ((16+2016*u)/4096,(16+4064*v)/4096)
    if k=='nail':return ((2064+2016*u)/4096,(3536+544*v)/4096)
    if type(k)==str:return ((2064+2016*u)/4096,(16+704*names.index(k)+672*v)/4096)
    return ((8+512*(k%4)+496*u)/2048,(8+512*(k//4)+496*v)/2048)
def face(ids,k,coords):
    # Sağ ve sol el aynı parametrik uzayı paylaşır.
    if side<0:ids=ids[::-1];coords=coords[::-1]
    fs.append(tuple(ids));uvs.extend(uv(k,*q) for q in coords)
    mats.append('TenV2' if type(k)==str else 'MetalV2' if k in (8,9,10) else 'DokumaV2')
def strip(a,b,k,t0,t1,skip=None,finger=False,rev=False):
    n=len(a)
    assert len(b)==n
    for j in range(n):
        if skip and skip(j):continue
        l=(j+1)%n
        values=[(j/n,t0),((j+1)/n,t0),((j+1)/n,t1),(j/n,t1)]
        ids=[a[j],a[l],b[l],b[j]]
        if finger:values=[(v,u) for u,v in values]
        if rev:ids.reverse();values.reverse()
        face(ids,k,values)
def cap(row,k,sgn,t=.5):
    row=row[::sgn];n=len(row)
    c=sum((pos[j] for j in row),Vector())/n
    m=put(c,weights[row[0]])
    for j in range(n):
        def q(i):return (.5+.48*sin(tau*i/n),.5-.48*cos(tau*i/n))
        coords=[(.5,.5),q(j),q(j+1)] if type(k)==int else [(t,.5),(t,j/n),(t,(j+1)/n)]
        face([m,row[j],row[(j+1)%n]],k,coords)
def loop(c,u,v,n,off=0):
    return [c+u*sin(a)-v*cos(a) for a in ((j/n+off)*tau for j in range(n))]
def chain(rings,k,capends=True):
    n=len(rings)-1
    for j in range(n):strip(rings[j],rings[j+1],k,j/n,(j+1)/n)
    if capends:cap(rings[0],k,-1);cap(rings[-1],k,1)
def tube(coords,r,k,w=None,n=6,axis=None,flat=1.,close=True):
    p=list(map(Vector,coords));rr=[]
    for j,c in enumerate(p):
        a=(p[min(j+1,len(p)-1)]-p[max(0,j-1)]).normalized()
        if axis is None:axis=Y if abs(a.y)<.85 else Z
        v=a.cross(axis).normalized();axis=v.cross(a)
        d=r[j] if isinstance(r,list) else r
        rr.append([put(x,w) for x in loop(c,axis*d,v*d*flat,n)])
    chain(rr,k,close)
def bone(f,i):return f+'_0'+str(i)
def joints(f):
    p=[J[bone(f,i)] for i in (1,2,3)]
    return p+[p[2]+(p[2]-p[1]).normalized()*[22.2,23,22.4,19,25][names.index(f)]]
def articulated(f,dist,dorsal=0):
    p=joints(f);c=0.
    for i in range(3):
        w=[13,8.9,7.8][i]*(1+.23*dorsal)* (1.19 if f=='thumb' else 1.)
        if dist<c+w:
            return ws('hand' if not i else bone(f,i),bone(f,i+1),smooth(.5+(dist-c)/(2*w)))
        c+=(p[i+1]-p[i]).length
    return {bone(f,3):1}

def armshape(x):
    profile=[(-565,43,43,0),(-525,58,61,1),(-476,54,58,-3),(-410,52,55,-4),
             (-360,45,49,-5),(-321,41,43,0),(-289,39,40,2),(-271,39,38,3),(-249,43,43,0),
             (-223,46,45,-1),(-187,46,43,-3),(-153,43,39,-2),(-110,37,33,-1),
             (-65,32,27,0),(-34,30,23,0),(-14,30,21,0),(-5,31,21,0),
             (4,32,21,0),(14,35,20.5,-1),(23,38,20.3,-1),(33,40,19.4,-1.3),
             (44,42,18.6,-1.1),(55,43,18,-1),(64,44.5,17,-1),(72,45.5,16,-1),
             (80,46,15.4,0),(88,45.8,14.9,.2),(100,45,14,0)]
    for a,b in zip(profile,profile[1:]):
        if x<=b[0]:return [lerp(i,j,sat((x-a[0])/(b[0]-a[0]))) for i,j in zip(a[1:],b[1:])]
    return profile[-1][1:]
def section(x,j):
    # Kesit, silindirik ön koldan düzleşen el ayasına kesintisiz geçer.
    t=tau*(j/40-.2);hand=smooth((x+6)/85)
    rx,rz,dz=armshape(x);y=sin(t);z=-cos(t)
    y0=y
    if j<=16 or 20<=j<=36:
        a=(j if j<=16 else 36-j)/16
        y=lerp(y,(-.954+1.90*a),hand)
    z=sp(z,1-.38*hand)
    # Dirsek çıkıntısı, radius, ulna, fleksör ve ekstansör yüzleri.
    bulge=1+.065*G((x+172)/93)*sin(3*t+.005*x)+.037*G((x+77)/68)*cos(4*t-.008*x)
    p=Vector((x,rx*y*bulge-1.6*hand,dz+rz*z*bulge))
    if x<21:
        p.y+=2.5*G((x+17)/9)*max(0,y)**4-1.9*G((x+8)/13)*max(0,-y)**6
        p.z+=3.8*G((x+20)/11)*G((y-.68)/.28)*max(0,z)
        p.z+=4*G((x+274)/24)*max(0,z)**6
        p.z+=max(0,-z)**2*(.67*G((x+2)/1.7)+.49*G((x-5)/1.3))
    if x>-183:
        top=max(0,z)**1.2
        for i,yy in enumerate((-33,-10,12,31)):
            line=lerp(yy*.38,yy,sat((x+30)/119))
            p.z+=top*(1.71*G((p.y-line)/3.3)*G((x-41)/73)+4.18*G((p.y-yy)/7.3)*G((x-J[bone(names[i],1)].x)/10.2))
        for a,b,c in ((16,8,.031),(-9,7,.042)):
            p.z+=top*1.31*G((x+42)/94)*G((p.y-a-b*sin(x*c))/2.8)
        under=max(0,-z)
        p.z-=under*(10.3*G((x-34)/27)*G((p.y+21)/14)+6.3*G((x-31)/29)*G((p.y-23)/12))
        p.z+=under*(3.95*G((x-56)/18)*G((p.y-1)/18)-3.1*G((x-80)/13))
        p.z-=1.64*under*G((p.y+4)/3.1)*G((x+57)/61)
        if x>50:p.z+=hand*(-1.8*(p.y/34)**2+.69)
    return p
def skin():
    global handrows
    handrows={}
    start=len(fs)
    xs=[-565,-534,-510,-467,-425,-384,-348,-320,-303,-286,-273,-260,-249,-235,-223,-204,-187,
        -166,-142,-117,-95,-78,-63,-50,-40,-31,-24,-20,-16,-11,-7,-3,1,5,9,14,23,33,44,55,63,70,76,81,85,89,94]
    last=None
    for x in xs:
        row=[]
        for j in range(40):
            p=section(x,j)
            w=arm_weight(x)
            if x>=70:
                l=min(16,max(0,j if j<=18 else 36-j))
                i=min(3,l//4);f=names[i];head=J[bone(f,1)]
                off=(head.x-94)*smooth((x-70)/24)
                p.x+=off
                p.z+=smooth((x-72)/22)*(head.z*.74)
                w=articulated(f,p.x-head.x,float(p.z>0))
                if 0<l<16 and l%4==0:
                    w=blend(w,articulated(names[i-1],p.x-J[bone(names[i-1],1)].x),.5)
            if (j>=34 or j<=2) and x<69:
                d=G((x-31)/24)
                w=blend(w,{'thumb_01':1},d*(.15 if j>=34 and j<38 else .32))
            row.append(put(p,w))
        v=.425*sat((x+565)/505)+.575*sat((x+60)/155)
        if last is not None:strip(last,row,'arm',prev,v,skip=lambda j:14<x<=55 and (j>=34 or j<2))
        else:cap(row,'arm',-1,0)
        last,prev=row,v;handrows[x]=row
    # Parmakların arasındaki dört kenarlı ağlar iki yana ortak. Parmak kökünde açık yüzey kalmaz.
    web=[]
    for j in (0,4,8,12,16):
        if j==0:col=[last[k] for k in (0,39,38,37,36)]
        elif j==16:col=last[16:21]
        else:
            a,b=last[j],last[36-j]
            col=[a]
            for i in (1,2,3):
                p=pos[a].lerp(pos[b],i/4)
                p.x+=4*sin(pi*i/4)
                col.append(put(p,blend(weights[a],weights[b],i/4)))
            col.append(b)
        web.append(col)
    for i,f in enumerate(names[:4]):
        j=i*4
        rim=last[j:j+4]+web[i+1][0:4]+last[32-j:36-j]+web[i][:0:-1]
        digit(f,rim)
    arc=list(range(34,40))+[0,1,2]
    rim=[handrows[14][j] for j in arc[:-1]]+[handrows[x][2] for x in (14,23,33,44)]
    rim+=[handrows[55][j] for j in arc[:0:-1]]+[handrows[x][34] for x in (55,44,33,23)]
    digit('thumb',rim)
    # Eklemin iki yanındaki ağırlıkları yumuşat. Tırnak ve parmak ucunun sertliği korunur.
    adj=[set() for p in pos]
    for face in fs[start:]:
        for a,b in zip(face,face[1:]+face[:1]):
            adj[a].add(b);adj[b].add(a)
    for _ in range(3):
        old=pos.copy();w0=weights.copy()
        for i,p in enumerate(old):
            if not adj[i] or p.x< -9 or p.x>115:continue
            thumb_root=p.y< -23 and p.x<61
            if not thumb_root and p.x<74:continue
            q=sum((old[j] for j in adj[i]),Vector())/len(adj[i])
            pos[i]=p.lerp(q,.43 if thumb_root else .29)
            w=w0[i]
            for k,j in enumerate(sorted(adj[i])):w=blend(w,w0[j],1/(k+6))
            w=dict(sorted(w.items(),key=lambda a:-a[1])[:4])
            weights[i]={k:a/sum(w.values()) for k,a in w.items() if a>.00001}

def finger_basis(f):
    a,b,c,d=joints(f)
    L=(b-a).length;M=L+(c-b).length;T=M+(d-c).length
    A=(c-b).normalized()
    N=Vector((.12,-.91,.42)) if f=='thumb' else Z
    U=N.cross(A).normalized()
    return a,b,c,d,L,M,T,A,U,A.cross(U)
def digit(f,rim):
    a,b,c,d,L,M,T,A,U,V=finger_basis(f)
    thumb=f=='thumb';n=len(rim)
    r=[9.95,10.2,9.78,8.5,11.7][names.index(f)]
    rows=[9,12.5,16] if not thumb else [11,15,20]
    rows+=[L-7,L-4,L-2,L,L+2,L+4,L+6,(L+M)*.5,M-5,M-3,M-1.5,M,M+2,M+4,M+6,T-10,T-7.6,T-5.5,T-3.5,T-2,T-.93,T-.24]
    last=rim;t0=0.
    prev=-100
    for x in sorted(rows):
        if x-prev<1.12:continue
        prev=x
        center=a.lerp(b,x/L) if x<L else b+A*(x-L)
        rr=[];t=x/T
        for j in range(n):
            theta=tau*(j/n-.125)
            y=sin(theta);z=-cos(theta)
            bone_bulge=G((x-L)/5)+.77*G((x-M)/4.2)
            shaft=1-.17*t+.080*bone_bulge+.065*G((x-11)/6)-.071*G((x-L+10)/7)
            tip=sqrt(max(.005,1-sat((x-T+8)/8)**2))
            radius=r*shaft*tip
            high=r*.885*(1-.17*t)+bone_bulge*1.40
            pad=r*(1.17-.24*t)+.65*G((x-T+10)/6)
            fold=G((x-L)/1.55)+.8*G((x-M)/1.46)
            v=high*sp(z,.77) if z>0 else (pad-1.21*fold)*z
            end=smooth((x-T+8)/8)
            v=tip*v-1.55*end
            if z>0 and x>T-16:v-=.5*G((x-T+10)/5)*z
            p=center+U*(radius*sp(y,.86))+V*v
            if thumb and x<24:p+=V*(2.9*G((x-11)/11))
            rr.append(p)
        if last is rim and thumb:
            # Kökteki oval açıklığın en küçük burulmayla karşılık gelen köşeleri.
            off=min(range(n),key=lambda k:sum((pos[rim[(j+k)%n]]-p).length_squared for j,p in enumerate(rr)))
            last=rim[off:]+rim[:off]
        if x<=12 and thumb:
            mid=[put(pos[ix].lerp(p,.46)-Z*2.0-Y*2.4,blend(weights[ix],articulated(f,x),.5)) for ix,p in zip(last,rr)]
            strip(last,mid,f,0,.06,finger=True);last=mid;t0=.06
        row=[put(p,articulated(f,x,max(0,-cos(tau*(j/n-.125))))) for j,p in enumerate(rr)]
        strip(last,row,f,t0,t,finger=True)
        last,t0=row,t
    cap(last,f,1,1.)
    # Tırnak yatağı çift eğrilikli levha. Kök ve yan duvarlar derinin içinde kapanır.
    W=r*(.68 if thumb else .63);length=16.9 if thumb else 14.8 if f!='pinky' else 12.2
    rows=[];w=bone(f,3)
    for i,v in enumerate((0,.035,.09,.24,.49,.72,.83,.91,.965,1.)):
        row=[]
        for j in range(13):
            q=(j-6)/6
            u=q*W*(1-.23*G(v/.109)-.14*G((v-1)/.09))
            x=T-1.1-length+length*v+1.96*q*q*(1-2*v)
            height=r*.885*(1-.17*x/T)-1.09*abs(q)**1.89
            height+=.73-.88*G(v/.072)-2.54*(v**4)-.97*abs(q)**6
            p=b+A*(x-L)+U*u+V*height
            row.append(put(p,w))
        if i:
            for j in range(12):
                face([last[j],row[j],row[j+1],last[j+1]],'nail',[(j/12,prev),(j/12,v),((j+1)/12,v),((j+1)/12,prev)])
        last=row;prev=v;rows.append(row)
    edge=rows[0][::-1]+[row[0] for row in rows[1:]]+rows[-1][1:]+[row[-1] for row in rows[-2:0:-1]]
    under=[put(pos[i]-V*3.1-A*1.7,w) for i in edge]
    for j in range(len(edge)):
        m=(j+1)%len(edge)
        face((edge[j],under[j],under[m],edge[m]),'nail',[(.45,.96),(.46,.64),(.54,.64),(.55,.96)])
    cap(under,'nail',-1,.5)

def ring(x,r,h,n=24,w=None,zy=0):
    return [put(p,w) for p in loop(Vector((x,0,zy)),Y*r,Z*h,n,-.2)]
def band(x,width,rx,rz,k,w=None,n=24,rounded=True):
    profile=[(-.5,-1.9),(-.43,0),(.43,0),(.5,-1.9)] if rounded else [(-.5,0),(.5,0)]
    rows=[ring(x+t*width,rx+d,rz+d,n,w) for t,d in profile]
    chain(rows,k,False)
    if rounded:strip(rows[-1],rows[0],k,1,0)
def pill(p,scale,k,w,n=8):
    rows=[]
    for z,r in [(-1,.2),(-.68,.8),(0,1),(.68,.8),(1,.2)]:
        rows.append([put(x,w) for x in loop(Vector(p)+Z*(scale[2]*z),X*(r*scale[0]),Y*(r*scale[1]),n)])
    chain(rows,k)
def watch():
    w='burma_2'
    x=-48
    if side<0:
        band(-29,10,34,26,15,w,24)
        for phase in (1,-1):
            line=[Vector((-29+phase*2.9*sin(t*17),34.6*sin(t),-26.6*cos(t))) for t in (tau*j/68 for j in range(69))]
            tube(line,1.65,14 if phase==1 else 8,w,5,close=False)
        band(-44,5.6,34.7,28,8,w,24)
        return
    band(x,24,36.7,29.4,8,w,32)
    band(x,11,37.2,29.8,8,w,32,False)
    for j in range(20):
        t=tau*j/20
        tube([(x+d,37.1*sin(t),-29.8*cos(t)) for d in (-11,11)],.55,15,w,4,close=False)
    # Özgün Mistral kadran. Dalgıç tipi tırtıklı kasanın parçaları aynı malzemede.
    center=Vector((x,0,30))
    def circle(r,h,n=40):
        return [put(p,w) for p in loop(center+Z*h,X*r,Y*r,n)]
    rows=[circle(r,z) for z,r in [(-6,19),(-5,22),(-1,22.4),(1,21.3),(2,21.9),(4,21.9),(5,20),(5,18.6),(4,18.1)]]
    chain(rows,8,False)
    cap(rows[0],8,-1)
    strip(rows[-1],circle(17.7,4.2),9,0,1)
    cap(circle(17.9,4.28),10,1)
    tube([center+Y*q for q in (20,23,24.5)],[2.8,3.3,2.9],8,w,12)
    pill(center+Z*4.7,(1.12,1.12,.51),8,w)
    for j in range(24):
        t=tau*j/24
        tube([center+Vector((21.93*sin(t),21.93*cos(t),d)) for d in (1.7,3.5)],.42,8,w,4,close=False)
def sleeve(name):
    end={'Deniz':-37,'Baran':-45,'Halil':-185,'Kaoscu':-28}[name]
    col={'Deniz':0,'Baran':1,'Halil':2,'Kaoscu':3}[name]
    rows=[];n=24
    xs=[-565,-530,-480,-425,-370,-330,-302,-282,-269,-254,-239,-224]
    xs+=[x for x in [-203,-188,-164,-151,-138,-116,-96,-83,-66,-55] if x<end-28]
    xs+=[end-25,end-17,end-10,end-4,end]
    for i,x in enumerate(xs):
        a,b,dz=armshape(x)
        value=(x+565)/(end+565)
        row=[]
        for j in range(n):
            t=tau*(j/n-.2)
            fold=sin((i*1.89)+sin(t*2.4+i*.13)*1.5)+.71*sin(t*7+value*13)+.34*cos(t*12+i)
            amp=2.75 if name in ('Kaoscu','Deniz') else 1.7
            fl=10+amp*fold+3*G((x+257)/27)+4*G((x-end+12)/9)
            if name=='Baran':fl-=2.9
            if name=='Halil':fl=lerp(fl,5.2,smooth((x+232)/21))
            z=dz-(b+fl)*cos(t)
            y=(a+fl)*sin(t)
            dx=sin(t*3+i*.65)*min(5,(end-x)*.27)
            row.append(put((x+dx,y,z)))
        if rows:strip(rows[-1],row,col,prev,value)
        prev=value;rows.append(row)
    a,b,dz=armshape(end)
    lip=ring(end+2,a+3,b+3,n,zy=dz)
    strip(rows[-1],lip,col,.94,1.)
    strip(lip,ring(end-4,a-1,b-1,n,zy=dz),col,.97,1.)
    # Kabartmalı kol dikişi.
    idx=26%n
    seam=[pos[r[idx]] for r in rows]
    tube(seam,1.08,4 if name=='Deniz' else 7 if name=='Baran' else 11,n=4,close=False)
    if name=='Halil':
        band(-190,41,58,55,2,n=28)
        band(-200,6,59,56,13,n=28,rounded=False)
        band(-171,14,55,52,2)
    elif name=='Deniz':
        band(-24,37,36,28,4)
        band(-24,4,37,29,12,n=20,rounded=False)
    elif name=='Baran':
        band(-36,22,35,28,1)
        band(-14,27,34,26,5)
        band(-15,9,35.4,27.4,13,rounded=False)
        if side<0:
            a,b,*_=joints('ring')
            rings=[];u=Z.cross((b-a).normalized())
            for t,r in ((.30,10),(.327,11.2),(.49,11.2),(.52,10)):
                rings.append([put(p,'ring_01') for p in loop(a.lerp(b,t),u*r,Z*(r*1.04),20)])
            chain(rings,9,False)
            pill(a.lerp(b,.414)+Z*10,(4.2,5.6,1.75),8,'ring_01')
    else:
        band(-13,34,36,29,11)
        band(-14,6,37.2,30.2,13,rounded=False)
        band(-2,5,37.2,30.2,7,rounded=False)

def glove(name):
    # Eldiveni derinin üzerinden ör. Kaynak yüz bağlantıları ve ağırlıkları aynıdır.
    global pos,weights,fs,mats,uvs
    stash=pos,weights,fs,mats,uvs
    pos,weights,fs,mats,uvs=[],[],[],[],[]
    skin()
    verts,ws0,faces0,uv0=pos,weights,fs,uvs
    pos,weights,fs,mats,uvs=stash
    ids={};normals=[Vector() for p in verts];take=[]
    uvstart=0
    for f in faces0:
        u,v=uv0[uvstart];uvstart+=len(f)
        finger=u>.5
        if finger:
            if v>.86 or u>(.76 if v>.686 else .647):continue
            if name=='Kaoscu':continue
        if not finger and min(verts[i].x for i in f)<-20:continue
        a,b,c=[verts[i] for i in f[:3]]
        n=(b-a).cross(c-a).normalized()*side
        for j in f:normals[j]+=n
        take.append((f,finger))
    for f,finger in take:
        q=[]
        for i in f:
            if i not in ids:ids[i]=put(verts[i]+normals[i].normalized()*(1.4 if finger else 2.4),ws0[i])
            q.append(ids[i])
        uvset=[(sat((verts[i].y+80)/140),sat((verts[i].x+20)/165)) for i in f]
        col=6 if finger else 4 if name=='Deniz' else 6
        # f zaten dünyanın el yönüne göre sıralı.
        fs.append(tuple(q));mats.append("DokumaV2");uvs.extend(uv(col,*p) for p in uvset)
    band(7,18,36.6,26.8,6,'hand')
    for i in range(3):
        tube([(15,-16+i*9,23),(26,-17+i*9,23.6),(30,-10+i*9,24)],1.7,0,'hand',6)
    for n,f in enumerate(names[:4]):
        center=J[bone(f,1)]+Vector((-12,0,17.3))
        pill(center,(12.7,8.6,4.1),6,'hand',8)
def outfit(name):
    if name=='Riza':watch()
    else:sleeve(name)
    if name=='Deniz':glove(name)
    if name=='Kaoscu':
        for i in (-1,0,1):
            tube([(x,11*i,z-1.1*abs(i)) for x,z in ((6,21),(30,20),(61,18.4),(78,16))],1.65,7,'hand',6)
        for f in names[:4]:
            pill(J[bone(f,1)]+Vector((-11,0,13.9)),(13,8.5,4.4),7,'hand')

def generate():
    global pos,weights,fs,uvs,mats,side,J
    import numpy as np
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(K/'Models/Kollar.fbx'))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    for o in list(bpy.context.scene.objects):
        if o!=rig:bpy.data.objects.remove(o,do_unlink=True)
    assert len(rig.data.bones)==40
    common={k:bpy.data.materials.new(k) for k in ('TenV2','DokumaV2','MetalV2')}
    total=0
    for name in ['TenV2','Riza','Deniz','Baran','Halil','Kaoscu']:
        loc=[];allw=[];fs=[];uvs=[];mats=[]
        for side in (-1,1):
            pos=[];weights=[]
            suffix='_r' if side<0 else '_l'
            base=rig.data.bones['hand'+suffix].head_local
            J={b.name[:-2]:Vector(((b.head_local.x-base.x)*side,b.head_local.y-base.y,b.head_local.z-base.z))*1000 for b in rig.data.bones if b.name.endswith(suffix)}
            cur=len(fs)
            if name=='TenV2':skin()
            else:outfit(name)
            for i in range(cur,len(fs)):fs[i]=tuple(v+len(loc) for v in fs[i])
            loc.extend(base+Vector((side*p.x,p.y,p.z))*.001 for p in pos)
            allw.extend({k+suffix:a for k,a in w.items()} for w in weights)
        if not fs:continue
        # Parmak köklerindeki deliklerin içinden kalan bağımsız örnekleri at.
        used=sorted({j for f in fs for j in f});idx={v:i for i,v in enumerate(used)}
        me=bpy.data.meshes.new(name)
        me.from_pydata([loc[i] for i in used],[],[tuple(idx[i] for i in f) for f in fs]);me.update()
        slots=sorted(set(mats))
        for k in slots:me.materials.append(common[k])
        me.polygons.foreach_set('material_index',np.array([slots.index(k) for k in mats],dtype='i'))
        me.uv_layers.new().data.foreach_set('uv',np.array(uvs,dtype='f').ravel())
        me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=bool))
        bm=bmesh.new();bm.from_mesh(me)
        if name=='TenV2':
            print('Acik kenarlar',sum(not e.is_manifold for e in bm.edges))
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bm.to_mesh(me);bm.free();me.update()
        assert len(me.vertices)==len(used)
        o=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(o);o.parent=rig
        for b in rig.data.bones:o.vertex_groups.new(name=b.name)
        for j,v in enumerate(used):
            for k,a in allw[v].items():o.vertex_groups[k].add([j],a,'REPLACE')
        o.modifiers.new('Iskelet','ARMATURE').object=rig
        o.select_set(True)
        total+=len(me.polygons)
        print(name,len(me.polygons),'tri',slots,flush=True)
    print('Tam dosya',total,'ucgen')
    assert total<=45000
    bpy.context.view_layer.objects.active=rig;rig.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(OUT),use_selection=True,axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',
      bake_space_transform=False,mesh_smooth_type='OFF',bake_anim=False,add_leaf_bones=False)
if __name__=='__main__':generate()
