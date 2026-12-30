"""FBX'i yeniden içeri alır, ağırlıkları sınar, dört oyun dışı önizleme üretir.
blender -b --factory-startup -P ArtSource/insan/oyuncu_bak.py -- Riza [on arka yuz katana]
"""
import sys,bpy,math
from pathlib import Path
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parents[2]
K=D/"Assets/KAOS/Features/Insanlar"
OUT=D/"Logs/Kareler/karakter"
OUT.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index("--")+1:]
ad=args[0]; name='Oyuncu_'+ad
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(K/"Models/Oyuncular"/(name+".fbx")))
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==57
def surface(mat,path):
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get("Principled BSDF")
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(path),check_existing=True)
    tree.links.new(tex.outputs[0],bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value=.69
    bs.inputs["Specular IOR Level"].default_value=.23
for i in range(3):
    o=sc.objects['Insan_LOD'+str(i)]
    o.hide_render=i!=0
    assert o.find_armature()==rig and len(o.data.materials)==1
    assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.002 for v in o.data.vertices)
    assert len(o.data.polygons)<=22000
    print(name,i,len(o.data.polygons),'tri',len(o.data.vertices),'vert',len(o.vertex_groups),'groups',flush=True)
surface(sc.objects['Insan_LOD0'].data.materials[0],K/"Textures/Oyuncular"/(name+"_body_color.png"))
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
        if sword and s==-1:
            turn('thumb_01_r',wrist@R('Z',-.52)@R('X',.31)@wrist.inverted(),False)
            turn('thumb_02_r',wrist@R('Z',-.59)@wrist.inverted(),False)
            katana(wrist)
def katana(wrist):
    src=K.parent/"Silahlar"
    bpy.ops.import_scene.fbx(filepath=str(src/'Models/SilahModelleri.fbx'))
    meshes=list(bpy.context.selected_objects)
    obj=next(o for o in meshes if o.name=="Katana")
    obj.data.transform(obj.matrix_world);obj.parent=None
    for o in meshes:
        if o!=obj:bpy.data.objects.remove(o,do_unlink=True)
    for mat in obj.data.materials:surface(mat,src/'Textures/antique_katana_01_diff_2k.jpg')
    c=rig.pose.bones["hand_r"].head
    f=(rig.data.bones["middle_01_r"].head_local-rig.data.bones["hand_r"].head_local).length/.095
    palm=c+wrist@(Vector((-.071,-.003,-.036))*f)
    obj.matrix_world=rig.matrix_world@Matrix.Translation(palm)@wrist@Matrix.Translation((0,-.118,0))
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
h={'Baran':1.965,'Deniz':1.747,'Riza':1.85,'Halil':1.86}[ad]
pose(False)
for shot in args[1:] or ['on','arka','yuz','katana']:
    cam.location=(.6,-6,h*.87);center=(0,0,h*.5)
    w,y,span=490,800,h*1.12
    if shot=='arka':cam.location=(-.52,6,h*.87)
    if shot=='yuz':
        z=rig.pose.bones["lid_top_r"].head.z
        cam.location=(-1.92,-5,z+.38);center=(0,0,z-.045)
        w,y,span=610,610,.51
    if shot=='katana':
        pose(True)
        cam.location=(2.7,-5,h*.91);center=(-.13,-.12,h*.54)
        w,y,span=760,820,h*1.18
    point(cam,center);cam.data.ortho_scale=span
    sc.render.resolution_x=w;sc.render.resolution_y=y
    sc.render.filepath=str(OUT/(ad+'_'+shot+'.png'));bpy.ops.render.render(write_still=True)
