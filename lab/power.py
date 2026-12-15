"""Integrate calibrated pack voltage and current at measured timestamps."""
class Energy:
    def __init__(self):
        self.wh = self.mah = 0.
        self.last = None

    def step(self, t, volts, amps):
        if volts is None or amps is None:
            self.last = None
            return
        if self.last:
            prev,v,i = self.last
            dt = t-prev
            if 0 < dt <= 1:
                self.wh += (volts*amps+v*i)*dt/7200
                self.mah += (amps+i)*dt/7.2
        self.last = t,volts,amps
