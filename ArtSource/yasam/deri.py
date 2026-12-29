"""Deri, UV ve ayrıntı seviyeleri. Blender Python'u."""
import bpy
import math
import numpy as np
from mathutils import Matrix


def malzemeler(parts):
    return {key:bpy.data.materials.new(key) for key in dict.fromkeys(p[1] for p in parts)}


def iskelet(ad, kemikler, ust):
    arm = bpy.data.armatures.new("Iskelet")
    rig = bpy.data.objects.new(ad,arm)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(a,b) in kemikler.items():
        e=arm.edit_bones.new(n)
        e.head,e.tail=a,b
    for n,p in ust.items():
        if p:
            arm.edit_bones[n].parent=arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig


def sec(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]


def bagla(o,agirlik,sinir,yumusat=0):
    isim=list(agirlik)
    W=np.stack(list(agirlik.values()),1)
    if yumusat:
        # Boyun ve kasıktaki kısa kenarlarda ağırlıkları aynı ağ üzerinde yay.
        src,dst=np.array([e.vertices[:] for e in o.data.edges]).T
        a,b=np.r_[src,dst],np.r_[dst,src]
        degree=np.bincount(a,minlength=len(W))[:,None].clip(1)
        W/=W.sum(axis=1,keepdims=True)
        for i in range(yumusat):
            u=np.zeros_like(W)
            np.add.at(u,a,W[b])
            W=.43*W+.57*u/degree
    np.put_along_axis(W,np.argsort(-W,axis=1)[:,sinir:],0,axis=1)
    W[W<.01]=0
    W/=W.sum(axis=1,keepdims=True)
    assert np.isfinite(W).all()
    for i,n in enumerate(isim):
        idx=np.nonzero(W[:,i])[0]
        if len(idx):
            grup=o.vertex_groups.new(name=n)
            for v in idx:
                grup.add([int(v)],float(W[v,i]),'REPLACE')


def modeller(ad, rig, parcalar, agirlik, hedef, limit, yumusat=None):
    tum=[]
    for lod,ek in ((1,"Orta"),(2,"Uzak"),(0,"Govde")):
        secilen=[]
        for k in parcalar:
            etiket=k.name.removesuffix("_Sol")
            if lod:
                sayi=hedef[etiket][lod-1]
                if not sayi:
                    continue
                o=k.copy()
                o.data=k.data.copy()
                bpy.context.collection.objects.link(o)
                sec([o])
                d=o.modifiers.new('Azalt','DECIMATE')
                d.ratio=min(1,sayi/len(o.data.loop_triangles))
                bpy.ops.object.modifier_apply(modifier=d.name)
            else:
                o=k
            P=np.array([v.co for v in o.data.vertices])
            bagla(o,agirlik(etiket,o["bag"],P),2 if lod==2 else 4,(yumusat or {}).get(etiket,(0,0,0))[lod])
            secilen.append(o)
        sec(secilen)
        bpy.ops.object.join()
        o=secilen[0]
        o.name=o.data.name=ad+ek
        o.parent=rig
        m=o.modifiers.new("Iskelet","ARMATURE")
        m.object=rig
        n=len(o.data.loop_triangles)
        print(o.name,n)
        assert n<=limit[lod],(ad,n,limit[lod])
        tum.append(o)
    return [tum[2],tum[0],tum[1]]


def atlas(objs, yol, olcekler, ayrinti=None, pay=.0018):
    # Üç LOD bir atlas paylaşır. Göz ve burun küçük olduğundan fazladan piksel alır.
    kayit=[]
    for o,s in zip(objs,olcekler):
        me=o.data
        v=np.array([p.co for p in me.vertices],np.float32)
        kayit.append(v)
        q=v.copy()
        if ayrinti:
            for p in me.polygons:
                m=me.materials[p.material_index].name
                if m in ayrinti:
                    ix=list(p.vertices)
                    q[ix]=v[ix]*ayrinti[m]
        me.vertices.foreach_set("co",(q*s).ravel())
        me.update()
    sec(objs)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(68),island_margin=pay,margin_method='FRACTION',
                             area_weight=.35,scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    pos,uv,mat=[],[],[]
    for o,v in zip(objs,kayit):
        me=o.data
        me.vertices.foreach_set("co",v.ravel())
        me.update()
        me.calc_loop_triangles()
        coords=np.array([p.uv for p in me.uv_layers.active.data],np.float32)
        for tri in me.loop_triangles:
            pos.append(v[list(tri.vertices)])
            uv.append(coords[list(tri.loops)])
            mat.append(me.materials[tri.material_index].name)
    np.savez(str(yol),pos=np.array(pos),uv=np.array(uv),mat=mat)


def aktar(ad,klasor,objs,rig=None,klip=None):
    don=Matrix.Rotation(math.pi,4,'Z')
    for o in objs:
        o.data.transform(don)
    if rig:
        rig.data.transform(don)
    if klip:
        bpy.context.view_layer.update()
        klip(rig)
    sec(([rig] if rig else [])+objs)
    bpy.ops.export_scene.fbx(filepath=str(klasor/(ad+'.fbx')),use_selection=True,
        axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',
        add_leaf_bones=False,bake_space_transform=rig is None,bake_anim=bool(klip),
        bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,
        colors_type='LINEAR')
