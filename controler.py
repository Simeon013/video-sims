# Refuse une video abimee : format, duree, son, image vide ou figee
import subprocess, json, sys, re, os, glob, numpy as np
def controle(f):
    d=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f],capture_output=True,text=True,check=True).stdout); P=[]; v=[s for s in d['streams'] if s['codec_type']=='video']; a=[s for s in d['streams'] if s['codec_type']=='audio']; t=float(d['format']['duration'])
    if not v or (v[0]['width'],v[0]['height'])!=(1080,1920): P.append('format')
    if not 30<=t<=110: P.append(f'duree {t:.0f}s')
    if int(d['format']['size'])>95e6: P.append('trop lourd')
    if not a: P.append('pas de son')
    else:
        m=re.search(r'mean_volume: (-?[\d.]+)',subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr)
        if not m or not -32<float(m[1])<-8: P.append('volume '+(m[1] if m else '?'))
    im=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','fps=4,scale=54:96,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,96,54).astype(float)
    if im.std((1,2)).min()<8: P.append('image vide')
    fig=np.abs(np.diff(im,axis=0)).mean((1,2))<.12
    if fig[:8].all() or max((len(z) for z in ''.join('x' if q else ' ' for q in fig).split()),default=0)>16: P.append('image figee')
    n=os.path.basename(f)[:-4]; w=f'data/{n}.wav'
    if os.path.exists(w) and any(os.path.getmtime(j)<=os.path.getmtime(w) for j in glob.glob(f'images/{n}/*.jpg')): P.append("images d'un ancien episode")
    if os.path.exists(w) and os.path.getmtime(f)<=os.path.getmtime(w): P.append('video plus vieille que sa simulation')
    return P
if __name__=='__main__':
    ko=0
    for f in sys.argv[1:]: p=controle(f); ko+=bool(p); print('REFUSEE' if p else 'OK',f,*p)
    sys.exit(ko>0)
