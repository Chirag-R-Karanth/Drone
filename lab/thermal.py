"""MPU die trend. This does not measure motor or battery temperature."""
from collections import deque


class Temperature:
    def __init__(self):
        self.values = deque(maxlen=500)

    def step(self, t, celsius):
        self.values.append((t,celsius))
        start,first = self.values[0]
        return (max(v for _,v in self.values),
                (celsius-first)/(t-start) if t>start else 0.)
