"""Kollar V2, Blender 5.3 ile gerçek FBX geri okuması ve 1080p pozlar."""
import sys,bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from math import pi,sin,cos
D=Path(__file__).resolve().parents[2]
if not (D/'Assets').exists():D=Path.cwd()
K=D/'Assets/KAOS/Features/Kollar'
OUT=D/'Logs/Kareler/eller';OUT.mkdir(exist_ok=True,parents=True)
T=K/'Textures/V2'
args=sys.argv[sys.argv.index('--')+1:]
small='hizli' in args
fbx=OUT/'test.fbx' if 'test' in args else K/'Models/KollarV2.fbx'
fingers=['index','middle','ring','pinky','thumb']
def tex(tree,name,srgb=False):
    t=tree.nodes.new("ShaderNodeTexImage")
    t.image=bpy.data.images.load(str(T/(name+'.png')),check_existing=True)
    if not srgb:t.image.colorspace_settings.name='Non-Color'
    return t.outputs['Color']
def material(m,ad):
    m.use_nodes=True;tree=m.node_tree;nodes=tree.nodes;link=tree.links.new
    bs=nodes.get("Principled BSDF")
    skin=m.name.startswith('TenV2');glove=skin and ad=='Kaoscu'
    key='Eldiven' if glove else 'Ten' if skin else 'Dokuma'
    col=tex(tree,key+'V2',True)
    if not glove:
        split=nodes.new('ShaderNodeSeparateColor')
        link(tex(tree,key+'MaskeV2'),split.inputs[0])
        inv=nodes.new('ShaderNodeMath');inv.operation='SUBTRACT'
        inv.inputs[0].default_value=1;link(split.outputs[0],inv.inputs[1]);link(inv.outputs[0],bs.inputs['Roughness'])
        if skin:
            tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
            tint.inputs[2].default_value={'Halil':(.88,.74,.65,1),'Deniz':(.99,.95,.99,1),'Baran':(.49,.33,.25,1)}.get(ad,(1,.98,.94,1))
            link(col,tint.inputs[1]);col=tint.outputs[0]
            if ad=='Halil':
                oil=nodes.new('ShaderNodeMixRGB');link(split.outputs[2],oil.inputs[0]);link(col,oil.inputs[1])
                oil.inputs[2].default_value=(.021,.015,.01,1);col=oil.outputs[0]
            bs.inputs['Specular IOR Level'].default_value=.28
            bs.inputs['Subsurface Weight'].default_value=.085
            bs.inputs['Subsurface Scale'].default_value=.0024
        else:link(split.outputs[1],bs.inputs['Metallic'])
    else:bs.inputs['Roughness'].default_value=.59
    link(col,bs.inputs['Base Color'])
    nm=nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value=.64 if skin and not glove else .65
    link(tex(tree,key+'NormalV2'),nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def setup(ad,shot):
    global rig,sc
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    assert len(rig.data.bones)==40
    for o in sc.objects:
        if o.type=='MESH':o.hide_render=o.name not in ('TenV2',ad)
    for m in list(bpy.data.materials):
        if m.name.startswith(('TenV2','DokumaV2','MetalV2')):material(m,ad)
    sc.render.engine='CYCLES';sc.cycles.samples=3 if small else 5;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=50 if small else 100
    sc.world=bpy.data.worlds.new('Hangar');sc.world.color=(.13,.17,.23)
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    for loc,power,size,col in [((-.64,-.1,.35),6,.29,(1,.87,.73)),((.55,-.21,.43),1.8,.43,(.71,.84,1)),((.18,.54,.2),3.4,.25,(1,.93,.83))]:
        bpy.ops.object.light_add(type='AREA',location=loc)
        o=bpy.context.object;o.data.color=col;o.data.energy=power;o.data.shape='DISK';o.data.size=size
        look(o,(0,0,0))
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.36))
    floor=bpy.data.materials.new('Zemin');floor.use_nodes=True
    floor.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.042,.061,.077,1)
    bpy.context.object.data.materials.append(floor)
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.clip_start=.008;cam.data.clip_end=25
    sc.render.filepath=str(OUT/(shot+('_test' if small else '')+'.png'))
def camera(c,target,lens=49,up=None):
    cam=sc.camera
    cam.location=c
    look(cam,target)
    if up:
        z=(Vector(c)-Vector(target)).normalized()
        x=Vector(up).cross(z).normalized();y=z.cross(x)
        cam.rotation_euler=Matrix([x,y,z]).transposed().to_euler()
    cam.data.lens=lens
def R(axis,degrees):return Matrix.Rotation(math.radians(degrees),3,axis)
def apply(name,rot,anchor=None):
    b=rig.pose.bones[name]
    b.matrix=Matrix.Translation(b.head if anchor is None else anchor)@(rot@b.bone.matrix_local.to_3x3()).to_4x4()
    bpy.context.view_layer.update()
def bend(suf,orient,rotations):
    for i,f in enumerate(fingers):
        m=orient
        for j in range(3):
            m=m@rotations[3*i+j]
            apply(f+'_0'+str(j+1)+suf,m)
def display(shot):
    fist=shot=='yumruk'
    clothes=shot not in ('acik','yumruk')
    for side,suf in ((-1,'_r'),(1,'_l')):
        sign=-side
        origin=Vector((.092*sign if fist else .102*sign,-.051 if fist else -.076,.009))
        rot=R('Z',90*side-6*sign)@R('X',32 if sign>0 and fist else 14 if sign>0 else 170 if not fist else 162)
        if clothes:
            origin=Vector((sign*.106,0,.016*sign))
            rot=R('Z',side*90-9*side)@R('X',-12 if side==1 else 27)
        wrist=rig.data.bones['hand'+suf].head_local
        shoulder=rig.data.bones['upperarm'+suf].head_local
        apply('upperarm'+suf,rot,origin+rot@(shoulder-wrist))
        turns=[]
        for i,ang in enumerate(((71,99,65),(78,102,69),(81,105,67),(83,105,67)) if fist else ((4,8,5),(7,11,6),(10,14,7),(12,17,9))):
            for j,a in enumerate(ang):
                turns.append(R('Y',side*a)@R('Z',side*((1,0,-1,-2) if fist else (-9,-2,5,14))[i] if j==0 else 0))
        if fist:turns.extend([R('X',65)@R('Y',side*43)@R('Z',side*32),R('Y',-side*13),R('Y',-side*39)])
        else:turns.extend([R('Y',-side*7)@R('Z',side*4),R('Y',-side*5),R('Y',-side*5)])
        bend(suf,rot,turns)
    if clothes:
        camera((.008,-.457,.443),(0,-.04,0),42,(0,1,0))
        return
    camera((.03,-.234,.421 if fist else .527),(0,.005,0),49,(0,1,0))
# Unity sol el sistemi -> Blender, model uzayının tersi.
C=Matrix(((-1.,0,0),(0,0,-1.),(0,1.,0)))
def value(a):return Vector([a[k] for k in 'xyz'])
def rotation(a):return Quaternion((a['w'],a['x'],a['y'],a['z'])).to_matrix()
def look_frame(front,up):
    z=front.normalized();x=up.cross(z).normalized()
    return Matrix([x,z.cross(x),z]).transposed()
def solve(g,offset):
    # Kol.cs'deki IK, bilek burulması ve parmak yönleri.
    sol=g['sol'];s=-1 if sol else 1;suf='_l' if sol else '_r'
    shoulder=Vector((s*.19,-.25,-.15))
    w=offset+value(g['bilek']);r=rotation(g['yon'])
    hint=value(g['dirsek'])*.6+Vector((s*.55,-1,-.1)).normalized()
    a=.2858;b=.27092
    d=w-shoulder
    if d.length>(a+b)*.985:shoulder=w-d.normalized()*(a+b)*.985
    d=w-shoulder;e=d.normalized();side=(hint-e*hint.dot(e)).normalized()
    t=max(-1,min(1,(a*a+d.length_squared-b*b)/(2*a*d.length)))
    elbow=shoulder+e*a*t+side*a*math.sqrt(1-t*t)
    axis=Vector((s,0,0));hinge=side.cross(e)
    def align(x):return look_frame(x,hinge)@look_frame(axis,Vector((0,-s,0))).transposed()
    lo=align(w-elbow)
    diff=(lo.transposed()@r).to_quaternion()
    twist=math.degrees(2*math.atan2(diff.x*s,diff.w))
    twist=(twist+180)%360-180;initial=max(-45,min(45,twist*.35))
    for key,p,m in [('upperarm',shoulder,align(elbow-shoulder)@R('X',s*initial*.5)),
                      ('lowerarm',elbow,lo@R('X',s*initial)),('burma_1',elbow,lo@R('X',s*(initial+twist)*.5)),
                      ('burma_2',elbow.lerp(w,.5),lo@R('X',s*twist)),('hand',w,r)]:
        apply(key+suf,C@m@C.transposed(),C@p)
    bend(suf,C@r@C.transposed(),[C@rotation(v)@C.transposed() for v in g['parmak']])
def weapon(shot):
    f=json.loads((D/'ArtSource/kollar_v2/KavramalarV2.json').read_text('utf8'))['liste']
    library={g['ad']:g for g in f}
    pistol=shot in ('tabanca','surgu','tabanca_yan')
    kind='Tabanca' if pistol else 'Tufek'
    bpy.ops.import_scene.fbx(filepath=str(D/'Assets/KAOS/Core/Models/Silahlar.fbx'))
    colors={'SilahPolimer':(.021,.027,.038),'SilahMetal':(.07,.085,.106),'SilahKum':(.26,.195,.127),'SilahAcik':(.28,.307,.32),
            'SilahCam':(.042,.114,.14),'SilahAksan':(.45,.27,.141),'Vizor':(.08,.105,.098)}
    offset=Vector((.125,-.15,.44) if pistol else (.145,-.185,.3))
    for o in list(bpy.context.selected_objects):
        if o.type!='MESH' or not o.name.startswith(kind+'_') or o.name.endswith(('SagEl','SolEl')):
            o.hide_render=True;continue
        o.matrix_world=Matrix.Translation(C@offset)@o.matrix_world
        for m in o.data.materials:
            m.use_nodes=True
            bs=m.node_tree.nodes.get("Principled BSDF")
            bs.inputs[0].default_value=(*colors.get(m.name,(.06,.06,.06)),1)
            bs.inputs['Metallic'].default_value=.64 if m.name=='SilahMetal' else .17
            bs.inputs['Roughness'].default_value=.38
    right='Tabanca_SagEl_V2' if pistol else 'Tufek_Duz_SagEl' if shot in ('duz','tufek') else 'Tufek_Tetik_SagEl'
    left='Tabanca_SolEl_V2' if pistol else 'Tufek_Yan_SolEl'
    left={'alt':'Tufek_Alt_SolEl','surgu':'Tabanca_Surgu_SolEl','kurma':'Tufek_Kurma_SolEl','sarjor':'Tufek_Sarjor_V2_SolEl'}.get(shot,left)
    solve(library[right],offset);solve(library[left],offset)
    if shot in ('duz','tetik','tabanca_yan'):
        camera(C@(offset+Vector((.35,.06,-.20))),C@(offset+Vector((0,-.055,-.028))),43)
    elif shot in ('alt','kurma','surgu','sarjor'):
        camera(C@(offset+Vector((-.42,.24,-.21))),C@(offset+Vector((0,-.044,.13 if shot=='alt' else .018))),34)
    elif pistol:
        camera((.055,-.016,.009),(-.104,-.37,-.18),39)
    else:
        camera((.046,.036,.02),(-.091,-.38,-.177),29)
for shot in [q for q in args if q not in ('test','hizli')] or ['acik','yumruk','tufek','tabanca','Riza','Deniz','Baran','Halil','Kaoscu']:
    ad=shot if shot in ('Riza','Deniz','Baran','Halil','Kaoscu') else 'Temel'
    setup(ad,shot)
    if shot in ('acik','yumruk') or ad!='Temel':display(shot)
    else:weapon(shot)
    bpy.ops.render.render(write_still=True)
