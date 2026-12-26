"""ESSENCE | Cycles virtual soundstage. Run from repository root with Blender."""
import os
os.environ.setdefault('CYCLES_METAL_SPECIALIZATION_LEVEL', '0')
import bpy as b, sys, math, random, time
from math import sin, cos, pi, exp, sqrt, radians
from mathutils import Vector, Quaternion
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:]
shot=args[0]
width, samples = map(int,args[1:3])
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES'
C=S.cycles
try:
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type=os.getenv('DEVICE','METAL')
    prefs.get_devices()
    for d in prefs.devices: d.use=d.type==prefs.compute_device_type
    if any(d.use for d in prefs.devices): C.device='GPU'
except TypeError: pass
C.samples=samples
C.use_adaptive_sampling=False
C.max_bounces=12
C.diffuse_bounces=1
C.transmission_bounces=10
C.glossy_bounces=5
C.sample_clamp_indirect=8
C.use_denoising=True
C.use_animated_seed=False
S.render.use_persistent_data=True
S.render.resolution_x=width
S.render.resolution_y=round(width*9/16)
S.render.resolution_percentage=100
S.render.image_settings.file_format='JPEG'
S.render.image_settings.quality=98
S.render.image_settings.color_mode='RGB'
S.render.fps=60
S.render.fps_base=1
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
S.world=b.data.worlds.new('Umber')
S.world.color=(.055,.038,.03)
S.render.film_transparent=False

def mat(name,color,rough=.3,metal=0,ior=1.5,glass=False):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for key,v in {'Base Color':(*color,1),'Roughness':rough,'Metallic':metal,'IOR':ior,'Transmission Weight':float(glass)}.items():p.inputs[key].default_value=v
    return m
def node(m,typ):
    return m.node_tree.nodes.new('ShaderNode'+typ)
def link(m,f,t):
    m.node_tree.links.new(f,t)
def finish(o,m):
    o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
def mesh(name,verts,faces,m):
    data=b.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    o=b.data.objects.new(name,data)
    S.collection.objects.link(o)
    return finish(o,m)
def bevel(o,amt):
    k=o.modifiers.new('Rolled lip','BEVEL')
    k.width=amt;k.segments=6
    o.modifiers.new('Polish','WEIGHTED_NORMAL')
    return o
def cylinder(name,r,z,h,m,be=.01,x=0):
    b.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=h,location=(x,0,z))
    o=b.context.object;o.name=name
    return bevel(finish(o,m),be)
def ball(name,loc,scale,m,n=48):
    b.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2,location=loc)
    o=b.context.object;o.name=name;o.scale=scale
    return finish(o,m)
def aim(o,target,roll=0):
    o.rotation_euler=((Vector(target)-o.location).to_track_quat('-Z','Y') @ Quaternion((0,0,1),roll)).to_euler()
def softbox(loc,target,w,h,power,col=(1,.91,.8)):
    b.ops.object.light_add(type='AREA',location=loc)
    o=b.context.object;aim(o,target)
    o.data.shape='RECTANGLE';o.data.size=w;o.data.size_y=h
    o.data.energy=power;o.data.color=col
    return o
b.ops.object.camera_add()
cam=S.camera=b.context.object
def camera(loc,target,lens=68,shift=0,roll=0,focus=0,fstop=1.5):
    cam.location=loc;aim(cam,target,roll)
    cam.data.lens=lens;cam.data.shift_x=shift
    cam.data.dof.use_dof=focus!=0
    cam.data.dof.focus_distance=(Vector(target)-Vector(loc)).length+focus
    cam.data.dof.aperture_fstop=fstop
    cam.data.clip_start=.01

crystal=mat('Crystal',(.996,.992,.982),.017,ior=1.515,glass=True)
nectar=mat('Nectar',(1,.55,.204),.022,ior=1.368,glass=True)
gold=mat('Gold',(.94,.61,.29),.21,1)
ink=mat('Ink',(.047,.021,.009),.3,.32)
onyx=mat('Onyx',(.016,.009,.007),.19,.25)
def grain(m,scale,amt,dist):
    n=node(m,'TexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
    bump=node(m,'Bump');bump.inputs['Strength'].default_value=amt;bump.inputs['Distance'].default_value=dist
    link(m,n.outputs[0],bump.inputs['Height']);link(m,bump.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Normal'])
grain(gold,260,.16,.0015)
def studio():
    # A luminous silk scrim fading from honey to bone
    m=mat('Dawn',(1,1,1))
    tc=node(m,'TexCoord');sep=node(m,'SeparateXYZ');ramp=node(m,'ValToRGB')
    link(m,tc.outputs[0],sep.inputs[0]);link(m,sep.outputs[1],ramp.inputs[0])
    ramp.color_ramp.elements[0].color=(.18,.068,.025,1)
    ramp.color_ramp.elements[1].color=(.63,.32,.18,1)
    ramp.color_ramp.elements.new(.48).color=(2.28,1.66,1.18,1)
    ramp.color_ramp.elements.new(.66).color=(.67,.32,.16,1)
    em=node(m,'Emission');link(m,ramp.outputs[0],em.inputs[0]);link(m,em.outputs[0],m.node_tree.nodes['Material Output'].inputs[0])
    b.ops.mesh.primitive_plane_add(size=32,location=(0,6,2),rotation=(pi/2,0,.1))
    o=finish(b.context.object,m);o.scale.y=.5

    o.rotation_euler.rotate_axis('Z',-.69)
    if shot=='silk':o.location.y=14;o.scale*=1.6
    m.cycles.emission_sampling='NONE'
    softbox((-4,-3,6),(0,0,1.5),2,5,305)
    softbox((3,1.5,4),(0,0,1.5),.52,6,460,(1,.81,.62))
    softbox((0,1,7),(0,0,1),4,2,135)
    softbox((-3,2,2),(0,0,1.6),.32,5,220)
    return o

# Cast outer envelope, inner wall, soft punt and raised meniscus
outer=[(0,.01,.01,0),(.002,.79,.43,0),(.012,.93,.49,0),(.047,1,.527,0),(.14,1.095,.57,0),(.34,1.238,.637,-.028),(.68,1.354,.711,-.042),(1,1.361,.739,-.024),(1.34,1.287,.728,.025),(1.67,1.136,.692,.11),(1.99,.926,.606,.204),(2.26,.699,.492,.267),(2.4,.53,.411,.28),(2.49,.362,.322,.265),(2.52,.278,.269,.25),(2.55,.238,.238,.25),(2.67,.234,.234,.25)]
inner=[(.265,.01,.01,0),(.25,.68,.365,-.035),(.27,.807,.432,-.046),(.327,.91,.48,-.054),(.51,1.077,.54,-.068),(.74,1.15,.577,-.063),(1,1.165,.595,-.027),(1.34,1.098,.58,.033),(1.67,.946,.54,.117),(1.99,.714,.464,.207),(2.18,.555,.38,.251),(2.28,.45,.318,.261),(2.37,.292,.239,.253),(2.41,.174,.174,.25),(2.67,.161,.161,.25)]
def spline(rows,n):
    P=np.array([rows[0],*rows,rows[-1]])
    result=[]
    for i in range(len(rows)-1):
        a,b0,c,d=P[i:i+4]
        for j in range(n):
            t=j/n
            result.append(b0+.5*t*(c-a+t*(2*a-5*b0+4*c-d+t*(3*(b0-c)+d-a))))
    return np.array([*result,rows[-1]])
def surface(rows,N,flute=False):
    z,w,d,x=rows.T[:,:,None]
    a=np.linspace(0,2*pi,N,endpoint=False)[None,:]
    u=np.sin(a);v=-np.cos(a)
    k=np.clip((2.54-z)*1.5,0,1)*np.clip(z*4,0,1)
    r=1+k*.34*u*u*v*v
    if flute:
        f=np.maximum(0,(np.abs(u)-.58)/.42)**2
        r+=.014*k*f*np.cos(66*a+3*z)
    return np.stack((x+w*u*r,d*v*r,z+0*u),axis=2).reshape(-1,3)
def lathe(name,rings,N,m):
    pts=np.concatenate(rings)
    idx=np.arange(len(pts)-N)
    nex=idx+1-(idx%N==N-1)*N
    faces=np.stack((idx,nex,nex+N,idx+N),axis=1).tolist()
    faces.extend([list(reversed(range(N))),list(range(len(pts)-N,len(pts)))])
    o=mesh(name,pts,faces,m)
    return o
def product():
    n=160 if shot=='export' else 384
    density=3 if shot=='export' else 7
    a=spline(outer,density);a[:,0]=np.maximum(a[:,0],0)
    shell=lathe('Tide | fluted crystal',[surface(a,n,True),surface(spline(inner,density)[::-1],n)],n,crystal)
    l=spline(inner[:11],density);l[:,1:3]*=.997;l[:density*3,0]+=.002
    meniscus=np.array([(2.17,.54,.368,.25),(2.164,.51,.34,.25),(2.164,.09,.07,.25)])
    juice=lathe('Parfum | meniscus',[surface(np.vstack([l,meniscus]),n)],n,nectar)
    for m in (() if shot=='export' else (crystal,nectar)):
        path=node(m,"LightPath");mix=node(m,"MixShader");through=node(m,"BsdfTransparent")
        through.inputs[0].default_value=(.82,.74,.66,1) if m==crystal else (.94,.68,.38,1)
        link(m,path.outputs["Is Shadow Ray"],mix.inputs[0]);link(m,m.node_tree.nodes["Principled BSDF"].outputs[0],mix.inputs[1]);link(m,through.outputs[0],mix.inputs[2])
        link(m,mix.outputs[0],m.node_tree.nodes["Material Output"].inputs[0])
    x=.25
    cylinder('Foot ring',.32,2.553,.09,gold,.016,x)
    cylinder('Collar',.271,2.675,.168,gold,.012,x)
    for i in range(3):cylinder('Fillet',.276,2.63+i*.022,.011,gold,.005,x)
    cylinder('Shadow gap',.25,2.776,.044,onyx,.006,x)
    cylinder('Crown ring',.396,2.826,.08,gold,.019,x)
    cap=[(2.84,.22,.21,.25),(2.853,.405,.325,.25),(2.9,.52,.386,.239),(3.06,.661,.47,.198),(3.215,.668,.479,.178),(3.33,.563,.421,.173),(3.416,.34,.279,.19),(3.452,.025,.02,.2)]
    lathe('River stone',[surface(spline(cap,density),128)],128,onyx)
    font=b.data.fonts.load(str(root/'blender/fonts/CormorantGaramond.ttf'))
    for word,z,w,spacing in [('ESSENCE',1.14,1.41,1.18),('EAU DE PARFUM',.864,.85,1.29)]:
        b.ops.object.text_add()
        o=b.context.object;o.name=word;o.data.body=word;o.data.font=font;o.data.align_x='CENTER';o.data.align_y='CENTER'
        o.data.space_character=spacing;o.data.resolution_u=10;o.data.extrude=.002
        b.context.view_layer.update()
        o.data.size=w/o.dimensions.x
        b.ops.object.convert(target='MESH')
        for v in o.data.vertices:
            X,Z,Y=v.co;Z+=z
            row=[np.interp(Z,a[:,0],col) for col in a.T]
            _,W,D,X0=row;u=(X-X0)/W
            for _ in range(6):u=(X-X0)/W/(1+.34*u*u*(1-u*u))
            v.co=(X,-D*sqrt(1-u*u)*(1+.34*u*u*(1-u*u))-.004-Y,Z)
        o.data.materials.append(ink)
def plinth():
    stone=mat('Alabaster',(.57,.397,.25),.42,.04)
    # Art-directed falloff under the clear punt, in world coordinates
    world=node(stone,'NewGeometry')
    scale=node(stone,'VectorMath');scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(.51,.94,1)
    link(stone,world.outputs['Position'],scale.inputs[0])
    length=node(stone,'VectorMath');length.operation='LENGTH'
    link(stone,scale.outputs[0],length.inputs[0])
    r=node(stone,'ValToRGB')
    r.color_ramp.elements[0].color=(.058,.019,.005,1)
    r.color_ramp.elements[0].position=.453
    r.color_ramp.elements[1].color=(.57,.397,.25,1)
    r.color_ramp.elements.new(.56).color=(.42,.235,.092,1)
    link(stone,length.outputs[1],r.inputs[0]);link(stone,r.outputs[0],stone.node_tree.nodes['Principled BSDF'].inputs[0])
    grain(stone,95,.23,.015)
    o=cylinder('Alabaster dune',4.2,-.63,1.26,stone,.21)
    o.location.x=.53;o.location.y=1.72
    o.scale.y=.86
    return o
def hero(t):
    angle=-.115+.068*sin(t*2*pi)
    camera((14*sin(angle),-14*cos(angle),3.22+.16*cos(t*2*pi)),(0,0,1.69),66,-.18,focus=-.48,fstop=2.8)
def render(path):
    S.render.filepath=str(path)
    b.ops.render.render(write_still=True)
if shot=='export':
    b.data.objects.remove(cam,do_unlink=True)
    product()
    b.ops.export_scene.gltf(filepath=str(root/'web/public/essence.glb'),export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
elif shot=='test':
    product();studio();plinth();hero(0)
    render(root/'work/test.jpg')
    hero(.25);render(root/'work/test2.jpg')

def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)
def patch(name,m,nx,ny,w,d):
    x,y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-d/2,d/2,ny))
    i=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
    faces=np.stack((i,i+1,i+1+nx,i+nx),1)
    o=mesh(name,np.stack((x,y,x*0),2).reshape(-1,3),faces.tolist(),m)
    def deform(a,b,c):
        v=np.stack(np.broadcast_arrays(a,b,c),2).astype('f')
        o.data.vertices.foreach_set('co',v.ravel());o.data.update()
    return x,y,o,deform
def textile():
    m=mat('Charmeuse',(.69,.336,.211),.336,.37)
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Anisotropic'].default_value=.5
    p.inputs['Sheen Weight'].default_value=.37
    p.inputs['Sheen Tint'].default_value=(1,.76,.53,1)
    p.inputs['Coat Weight'].default_value=.08
    grain(m,540,.35,.004)
    tex=node(m,'TexCoord');wave=node(m,'TexWave')
    wave.inputs['Scale'].default_value=284;wave.inputs['Distortion'].default_value=1.6
    link(m,tex.outputs['Generated'],wave.inputs[0])
    bump=node(m,'Bump');bump.inputs['Strength'].default_value=.11;bump.inputs['Distance'].default_value=.002
    link(m,wave.outputs[0],bump.inputs['Height']);link(m,m.node_tree.nodes['Bump'].outputs[0],bump.inputs['Normal'])
    link(m,bump.outputs[0],p.inputs['Normal'])
    return m
def petals(count,base,rad):
    rng=random.Random(44)
    m=mat('Tea rose',(.83,.324,.24),.4)
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Sheen Weight'].default_value=.32
    p.inputs['Subsurface Weight'].default_value=.08
    p.inputs['Subsurface Scale'].default_value=.04
    grain(m,37,.26,.004)
    items=[]
    for j in range(count):
        u,v,o,deform=patch('Petal',m,29,39,2,2)
        taper=np.sqrt(1-v*v+.001)*(.73+.28*v)
        deform(u*taper,v-.14*u*u+.035*np.cos(8*u)*v*v,.22*u*u+.35*v*v+.19*u*v+.04*np.cos(8*u+v)*v*v)
        s=rng.uniform(.09,.24)*rad;o.scale=(s,s,s)
        items.append((o,rng.random()*pi*2,rng.random()*pi*2))
    def motion(t):
        for i,(o,a,q) in enumerate(items):
            h=a+1.23*t
            o.rotation_euler=(q+2*t,a-1.6*t,q+.72*t)
            o.location=(rad*(1.9+i%3*.42)*cos(h),rad*(1.12*sin(h)-.26),base+rad*(1.18*sin(a*7)+.41*cos(h*2)-.27*t))
    return motion
def dust(scale):
    rng=random.Random(23)
    m=mat('Pollen',(1,.64,.34))
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Emission Color'].default_value=(1,.75,.34,1)
    p.inputs['Emission Strength'].default_value=2.3
    grains=[]
    for j in range(120):
        r=scale*rng.uniform(.003,.011)
        grains.append((ball('Mote',(0,0,0),(r,r,r),m,8),rng.uniform(-4,4),rng.uniform(-2.2,2.1),rng.uniform(-2.4,2.4)))
    def motion(t):
        for j,(o,x,y,z) in enumerate(grains):
            o.location=((x+.51*t+.135*sin(t*4+y*4))*scale,y*scale,1.7+(z+.31*t+.16*cos(j+3*t))*scale)
    return motion

def silk():
    m=textile()
    x,y,o,bend=patch('Bias cut',m,395,324,15,16)
    y+=2.2
    fine=o.modifiers.new('Continuous selvage','SUBSURF')
    fine.levels=1;fine.render_levels=1
    def update(t):
        a=t*2*pi
        c=x*.76+y*.62+.48*np.sin(.93*x-.67*y+a)+.21*np.cos(1.3*y+a)
        p=3.8*c-a+.24*np.cos(x+y+a)
        q=6.7*c+.86*y-2*a
        z=.45*np.sin(p)+.11*np.sin(2*p+.6)+.122*np.sin(q)+.025*np.sin(2*q)+.32*np.sin(y*.73-x*.49+a)+.13*np.cos(x*.94+y*1.5-a)
        bend(x+.12*np.cos(p),y+.092*np.cos(p),1.25+z+.023*np.sin(p*3+.4*y)+.119*np.maximum(y-3,0)**2)
        camera((1.1*cos(a),-4.28+.58*sin(a),3.14+.41*cos(a)),(.75*sin(a),.21*cos(a),1.33),40,roll=.21*sin(a-.7),focus=-.22,fstop=.48)
    return update

def liquid(loop=False):
    m=mat('Eau',(1,.655,.285),.031,ior=1.336,glass=True)
    x,y,o,bend=patch('Ripple',m,296,210,13,9)
    mod=o.modifiers.new('Depth','SOLIDIFY');mod.thickness=.16
    o.visible_shadow=False
    rng=random.Random(7)
    beads=[]
    for j in range(33):
        x0,y0,z0=rng.uniform(-2.8,2.8),rng.uniform(-1.6,1.5),rng.uniform(1,3.3)
        r=.02+.17*rng.random()**3
        if j==0:x0,y0,z0,r=.22,-.33,2.117,.493
        if j>0 and abs(x0)<.97:x0+=1.02 if x0>=0 else -1.02
        obj=ball('Amber bead',(x0,y0,z0),(r,)*3,m,96 if j==0 else 40)
        obj.visible_shadow=False
        obj.hide_render=j in (1,2,3,8,9,11,13,17,19,20,25,26,30,31,32)
        beads.append((obj,x0,y0,z0,r))
    def update(t):
        a=t*2*pi
        r=np.sqrt((x-.15)**2+(y+.2)**2+.02)
        p=x*1.63+y*1.14-a+.49*np.cos(.91*y+a)
        z=.27*np.sin(p)+.145*np.sin(3.35*y-1.1*x+a)+.066*np.sin(8*r-2*a)/(r+.7)
        bend(x+.078*np.cos(p),y,1+z)
        for i,(obj,x0,y0,z0,r0) in enumerate(beads):
            k=1+.063*sin(a*2+i)
            obj.location=(x0+.2*sin(a+i),y0+.098*sin(a),z0+.19*cos(a+i*4))
            obj.scale=(r0*k,r0*k,r0/k**2)
        s=0 if loop else ease((t-.675)/.349)
        target=Vector(beads[0][0].location)
        eye=Vector((.77*cos(a),-7+.52*sin(a),2.57+.27*cos(a)))
        camera(eye.lerp(target+Vector((0,-.59,.04)),s),target,58,shift=.082*sin(a)*(1-s),roll=.19*cos(a+.6),focus=-.36,fstop=.6+1.5*s)
    return update
def light():
    x,y,o,bend=patch('Lightwell',crystal,320,178,11,7)
    thick=o.modifiers.new('Wall','SOLIDIFY');thick.thickness=.19
    o.visible_shadow=False
    motes=dust(.53)
    key=softbox((-4,-1,4),(0,0,1.7),.12,6,490,(1,.68,.39))
    def update(t):
        a=2.3*t
        p=2.97*(x-.56*y+.34*np.cos(.96*y+.5*x+a))-.77*a
        z=.3*np.sin(p)+.12*np.cos(2*p+.36)+.69*np.sin(1.14*x+.65*y-a)+.12*np.sin(4*y+a)
        bend(x,z,1.65+y)
        motes(t)
        key.location.x=-4+6*t;aim(key,(0,0,1.7))
        camera((-1.4+2.55*t,-3.87+.64*t,1.48+.55*t),(-.74+1.51*t,0,1.7),61,roll=.67-.49*t,focus=-.41,fstop=.64)
    return update
def macro():
    product()
    # Condensation tracing the rising shoulder
    rows=spline(outer,9)
    rng=random.Random(28)
    for j in range(23):
        z=rng.uniform(1.58,2.29)
        _,w,d,x0=[np.interp(z,rows[:,0],col) for col in rows.T]
        u=rng.uniform(-.88,-.36);k=1+.34*u*u*(1-u*u)*min(1,(2.54-z)*1.5)
        r=.006+.047*rng.random()**3
        ball('Dew',(x0+w*u*k,-d*sqrt(1-u*u)*k,z),(r,.72*r,r*1.07),crystal,28)
    def update(t):
        # Glide along shoulder to crown and arc back to the inscription
        u=ease(t/.435);v=ease((t-.37)/.47)
        z=1.67+1.05*u-1.58*v
        x=-.77+1.03*u-.39*v
        pull=ease((t-.811)/.25)
        x+=.13*pull;z+=.55*pull
        dist=2.64+.44*u+2.75*v+3.27*pull
        ang=-.69+.96*t+.12*pull
        camera((x+dist*sin(ang),-dist*cos(ang),z+.29+.88*v-1.31*pull),(x,0,z),78-12*pull,roll=-.33+.46*t-.036*pull,focus=-.52+.22*u-.41*v+.23*pull,fstop=.74+.45*v+1.61*pull)
    return update

def reveal():
    product();plinth()
    silkmat=textile()
    u0,y,o,bend=patch('Train',silkmat,341,122,22,3.2)
    petals_move=petals(9,2.48,1.21)
    motes=dust(1.13)
    def update(t):
        x=u0
        a=t*7.2
        p=x*1.26-y*2.9-a+.67*np.cos(y+.62*x+a)
        z=2.05+.73*np.sin(.97*x-a)+.28*np.sin(p)+.12*np.cos(2*p)+.49*y+1.4*np.sin(.41*x+.31*y+a)
        # Silk rises behind the bottle on a shallow bias. Its lower edge
        # keeps a soft clearance over the lip and its back stays clear of the scrim.
        height=.24+np.logaddexp(0,4*(z-.24))/4
        bend(x,3.92+.56*y+.19*np.cos(p)+.1*x,height+7*ease((t-.22)/.39))
        petals_move(t*2);motes(t)
        for obj in S.objects:
            if obj.name.startswith(('Mote','Petal')):
                if obj.name.startswith('Petal'):
                    index=0 if obj.name=='Petal' else int(obj.name[-1])
                    sign=1 if index%2==0 else -1
                    obj.location.x=sign*(1.93+.18*(index%4)+.48*cos(index*5.2+a)+4.8*ease((t-.27)/.32))-.5
                    obj.location.y=1.48+.19*sin(a+index)
                if obj.name.startswith('Mote'):obj.location.z+=4*ease((t-.3)/.38)
        w=ease((t-.0743)/.67)
        angle=.39-.505*w

        shift=-.18*ease((t-.32)/.39)
        if t<36/323:
            # Match both cameras exactly throughout the dissolve
            u=(168+t*323)/191;pull=ease((u-.811)/.25)
            x=-.13+.13*pull;z=1.14+.55*pull
            d=5.83+3.27*pull;ang=-.69+.96*u+.12*pull
            target=Vector((x,0,z))
            eye=Vector((x+d*sin(ang),-d*cos(ang),z+1.17-1.31*pull))
            camera(eye,target,78-12*pull,roll=-.33+.46*u-.036*pull,focus=-.71+.23*pull,fstop=1.19+1.61*pull)
            return
        dist=9.1+4.9*(1-(1-min(1,max(0,(t-.111)/.632)))**2.65)
        angle+=.073*(1-ease((t-.111)/.175))
        camera((dist*sin(angle),-dist*cos(angle),1.55+1.83*w),(0,0,1.69),66,shift,roll=.123*(1-w),focus=-.48,fstop=2.8)
    return update

lengths=dict(light=330,silk=420,liquid=480,glass=480,reveal=810,bottle=300,water=480,hero=360)
# Parameterized camera curves use these spans in frames, including a
# short tail beyond the match point at the end of the macro shot.
spans=dict(light=327.5,glass=477.5,reveal=807.5)
if shot in lengths:
    studio()
    update={'light':light,'silk':silk,'liquid':liquid,'glass':macro,'reveal':reveal,'water':lambda:liquid(True)}.get(shot)
    if update:update=update()
    else:product();plinth();update=hero
    total=lengths[shot];S.frame_end=total
    period=spans.get(shot,total)
    folder=root/'work'/'negative'/shot
    folder.mkdir(exist_ok=True,parents=True)
    mode=args[3]
    print(shot,'start',mode,flush=True)
    if mode=='setup' and shot=='hero':
        indices=[]
        update(0)
        S.render.filepath='//renders/hero-'
        b.ops.file.pack_all()
        b.ops.wm.save_as_mainfile(filepath=str(root/'deliverables'/'hero.blend'),compress=True)
    elif mode=='bake':
        indices=[]
        exec((root/'blender/bake.py').read_text())
    elif mode=='preview': indices=[0,total//4,total//2,3*total//4,total-1]
    elif mode=='still':indices=[int(args[4])]
    else:
        indices=range(int(args[4]),int(args[6]) if len(args)>6 else total,int(args[5]))

    for i in indices:
        S.frame_set(i+1)
        update(i/period)
        file=folder/f'{mode}{i:04d}.jpg'
        if mode=='still':
            file=root/'deliverables'/f'{shot}.jpg'
        if mode!='frame' or not file.exists():
            print(shot,i,width,samples,time.strftime('%H:%M:%S'),flush=True)
            render(file)
