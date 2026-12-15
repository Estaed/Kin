"""Local Cycles material comparison for a frame read back by cast.py."""
from pathlib import Path
import sys,json,math,time
import bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
base=root/'.tmp/cast'
out=root/'qa'/sys.argv[sys.argv.index('--')+1]
info=json.loads((base/'geometry.json').read_text())
both=np.fromfile(base/'both.bin',dtype='<f4').reshape(2,27,33,193,3).astype(float)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for device in prefs.devices:device.use=device.type=='OPTIX' and '5060' in device.name
devices=[d.name for d in prefs.devices if d.use]
if not devices:raise RuntimeError('No RTX OptiX device')
print('Device',devices,flush=True)
scene.cycles.device='GPU'
scene.cycles.samples=28
scene.cycles.use_denoising=True
scene.cycles.max_bounces=8
scene.cycles.transparent_max_bounces=12
scene.cycles.transmission_bounces=6
scene.render.resolution_x=1440;scene.render.resolution_y=810
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=bpy.data.worlds.new('Dark water')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.043,.085,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.4

def item(name,data):
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj);return obj
def point(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,power,color,size):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size=size;data.size_y=.75
    data.energy=power;data.color=color
    o=item(name,data);o.location=xyz;point(o,(0,0,0))
light('Window',(-2.4,3.4,2.2),265,(.71,.91,1),4.9)
light('Rim',(1.8,2,-2.5),320,(.98,.85,.61),4.4)
light('Strip',(2.3,-2.8,.9),145,(.29,.68,1),3.5)
camdata=bpy.data.cameras.new('Macro')
camera=item('Camera',camdata);camera.location=(0,0,9)
point(camera,(0,0,0));camdata.type='ORTHO';camdata.ortho_scale=10
scene.camera=camera
def material(name,rgb,trans=0,emit=0,opacity=1,rough=.19,metal=.16):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree;shader=nt.nodes['Principled BSDF']
    for key,v in [('Base Color',(*rgb,1)),('Metallic',metal),('Transmission Weight',trans),('Roughness',rough),('IOR',1.38),
                  ('Coat Weight',.38),('Coat Roughness',.09),('Emission Color',(*rgb,1)),('Emission Strength',emit)]:
        shader.inputs[key].default_value=v
    if opacity<1:
        mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=opacity
        nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
        nt.links.new(shader.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
    return m
def wire(name,mat,splines,radius):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D';c.resolution_u=1;c.bevel_resolution=1
    c.bevel_depth=radius
    for path in splines:
        s=c.splines.new('POLY');s.points.add(len(path)-1)
        loc=np.ones((len(path),4),dtype='f');loc[:,:3]=path
        s.points.foreach_set('co',loc.ravel())
    c.materials.append(mat);return item(name,c)
def ball(pos,radius,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=24,radius=radius,location=pos)
    o=bpy.context.object;o.data.materials.append(mat)
    o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),dtype=bool))
def grid(name,points,mat):
    mesh=bpy.data.meshes.new(name)
    faces=[(v*193+u,v*193+u+1,v*193+u+194,v*193+u+193) for v in range(32) for u in range(192)]
    mesh.from_pydata(points.reshape(-1,3).tolist(),[],faces)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    mesh.materials.append(mat);return item(name,mesh)
black=material('Pupil',(.002,.007,.015),rough=.06,metal=.02)
pearl=material('Calcium',(.81,.92,1),emit=.72)
for j,mesh in enumerate(both):
    mesh*=info['bodies'][j]['lengthPx']
    mesh-=(960,540,0);mesh*=10/1920
    rgb=[(.033,.42,.72),(.99,.22,.048)][j]
    bright=[(.35,.93,1),(1,.63,.22)][j]
    tissue=material('Sail',rgb,.44,.025,.56,.22)
    globe=material('Hyaline',rgb,.74,.055,.84,.135)
    core=material('Marrow',rgb,.15,.61,.94)
    rib=material('Vessels',bright,.1,.62,.92)
    line=material('Membrane',bright,.25,.34,.74)
    for k in range(9):
        grid(f'{j} surface {k}',mesh[k],core if k==7 else globe if k>=6 else tissue)
    rims=[];veins=[]
    for k,m in enumerate(mesh[:6]):
        if k in [2,3]:
            rims.append(m[-1]);veins.extend([m[:,u] for u in range(1,192,5)])
        else:
            rims.extend([m[:,-1],m[-1]])
            veins.extend(list(m[::2]))
    wire('Hem',rib,rims,.0025)
    wire('Rays',line,veins,.0016)
    wire('Cilia',line,[s[16] for s in mesh[10:]],.0017)
    wire('Axis',pearl,[mesh[7][16,:160]],.0045)
    wire('Spiracles',rib,[mesh[7][:,u] for u in range(42,155,6)],.0038)
    eye=mesh[9,16,96]
    ball(eye,.061,rib);ball(eye+(0,0,.033),.044,black);ball(eye+(-.012,.014,.076),.009,pearl)
    ball(mesh[7,12,43],.048,material('Heart',(1,.245,.09),emit=1.1))
scene.render.filepath=str(out/'optix.png')
start=time.perf_counter()
bpy.ops.render.render(write_still=True)
report=dict(device=devices,backend=prefs.compute_device_type,version=bpy.app.version_string,engine=scene.render.engine,
            samples=scene.cycles.samples,objects=len(scene.objects),seconds=round(time.perf_counter()-start,2))
print(report)
(out/'optix.json').write_text(json.dumps(report,indent=2))
