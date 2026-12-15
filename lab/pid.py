"""Bounded PID with filtered derivative on measurement."""
class PID:
    def __init__(self, kp, ki, kd, bound):
        self.kp,self.ki,self.kd,self.bound = kp,ki,kd,bound
        self.prev = None
        self.i = self.d = 0.

    def step(self, target, actual, dt):
        if dt <= 0:
            raise ValueError("dt")
        if self.prev is not None:
            self.d += dt/(.02+dt)*((actual-self.prev)/dt-self.d)
        self.prev = actual
        error = target-actual
        u = self.kp*error-self.kd*self.d
        candidate = self.i+self.ki*dt*error
        if abs(u+candidate)<=self.bound or (u+candidate)*error<0:
            self.i = candidate
        return max(-self.bound,min(self.bound,u+self.i))
