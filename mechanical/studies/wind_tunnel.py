"""2-D D2Q9 lattice-Boltzmann virtual wind tunnel, reduced-Re planform study.

Uses a projected custom-frame silhouette; stationary, laminar, no rotor flow.
Results are nondimensional qualitative screening, not full-scale CFD or Fluent.
"""
from pathlib import Path
import argparse,csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
C=np.array([[0,0],[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[-1,-1],[1,-1]])
W=np.array([4/9,1/9,1/9,1/9,1/9,1/36,1/36,1/36,1/36])
OPP=np.array([0,3,4,1,2,7,8,5,6])
U0=.045
REF_MM=136.
BOX=(-450.,750.,-400.,400.)

def silhouette(x,y):
    # Project the 136-mm plate, four 20-mm-wide radial arms and the 40-mm
    # motor pads. Holes and stacked z-heights are intentionally omitted.
    obstacle=(np.abs(x)<=68)&(np.abs(y)<=68)
    for a in np.deg2rad([45,135,225,315]):
        r=x*np.cos(a)+y*np.sin(a);s=-x*np.sin(a)+y*np.cos(a)
        obstacle |= ((r>=30)&(r<=225)&(np.abs(s)<=10))|((r-225)**2+s*s<=20**2)
    return obstacle

def macro(f):
    rho=f.sum(axis=0)
    u=(f[1]+f[5]+f[8]-f[3]-f[6]-f[7])/rho
    v=(f[2]+f[5]+f[6]-f[4]-f[7]-f[8])/rho
    return rho,u,v

def eq(rho,u,v,q):
    cx,cy=C[q];cu=cx*u+cy*v
    return W[q]*rho*(1+3*cu+4.5*cu*cu-1.5*(u*u+v*v))

def run(dx,reynolds,steps):
    x=np.arange(BOX[0]+dx/2,BOX[1],dx);y=np.arange(BOX[2]+dx/2,BOX[3],dx)
    X,Y=np.meshgrid(x,y);obstacle=silhouette(X,Y)
    solid=obstacle.copy();solid[[0,-1],:]=True
    fluid=~solid
    nu=U0*(REF_MM/dx)/reynolds;tau=.5+3*nu
    rho=np.ones_like(X);u=np.full_like(X,U0);v=np.zeros_like(X);u[solid]=0
    f=np.stack([eq(rho,u,v,q) for q in range(9)])
    history=[];prev_u=u.copy();prev_v=v.copy()
    wake=(X>230)&(X<450)&(abs(Y)<70)&fluid
    for k in range(1,steps+1):
        rho,u,v=macro(f)
        u[solid]=v[solid]=0
        # BGK collision on fluid sites, full-way reflection at solid sites.
        for q in range(9):
            fq=f[q];fe=eq(rho,u,v,q)
            fq[fluid]+=(fe[fluid]-fq[fluid])/tau
        for q,(cx,cy) in enumerate(C):
            if q: f[q]=np.roll(f[q],(int(cy),int(cx)),axis=(0,1))
        f[:,solid]=f[OPP][:,solid]
        # Zou/He fixed-velocity inlet, zero-gradient outlet approximation.
        j=slice(1,-1);a=f[:,j,0]
        r=(a[0]+a[2]+a[4]+2*(a[3]+a[6]+a[7]))/(1-U0)
        a[1]=a[3]+(2/3)*r*U0
        a[5]=a[7]+.5*(a[4]-a[2])+r*U0/6
        a[8]=a[6]+.5*(a[2]-a[4])+r*U0/6
        f[:,j,-1]=f[:,j,-2]
        if k%250==0 or k==steps:
            rho,u,v=macro(f);u[solid]=v[solid]=0
            speed=np.hypot(u,v)
            if not np.isfinite(rho).all() or rho.min()<=0 or speed.max()>.35: raise RuntimeError(f"Unstable at step {k}")
            delta=np.sqrt(np.mean((u[fluid]-prev_u[fluid])**2+(v[fluid]-prev_v[fluid])**2))/U0
            history.append(dict(step=k,relative_field_change=float(delta),max_speed_over_inlet=float(speed[fluid].max()/U0),
                                mean_wake_ux_over_inlet=float(u[wake].mean()/U0),relative_density_span=float(np.ptp(rho[fluid])/rho[fluid].mean())))
            prev_u=u.copy();prev_v=v.copy()
    rho,u,v=macro(f);u[solid]=v[solid]=0
    return x,y,obstacle,solid,rho,u,v,tau,history

def csvwrite(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

def plot(path,cases):
    fig,axs=plt.subplots(len(cases),2,figsize=(12,4.4*len(cases)),squeeze=False,layout='constrained')
    for (re,dx,x,y,obs,solid,rho,u,v,tau,hist),axes in zip(cases,axs):
        speed=np.ma.array(np.hypot(u,v)/U0,mask=solid)
        ax=axes[0];p=ax.pcolormesh(x,y,speed,cmap='viridis',shading='auto',vmin=0,vmax=max(1.6,float(speed.max())))
        ax.contourf(x,y,obs.astype(float),levels=[.5,1.5],colors=['#141c25'])
        ax.streamplot(x,y,np.ma.array(u,mask=solid),np.ma.array(v,mask=solid),density=.8,color='white',linewidth=.45,arrowsize=.65)
        ax.set_title(f'Re = {re:g} · speed / inlet speed');ax.set_aspect('equal');fig.colorbar(p,ax=ax,shrink=.7)
        ax=axes[1];vort=(np.gradient(v,axis=1)-np.gradient(u,axis=0))*(REF_MM/dx)/U0
        vm=np.ma.array(vort,mask=solid);limit=max(.01,np.percentile(abs(vm.compressed()),97))
        p=ax.pcolormesh(x,y,vm,cmap='RdBu_r',vmin=-limit,vmax=limit,shading='auto')
        ax.contourf(x,y,obs.astype(float),levels=[.5,1.5],colors=['#141c25']);ax.set_aspect('equal');ax.set_title('Normalized out-of-plane vorticity');fig.colorbar(p,ax=ax,shrink=.7)
        for ax in axes:ax.set_xlabel('Streamwise x (mm)');ax.set_ylabel('Cross-stream y (mm)')
    fig.suptitle('Reduced-Re virtual wind tunnel · 2D stationary frame projection (Python LBM, not Fluent)',fontweight='bold',fontsize=14)
    fig.savefig(path,dpi=125);plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=HERE/'results');p.add_argument('--dx',type=float,default=5.);p.add_argument('--re',nargs='+',type=float,default=[60.,100.]);p.add_argument('--steps',type=int,default=10000);a=p.parse_args()
    out=a.out;out.mkdir(parents=True,exist_ok=True);cases=[];summary=[]
    for re in a.re:
        x,y,obs,solid,rho,u,v,tau,h=run(a.dx,re,a.steps)
        name=f're{re:g}'
        csvwrite(out/f'wind_{name}_history.csv',h)
        np.savez_compressed(out/f'wind_{name}_field.npz',x_mm=x,y_mm=y,obstacle=obs,solid=solid,rho=rho.astype(np.float32),ux=u.astype(np.float32),uy=v.astype(np.float32),inlet_lattice_speed=U0,reynolds=re)
        row=dict(reynolds=re,dx_mm=a.dx,nx=len(x),ny=len(y),steps=a.steps,tau=tau,reference_length_mm=REF_MM,**{k:v for k,v in h[-1].items() if k!='step'})
        summary.append(row);print(json.dumps(row),flush=True)
        cases.append((re,a.dx,x,y,obs,solid,rho,u,v,tau,h))
    csvwrite(out/'wind_summary.csv',summary);plot(out/'wind_tunnel.png',cases)
    csvwrite(out/'dynamic_pressure_only.csv',[dict(air_density_kg_m3=1.225,assumed_speed_m_s=v,dynamic_pressure_Pa=.5*1.225*v*v) for v in [3,5,8]])
if __name__=='__main__':main()
