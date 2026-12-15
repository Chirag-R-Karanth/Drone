"""Read-only bench replay. CSV fields are documented in BENCH.md."""
import csv
import math
import numpy as np
from .kalman import Tilt
from .power import Energy
from .thermal import Temperature

FIELDS = "t roll pitch ax ay az gx gy gz die_c volts amps".split()


def parse(line):
    if line.startswith("B,"):
        fields = line.strip().split(",")[1:]
        if len(fields)!=len(FIELDS):
            raise ValueError("field count")
        row = [float(s) if s else None for s in fields]
        row[0] /= 1000
    else:
        raise ValueError("bench mode required")
    if not all(v is not None and math.isfinite(v) for v in row[:10]):
        raise ValueError("invalid motion")
    return row


def demo():
    for i in range(1500):
        t = i/50
        r,p = 18*math.sin(t),10*math.sin(.5*t)
        x,y = np.deg2rad([r,p])
        yield [t,r,p,math.sin(y),math.sin(x)*math.cos(y),math.cos(x)*math.cos(y),
               18*math.cos(t)+.2,5*math.cos(t*.5)*math.cos(x),
               -5*math.cos(t*.5)*math.sin(x),26+t*.06,12-t*.007,1+.1*math.sin(t)]


def replay(path):
    with open(path,newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != FIELDS:
            raise ValueError("Expected bench CSV header")
        for row in rows:
            yield [float(row[k]) if row[k] else None for k in FIELDS]


class Twin:
    def __init__(self):
        self.angle = Tilt()
        self.energy = Energy()
        self.thermal = Temperature()
        self.last = None

    def step(self,row):
        t,r,p,x,y,z,gx,gy,gz,temp,v,i = row
        dt = .02 if self.last is None else t-self.last
        if dt<=0 or dt>1:
            self.__init__()
            dt = .02
        self.last = t
        valid = .81 < x*x+y*y+z*z < 1.21
        measurement = math.degrees(math.atan2(y,z)) if valid else None
        a,b = np.deg2rad([r,p])
        rate = gx+(gy*math.sin(a)+gz*math.cos(a))*math.tan(b)
        tilt = self.angle.step(rate,measurement,dt)
        self.energy.step(t,v,i)
        peak,slope = self.thermal.step(t,temp)
        return [t,r,p,x,y,z,gx,gy,gz,tilt,peak,slope,valid]
