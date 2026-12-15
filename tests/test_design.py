import re
import unittest
from collections import Counter
from pathlib import Path


class Designs(unittest.TestCase):
    def test_nets(self):
        board = Path('electronics/v2/UnoShield.kicad_pcb').read_text()
        for n,expected in enumerate([0,3,7,2,2,2,2,2,2,2,1]):
            if not n:
                continue
            pads = set()
            for block in board.split('(footprint ')[1:]:
                x,y = map(float,re.search(r'\(at (\S+) ([^)]+)',block).groups())
                for a,b in re.findall(r'\(pad .*?\(at (\S+) ([^)]+).*?\(net '+str(n)+' ',block):
                    pads.add((round(x+float(a),3),round(y+float(b),3)))
            self.assertEqual(len(pads),expected)
            lines = re.findall(r'\(segment \(start (\S+) ([^)]+)\) \(end (\S+) ([^)]+).*?\(net '+str(n)+r'\)',board)
            reached = {min(pads)}
            for _ in lines:
                for line in lines:
                    z = tuple(round(float(k),3) for k in line)
                    if z[:2] in reached or z[2:] in reached:
                        reached.update([z[:2],z[2:]])
            self.assertTrue(pads<=reached)

    def test_meshes(self):
        for part in ['arm','plate','cover','skid']:
            file = Path('mechanical/v2/'+part+'.stl')
            vertices = re.findall(r'vertex ([^\r\n]+)',file.read_text())
            edges = Counter(tuple(sorted((vertices[i+j],vertices[i+(j+1)%3])))
                            for i in range(0,len(vertices),3) for j in range(3))
            self.assertEqual(set(edges.values()),{2},part)

    def test_convergence(self):
        from lab.fea import arm
        self.assertAlmostEqual(arm(8)[-1][0],arm(16)[-1][0],places=3)
