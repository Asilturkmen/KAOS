"""Dört karakteri aynı ölçekte karşılaştırır ve kaynak kemiklerini doğrular."""
import sys,bpy,math
from pathlib import Path
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(D/'ArtSource/insan'))
from oyuncu import BASE,K
OUT=D/'Logs/Kareler/karakter'
OUT.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def surface(mat,path):
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get("Principled BSDF")
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path),check_existing=True)
    tree.links.new(tex.outputs[0],bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value=.69
    bs.inputs["Specular IOR Level"].default_value=.23

def R(axis,a):return Matrix.Rotation(a,4,axis)
def turn(b,m,absolute=True):
    bone=rig.pose.bones[b]
    basis=bone.bone.matrix_local if absolute else bone.matrix
    bone.matrix=Matrix.Translation(bone.head)@m@basis.to_3x3().to_4x4()
    bpy.context.view_layer.update()
def pose(sword):
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    for s,q in ((1,'_l'),(-1,'_r')):
        wrist=R('Y',s*1.32)@R('X',s*.97)
        turn('upperarm'+q,R('Y',s*1.30))
        turn('lowerarm'+q,R('Z',-s*.31)@R('Y',s*1.32))
        if sword and s==-1:
            turn('upperarm_r',R('Z',.30)@R('Y',-1.12))
            wrist=R('Z',.97)@R('Y',.09)@R('X',-1.03)
            turn('lowerarm_r',R('Z',.97)@R('Y',.09)@R('X',-.53))
        turn('hand'+q,wrist)
        for f in ('index','middle','ring','pinky'):
            for j in (1,2,3):
                angle=(1.05,1.24,1.04)[j-1] if sword and s==-1 else (.22,.37,.21)[j-1]
                turn(f+'_0'+str(j)+q,wrist@R('Y',s*angle)@wrist.inverted(),False)

sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.world=bpy.data.worlds.new('Studyo');sc.world.color=(.31,.37,.44)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def point(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,energy,size,col in [((-2,-3,3.7),275,2.1,(1,.85,.71)),((2,-2,2),115,2,(.77,.91,1)),((1.5,1.7,3),345,1.8,(.82,.92,1))]:
    bpy.ops.object.light_add(type="AREA",location=loc)
    o=bpy.context.object;o.data.color=col;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;point(o,(0,0,1.2))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
floor=bpy.data.materials.new("Zemin");floor.diffuse_color=(.135,.185,.216,1)
bpy.context.object.data.materials.append(floor)
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'

def read(path):
    bpy.ops.import_scene.fbx(filepath=str(path))
    return next(o for o in bpy.context.selected_objects if o.type=='ARMATURE')
for ad,x,y,angle in [('Deniz',-1.18,.12,.19),('Riza',-.415,-.25,.07),('Baran',.415,.20,-.11),('Halil',1.18,0,-.24)]:
    name='Oyuncu_'+ad
    base=read(K/'Models'/(BASE[ad]+'.fbx'))
    source={b.name:(b.parent.name if b.parent else None,b.head_local.copy(),b.matrix_local.to_quaternion()) for b in base.data.bones}
    for o in list(bpy.context.selected_objects):bpy.data.objects.remove(o,do_unlink=True)
    rig=read(K/'Models/Oyuncular'/(name+'.fbx'))
    scale=1.055 if ad=='Baran' else 1
    assert len(rig.data.bones)==len(source)==57
    error=0;angle_error=0
    for b in rig.data.bones:
        parent,h,r=source[b.name]
        assert (b.parent.name if b.parent else None)==parent
        error=max(error,(h*scale-b.head_local).length)
        angle_error=max(angle_error,1-abs(b.matrix_local.to_quaternion().dot(r)))
    print(ad,'Joints max error',error,angle_error,flush=True)
    assert error<.0001 and angle_error<.0001
    meshes=sorted((o for o in bpy.context.selected_objects if o.type=='MESH'),key=lambda o:o.name)
    assert len(meshes)==3
    for i,o in enumerate(meshes):
        me=o.data
        o.hide_render=i!=0
        assert o.find_armature()==rig and len(me.materials)==1 and len(me.uv_layers)==1
        assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.002 for v in me.vertices)
        assert len(me.polygons)<=22000
        assert set(g.name for g in o.vertex_groups)==set(source)
        assert all(math.isfinite(c) for v in me.vertices for c in v.co)
        assert all(-.001<c<1.001 for l in me.uv_layers[0].data for c in l.uv)
        print(ad,i,len(me.polygons),'tris',len(me.vertices),'vertices',flush=True)
    surface(meshes[0].data.materials[0],K/"Textures/Oyuncular"/(name+"_body_color.png"))
    pose(False)
    turn("Head",R('Z',-angle*.66))
    rig.rotation_euler.z=angle
    rig.location+=Vector((x,y,0))
sc.render.resolution_x=1440;sc.render.resolution_y=960
sc.cycles.samples=7
cam.location=(.25,-8,1.5);point(cam,(0,0,.97))
cam.data.ortho_scale=3.28
sc.render.filepath=str(OUT/'Tayfa.png')
bpy.ops.render.render(write_still=True)
