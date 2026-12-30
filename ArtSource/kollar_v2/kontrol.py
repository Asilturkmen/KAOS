"""Blender'da FBX ve Kavrama.cs veri uyumluluğu denetimi."""
import bpy,bmesh,math,sys,json,struct
from pathlib import Path
D=Path(__file__).resolve().parent
K=D.parents[1]/'Assets/KAOS/Features/Kollar'
def read(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(K/'Models'/name))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    return {b.name:(b.parent.name if b.parent else '',b.head_local.copy(),b.matrix_local.to_quaternion()) for b in rig.data.bones}
source=read('Kollar.fbx')
output=read('KollarV2.fbx')
assert source.keys()==output.keys() and len(source)==40
dist=angle=0
for key,(parent,pos,r) in output.items():
    old,center,q=source[key]
    assert old==parent
    dist=max(dist,(pos-center).length)
    angle=max(angle,1-abs(r.dot(q)))
print("40 kemik, sapma (m)",dist,"yon 1-|dot|",angle)
assert dist<1e-5 and angle<1e-5
counts={};materials=set()
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    me=o.data
    assert o.find_armature()
    assert len(me.uv_layers)==1
    assert all(-.0001<=v<=1.0001 for l in me.uv_layers[0].data for v in l.uv)
    assert all(len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.0002 for v in me.vertices)
    assert all(math.isfinite(x) for v in me.vertices for x in v.co)
    assert all(g.name in output for g in o.vertex_groups)
    me.calc_loop_triangles()
    counts[o.name]=len(me.loop_triangles)
    materials.update(m.name for m in me.materials)
    for v in me.vertices:
        suffix='_r' if v.co.x<0 else '_l'
        assert all(o.vertex_groups[g.group].name.endswith(suffix) for g in v.groups)
    if o.name=='TenV2':
        bm=bmesh.new();bm.from_mesh(me)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        bm.free()
assert set(counts)=={'TenV2','Baran','Riza','Halil','Deniz','Kaoscu'}
assert materials=={'TenV2','MetalV2','DokumaV2'}
print(counts,sum(counts.values()),materials,flush=True)
assert sum(counts.values())<=45000
for tex in ('TenV2','TenNormalV2','TenMaskeV2','DokumaV2','DokumaNormalV2','DokumaMaskeV2','EldivenV2','EldivenNormalV2'):
    with (K/'Textures/V2'/(tex+'.png')).open('rb') as img:
        dims=struct.unpack('>II',img.read(24)[16:24])
    assert dims==((4096,4096) if tex.startswith('Ten') else (2048,2048))
poses=json.loads((D/'KavramalarV2.json').read_text('utf-8'))['liste']
assert len({p['ad'] for p in poses})==len(poses)==10
for p in poses:
    assert len(p['parmak'])==15 and set(p)=={'ad','sol','bilek','yon','dirsek','parmak'}
    for q in [p['yon'],p['dirsek']]+p['parmak']:
        assert abs(sum(v*v for v in q.values())-1)<.00001
print('8 doku, 10 poz, 150 parmak donusu. OK')
