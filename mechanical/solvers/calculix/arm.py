"""Exact-curve Gmsh OCC arm model + genuine CalculiX quadratic tetrahedral FEA.
Units: N, mm, MPa. Geometry follows mechanical/v2/frame.scad.
"""
from pathlib import Path
import argparse,csv,gzip,json,re,shutil,subprocess
import numpy as np
import gmsh

HERE=Path(__file__).resolve().parent
E=2000.;NU=.35;FORCE=6.
HOLES=[(38,0,1.75),(55,0,1.75),(225,0,5.),(217,0,1.75),(233,0,1.75),(225,-9.5,1.75),(225,9.5,1.75)]
def mesh_arm(h,out):
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal",0)
        gmsh.option.setNumber("General.NumThreads",2)
        gmsh.model.add("custom_arm")
        occ=gmsh.model.occ
        bar=occ.addBox(30,-10,0,195,20,12)
        disk=occ.addCylinder(225,0,0,0,0,12,20)
        body,_=occ.fuse([(3,bar)],[(3,disk)])
        holes=[(3,occ.addCylinder(x,y,-1,0,0,14,r)) for x,y,r in HOLES]
        body,_=occ.cut(body,holes)
        assert len(body)==1
        # Conforming partition at the fixed-root boundary and motor load strip.
        left=occ.addBox(29,-21,-1,26,42,14)
        right=occ.addBox(210,-21,-1,36,42,14)
        allparts, maps=occ.fragment(body,[(3,left),(3,right)])
        keep=set(maps[0])
        discard=[tag for tag in allparts if tag not in keep]
        occ.remove(discard,recursive=True);occ.synchronize()
        vols=sorted(tag for dim,tag in keep if dim==3)
        assert len(vols)==3,vols
        volume=sum(occ.getMass(3,v) for v in vols)
        gmsh.option.setNumber("Mesh.MeshSizeMin",max(.55,h/4))
        gmsh.option.setNumber("Mesh.MeshSizeMax",h)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",12)
        gmsh.option.setNumber("Mesh.Algorithm3D",1)
        gmsh.option.setNumber("Mesh.ElementOrder",2)
        gmsh.option.setNumber("Mesh.SecondOrderLinear",0)
        gmsh.option.setNumber("Mesh.HighOrderOptimize",1)
        gmsh.model.mesh.generate(3)
        etypes,_,enodes=gmsh.model.mesh.getElements(3)
        assert list(etypes)==[11],etypes
        # Gmsh's final two edge nodes (3-4 and 2-4) are opposite the
        # CalculiX/Abaqus C3D10 ordering. Swap them explicitly.
        gmsh_ref=gmsh.model.mesh.getElementProperties(11)[4].reshape(-1,3)
        assert np.allclose(gmsh_ref[8],[0,.5,.5]) and np.allclose(gmsh_ref[9],[.5,0,.5])
        raw=enodes[0].reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]
        tags,coord,_=gmsh.model.mesh.getNodes()
        ids=np.argsort(tags);tags=tags[ids];coords=coord.reshape(-1,3)[ids]
        used=np.unique(raw)
        node=coords[np.searchsorted(tags,used)]
        conn=np.searchsorted(used,raw)
        # Check exact partition topology: all constrained nodes x<=55 mm.
        fixed=np.flatnonzero(node[:,0]<=55+1e-5)
        # Consistent uniform traction on top motor-pad strip (x>=210).
        # For quadratic triangle shape functions on planar triangles the
        # integrated corner weights are zero and edge-node weights A/3.
        # Use vertex-triangle area for curved-edge geometric quadrature.
        weights=np.zeros(len(node));area=0.
        exterior=gmsh.model.getBoundary([(3,v) for v in vols],combined=True,oriented=False)
        for dim,tag in exterior:
            bb=gmsh.model.getBoundingBox(dim,tag)
            if dim!=2 or bb[0]<210-1e-4 or abs(bb[2]-12)>1e-4 or abs(bb[5]-12)>1e-4:continue
            types,_,elements=gmsh.model.mesh.getElements(2,tag)
            for typ,arr in zip(types,elements):
                assert typ==9,typ
                tri=np.searchsorted(used,arr.reshape(-1,6))
                a=node[tri[:,1]]-node[tri[:,0]];b=node[tri[:,2]]-node[tri[:,0]]
                ar=np.linalg.norm(np.cross(a,b),axis=1)/2
                area+=ar.sum()
                for j in (3,4,5):np.add.at(weights,tri[:,j],ar/3)
        loaded=np.flatnonzero(weights>0)
        assert area>0 and len(fixed)>0 and len(loaded)>0
        assert np.all(node[loaded,0]>=210-1e-5)
        weights/=weights.sum()
        # Quality is evaluated on the actual high-order tetrahedra.
        ids3=gmsh.model.mesh.getElements(3)[1][0]
        quality=gmsh.model.mesh.getElementQualities(ids3,"minSICN")
        if np.min(quality)<=0: raise RuntimeError("Non-positive minimum signed inverse condition number")
        stats=dict(mesh_target_mm=h,nodes=len(node),elements=len(conn),cad_volume_mm3=volume,
                   loaded_area_mm2=area,loaded_nodes=len(loaded),fixed_nodes=len(fixed),
                   gmsh_min_SICN=float(np.min(quality)),gmsh_mean_SICN=float(np.mean(quality)),
                   gmsh_version=gmsh.__version__)
        gmsh.write(str(out/'arm.msh'))
        return node,conn,fixed,loaded,weights,stats
    finally:gmsh.finalize()

def nset(f,name,indices):
    f.write(f'*NSET,NSET={name}\n')
    for i in range(0,len(indices),16):f.write(','.join(str(x+1) for x in indices[i:i+16])+'\n')

def deck(path,node,conn,fixed,loaded,weights,force):
    with path.open('w') as f:
        f.write('*HEADING\nCustom frame arm | quadratic tetrahedra Gmsh OCC | N mm MPa\n*NODE,NSET=NALL\n')
        for i,(x,y,z) in enumerate(node,1):f.write(f'{i},{x:.10g},{y:.10g},{z:.10g}\n')
        f.write('*ELEMENT,TYPE=C3D10,ELSET=ARM\n')
        for i,c in enumerate(conn,1):f.write(str(i)+','+','.join(str(x+1) for x in c)+'\n')
        nset(f,'FIXED',fixed);nset(f,'MOTOR',loaded)
        f.write(f'*MATERIAL,NAME=IDEAL_POLYMER\n*ELASTIC\n{E},{NU}\n*SOLID SECTION,ELSET=ARM,MATERIAL=IDEAL_POLYMER\n*BOUNDARY\nFIXED,1,3,0\n*STEP\n*STATIC\n*CLOAD\n')
        for i in loaded:f.write(f'{i+1},3,{-force*weights[i]:.12g}\n')
        f.write('*NODE PRINT,NSET=NALL\nU\n*NODE PRINT,NSET=FIXED,TOTALS=YES\nRF\n*EL PRINT,ELSET=ARM\nS\n*NODE FILE\nU,RF\n*EL FILE\nS\n*END STEP\n')

def section_rows(text,header,ncols):
    """Read one native CalculiX DAT table using its heading."""
    lines=text.splitlines();start=None;result=[]
    for i,l in enumerate(lines):
        if header(l.lower()):start=i+1;break
    if start is None:raise ValueError('Missing native DAT table')
    for l in lines[start:]:
        p=l.split()
        if len(p)==ncols and p[0].isdigit():
            try:result.append([float(v.replace('D','E')) for v in p]);continue
            except ValueError:pass
        if result:break
    if not result:raise ValueError('Empty DAT table')
    return np.array(result)

def von_mises(s):
    x,y,z,xy,xz,yz=s.T
    return np.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(xy**2+xz**2+yz**2))

def read_run(dat,node,conn,loaded,weights,force):
    text=dat.read_text()
    disp=section_rows(text,lambda l:'displacements' in l and 'nall' in l,4)
    react=section_rows(text,lambda l:'forces' in l and 'fixed' in l and 'total' not in l,4)
    stress=section_rows(text,lambda l:'stresses' in l and 'arm' in l,8)
    assert len(disp)==len(node) and len(stress)>=len(conn)
    u=np.zeros((len(node),3));u[disp[:,0].astype(int)-1]=disp[:,1:]
    vm=von_mises(stress[:,2:])
    elem=stress[:,0].astype(int)-1
    avg=np.bincount(elem,weights=vm,minlength=len(conn))/np.maximum(1,np.bincount(elem,minlength=len(conn)))
    reaction=react[:,1:].sum(axis=0)
    assert abs(reaction[2]-force)<max(.005,force*.002),(reaction,force)
    stats=dict(load_N=force,mean_motor_displacement_mm=float(-u[loaded,2]@weights[loaded]),
               max_displacement_mm=float(np.linalg.norm(u,axis=1).max()),
               peak_integration_vm_MPa=float(vm.max()),p95_integration_vm_MPa=float(np.percentile(vm,95)),
               vertical_reaction_N=float(reaction[2]),integration_points=len(vm))
    return stats,u,avg

def vtk(path,node,conn,u,stress):
    with gzip.open(path,'wt') as f:
        f.write(f'# vtk DataFile Version 3.0\nCalculiX arm: N-mm-MPa\nASCII\nDATASET UNSTRUCTURED_GRID\nPOINTS {len(node)} float\n')
        np.savetxt(f,node,fmt='%.8g')
        f.write(f'CELLS {len(conn)} {11*len(conn)}\n');np.savetxt(f,np.c_[np.full(len(conn),10),conn],fmt='%d')
        f.write(f'CELL_TYPES {len(conn)}\n');np.savetxt(f,np.full(len(conn),24),fmt='%d')
        f.write(f'POINT_DATA {len(node)}\nVECTORS displacement_mm float\n');np.savetxt(f,u,fmt='%.8g')
        f.write(f'CELL_DATA {len(conn)}\nSCALARS mean_integration_vm_MPa float 1\nLOOKUP_TABLE default\n');np.savetxt(f,stress,fmt='%.8g')

def render(path,node,conn,u,stress,mesh,force):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import Normalize
    from matplotlib.cm import ScalarMappable
    faces={}
    # Exterior corner triangles; actual quadratic solution retained in VTK.
    for i,el in enumerate(conn):
        for tr in ((0,2,1),(0,1,3),(1,2,3),(2,0,3)):
            face=el[list(tr)];key=tuple(sorted(face))
            if key in faces:del faces[key]
            else:faces[key]=(face,i)
    fac=np.array([a for a,_ in faces.values()]);val=np.array([stress[i] for _,i in faces.values()])
    d=node+10*u;az=np.deg2rad(-72);el=np.deg2rad(37)
    eye=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
    right=np.array([-np.sin(az),np.cos(az),0]);up=np.cross(eye,right)
    tri=d[fac];order=np.argsort(tri.mean(axis=1)@eye)
    xy=np.stack([tri@right,tri@up],axis=-1)
    cmap=plt.get_cmap('inferno');norm=Normalize(0,max(val.max(),1e-8))
    fig,ax=plt.subplots(figsize=(11,4.8),layout='constrained')
    ax.add_collection(PolyCollection(xy[order],facecolors=cmap(norm(val[order])),edgecolors=(.07,.07,.07,.17),linewidths=.17))
    ax.autoscale_view();ax.set_aspect('equal');ax.margins(.10);ax.axis('off')
    ax.set_title(f'Gmsh C3D10 mesh · target {mesh:g} mm · deformation ×10')
    fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation='horizontal',shrink=.75,pad=.03,label='Element mean integration-point von Mises (MPa)')
    fig.suptitle(f'CalculiX 2.20 · actual solver solution · {force:g} N motor-pad load',fontweight='bold',fontsize=15)
    fig.savefig(path,dpi=135);plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--meshes',type=float,nargs='+',default=[5.,3.5,2.5]);p.add_argument('--force',type=float,default=FORCE);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);rows=[]
    for h in a.meshes:
        run=a.out/f'h{h:g}';run.mkdir(exist_ok=False)
        node,conn,fixed,loaded,weights,stats=mesh_arm(h,run)
        deck(run/'arm.inp',node,conn,fixed,loaded,weights,a.force)
        with (run/'solver.log').open('w') as f:subprocess.run(['ccx','-i','arm'],cwd=run,stdout=f,stderr=subprocess.STDOUT,check=True)
        if 'Job finished' not in (run/'solver.log').read_text():raise RuntimeError('CalculiX did not finish normally')
        summary,u,stress=read_run(run/'arm.dat',node,conn,loaded,weights,a.force)
        stats.update(summary);rows.append(stats);print(json.dumps(stats),flush=True)
        (run/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
        vtk(run/'arm_solution.vtk.gz',node,conn,u,stress)
        render(run/'stress.png',node,conn,u,stress,h,a.force)
    with (a.out/'mesh_summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
