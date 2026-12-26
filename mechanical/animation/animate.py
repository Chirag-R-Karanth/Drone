"""Exploded custom-frame animation, rendered from repository STL parts.
Only motor cylinders and board envelope are recreated from frame.scad.
Requires numpy, Pillow and ffmpeg; no Blender/GPU required.
"""
from pathlib import Path
import argparse,math,re,subprocess,tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
CAD=HERE.parent/'v2'
COLORS={'plate':[.50,.62,.68],'arm':[.12,.68,.63],'skid':[.35,.46,.52],
        'motor':[.62,.66,.70],'board':[.18,.39,.83],'cover':[.32,.51,.65]}
def load(name):
    return np.array(re.findall(r'\bvertex\s+(\S+)\s+(\S+)\s+(\S+)',(CAD/name).read_text()),float).reshape(-1,3,3)
def rotation(a):
    c,s=np.cos(a),np.sin(a);return np.array([[c,s,0],[-s,c,0],[0,0,1]])
def cylinder(d,h,n=32):
    a=np.arange(n)*2*np.pi/n;r=d/2;p=np.column_stack([r*np.cos(a),r*np.sin(a),np.zeros(n)]);q=p+[0,0,h];tri=[]
    for i in range(n):
        j=(i+1)%n
        tri.extend([[p[i],p[j],q[j]],[p[i],q[j],q[i]],[[0,0,0],p[j],p[i]],[[0,0,h],q[i],q[j]]])
    return np.array(tri)
def box(w,d,h):
    v=np.array([[-w/2,-d/2,0],[w/2,-d/2,0],[w/2,d/2,0],[-w/2,d/2,0],[-w/2,-d/2,h],[w/2,-d/2,h],[w/2,d/2,h],[-w/2,d/2,h]])
    f=np.array([[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]])
    return v[f]
def parts():
    P=[]
    # Mesh, final pose, exploded offset, staged insertion window, type.
    plate=load('plate.stl');arm=load('arm.stl');skid=load('skid.stl');cover=load('cover.stl')
    for sign in [-1,1]:P.append((skid+[sign*58,0,-60],np.array([sign*23,0,-45]),(.08,.24),'skid'))
    P.append((plate, np.array([0,0,-23]),(.10,.24),'plate'))
    for angle in np.deg2rad([45,135,225,315]):
        A=rotation(angle);rad=np.array([math.cos(angle),math.sin(angle),0])
        P.append((arm@A+[0,0,3],rad*55,(.22,.39),'arm'))
        motor=(cylinder(28,26)+[225,0,15])@A
        P.append((motor,np.array([0,0,50])+rad*55,(.42,.57),'motor'))
    P.append((plate+[0,0,15],np.array([0,0,45]),(.36,.48),'plate'))
    P.append((box(69,54,20)+[0,0,23],np.array([0,0,100]),(.55,.68),'board'))
    P.append((cover+[0,0,18],np.array([0,0,145]),(.66,.81),'cover'))
    return P
def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def geometry(P,t):
    v=[];colors=[]
    for vertices,offset,(a,b),kind in P:
        v.append(vertices+(1-smooth((t-a)/(b-a)))*offset)
        colors.append(np.tile(COLORS[kind],(len(vertices),1)))
    return np.concatenate(v),np.concatenate(colors)
def render(vertices,base,az,elev,w,h):
    normal=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-9)
    eye=np.array([np.cos(elev)*np.cos(az),np.cos(elev)*np.sin(az),np.sin(elev)]);right=np.array([-np.sin(az),np.cos(az),0]);up=np.cross(eye,right)
    n=np.stack([normal@right,normal@up,normal@eye],axis=-1)
    vv=vertices-np.array([0,0,25]);xy=np.stack([vv@right,vv@up,vv@eye],axis=-1)
    xmin,xmax=xy[:,:,0].min(),xy[:,:,0].max();ymin,ymax=xy[:,:,1].min(),xy[:,:,1].max()
    scale=min((w-54)/max(xmax-xmin,1),(h-132)/max(ymax-ymin,1),1.25)
    xy[:,:,0]=(xy[:,:,0]-(xmin+xmax)/2)*scale+w/2
    xy[:,:,1]=-(xy[:,:,1]-(ymin+ymax)/2)*scale+(60+h-29)/2
    light=np.array([-.3,.6,1]);light/=np.linalg.norm(light)
    shade=.33+.67*np.maximum(n@light,0)
    colors=np.clip(255*(base*shade[:,None]+.09),0,255).astype('uint8')
    # Subtle light-blue background, z-buffered triangle rasterization.
    im=np.tile(np.array([228,235,239],np.uint8),(h,w,1));zb=np.full((h,w),-np.inf)
    for i,t in enumerate(xy):
        if n[i,2]<0:continue
        x0=max(0,int(np.floor(t[:,0].min())));x1=min(w-1,int(np.ceil(t[:,0].max())))
        y0=max(0,int(np.floor(t[:,1].min())));y1=min(h-1,int(np.ceil(t[:,1].max())))
        if x1<x0 or y1<y0:continue
        a,b,c=t;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8:continue
        X,Y=np.ogrid[y0:y1+1,x0:x1+1];X,Y=Y+.5,X+.5
        p=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/den
        q=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/den
        r=1-p-q;z=p*a[2]+q*b[2]+r*c[2]
        sub=zb[y0:y1+1,x0:x1+1];mask=(p>=0)&(q>=0)&(r>=0)&(z>sub)
        sub[mask]=z[mask];im[y0:y1+1,x0:x1+1][mask]=colors[i]
    return Image.fromarray(im)
def font(size,bold=False):
    try:return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
    except OSError:return ImageFont.load_default()
def label(im,t):
    d=ImageDraw.Draw(im);w,h=im.size
    stages=[(.10,'Exploded components'),(.23,'Lower plate + landing skids'),(.42,'Four arms + upper plate'),(.57,'Motor envelopes'),(.70,'Electronics envelope'),(.82,'Vented cover'),(1.1,'Assembled custom frame')]
    stage=next(s for end,s in stages if t<end)
    d.rectangle((0,0,w,60),fill='#14242e');d.text((18,11),'450 mm custom quadcopter',font=font(21,True),fill='#e6f3f7');d.text((18,38),stage,font=font(13),fill='#9eccd1')
    d.rectangle((0,h-29,w,h),fill='#14242e');d.text((14,h-23),'CAD fit study · actual STL parts · motor / board simplified envelopes · props not modeled',font=font(11),fill='#c4d8de')
    d.rectangle((0,h-3,int(t*w),h),fill='#42c3b3')
    return im
def main():
    p=argparse.ArgumentParser();p.add_argument('--frames',type=int,default=84);p.add_argument('--fps',type=int,default=10);p.add_argument('--out',type=Path,default=HERE);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    P=parts()
    with tempfile.TemporaryDirectory() as folder:
        for k,t in enumerate(np.linspace(0,1,a.frames)):
            V,C=geometry(P,t);az=.62+.96*smooth((t-.8)/.2)
            im=label(render(V,C,az,.57,760,520),t)
            im.save(Path(folder)/f'{k:04d}.png')
            if k in (0,a.frames-1):im.save(a.out/('exploded.png' if k==0 else 'assembled.png'))
            if k%15==0:print('frame',k,flush=True)
        inp=str(Path(folder)/'%04d.png')
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(a.fps),'-i',inp,'-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(a.out/'assembly.mp4')],check=True)
        # A compact GitHub-inline preview using a single global palette.
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(a.fps),'-i',inp,'-vf','fps=6,scale=560:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=48[p];[s1][p]paletteuse=dither=none','-loop','0',str(a.out/'assembly.gif')],check=True)
if __name__=='__main__':main()
