"""Regenerate the KiCad 7 design with Python 3. Run inside electronics/."""
from uuid import uuid5, NAMESPACE_URL
from pathlib import Path
from itertools import count

seq = count()
def uid(tag=None):
    return str(uuid5(NAMESPACE_URL,'shield/'+str(next(seq) if tag is None else tag)))

names=['','5V','GND','A4_SDA','A5_SCL','D0_RX','D2','D3','D4','D5']
# Header positions in mm, viewed from above. J1, J2 and J3 face down.
names.append('TX_UNUSED')
headers=[('DIG',117.7,53,[9,8,7,6,10,5]),('POWER',105,101.26,[1,2]),
         ('I2C',127.86,101.26,[3,4]),('IMU',122.78,89,[1,2,3,4]),
         ('RADIO',125.32,75,[1,2,5])]+[
         ('M'+str(4-i),117.7+2.54*i,63,[9-i,2]) for i in range(4)]
root=uid('root')
pcb=['(kicad_pcb (version 20221018) (generator pcbnew)',
     '(general (thickness 1.6)) (paper "A4")',
     '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen") (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user))',
     '(setup (pad_to_mask_clearance 0))',
     '(gr_rect (start 100 50) (end 134 104) (layer "Edge.Cuts") (width 0.1) (fill none))']
for n,name in enumerate(names):
    pcb.append(f'(net {n} "{name}")')
font='(effects (font (size 1.27 1.27)))'
small='(effects (font (size 0.85 0.85) (thickness 0.14)))'
sch=[f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root}) (paper "A4") (lib_symbols']
for size in [2,3,4,6]:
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
    # Silkscreen labels below identify groups.
    pcb.append(f'(fp_text reference "{ref}" (at 0 -2.2) (layer "F.SilkS") hide {small}) (fp_text value "{role}" (at -5 -2.2) (layer "F.SilkS") hide {small})')
    sx=63.5+76.2*(j//3)
    sy=38.1+53.34*(j%3)
    sch.append(f'(symbol (lib_id "Harness:H{len(nets)}") (at {sx} {sy} 0) (unit 1) (in_bom yes) (on_board yes) (uuid {sid})')
    for idx,(key,val) in enumerate([('Reference',ref),('Value',role),('Footprint',footprint)]):
        fx=font if idx!=2 else '(effects (font (size 1 1)) hide)'
        sch.append(f'(property "{key}" "{val}" (at {sx} {sy-5.08+idx*2.54} 0) {fx})')
    for i,n in enumerate(nets):
        shape='circle' if i else 'rect'
        pcb.append(f'(pad "{i+1}" thru_hole {shape} (at {2.54*i if j<5 else 0} {0 if j<5 else 2.54*i}) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask") (net {n} "{names[n]}"))')
        sch.append(f'(pin "{i+1}" (uuid {uid()}))')
    pcb.append(')')
    sch.append(f'(instances (project "UnoShield" (path "/{root}" (reference "{ref}") (unit 1)))))')
    for i,n in enumerate(nets):
        sch.append(f'(label "{names[n]}" (at {sx-5.08:.2f} {sy+2.54*i:.2f} 180) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid {uid()}))')
sch.append(f'(sheet_instances (path "/" (page "1"))))')
def route(n,points,layer="F.Cu"):
    for (x,y),(a,b) in zip(points,points[1:]):
        pcb.append(f'(segment (start {x} {y}) (end {a} {b}) (width {0.6 if n<3 else 0.3}) (layer "{layer}") (net {n}))')
for j,(role,x,y,nets) in enumerate(headers):
    text = ['D5  4  3  2  TX RX','5V G','A4 A5','+  -  DA CL','+  -  RX'][j] if j<5 else role
    cx=x+(len(nets)-1)*1.27 if j<5 else x
    pcb.append(f'(gr_text "{text}" (at {cx} {y+(2.5 if not j else -2.5)}) (layer "F.SilkS") {small})')
for i in range(4):
    x=117.7+i*2.54
    route(9-i,[(x,53),(x,63)])
route(5,[(130.4,53),(130.4,75)])
for i in range(2):
    x=127.86+2.54*i
    route(3+i,[(x,89),(x,101.26)])
route(1,[(105,101.26),(105,89),(105,75),(125.32,75)])
route(1,[(105,89),(122.78,89)])
route(2,[(107.54,101.26),(107.54,86.46),(107.54,72.46),(107.54,65.54),
         (117.7,65.54),(120.24,65.54),(122.78,65.54),(125.32,65.54)],'B.Cu')
# Keep the return traces clear of the intervening through-hole supply pads.
for y,x in [(89,125.32),(75,127.86)]:
    route(2,[(107.54,y-2.54),(x,y-2.54),(x,y)],'B.Cu')
pcb.append(')')
for ext,parts in [('kicad_sch',sch),('kicad_pcb',pcb)]:
    data='\n'.join(parts)+'\n'
    assert data.count('(')==data.count(')')
    Path('UnoShield.'+ext).write_text(data,encoding='ascii')
