"""KAOS V2. Tamamı matematiksel olarak üretilen sRGB yüzeyler ve doğrusal veri haritaları.
python ArtSource/kollar_v2/atlas.py   (numpy, opencv-python)
"""
from pathlib import Path
import numpy as np, cv2, math
D=Path(__file__).resolve().parents[2]/'Assets/KAOS/Features/Kollar/Textures/V2'
D.mkdir(parents=True,exist_ok=True)
cv2.setNumThreads(3)
rng=np.random.default_rng(849)
pi=np.pi
def rgb(s):return np.array(list(bytes.fromhex(s)),np.float32)
def png(name,a):
    out=D/(name+'.png')
    tmp=D.parents[5]/'Logs/Kareler/eller'/(name+'.png')
    tmp.parent.mkdir(parents=True,exist_ok=True)
    ok,buf=cv2.imencode('.png',cv2.cvtColor(a[::-1],cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,3])
    assert ok
    if not out.exists() or out.read_bytes()!=buf.tobytes():
        tmp.write_bytes(buf.tobytes());tmp.replace(out)
    print(name,a.shape,flush=True)
def G(x):return np.exp(-x*x)
def noise(w,h,scale,yscale=None):
    a=rng.standard_normal((max(2,round(h/(yscale or scale))),max(2,round(w/scale))),dtype=np.float32)
    return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
def clip(f):return np.clip(f,0.,1.)
def byte(f):return np.clip(f,0,255).astype(np.uint8)
def blend(a,b,f):
    t=clip(f)[...,None]
    return a*(1-t)+b*t
def normal(height,amount):
    v,u=np.gradient(height)
    l=(1+(u*u+v*v)*amount**2)**-.5
    return byte(127.5+127.5*np.dstack((-u*l*amount,-v*l*amount,l)))
def raster(w,h,count,kind):
    layer=np.zeros((h,w),np.uint8)
    for j in range(count):
        x,y=rng.integers(0,w),rng.integers(0,h)
        t=rng.uniform(-1,1);q=rng.uniform(-1,1)
        if kind=='hair':
            if not (.44<x/w<.96 and y/h<.79):continue
            dx,dy=(11+23*q),-(14+32*abs(t))
        else:dx,dy=4+19*abs(q),18*t
        pts=[(x,y),(x+dx*.42+q*4,y+dy*.59),(x+dx,y+dy)]
        cv2.polylines(layer,[np.int32(pts)],False,int(rng.integers(85,247)),1,cv2.LINE_AA)
    return cv2.GaussianBlur(layer.astype(np.float32)/255,(3,3),.56)
def create_skin():
    img=np.zeros((4096,4096,3),np.uint8)
    mask=img.copy();norm=img.copy()
    for slot in range(7):
        x,y,w,h=(0,0,2048,4096) if slot==0 else (2048,(slot-1)*704,2048,704) if slot<=5 else (2048,3520,2048,576)
        u,v=np.meshgrid((np.arange(w,dtype='f')-16)/(w-32),(np.arange(h,dtype='f')-16)/(h-32))
        coarse=noise(w,h,156);soft=noise(w,h,42);grain=noise(w,h,3)
        speck=noise(w,h,1)
        pore=np.maximum(0,noise(w,h,3)-.94)**1.45
        bump=noise(w,h,8)*.125+grain*.04+speck*.034-.29*pore
        base=coarse*3.3+soft*2.3+grain*1.7+speck*2.0-2*pore
        blush=soft*.028
        height=bump
        if slot==0:
            # Dikiş altta. Üst el sırtı u=.70, avuç merkezi u=.20.
            palm=clip(.45+.72*np.cos((u-.20)*2*pi))
            hand=clip((v-.54)*12)
            hair=raster(w,h,12600,'hair')*(1-palm)
            flecks=clip((noise(w,h,6)-2.35)*1.5)
            base+=4*hand+5*palm-31*hair-14*flecks
            height+=hair*.35
            blush+=.16*hand+.16*G((v-.5)/.025)
            vein=np.zeros_like(u)
            for i,(a,b,c,d) in enumerate([(.60,.64,.64,.09),(.668,.7,.58,.11),(.84,.78,.74,.05),(.88,.77,.35,.12),(.52,.64,.40,.1),(.35,.48,.59,.08),(.71,.76,.79,.055)]):
                f=b+(a-b)*np.tanh((v-c)/d)+.008*np.sin(37*v+i)+.004*np.sin(77*v+2*i)
                line=G((u-f)/(.006+.001*np.sin(v*60)))*G((v-c)/(d*1.7))
                vein+=line
                height+=2.35*line
            # Palmaris longus, hücre kıvrımları, avuç yayları ve bilek çizgileri.
            wrinkle=np.zeros_like(u)
            for i,(a,b,c,d,r) in enumerate([(.55,.0,.19,.19,.0016),(.573,-.006,.19,.18,.0011),(.59,.01,.22,.18,.0008),
                    (.80,-.02,.18,.20,.0017),(.84,.017,.26,.14,.001),(.90,.015,.17,.16,.0017),(.876,-.02,.15,.13,.0009)]):
                arc=a+b*np.sin(u*18+i)+.002*np.sin(u*76+v*7)
                if i>=3:arc+=.13*(u-c)
                wrinkle+=G((v-arc)/r)*G(((u-c)/d)**3)
                wrinkle+=.42*G((v-arc+.004)/.0009)*G(((u-c)/d)**3)
            wrinkle+=G((u-(.115+.055*np.sin((v-.58)*12)))/.003)*G(((v-.694)/.116)**3)
            base-=15*wrinkle
            height-=1.02*wrinkle
            for i,c in enumerate([.555,.652,.748,.846]):
                red=G((u-c)/.044)*G((v-.951)/.046)
                blush+=.8*red
                base-=6*red
                for a in (.904,.927,.965):
                    line=G((v-a-.005*np.sin((u-c)*48+i))/.0018)*G((u-c)/.024)
                    height-=.42*line;base-=6*line
            thin=.12+.12*hand+.27*(1-np.abs(np.sin((u-.45)*pi*2)))**4*hand
            grime=clip((.39*coarse+.26*soft+.21*grain+.18)*clip((v-.48)*5)+.29*wrinkle)
            smooth=.285+.092*palm+.015*soft
        elif slot<6:
            # U parmak boyu, V kesit açısı. Parmak altı .125, tırnak .625.
            palm=clip(.5+.78*np.cos((v-.125)*2*pi))
            vein=np.zeros_like(u)
            base+=palm*6+4
            crease=np.zeros_like(u)
            for i,at in enumerate([[.05,.396,.712],[.05,.427,.739],[.04,.406,.715],[.055,.449,.706],[.024,.29,.673]][slot-1]):
                if i==0:continue
                a=at+.015*np.sin((v+.08)*pi*2)+.0025*soft
                f=G((u-a)/.088)
                blush+=f*(.38+.42*(1-palm));base-=7*f
                for j in range(-3,4):
                    d=(u-a)-j*.013*(1-.4*palm)-.006*np.sin(v*19+i*1.3+j*.61)
                    groove=G(d/(.0029+(.0011 if j==0 else 0)))
                    crease+=groove*(.41+.53*G(j/1.4))*(.12+.8*(G((v-.625)/.152)+palm*(j in (-1,0,1))))
            height-=1.43*crease;base-=20*crease
            tip=clip((u-.72)*4)
            blush+=.65*tip+.14
            blend0=clip((u-.035)*7)
            height=height*blend0+bump*(1-blend0)
            base=base*blend0+(3.7+grain*1.6+speck*2)*(1-blend0)
            blush=blush*blend0+.15*(1-blend0)
            # Parmak izi ve dar deri çatlakları.
            ridges=np.sin(np.sqrt(((u-.92)*2.7)**2+((v-.14)*1.35)**2+.0002)*410+soft*.4)
            height+=ridges*.091*palm*(.5+.5*tip)
            side=G((v-.37)/.089)+G((v-.87)/.089)
            thin=.27+.37*tip+.29*side
            smooth=.32+.086*palm+.038*tip+.017*soft
            grime=clip(.33*soft+.3*coarse+.31*tip+.43*crease+.085*grain)
        else:
            bed=np.broadcast_to(rgb("D59486"),(h,w,3)).copy()
            root=G((u-.5)/.29)*G(v/.167)
            bed=blend(bed,rgb("ECD1BB"),root*.49)
            edge=clip((v-.85-.115*G((u-.5)/.36))*40)
            bed=blend(bed,rgb("EEE2CA"),edge*.94)
            bed+=((.5-np.abs(u-.5))*10+base*.42-16*G((v-.038)/.022))[...,None]
            height=height*.29+noise(w,h,10,360)*.55
            img[y:,x:]=byte(bed)
            norm[y:,x:]=normal(height,.32)
            mask[y:,x:]=byte(255*np.dstack((.56+.016*soft,.26+edge*.34,clip(edge*.6+.08+grain*.12))))
            continue
        line=raster(w,h,int(w*h/100),'skin')
        height-=line*.26;base-=line*3
        col=rgb("C58E70")+base[...,None]
        col+=blush[...,None]*np.array([7,-10,-7],dtype='f')
        col+=vein[...,None]*np.array([-16,-3,3],dtype='f')
        img[y:y+h,x:x+w]=byte(col)
        norm[y:y+h,x:x+w]=normal(height,.69)
        mask[y:y+h,x:x+w]=byte(255*np.dstack((smooth-.018*grain,thin,grime)))
        print("Deri",slot,flush=True)
    # Kolun boyuna UV dikişinde iki yönü birleştir, komşu 16 pikseli mip payı olarak sar.
    for sheet in (img,norm,mask):
        gain=(.5*(1.-np.linspace(0.,1.,96,dtype='f'))**2)[None,:,None]
        left=sheet[:,16:112].astype('f');right=sheet[:,1936:2032][:,::-1].astype('f')
        sheet[:,16:112]=byte(left+(right-left)*gain)
        sheet[:,1936:2032]=byte(right+(left-right)*gain)[:,::-1]
        sheet[:,:16]=sheet[:,2016:2032]
        sheet[:,2032:2048]=sheet[:,16:32]
    png('TenV2',img);png('TenNormalV2',norm);png('TenMaskeV2',mask)

colors=['D69A26','9B9C9F','293D5E','D35A23','124448','452562','231F22','434044',
        'DE9F47','ACB0AC','20323B','181921','F3DFBA','FF8C30','732033','723C25']
def cloth():
    img=np.zeros((2048,2048,3),np.uint8);norm=img.copy();mask=img.copy()
    u,v=np.meshgrid((np.arange(512,dtype='f')-8)/496,(np.arange(512,dtype='f')-8)/496)
    def weave(u,v):return np.sin(2*pi*u*110+.4*np.sin(v*60))*.5+np.cos((u+v)*pi*135)*np.cos((u-v)*pi*86)
    for i,c in enumerate(colors):
        x=i%4*512;y=i//4*512
        tex=noise(512,512,3);fabric=weave(u,v)
        metal=i in (8,9);rib=i in (4,5)
        h=tex*.06+fabric*.16
        light=3*fabric+1.6*tex+noise(512,512,45)*2
        if rib:
            ridge=np.cos(2*pi*26*u)
            light+=ridge*8;h+=ridge*.64
        if i in (6,7,15):
            h=tex*.15+noise(512,512,11)*.14
            light=tex*3+noise(512,512,47)*3
        if i in (8,9,10,11,12,13,14):
            h*=.13;light*=.4
        if i in (0,1,2,3):
            d=np.minimum(abs(u-.018),abs(u-.982))
            h-=G(d/.008)*.7
            stitch=G((d-.011)/.004)*clip(1.35*np.sin(v*2*pi*25))
            light+=35*stitch-21*G(d/.009);h+=.65*stitch
            for j in range(5):
                a=rng.uniform(.035,.97)
                curve=v-a-.034*np.cos(u*8+j)
                light+=4*G((curve+.021)/.016)-7*G(curve/.013)
                h+=.42*G((curve+.021)/.016)-.6*G(curve/.013)
            if i==2:light-=29*clip(noise(512,512,31)-.48)
        if metal:
            brushed=noise(512,512,60,1)
            light+=brushed*5+11*np.cos(8*v);h+=brushed*.024
        col=rgb(c)+light[...,None]
        if i==10:
            X=u-.5;Y=v-.5
            a=np.arctan2(X,Y);r=np.sqrt(X*X+Y*Y)
            col+=8*np.cos(36*a)[...,None]
            col[abs(r-.461)<.004]=rgb("CB994B")
            col[(r>.426)&(r<.45)&(np.cos(60*a)>.96)]=rgb("E6DEB6")
            col[(r>.368)&(r<.449)&(np.cos(12*a)>.97)]=rgb("FFDA85")
            col[(r<.194)&(abs(np.cos(4*a))>.28+3.5*r)]=rgb("AB7850")
            for a1,l,d,c1 in [(-1.04,.265,.02,"FFF1C8"),(.98,.382,.012,"F6D176"),(2.8,.395,.006,"FF854D")]:
                t=X*np.sin(a1)+Y*np.cos(a1)
                col[(abs(X*np.cos(a1)-Y*np.sin(a1))<d)&(t>-.045)&(t<l)]=rgb(c1)
            col[r<.034]=rgb("D5A043")
        sh=.67 if metal else .59 if i==10 else .39 if i in (6,7,15) else .23
        img[y:y+512,x:x+512]=byte(col)
        norm[y:y+512,x:x+512]=normal(h,.72)
        mask[y:y+512,x:x+512]=byte(np.dstack((255*sh+tex*6,np.full_like(u,224 if metal else 0),np.zeros_like(u))))
    png('DokumaV2',img);png('DokumaNormalV2',norm);png('DokumaMaskeV2',mask)
    u,v=np.meshgrid(np.arange(2048,dtype='f')/2048,np.arange(2048,dtype='f')/2048)
    f=weave(u*3,v*3)+noise(2048,2048,2)
    h=f*.085;light=3.3*f+noise(2048,2048,32)*2.5
    for k in range(5):
        z=(v-k*704/4096)*4096/704
        t=(u-.5)*2
        stitch=G((z-.366)/.012)*clip(np.sin(t*109))
        light+=28*stitch*(u>.5)
        h+=.58*stitch*(u>.5)
    col=rgb("312D2A")+light[...,None]
    col[(u>.5)&(v>.859)]=rgb("393632")
    png("EldivenV2",byte(col));png("EldivenNormalV2",normal(h,.85))
if __name__=='__main__':
    cloth();create_skin()
