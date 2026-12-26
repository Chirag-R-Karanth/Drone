"""3-D small-strain hexahedral FE model of the custom arm (SI internally).

Voxel geometry follows mechanical/v2/frame.scad: beam, motor pad, root/motor
holes. This is a voxelized continuum approximation, not an ANSYS result.
"""
from pathlib import Path
import csv
import gzip
import json
import argparse
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E, NU = 2e9, .35
LOAD = 6.0
LOCAL = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],
                  [0,0,1],[1,0,1],[1,1,1],[0,1,1]],int)
SIGNS=2*LOCAL-1

def constitutive(E=E, nu=NU):
    lam=E*nu/((1+nu)*(1-2*nu)); mu=E/(2*(1+nu))
    D=np.zeros((6,6)); D[:3,:3]=lam
    D[np.arange(3),np.arange(3)]+=2*mu
    D[3:,3:]=np.eye(3)*mu
    return D

def B_at(r,s,t,h):
    q=np.array([r,s,t])
    deriv=np.empty((8,3))
    for i,sgn in enumerate(SIGNS):
        for j in range(3):
            others=[a for a in range(3) if a!=j]
            deriv[i,j]=sgn[j]*np.prod(1+sgn[others]*q[others])/8*2/h
    B=np.zeros((6,24))
    for i,(x,y,z) in enumerate(deriv):
        B[:,3*i:3*i+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
    return B

def element(h,D):
    K=np.zeros((24,24))
    for a in [-1/np.sqrt(3),1/np.sqrt(3)]:
        for b in [-1/np.sqrt(3),1/np.sqrt(3)]:
            for c in [-1/np.sqrt(3),1/np.sqrt(3)]:
                B=B_at(a,b,c,h); K+=B.T@D@B*(h/2)**3
    return K

def geometry(h_mm):
    h=h_mm; origin=np.array([30.,-20.,0.])
    shape=np.ceil(np.array([215,40,12])/h).astype(int)
    ijk=np.indices(tuple(shape)).reshape(3,-1).T
    x,y,z=(origin+(ijk+.5)*h).T
    solid=(((x<=225)&(abs(y)<=10))|((x-225)**2+y*y<=20**2))&(z<=12)
    for cx,cy,r in [(38,0,1.75),(55,0,1.75),(225,0,5),(217,0,1.75),(233,0,1.75),(225,-9.5,1.75),(225,9.5,1.75)]:
        solid &= (x-cx)**2+(y-cy)**2>r*r
    cell=ijk[solid]
    points=cell[:,None,:]+LOCAL[None,:,:]
    node_ids, inv=np.unique(points.reshape(-1,3),axis=0,return_inverse=True)
    node=origin+node_ids*h
    conn=inv.reshape(-1,8)
    # Clamp arm-root region up to outer bolt radius (x=55 mm).
    fixed=np.flatnonzero(node[:,0]<=55+1e-8)
    top=node[:,2]>=node[:,2].max()-1e-8
    loaded=np.flatnonzero(top & (node[:,0]>=210) & ((node[:,0]-225)**2+node[:,1]**2<=20**2))
    if not len(fixed) or not len(loaded): raise ValueError("Empty boundary")
    return node,conn,fixed,loaded,origin+(cell+.5)*h

def von_mises(stress):
    x,y,z,xy,yz,zx=stress.T
    return np.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(xy**2+yz**2+zx**2))

def solve(h_mm,load=LOAD):
    node,conn,fixed,loaded,centers=geometry(h_mm)
    h=h_mm/1000; D=constitutive(); ke=element(h,D)
    dof=(3*conn[:,:,None]+np.arange(3)).reshape(-1,24)
    ndof=3*len(node)
    K=coo_matrix((np.tile(ke.ravel(),len(conn)),
        (np.repeat(dof,24,axis=1).ravel(),np.tile(dof,(1,24)).ravel())),shape=(ndof,ndof)).tocsr()
    F=np.zeros(ndof); F[3*loaded+2]=-load/len(loaded)
    constrained=(3*fixed[:,None]+np.arange(3)).ravel()
    free=np.setdiff1d(np.arange(ndof),constrained)
    u=np.zeros(ndof); u[free]=spsolve(K[free][:,free],F[free])
    residual=K@u-F
    b=B_at(0,0,0,h); stress=(u[dof]@b.T)@D.T
    vm=von_mises(stress)
    tip=-np.mean(u[3*loaded+2])*1000
    reaction=residual[constrained].reshape(-1,3).sum(0)
    energy=.5*u@K@u
    stat=dict(mesh_mm=h_mm,elements=len(conn),nodes=len(node),load_N=load,mean_motor_displacement_mm=tip,
              max_displacement_mm=np.linalg.norm(u.reshape(-1,3),axis=1).max()*1000,
              peak_element_vm_MPa=vm.max()/1e6,p95_element_vm_MPa=np.percentile(vm,95)/1e6,
              vertical_reaction_N=reaction[2],free_residual_N=np.linalg.norm(residual[free]),
              strain_energy_J=energy,external_work_half_J=.5*F@u)
    assert np.isfinite(u).all() and abs(reaction[2]-load)<1e-5
    assert stat['free_residual_N']<1e-5 and np.isclose(energy,.5*F@u,rtol=1e-6)
    return stat,node,conn,fixed,loaded,centers,u.reshape(-1,3)*1000,vm/1e6

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

def apdl(path,node,conn,fixed,loaded):
    # N-mm-MPa APDL solid deck. No proprietary solver invoked.
    with path.open('w') as f:
        f.write("! Custom-arm voxel mesh; units N, mm, MPa. ANSYS execution not verified.\n/CLEAR\n/FILNAME,arm_voxel\n/PREP7\nET,1,185\nMP,EX,1,2000\nMP,PRXY,1,0.35\nTYPE,1\nMAT,1\n")
        for i,(x,y,z) in enumerate(node,1): f.write(f"N,{i},{x:.6g},{y:.6g},{z:.6g}\n")
        for i,c in enumerate(conn,1): f.write(f"EN,{i},"+', '.join(str(j+1) for j in c)+"\n")
        for i in fixed: f.write(f"D,{i+1},ALL,0\n")
        for i in loaded: f.write(f"F,{i+1},FZ,{-LOAD/len(loaded):.12g}\n")
        f.write("FINISH\n/SOLU\nANTYPE,STATIC\nOUTRES,ALL,ALL\nSOLVE\nFINISH\n/POST1\nSET,LAST\nPRNSOL,U,COMP\nPRNSOL,S,PRIN\nPLNSOL,U,SUM\nPLNSOL,S,EQV\nFINISH\n")

def vtk(path,node,conn,u,vm):
    with gzip.open(path,'wt') as f:
        f.write(f"# vtk DataFile Version 3.0\nArm voxel FE solution mm and MPa\nASCII\nDATASET UNSTRUCTURED_GRID\nPOINTS {len(node)} float\n")
        np.savetxt(f,node,fmt='%.6g')
        f.write(f"CELLS {len(conn)} {9*len(conn)}\n")
        np.savetxt(f,np.column_stack((np.full(len(conn),8),conn)),fmt='%d')
        f.write(f"CELL_TYPES {len(conn)}\n");np.savetxt(f,np.full(len(conn),12),fmt='%d')
        f.write(f"POINT_DATA {len(node)}\nVECTORS displacement_mm float\n");np.savetxt(f,u,fmt='%.7g')
        f.write(f"CELL_DATA {len(conn)}\nSCALARS von_mises_MPa float 1\nLOOKUP_TABLE default\n");np.savetxt(f,vm,fmt='%.7g')

def plot(path,rows,node,conn,centers,u,vm):
    fig,axs=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    top=centers[:,2]==centers[:,2].max()
    # Color top-layer cell centres; scatter reflects voxel resolution.
    ax=axs[0,0];a=ax.scatter(centers[top,0],centers[top,1],c=vm[top],s=28,marker='s',cmap='inferno')
    ax.set_aspect('equal');ax.axvline(55,c='cyan',ls='--',lw=1.4);ax.set_title('Top layer · von Mises stress (MPa)');fig.colorbar(a,ax=ax,shrink=.75)
    ax=axs[0,1];topnodes=node[:,2]==node[:,2].max();a=ax.scatter(node[topnodes,0],node[topnodes,1],c=-u[topnodes,2],s=22,marker='s',cmap='viridis');ax.set_aspect('equal');ax.set_title('Top face · downward displacement (mm)');fig.colorbar(a,ax=ax,shrink=.75)
    for ax in axs[0]: ax.set_xlabel('Arm radial coordinate (mm)');ax.set_ylabel('Width (mm)')
    h=[r['mesh_mm'] for r in rows];axs[1,0].plot(h,[r['mean_motor_displacement_mm'] for r in rows],'o-',label='3D voxel FE');I=.02*.012**3/12;beam=LOAD*.17**3/(3*E*I)*1000
    axs[1,0].axhline(beam,ls='--',c='#777',label='170 mm ideal beam');axs[1,0].invert_xaxis();axs[1,0].set(xlabel='Voxel edge (mm) → refinement',ylabel='Displacement (mm)',title='Mesh sensitivity');axs[1,0].legend()
    axs[1,1].plot(h,[r['peak_element_vm_MPa'] for r in rows],'o-',label='Peak cell-center');axs[1,1].plot(h,[r['p95_element_vm_MPa'] for r in rows],'s-',label='95th percentile');axs[1,1].invert_xaxis();axs[1,1].set(xlabel='Voxel edge (mm) → refinement',ylabel='Stress (MPa)',title='Stress sensitivity');axs[1,1].legend()
    fig.suptitle('Custom drone arm · 6 N static load | Python continuum FE (not ANSYS)',fontweight='bold',fontsize=15)
    fig.savefig(path,dpi=130);plt.close(fig)

def plot_3d(path,node,conn,u,vm):
    """Color the actual exposed element faces; deform coordinates by 10x."""
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import Normalize
    from matplotlib.cm import ScalarMappable
    localfaces=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],
                         [1,2,6,5],[2,3,7,6],[3,0,4,7]])
    exposed={}
    for i,el in enumerate(conn):
        for face in el[localfaces]:
            key=tuple(sorted(face))
            if key in exposed: del exposed[key]
            else: exposed[key]=(face,i)
    faces=np.array([a for a,_ in exposed.values()]);vals=np.array([vm[i] for _,i in exposed.values()])
    cmap=plt.get_cmap('inferno');norm=Normalize(0,max(vm.max(),1e-6))
    fig,ax=plt.subplots(figsize=(11,4.9),layout='constrained')
    az=np.deg2rad(-72);el=np.deg2rad(37)
    eye=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
    right=np.array([-np.sin(az),np.cos(az),0]);up=np.cross(eye,right)
    deformed=node+10*u
    p=deformed[faces]
    normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    visible=np.flatnonzero(normals@eye>0)
    order=visible[np.argsort(p[visible].mean(axis=1)@eye)]
    xy=np.stack([p@right,p@up],axis=-1)
    collection=PolyCollection(xy[order],facecolors=cmap(norm(vals[order])),edgecolors=(.08,.08,.08,.20),linewidths=.22)
    ax.add_collection(collection);ax.autoscale_view();ax.set_aspect('equal');ax.margins(.10);ax.axis('off')
    def project(q):return np.array([q@right,q@up])
    ax.annotate('Fixed root',project(np.array([43.,0.,12.])),xytext=(.05,.92),textcoords='axes fraction',arrowprops={'arrowstyle':'->','color':'#34495e'},color='#34495e')
    k=np.argmax(node[:,0]);ax.annotate('Motor pad',project(deformed[k]),xytext=(.85,.15),textcoords='axes fraction',arrowprops={'arrowstyle':'->','color':'#34495e'},color='#34495e')
    ax.set_title(f'10× deformation magnification · peak cell-center stress {vm.max():.2f} MPa',fontsize=13,pad=10)
    fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation='horizontal',shrink=.72,pad=.03,label='von Mises stress (MPa)')
    fig.suptitle('Custom arm · 6 N static load | Python continuum FE (not ANSYS)',fontsize=15,fontweight='bold')
    fig.savefig(path,dpi=130);plt.close(fig)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=HERE/'results');parser.add_argument('--meshes',nargs='+',type=float,default=[4,3,2]);args=parser.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for h in args.meshes:
        result,node,conn,fixed,loaded,centers,u,vm=solve(h);rows.append(result);print(json.dumps(result),flush=True)
        if h==args.meshes[0]: apdl(out/'arm_ansys.inp',node,conn,fixed,loaded)
    write_csv(out/'structural_mesh.csv',rows)
    base=rows[-1];sweep=[]
    for force in [3.,6.,9.]:
        scale=force/LOAD
        sweep.append(dict(load_N=force,mean_motor_displacement_mm=base['mean_motor_displacement_mm']*scale,peak_element_vm_MPa=base['peak_element_vm_MPa']*scale,p95_element_vm_MPa=base['p95_element_vm_MPa']*scale))
    write_csv(out/'structural_load_sweep.csv',sweep)
    plot(out/'structural.png',rows,node,conn,centers,u,vm)
    vtk(out/'arm_fine.vtk.gz',node,conn,u,vm)
    plot_3d(out/'structural_3d.png',node,conn,u,vm)
if __name__=='__main__':main()
