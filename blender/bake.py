"""Bake the analytic rig as editable F-curves and absolute shape keys.
Loaded by essence.py once the camera and the requested set exist.
"""
def bake():
    loop = shot in ('silk','water','bottle')
    period = total if loop or shot=='liquid' else total-1
    end = total if loop else total-1
    actors = [obj for obj in S.objects if obj.name.startswith(('Mote','Petal','Amber bead'))]
    if shot=='light':
        actors.append([obj for obj in S.objects if obj.type=='LIGHT' and obj.data.energy==490][0])
    sheets = [obj for obj in S.objects if obj.name in ('Train','Bias cut','Ripple','Lightwell')]
    pose = dict(glass=48,light=35,silk=40,liquid=49,reveal=88).get(shot,0)
    # Independent vertex buffers avoid cumulative deformation of the basis.
    for i in sorted(set(range(0,end+1,4))|{pose,end}):
        update(i/period)
        for obj in [cam,*actors]:
            for key in ('location','rotation_euler','scale'):
                obj.keyframe_insert(data_path=key,frame=i+1)
        for key in ('lens','shift_x','dof.focus_distance','dof.aperture_fstop'):
            cam.data.keyframe_insert(data_path=key,frame=i+1)
        if i%8 and i not in (end,pose):continue
        for obj in sheets:
            coords=np.empty(len(obj.data.vertices)*3,dtype='f')
            obj.data.vertices.foreach_get('co',coords)
            block=obj.shape_key_add(name=f'Phase {i:03d}',from_mix=False)
            keys=obj.data.shape_keys
            keys.use_relative=False
            block.data.foreach_set('co',coords)
            block.interpolation='KEY_CATMULL_ROM'
            keys.eval_time=block.frame
            keys.keyframe_insert(data_path='eval_time',frame=i+1)
    for obj in sheets:
        obj.data.vertices.foreach_set('co',np.array([pt.co[:] for pt in obj.data.shape_keys.key_blocks[0].data],dtype='f').ravel())
        obj.data.update()
    S.frame_set(pose+1)
    S.render.filepath='//renders/'+shot+'-'
    S['production']='ESSENCE'
    S['source_frame']=pose+1
    b.ops.file.pack_all()
    b.ops.wm.save_as_mainfile(filepath=str(root/'deliverables'/f'{shot}.blend'),compress=True)
bake()
