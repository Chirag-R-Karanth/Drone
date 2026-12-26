"""Generate a native OpenFOAM v1912 stationary 3-D external-flow case.
Copy source templates and transform the original custom assembly STL mm -> m.
"""
from pathlib import Path
import argparse, math, re, shutil
HERE=Path(__file__).resolve().parent
CAD=HERE.parents[1]/'v2'/'assembly.stl'
def prepare(out, speed=5.0, iterations=350, level=3):
    out=Path(out).resolve()
    if out.exists() and any(out.iterdir()):raise FileExistsError(f"Refusing to overwrite nonempty case {out}")
    shutil.copytree(HERE/'template',out,dirs_exist_ok=True)
    tri=out/'constant'/'triSurface';tri.mkdir(parents=True,exist_ok=True)
    source=CAD.read_text()
    def scale(m):
        return 'vertex '+' '.join(f'{float(m[i])/1000:.10g}' for i in (1,2,3))
    scaled=re.sub(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)',scale,source)
    (tri/'drone.stl').write_text(scaled)
    U=out/'0'/'U';U.write_text(U.read_text().replace('@SPEED@',f'{speed:g}'))
    k=1.5*(.05*speed)**2;omega=k**.5/(.09**.25*.07*.136)
    for name,value in [('k',k),('omega',omega)]:
        f=out/'0'/name;f.write_text(f.read_text().replace('@VALUE@',f'{value:.8g}'))
    ctrl=out/'system'/'controlDict';ctrl.write_text(ctrl.read_text().replace('@ITERATIONS@',str(iterations)).replace('@WRITE_INTERVAL@', str(max(1, math.gcd(iterations, 50)))))
    sn=out/'system'/'snappyHexMeshDict';sn.write_text(sn.read_text().replace('@LEVEL@',str(level)).replace('@MINLEVEL@',str(max(1,level-1))))
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--speed',type=float,default=5.);p.add_argument('--iterations',type=int,default=350);p.add_argument('--level',type=int,choices=[2,3,4],default=3);a=p.parse_args()
    if a.speed<=0 or a.iterations<1: p.error('positive speed and iteration count required')
    print(prepare(a.out,a.speed,a.iterations,a.level))
