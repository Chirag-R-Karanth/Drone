"""Continuous-time counterpart of simulation/linear_quad.m."""
import numpy as np
from scipy.signal import freqs


def curves():
    # G = 4L / (s(Is+b)(tau*s+1)), C = kp + ki/s + kd*s/(1+Tf*s)
    num = 4*.225/np.sqrt(2)*np.array([.38*.02+.12,.38+.04*.02,.04])
    den = np.polymul(np.polymul([.023,.025,0],[.045,1]),[.02,1,0])
    w,h = freqs(num,den,np.logspace(-2,3,500))
    roots = np.array([np.roots(np.polyadd(den,k*num)) for k in np.logspace(-3,2,301)])
    return w,h,roots,np.roots(np.polyadd(den,num))


if __name__ == "__main__":
    import matplotlib.pyplot as plt
    w,h,roots,poles = curves()
    print("Nominal closed-loop poles",poles)
    fig,(a,b,c) = plt.subplots(3,1,figsize=(8,9),layout="constrained")
    a.semilogx(w,20*np.log10(abs(h)))
    a.set(ylabel="Gain (dB)")
    b.semilogx(w,np.unwrap(np.angle(h))*180/np.pi)
    b.set(xlabel="Angular frequency (rad/s)",ylabel="Phase (deg)")
    c.scatter(roots.real,roots.imag,s=1)
    c.scatter(poles.real,poles.imag,marker="x",color="red")
    c.axvline(0,color="grey")
    c.set(xlabel="Real",ylabel="Imaginary",title="Root locus")
    fig.savefig("control.png")
