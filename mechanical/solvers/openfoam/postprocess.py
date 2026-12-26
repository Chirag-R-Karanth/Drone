"""Read actual native OpenFOAM cell fields through VTK; render sampled slices.
No analytic wind-tunnel substitution, and no total drag claim without wall layers.
"""
import argparse
import csv
import json
import re
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from vtk import vtkOpenFOAMReader, vtkCompositeDataSet, vtkImageData, vtkProbeFilter
from vtk.util.numpy_support import vtk_to_numpy

RHO = 1.225
FIELDS = ("Ux", "Uy", "Uz", "p", "k", "omega")
def residuals(log):
    rows = {}
    step = None
    for line in log.splitlines():
        match = re.match(r"^Time = (\d+)$", line)
        if match:
            step = int(match[1]); rows[step] = {"iteration": step}
        if step is None:
            continue
        match = re.search(r"Solving for (\w+), Initial residual = ([\deE.+-]+)", line)
        if match:
            # Record the first pressure corrector (not the smaller second one).
            rows[step].setdefault(match[1], float(match[2]))
        match = re.search(r"sum local = ([\deE.+-]+), global = ([\deE.+-]+)", line)
        if match:
            rows[step].update(continuity_local=float(match[1]), continuity_global=float(match[2]))
    return [row for row in rows.values() if all(f in row for f in (*FIELDS,"continuity_local","continuity_global"))]

def read_case(case, time=None):
    marker = case / "case.foam"
    marker.touch()
    reader = vtkOpenFOAMReader()
    reader.SetFileName(str(marker)); reader.UpdateInformation()
    times = vtk_to_numpy(reader.GetTimeValues())
    if len(times) < 2:
        raise ValueError("No solved output time in case")
    time = float(times[-1] if time is None else time)
    if time not in times:
        raise ValueError(f"Time {time} not available")
    reader.EnableAllCellArrays(); reader.SetCreateCellToPoint(1)
    reader.UpdateTimeStep(time)
    output = reader.GetOutput()
    for i in range(output.GetNumberOfBlocks()):
        if output.GetMetaData(i).Get(vtkCompositeDataSet.NAME()) == "internalMesh":
            field = output.GetBlock(i)
            for name in ("U", "p"):
                if field.GetPointData().GetArray(name) is None:
                    raise ValueError(f"Missing {name}")
            return field, time
    raise ValueError("Missing internal mesh")

def sample(field, plane):
    x = np.linspace(-.35, .8, 241)
    q = np.linspace(-.31, .31, 131)
    grid = vtkImageData()
    if plane == "xy":
        grid.SetDimensions(len(x), len(q), 1)
        grid.SetOrigin(x[0], q[0], .009)
        grid.SetSpacing(x[1]-x[0], q[1]-q[0], 1.)
    else:
        grid.SetDimensions(len(x), 1, len(q))
        grid.SetOrigin(x[0], 0., q[0])
        grid.SetSpacing(x[1]-x[0], 1., q[1]-q[0])
    probe = vtkProbeFilter()
    probe.SetInputData(grid); probe.SetSourceData(field); probe.Update()
    d = probe.GetOutput().GetPointData()
    valid = vtk_to_numpy(d.GetArray("vtkValidPointMask")).reshape(len(q),len(x)).astype(bool)
    u = vtk_to_numpy(d.GetArray("U")).reshape(len(q),len(x),3).copy()
    p = vtk_to_numpy(d.GetArray("p")).reshape(len(q),len(x)).copy()*RHO
    u[~valid] = np.nan; p[~valid] = np.nan
    return dict(x=x,q=q,u=u,p=p,valid=valid)

def render(out, sections, time, rows, speed):
    fig, axes = plt.subplots(2,2,figsize=(12,7.8),layout="constrained")
    clim=max(.1, max(float(np.nanmax(np.abs(s["p"]))) for s in sections.values()))
    vmax=max(speed*1.4, max(float(np.nanmax(np.linalg.norm(s["u"],axis=2))) for s in sections.values()))
    for i,(plane,s) in enumerate(sections.items()):
        x,q,u,p,valid = (s[key] for key in ("x","q","u","p","valid"))
        ylabel = "y (m)" if plane=="xy" else "z (m)"
        label = "Horizontal at z = 9 mm" if plane=="xy" else "Vertical center plane y = 0"
        extent=(x[0],x[-1],q[0],q[-1])
        v=np.linalg.norm(u,axis=2)
        ax=axes[i,0]; ax.set_facecolor("#20272f")
        im=ax.imshow(v,extent=extent,origin="lower",cmap="viridis",vmin=0,vmax=vmax)
        ax.streamplot(x,q,np.ma.masked_invalid(u[:,:,0]),np.ma.masked_invalid(u[:,:,1 if plane=="xy" else 2]),color="white",density=.85,linewidth=.45,arrowsize=.5)
        fig.colorbar(im,ax=ax,label="Speed (m/s)",shrink=.8)
        ax.set_title(label+" · velocity")
        ax=axes[i,1]; ax.set_facecolor("#20272f")
        im=ax.imshow(p,extent=extent,origin="lower",cmap="coolwarm",vmin=-clim,vmax=clim)
        ax.set_title(label+" · gauge pressure")
        fig.colorbar(im,ax=ax,label="Pressure (Pa)",shrink=.8)
        for ax in axes[i]:
            ax.set(xlabel="x (m) → inlet flow",ylabel=ylabel,aspect="equal")
    fig.suptitle(f"OpenFOAM stationary 3-D frame · {speed:g} m/s · SIMPLE iteration {time:g}\nDark = solid or outside sampled fluid; streamlines are slice projections",fontweight="bold")
    fig.savefig(out/"wind_tunnel.png",dpi=135);plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4.5),layout="constrained")
    for name in FIELDS:
        ax.semilogy([r["iteration"] for r in rows],[max(r[name],1e-15) for r in rows],label=name)
    ax.set(xlabel="SIMPLE iteration",ylabel="Initial linear-solver residual",title="Actual OpenFOAM solver history (first pressure corrector)")
    ax.grid(True,which="both",alpha=.2);ax.legend(ncol=3)
    fig.savefig(out/"residuals.png",dpi=135);plt.close(fig)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("case",type=Path);parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--time",type=float)
    args=parser.parse_args();case=args.case.resolve();out=args.out
    out.mkdir(parents=True,exist_ok=True)
    field,time=read_case(case,args.time)
    sections={name:sample(field,name) for name in ("xy","xz")}
    rows=[row for row in residuals((case/"log.simpleFoam").read_text()) if row["iteration"]<=time]
    if not rows or rows[-1]["iteration"]!=time:
        raise ValueError("No residual record for saved time")
    with (out/"residuals.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["iteration",*FIELDS,"continuity_local","continuity_global"],lineterminator="\n");w.writeheader();w.writerows(rows)
    data={f"{plane}_{key}":(value.astype(np.float32) if key!="valid" else value) for plane,section in sections.items() for key,value in section.items()}
    np.savez_compressed(out/"sampled_fields.npz",**data)
    speed=float(re.search(r"internalField\s+uniform\s+\(([^ ]+)",(case/"0"/"U").read_text())[1])
    check=(case/"log.checkMesh").read_text()
    extended=(case/"log.checkMesh.extended").read_text()
    summary=dict(iteration=time,cells=field.GetNumberOfCells(),inlet_speed_m_s=speed,rho_kg_m3=RHO,
                 standard_mesh_check_passed="Mesh OK" in check,extended_mesh_check_passed="Mesh OK" in extended,
                 final_initial_residuals=rows[-1],
                 sampled_slice_extrema={plane:dict(speed_max_m_s=float(np.nanmax(np.linalg.norm(s["u"],axis=2))),pressure_min_Pa=float(np.nanmin(s["p"])),pressure_max_Pa=float(np.nanmax(s["p"]))) for plane,s in sections.items()})
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    render(out,sections,time,rows,speed)
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    main()
