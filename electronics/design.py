"""Regenerate the KiCad 7 design with Python 3. Run inside electronics/."""
from uuid import uuid5, NAMESPACE_URL
from pathlib import Path
from itertools import count

seq = count()
def uid(tag=None):
    return str(uuid5(NAMESPACE_URL,'unoquad/'+str(next(seq) if tag is None else tag)))

names=['','5V','GND','A4_SDA','A5_SCL','D0_RX','D2','D3','D4','D5']
headers=[('UNO',105,55,list(range(1,10))),('IMU',145,55,[1,2,3,4]),
         ('IBUS',145,68,[1,2,5])]+[('M'+str(i+1),145,78+7*i,[6+i,2]) for i in range(4)]
root=uid('root')
pcb=['(kicad_pcb (version 20221018) (generator pcbnew)',
     '(general (thickness 1.6)) (paper "A4")',
     '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user))',
     '(setup (pad_to_mask_clearance 0))',
     '(gr_rect (start 100 50) (end 150 106) (layer "Edge.Cuts") (width 0.1) (fill none))']
for n,name in enumerate(names):
    pcb.append(f'(net {n} "{name}")')
font='(effects (font (size 1.27 1.27)))'
small='(effects (font (size 0.85 0.85) (thickness 0.14)))'
sch=[f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root}) (paper "A4") (lib_symbols']
for size in [2,3,4,9]:
    sch.append(f'(symbol "Harness:H{size}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)')
    for i,(key,val) in enumerate([('Reference','J'),('Value','H'+str(size))]):
        sch.append(f'(property "{key}" "{val}" (at 0 {5.08-i*2.54} 0) {font})')
    sch.append(f'(symbol "H{size}_0_1" (rectangle (start -2.54 1.27) (end 5.08 {-2.54*size+1.27}) (stroke (width 0.254) (type default)) (fill (type background))))')
    sch.append(f'(symbol "H{size}_1_1"')
    for i in range(size):
        sch.append(f'(pin passive line (at -5.08 {-2.54*i} 0) (length 2.54) (name "~" {font}) (number "{i+1}" {font}))')
    sch.append('))')
sch.append(')')
for j,(role,x,y,nets) in enumerate(headers):
    ref=f'J{j+1}'
    sid=uid(ref)
    footprint=f'Connector_PinHeader_2.54mm:PinHeader_1x{len(nets):02}_P2.54mm_Vertical'
    pcb.append(f'(footprint "{footprint}" (layer "F.Cu") (tstamp {uid()}) (at {x} {y}) (path "/{sid}") (attr through_hole)')
    pcb.append(f'(fp_text reference "{ref}" (at 0 -2.2) (layer "F.SilkS") {small}) (fp_text value "{role}" (at -5 -2.2) (layer "F.SilkS") {small})')
    sx=76.2+76.2*((j+2)//4)
    sy=38.1+33.02*((j+2)%4)
    sch.append(f'(symbol (lib_id "Harness:H{len(nets)}") (at {sx} {sy} 0) (unit 1) (in_bom yes) (on_board yes) (uuid {sid})')
    for idx,(key,val) in enumerate([('Reference',ref),('Value',role),('Footprint',footprint)]):
        fx=font if idx!=2 else '(effects (font (size 1 1)) hide)'
        sch.append(f'(property "{key}" "{val}" (at {sx} {sy-5.08+idx*2.54} 0) {fx})')
    for i,n in enumerate(nets):
        shape='circle' if i else 'rect'
        pcb.append(f'(pad "{i+1}" thru_hole {shape} (at 0 {2.54*i}) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask") (net {n} "{names[n]}"))')
        sch.append(f'(pin "{i+1}" (uuid {uid()}))')
    pcb.append(')')
    sch.append(f'(instances (project "UnoHub" (path "/{root}" (reference "{ref}") (unit 1)))))')
    for i,n in enumerate(nets):
        tx=x+(5 if j==0 else -5)
        pcb.append(f'(gr_text "{names[n]}" (at {tx} {y+i*2.54}) (layer "F.SilkS") {small})')
        sch.append(f'(label "{names[n]}" (at {sx-5.08:.2f} {sy+2.54*i:.2f} 180) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid {uid()}))')
sch.append(f'(sheet_instances (path "/" (page "1"))))')
def route(n,points,layer="F.Cu"):
    for (x,y),(a,b) in zip(points,points[1:]):
        pcb.append(f'(segment (start {x} {y}) (end {a} {b}) (width {0.6 if n<3 else 0.3}) (layer "{layer}") (net {n}))')
for n in range(1,5):
    y=55+(n-1)*2.54
    route(n,[(105,y),(145,y)])
route(1,[(145,55),(133,55),(133,68),(145,68)],'B.Cu')
last=57.54
route(2,[(145,last),(138,last)],'B.Cu')
for _,x,y,nets in headers[2:]:
    g=y+2.54
    route(2,[(138,last),(138,g),(145,g)],'B.Cu')
    last=g
    n=nets[-1] if len(nets)==3 else nets[0]
    start=55+(n-1)*2.54
    bend=130-4*(n-5)
    route(n,[(105,start),(bend,start),(bend,y+nets.index(n)*2.54),(145,y+nets.index(n)*2.54)])
pcb.append(')')
for ext,parts in [('kicad_sch',sch),('kicad_pcb',pcb)]:
    data='\n'.join(parts)+'\n'
    assert data.count('(')==data.count(')')
    Path('UnoHub.'+ext).write_text(data,encoding='ascii')
