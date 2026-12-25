"""python render_preview.py OUTDIR WIDTH SAMPLES frame|start-end[:step] ..."""
import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__)); out,w,s,*fr=sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=f'{H}/missionpeak.blend')
sc=bpy.context.scene; r=sc.render; r.resolution_percentage=round(int(w)/10.8); sc.cycles.samples=int(s); r.threads_mode='FIXED' if 'THREADS' in os.environ else 'AUTO'; r.threads=int(os.environ.get('THREADS',4)); sc.cycles.denoising_prefilter='NONE'; sc.cycles.denoising_quality='FAST'; r.image_settings.file_format='JPEG'; r.image_settings.quality=95
for a in fr:
    a,_,st=a.partition(':'); lo,_,hi=a.partition('-')
    for f in range(int(lo),int(hi or lo)+1,int(st or 1)):
        p=f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True)
