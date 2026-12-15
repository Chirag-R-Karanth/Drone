"""Right multiplicative error-state EKF. Scalar-first quaternion, rad/s, g."""
import numpy as np


def skew(v):
    a,b,c = v
    return np.array([[0,-c,b],[c,0,-a],[-b,a,0]])


def advance(q, rot):
    v = np.linalg.norm(rot)/2
    a, b = np.cos(v), .5*np.sinc(v/np.pi)*rot
    new = np.r_[q[0]*a-q[1:]@b, q[0]*b+a*q[1:]+np.cross(q[1:],b)]
    return new/np.linalg.norm(new)


class Attitude:
    def __init__(self):
        self.q = np.array([1.,0.,0.,0.])
        self.bias = np.zeros(3)
        self.P = np.diag([.1]*3+[.001]*3)

    def step(self, gyro, accel, dt):
        rate = np.asarray(gyro)-self.bias
        self.q = advance(self.q, rate*dt)
        F = np.eye(6)
        F[:3,:3] -= skew(rate)*dt
        F[:3,3:] = -dt*np.eye(3)
        self.P = F@self.P@F.T + dt*np.diag([1e-5]*3+[1e-8]*3)
        norm = np.linalg.norm(accel)
        if .9 < norm < 1.1:
            w,x,y,z = self.q
            h = np.array([2*(x*z-w*y),2*(w*x+y*z),1-2*(x*x+y*y)])
            H = np.c_[skew(h),np.zeros((3,3))]
            R = .0004*np.eye(3)
            K = np.linalg.solve(H@self.P@H.T+R,H@self.P).T
            delta = K@(np.asarray(accel)/norm-h)
            self.q = advance(self.q,delta[:3])
            self.bias += delta[3:]
            A = np.eye(6)-K@H
            reset = np.eye(6)
            reset[:3,:3] -= .5*skew(delta[:3])
            self.P = reset@(A@self.P@A.T+K@R@K.T)@reset.T
        return self.q.copy()
