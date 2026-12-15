"""Euler-Bernoulli bending and consistent mass beam elements, SI units."""
import numpy as np
from scipy.linalg import eigh


def arm(elements=16, load=6., tip_mass=.07, length=.17, E=2e9, density=1240.):
    width,height = .02,.012
    area = width*height
    I = width*height**3/12
    h = length/elements
    K = np.zeros((2*elements+2,)*2)
    M = np.zeros_like(K)
    for i in range(elements):
        ix = slice(2*i,2*i+4)
        K[ix,ix] += E*I/h**3*np.array([
            [12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],
            [-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]])
        M[ix,ix] += density*area*h/420*np.array([
            [156,22*h,54,-13*h],[22*h,4*h*h,13*h,-3*h*h],
            [54,13*h,156,-22*h],[-13*h,-3*h*h,-22*h,4*h*h]])
    M[-2,-2] += tip_mass
    force = np.zeros(2*elements)
    force[-2] = load
    u = np.linalg.solve(K[2:,2:],force)
    omega2 = eigh(K[2:,2:],M[2:,2:],eigvals_only=True)
    assert np.isclose(u[-2],load*length**3/(3*E*I))
    return u[-2]*1000,load*length*height/(2*I)*1e-6,np.sqrt(omega2[:3])/(2*np.pi)


if __name__ == "__main__":
    for n in (4,8,16):
        print(n,"elements, tip mm, root MPa, modes Hz",arm(n))
