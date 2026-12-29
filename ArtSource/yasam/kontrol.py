"""Blender -b -P ArtSource/yasam/kontrol.py -- <çalışma klasörü> Kopek|Kedi|Kuslar"""
import bpy
import sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
import math

folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
ad=sys.argv[sys.argv.index('--')+2]


def al(dosya):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.wm.fbx_import(filepath=str(folder/(dosya+".fbx")),anim_offset=0,import_colors="LINEAR")
    return list(bpy.context.scene.objects)


def kemik(ad):
    return {b.name:(b.parent.name if b.parent else '',np.array(b.matrix_local)) for b in bpy.data.objects[ad].data.bones}


if ad=="Kopek" and (folder/"Asil.fbx").exists():
    al("Asil")
    eski=kemik(ad)
objs=al(ad)
if ad=="Kopek" and "eski" in globals():
    yeni=kemik(ad)
    assert eski.keys()==yeni.keys()
    assert all(eski[k][0]==yeni[k][0] and np.allclose(eski[k][1],yeni[k][1],atol=1e-6) for k in eski)
    print("Ayni iskelet",len(yeni))
for o in objs:
    if o.type!='MESH':
        continue
    print(o.name,len(o.data.loop_triangles))
    assert o.data.uv_layers.active
    if ad!="Kuslar":
        assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.001 for v in o.data.vertices)
        o.hide_render=not o.name.endswith('Govde')

sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=5
sc.cycles.max_bounces=2
sc.cycles.use_denoising=True
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.render.resolution_x,sc.render.resolution_y=800,580
sc.render.resolution_percentage=100
w=bpy.data.worlds.new("Gün")
sc.world=w
w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(.49,.59,.72,1)
w.node_tree.nodes["Background"].inputs[1].default_value=.62
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
zemin=bpy.data.materials.new("Zemin")
zemin.diffuse_color=(.19,.20,.195,1)
bpy.context.object.data.materials.append(zemin)
for x,y,z,e,r in [(2,-3,3,216,2),(-2,2,3,330,2),(-1,-2,1.5,40,1)]:
    bpy.ops.object.light_add(type='AREA',location=(x,y,z))
    a=bpy.context.object
    a.data.energy=e
    a.data.size=r
    a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam


def boya(renk):
    m=bpy.data.materials.new(renk)
    m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF")
    ek=m.node_tree.nodes.new
    bag=m.node_tree.links.new
    def doku(k,srgb=False):
        i=ek('ShaderNodeTexImage')
        i.image=bpy.data.images.load(str(folder/(k+'.png')),check_existing=True)
        if not srgb:
            i.image.colorspace_settings.name='Non-Color'
        return i
    bag(doku(renk,True).outputs[0],b.inputs['Base Color'])
    if ad!='Kuslar':
        a=ek("ShaderNodeNormalMap")
        bag(doku(ad+"Normal").outputs[0],a.inputs["Color"])
        bag(a.outputs[0],b.inputs["Normal"])
        p=doku(ad+"Parlak")
        p.image.alpha_mode="CHANNEL_PACKED"
        q=ek("ShaderNodeMath")
        q.operation="SUBTRACT"
        q.inputs[0].default_value=1
        bag(p.outputs[1],q.inputs[1])
        bag(q.outputs[0],b.inputs["Roughness"])
        q=ek("ShaderNodeSeparateColor")
        bag(p.outputs[0],q.inputs[0])
        bag(q.outputs[0],b.inputs["Metallic"])
    for o in objs:
        if o.type=='MESH':
            for s in o.material_slots:
                s.material=m


def kare(k,p,t,f=55):
    cam.location=p
    cam.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=f
    sc.render.filepath=str(folder/(ad+"-"+k+".png"))
    bpy.ops.render.render(write_still=True)


if ad=="Kedi":
    r=bpy.data.objects[ad]
    assert sc.render.fps==30 and tuple(r.animation_data.action.frame_range)==(0.,415.)
    g=bpy.context.evaluated_depsgraph_get()

    def noktalar(i):
        sc.frame_set(i)
        o=bpy.data.objects["KediGovde"].evaluated_get(g)
        v=np.empty(len(o.data.vertices)*3,np.float32)
        o.data.vertices.foreach_get("co",v)
        return v.reshape(-1,3)

    for a,b in [(0,24),(25,39),(40,130),(131,203),(204,294),(295,415)]:
        v=np.array([noktalar(i) for i in range(a,b+1)])
        taban=v[:,:,2].min(1)
        print("Klip",a,b,"zemin",taban.min(),taban.max())
        assert np.isfinite(v).all() and abs(v[0]-v[-1]).max()<.0001
        assert abs(taban).max()<.003

if "lod" in sys.argv and ad in ("Kopek","Kedi"):
    boya("KopekRenk" if ad=="Kopek" else "KediSari")
    sc.frame_set(295 if ad=="Kedi" else 0)
    sc.render.resolution_x,sc.render.resolution_y=460,340
    sc.cycles.samples=3
    for suffix in ("Govde","Orta","Uzak"):
        for o in objs:
            if o.type=="MESH":
                o.hide_render=o.name!=ad+suffix
        if ad=="Kedi":
            kare(suffix,(.825,-.921,.428),(0,.015,.238))
        else:
            kare(suffix,(1.65,-2.61,.91),(0,-.155,.56))

elif ad=="Kopek":
    boya("KopekRenk")
    kare("yuz",(.49,-1.53,1.06),(0,-.687,.973),66)
    kare("yan",(3.17,0,.76),(0,-.092,.562))
    kare("on",(1.65,-2.61,.91),(0,-.155,.56))
    pb=bpy.data.objects[ad].pose.bones["Cene"]
    ax=pb.bone.matrix_local.to_3x3().inverted()@Vector((1,0,0))
    pb.rotation_mode="QUATERNION"
    pb.rotation_quaternion=Matrix.Rotation(math.radians(30),3,ax).to_quaternion()
    kare("agiz",(.76,-1.58,.88),(0,-.71,.91),68)

if ad=="Kedi" and "poz" not in sys.argv and "lod" not in sys.argv:
    bpy.context.scene.frame_set(295)
    boya("KediSari")
    kare("yuz",(.162,-.604,.343),(0,-.20,.300),66)
    kare("yan",(1.43,-.06,.286),(0,.056,.24))
    for renk in ["KediSari","KediGri","KediSiyahBeyaz"]:
        boya(renk)
        kare(renk,(.825,-.921,.428),(0,.015,.238))
if ad=="Kedi" and "lod" not in sys.argv:
    r=bpy.data.objects["Kedi"]
    print("Klip",r.animation_data.action.frame_range[:],sc.render.fps)
    sc.render.resolution_x,sc.render.resolution_y=536,396
    sc.cycles.samples=3
    boya("KediGri")
    for i in [0,9,26,32,60,137,152,225,310]:
        sc.frame_set(i)
        kare(str(i),(1.31,-.348,.31),(0,.056,.229))

if ad=="Kuslar":
    assert len(objs)==8
    boya("Kuslar")
    for o in objs:
        assert o.type=="MESH" and len(o.material_slots)==1
        attr=o.data.color_attributes.active_color
        c=np.asarray([v.color[:] for v in attr.data])
        assert np.isfinite(c).all() and c.min()>=0 and c.max()<=1.00001
        assert c[:,1].min()==0 and c[:,1].max()>.999
        if "Ucan" in o.name:
            assert c[:,0].min()==0 and c[:,0].max()>.999 and len(np.unique(c[:,0]))>2
        else:
            assert c[:,0].max()==0
        print(o.name,attr.domain,'R',np.unique(c[:,0]).round(3),'G',np.unique(c[:,1]).size)
    sc.render.resolution_x,sc.render.resolution_y=720,520
    for o in objs:
        for x in objs:
            x.hide_render=x!=o
        if o.name.endswith("Uzak"):
            continue
        b=1.41 if o.name.startswith("Karga") else 1
        if 'Duran' in o.name:
            kare(o.name,(b*.61,-b*.325,b*.20),(0,0,b*.115))
        else:
            o.location.z=.46
            kare(o.name,(b*.49,-b*.85,.46+b*.81),(0,0,.46))
