"""Kavrama.cs için Unity kök uzayında V2 anahtarları. Girdi listesi değişmez."""
import re,sys,json,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
K=D.parents[1]/'Assets/KAOS/Features/Kollar'
def angles(a):
    x,y,z,w=a
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
                     [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],
                     [2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
def q(a):
    # Kararlı matris -> quaternion dönüşümü, xyzw
    m=np.array(a);x,y,z=m
    d=np.array([[x[0]-y[1]-z[2],x[1]+y[0],x[2]+z[0],z[1]-y[2]],
                [x[1]+y[0],y[1]-x[0]-z[2],y[2]+z[1],x[2]-z[0]],
                [x[2]+z[0],y[2]+z[1],z[2]-x[0]-y[1],y[0]-x[1]],
                [z[1]-y[2],x[2]-z[0],y[0]-x[1],np.trace(m)]])
    r=np.linalg.eigh(d)[1][:,-1]
    return r if r[-1]>=0 else -r
def R(i,deg):
    a=math.radians(deg)*.5
    r=[0,0,0,math.cos(a)];r[i]=math.sin(a)
    return angles(r)
def unit(a):return a/np.linalg.norm(a)
def look(forward,up):
    f=unit(np.array(forward));x=unit(np.cross(up,f))
    return np.stack([x,np.cross(f,x),f],1)
def vec(v):
    return dict(zip("xyzw",[round(float(a),8) for a in v]))
def parse():
    data={}
    s=(K/'Models/Kavramalar.asset').read_text('utf-8-sig')
    for item in s.split('  - ad: ')[1:]:
        name=item.splitlines()[0]
        parts=[np.array([float(y.split(': ')[1]) for y in x.split(', ')]) for x in re.findall(r'{([^}]+)}',item)]
        data[name]=(parts[0]*1000,angles(parts[1]),parts[2],[angles(k) for k in parts[3:18]])
    return data
def flex(j,curl,spread=0,sol=True):
    s=1 if sol else -1
    return R(2,s*curl)@R(1,s*spread)
def digits(curls,spread,thumb):
    r=[flex(j,a,spread[i] if j==0 else 0) for i,c in enumerate(curls) for j,a in enumerate(c)]
    r.extend((R(0,thumb[0])@R(1,thumb[1])@R(2,thumb[2]),R(2,thumb[3]),R(2,thumb[4])))
    return r
def thumbfit(f,r,w,targets):
    # KAOS başparmak kemiklerinin bileğe göre mm konumları.
    p=np.array([[-23.07,-13.14,32.77],[-42.16,-28.40,46.99],[-66.87,-44.38,56.74],[-86.79,-57.25,64.59]])
    def point(a):
        m=r.copy();x=w+m@p[0];ps=[]
        for j in range(3):
            m=m@R(0,a[j*3])@R(1,a[j*3+1])@R(2,a[j*3+2])
            x=x+m@(p[j+1]-p[j]);ps.append(x)
        return (np.array(ps)-targets).ravel()
    x=np.zeros(9)
    reg=np.diag([.10,.1,.05,.32,.23,.11,.4,.28,.13])
    for i in range(32):
        y=point(x)
        jac=np.stack([(point(x+d)-y)/.2 for d in np.eye(9)*.2],axis=1)
        step=np.linalg.solve(jac.T@jac+reg@reg+.03*np.eye(9),-jac.T@y-reg@reg@x)
        x+=np.clip(step,-9,9)
        x=np.maximum(np.minimum(x,[60,52,81,18,32,44,13,16,38]),[-65,-55,-52,-18,-32,-60,-13,-16,-73])
    f=f.copy()
    f[12:]=[R(0,a)@R(1,b)@R(2,c) for a,b,c in x.reshape(3,3)]
    return f
def build():
    src=parse();out=[]
    def add(name,sol,wrist,rot,elbow,rotations):
        assert len(rotations)==15
        out.append(dict(ad=name,sol=sol,bilek=vec(np.array(wrist)*.001),yon=vec(q(rot)),dirsek=vec(unit(np.array(elbow))),parmak=[vec(q(a)) for a in rotations]))
    w,r,e,f=src['Tufek/Tufek_SagEl']
    r=R(1,-13)@r
    w=w+np.array([4,7,-9])
    f[:3]=[flex(0,a,13 if j==0 else 0,False) for j,a in enumerate((11,51,28))]
    f[-3:]=[R(0,6)@R(1,-2)@R(2,-50),R(2,23),R(2,50)]
    add('Tufek_Tetik_SagEl',False,w,r,e,f)
    f=f.copy();f[:3]=[flex(0,28,31,False),flex(1,3,0,False),flex(2,4,0,False)]
    add('Tufek_Duz_SagEl',False,w,r,e,f)
    w,r,e,f=src['Tufek/Tufek_SolEl']
    f[-3:]=[R(0,4)@R(1,26)@R(2,44),R(2,-20),R(2,-34)]
    w=w+[0,8,0]
    f=thumbfit(f,r,w,[[-38,49,285],[-26,67,305],[-12,72,323]])
    add('Tufek_Yan_SolEl',True,w,r,e,f)
    up=look([-.29,.12,.95],[-.17,-.97,0])
    palm=np.array([-66,-19,4])
    w=np.array([-6,6,266])-up@palm
    f=digits([(36,52,35),(32,48,41),(34,57,42),(41,59,39)],[4,1,-3,-6],[9,19,55,-9,-28])
    f=thumbfit(f,up,w,[[-40,32,289],[-36,56,306],[-21,68,322]])
    add("Tufek_Alt_SolEl",True,w,up,e,f)
    w,r,e,f=src['Tabanca/Tabanca_SagEl']
    r=R(1,-10)@r;w=w+[6,2,0]
    f[:3]=[flex(0,a,4 if j==0 else 0,False) for j,a in enumerate((18,47,18))]
    add('Tabanca_SagEl_V2',False,w,r,e,f)
    w,r,e,f=src['Tabanca/Tabanca_SolEl']
    f[-3:]=[R(0,1)@R(1,6)@R(2,3),R(2,-9),R(2,-4)]
    r=R(1,31)@R(0,-14)@r
    w=np.array([-41,-60,15])-r@np.array([-91,-3,33])
    f=digits([(37,54,43),(38,59,47),(45,52,48),(47,59,42)],[1,0,-2,-5],[5,2,15,-2,-5])
    f=thumbfit(f,r,w,[[-37,-19,-26],[-33,-15,3],[-26,-11,27]])
    add('Tabanca_SolEl_V2',True,w,r,e,f)
    for name in ('Tufek','Tabanca'):
        w,r,e,f=src[name+'_Sarjor_SolEl']
        if name=='Tufek':
            r=R(1,24)@r
            w=np.array([-30,-132,120])-r@np.array([-91,-3,33])
            f=digits([(31,60,36),(36,61,42),(41,68,42),(44,76,45)],[3,0,-2,-4],[15,1,30,-25,-31])
            f=thumbfit(f,r,w,[[-18,-107,58],[9,-101,52],[24,-108,66]])
        add(name+'_Sarjor_V2_SolEl',True,w,r,e,f)
    for name,w,tilt,targets in [
        ('Tufek_Kurma_SolEl',[-46,75,-26],-13,[[-25,46,-59],[-23,22,-77],[-22,3,-90]]),
        ('Tabanca_Surgu_SolEl',[-67,53,5],-9,[[-26,24,-46],[-25,2,-22],[-27,-3,2]])]:
        r=R(1,tilt)@R(2,9)@R(1,180)
        f=digits([(68,82,37),(77,73,38),(76,74,35),(74,86,39)],[2,0,-3,-4],[2,1,20,-5,-18])
        f=thumbfit(f,r,np.array(w),targets)
        add(name,True,w,r,[-.73,-.27,-.62],f)
    return out
if __name__=='__main__':
    out=build()
    for k in out:
        assert abs(np.linalg.norm(list(k['yon'].values()))-1)<1e-6
        assert all(abs(np.linalg.norm(list(a.values()))-1)<1e-6 for a in k['parmak'])
    (D/'KavramalarV2.json').write_text(json.dumps(dict(liste=out),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(out),'poz')
