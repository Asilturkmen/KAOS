"""Kangal kırması. Blender -b -P ArtSource/kopek/kopek.py -- <çalışma klasörü>
Ardından sistem Python'uyla ArtSource/yasam/atlas.py <çalışma klasörü> Kopek.
Gövde +y yönünde modellenir. Birim metre. Kemikler KopekGovde.cs ile ortaktır.
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from yontu import *
from yasam import deri

klasor = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- iskelet (sağ taraf, sol aynası)
B = {"Kalca": ((0, -.43, .70), (0, -.10, .735)), "Bel": ((0, -.10, .735), (0, .16, .72)), "Gogus": ((0, .16, .72), (0, .38, .79)), "Boyun": ((0, .38, .79), (0, .60, 1.00)),
     "Kafa": ((0, .60, 1.00), (0, .95, .945)), "Cene": ((0, .665, .935), (0, .90, .885)), "Kuyruk1": ((0, -.52, .75), (0, -.655, .86)), "Kuyruk2": ((0, -.655, .86), (0, -.62, 1.03)), "Kuyruk3": ((0, -.62, 1.03), (0, -.41, 1.00)),
     "OnUst_r": ((.105, .325, .655), (.118, .225, .425)), "OnAlt_r": ((.118, .225, .425), (.112, .265, .145)), "OnPati_r": ((.112, .265, .145), (.112, .33, .02)),
     "ArkaUst_r": ((.095, -.41, .66), (.122, -.275, .42)), "ArkaAlt_r": ((.122, -.275, .42), (.112, -.505, .225)), "ArkaPati_r": ((.112, -.505, .225), (.112, -.435, .02)), "Kulak_r": ((.096, .592, 1.080), (.182, .624, .955))}
PARENT = {"Kalca": None, "Bel": "Kalca", "Gogus": "Bel", "Boyun": "Gogus", "Kafa": "Boyun", "Cene": "Kafa", "Kuyruk1": "Kalca", "Kuyruk2": "Kuyruk1", "Kuyruk3": "Kuyruk2",
          "OnUst_r": "Gogus", "OnAlt_r": "OnUst_r", "OnPati_r": "OnAlt_r", "ArkaUst_r": "Kalca", "ArkaAlt_r": "ArkaUst_r", "ArkaPati_r": "ArkaAlt_r", "Kulak_r": "Kafa"}
BONES, PAR = {}, {}
for n, (a, b) in B.items():
    BONES[n] = (np.array(a), np.array(b)); PAR[n] = PARENT[n]
    if n.endswith("_r"):
        s = np.array([-1, 1, 1]); BONES[n[:-2] + "_l"] = (np.array(a) * s, np.array(b) * s); p = PARENT[n]; PAR[n[:-2] + "_l"] = p[:-2] + "_l" if p.endswith("_r") else p


def coat(P):
    Q = mirror(P)
    x,y,z = Q[...,0], Q[...,1], Q[...,2]
    d = ellipsoid(P, (0,.177,.657), (.166,.311,.213))
    d = smin(d, ellipsoid(P, (0,-.110,.696), (.125,.345,.137)), .086)
    d = smin(d, ellipsoid(P, (0,-.398,.680), (.147,.18,.161)), .073)
    # Omuz, sternum, baldır ve bilek çıkıntıları
    d = smin(d, tube(Q, [(.096,.242,.765,.081),(.111,.324,.650,.086),(.113,.235,.438,.052),
        (.114,.255,.26,.035),(.112,.265,.15,.037),(.112,.287,.070,.031)], 3, (.85,1,1)), .039)
    d = smin(d, ellipsoid(Q, (.055,.354,.597), (.074,.115,.132)), .042)
    d = smin(d, ellipsoid(Q, (.124,.239,.685), (.048,.092,.131)), .026)
    d = smin(d, ellipsoid(Q, (.11,-.402,.593), (.079,.148,.167)), .049)
    d = smin(d, tube(Q, [(.109,-.356,.599,.114),(.121,-.297,.441,.077),(.12,-.350,.35,.055),
        (.112,-.501,.225,.034),(.112,-.493,.155,.027),(.112,-.464,.060,.033)], 3,(.71,1,1)), .027)
    d = smin(d, ellipsoid(Q, (.114,-.399,.436),(.053,.075,.094)), .035)
    for py in (.310,-.441):
        paw = ellipsoid(Q,(.112,py,.042),(.049,.065,.041))
        for t in (-.036,-.012,.012,.036):
            paw = smin(paw,ellipsoid(Q,(.112+t,py+.050-abs(t)*.51,.026),(.015,.034,.026)),.005)
        d = smin(d,paw,.019)
    tail = tube(P,[(0,-.495,.751,.044),(0,-.617,.817,.045),(.006,-.675,.928,.052),
        (.014,-.62,1.035,.056),(.021,-.507,1.065,.048),(.036,-.414,1.018,.033),
        (.055,-.392,.957,.012)],4)
    d = smin(d,tail,.028)
    d = smin(d,tube(P,[(0,.275,.746,.177),(0,.416,.841,.151),(0,.556,.965,.123)],3),.074)
    d = smin(d,ellipsoid(P,(0,.433,.726),(.105,.078,.139)),.046)
    head = ellipsoid(P,(0,.627,1.011),(.131,.151,.115))
    head = smin(head,ellipsoid(Q,(.074,.684,.966),(.061,.090,.079)),.033)
    head = smin(head,ellipsoid(P,(0,.772,.980),(.079,.109,.061)),.021)
    # Üst dudak geride yukarı kıvrılır. Kapalı pozda çenenin iki yanını örter.
    lip = P.copy()
    lip[...,2] += .039*smooth(.728,.881,y) - .008*smooth(.857,.936,y)
    head = smin(head,box(lip,(0,.825,.979),(.066,.109,.053),.039),.020)
    head = smin(head,ellipsoid(Q,(.039,.854,.935),(.037,.078,.047)),.016)
    head = smin(head,tube(Q,[(.033,.735,1.052,.014),(.066,.732,1.058,.022),(.105,.689,1.045,.017)],3),.014)
    head = smax(head,-ellipsoid(Q,(.068,.747,1.024),(.024,.026,.019)),.009)
    head = smax(head,-box(P,(0,.833,.877),(.047,.085,.054),.020),.005)
    d = smin(d,head,.039)
    return d - .0025*wrinkle(P,7,71,4)*smooth(.15,.035,abs(y-.396))*smooth(.58,.73,z)

def ear(P):
    # Pinna katlandığında dış kenarı yüze döner.
    u = P[...,1]-.624
    k = clamp((1.102-P[...,2])/.168)
    a = .109+.050*np.sin(1.87*k)+.018*np.sin(4*k)
    w = .057*np.sqrt(np.maximum(1-k**2.9,0))+.008
    r = P[...,0]-a+.016*(u/.06)**2-.004*np.sin(80*u)
    return smax(smax(abs(u-.016*k)-w,abs(r)-(.014-.007*k),.013),
                np.maximum(.933-P[...,2],P[...,2]-1.104),.012)

def jaw(P):
    return smin(tube(mirror(P),[(.047,.656,.937,.039),(.043,.736,.911,.033),
        (.033,.794,.894,.027),(.023,.881,.881,.022)],3),
        ellipsoid(P,(0,.820,.888),(.052,.104,.034)),.014)

def tongue(P):
    q=P.copy()
    q[...,2] += .017*smooth(.72,.91,q[...,1])+.002*smooth(.006,0,abs(q[...,0]))
    return box(q,(0,.805,.926),(.029,.091,.012),.011)

def teeth(P):
    Q=mirror(P)
    d=tube(Q,[(.035,.882,.937,.010),(.036,.879,.918,.008),(.036,.874,.891,.0013)],2)
    for y in (.839,.810,.781):
        d=np.minimum(d,tube(Q,[(.038,y,.932,.009),(.038,y-.003,.913,.001)]))
    return d

def alt_dis(P):
    Q=mirror(P)
    d=tube(Q,[(.032,.863,.894,.008),(.033,.866,.907,.006),(.032,.864,.920,.001)],2)
    for y in (.834,.806,.778):
        d=np.minimum(d,tube(Q,[(.036,y,.90,.008),(.036,y,.916,.001)]))
    return d

def nose(P):
    Q=mirror(P)
    d=smin(ellipsoid(P,(0,.926,.970),(.045,.030,.026)),
           ellipsoid(Q,(.024,.933,.965),(.022,.023,.022)),.011)
    return smax(d,-ellipsoid(Q,(.024,.954,.965),(.012,.014,.008)),.004)

def eye(P):
    return ellipsoid(P,(.067,.740,1.024),(.020,.016,.014))

def claws(P):
    Q=mirror(P)
    d=1
    for py in (.310,-.441):
        for t in (-.036,-.012,.012,.036):
            b=py+.073-abs(t)*.51
            d=np.minimum(d,tube(Q,[(.112+t,b,.025,.0055),(.112+t*1.14,b+.019,.009,.001)]))
    return d

def ring(P):
    x,y,z = P[...,0],P[...,1]-.462,P[...,2]-.888
    v=.69*y-.724*z
    return np.sqrt(x*x+((.953+.046*smooth(.02,-.08,v))*v)**2),.724*y+.69*z,np.arctan2(v,x)

def collar(P):
    r,t,_=ring(P)
    return smax(abs(r-.151)-.009,abs(t)-.023,.004)

def studs(P):
    r,t,a=ring(P)
    a -= np.round(a*12/(2*np.pi))*(2*np.pi/12)
    return ellipsoid(np.stack([r*np.cos(a),r*np.sin(a),t],-1),(.159,0,0),(.006,.009,.009))

parts=[
    ("Kurk","KopekKurk",coat,(-.24,-.79,-.018),(.24,.99,1.17),.007,9650,"deri",False),
    ("Kulak","KopekMaske",ear,(.055,.53,.90),(.23,.742,1.14),.0038,364,"Kulak",True),
    ("CeneKurk","KopekKrem",jaw,(-.10,.59,.83),(.10,.95,.995),.004,660,"Cene",False),
    ("Ust","KopekEt",lambda p:box(p,(0,.824,.937),(.044,.09,.010),.01),(-.065,.70,.91),(.065,.95,.964),.004,140,"Kafa",False),
    ("Dil","KopekEt",tongue,(-.06,.68,.87),(.06,.96,.96),.003,220,"Cene",False),
    ("Dis","KopekDis",teeth,(-.062,.75,.881),(.062,.921,.96),.002,344,"Kafa",False),
    ("DisAlt","KopekDis",alt_dis,(-.056,.75,.87),(.056,.90,.94),.002,220,"Cene",False),
    ("Burun","KopekBurun",nose,(-.065,.87,.929),(.065,.98,1.016),.002,528,"Kafa",False),
    ("Goz","KopekGoz",eye,(.03,.696,.99),(.10,.78,1.065),.0015,220,"Kafa",True),
    ("Tirnak","KopekBurun",claws,(-.18,-.42,-.005),(.18,.43,.04),.003,288,"deri",False),
    ("Tasma","KopekTasma",collar,(-.19,.26,.68),(.19,.66,1.09),.004,444,"Boyun",False),
    ("Perçin","KopekMetal",studs,(-.2,.26,.68),(.20,.67,1.1),.0035,296,"Boyun",False)]
objs=sculpt(parts,deri.malzemeler(parts),str(klasor/'kopek'),globals())

def seg(P, a, b): ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1)
THICK = {"Kalca": .10, "Bel": .10, "Gogus": .17, "Boyun": .13, "Kafa": .10, "OnUst": .06, "ArkaUst": .085, "OnAlt": .035, "ArkaAlt": .035, "OnPati": .03, "ArkaPati": .03, "Kuyruk1": .045, "Kuyruk2": .055, "Kuyruk3": .05}
def skin(P):
    names = [n for n in BONES if n.split("_")[0] in THICK]; D = []
    for n in names:
        d = seg(P, *BONES[n]) - THICK[n.split("_")[0]]
        if n[-2:] in ("_r", "_l"):
            s = 1 if n.endswith("_r") else -1; d = d + np.clip(-P[:, 0] * s + .01, 0, 1) * 4
            if "Ust" in n: d = d + smooth(.60, .74, P[:, 2]) * .10
        D.append(d)
    D = np.stack(D, 1); W = np.exp(-(D - D.min(1, keepdims=True)) / .017); return {n: W[:, i] for i, n in enumerate(names)}

def agirlik(ad,bag,P):
    if bag=="deri":
        W=skin(P)
        # Kafadaki tüyler göz ve burunla aynı kemiğe kilitlenir.
        k=smooth(.58,.697,P[:,1])
        for n in W:
            W[n]=W[n]*(1-k)+k*(n=="Kafa")
        return W
    if bag=="Kulak":
        k=smooth(1.090,1.045,P[:,2])
        return {"Kulak"+("_l" if P[:,0].mean()<0 else "_r"):k,"Kafa":1-k}
    if ad=="CeneKurk":
        k=smooth(.655,.712,P[:,1])
        return {"Cene":k,"Kafa":1-k}
    return {bag:np.ones(len(P))}

hedef={"Kurk":(3060,804),"Kulak":(78,24),"CeneKurk":(210,64),
       "Ust":(44,0),"Dil":(56,0),"Dis":(0,0),"DisAlt":(0,0),"Burun":(120,36),
       "Goz":(54,0),"Tirnak":(0,0),"Tasma":(150,0),"Perçin":(0,0)}
rig=deri.iskelet("Kopek",BONES,PAR)
modeller=deri.modeller("Kopek",rig,objs,agirlik,hedef,(14000,4000,1000))
deri.atlas(modeller,klasor/"Kopek.npz",[1,.39,.22],{"KopekGoz":3,"KopekBurun":1.45})
deri.aktar("Kopek",klasor,modeller,rig)
