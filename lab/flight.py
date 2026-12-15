"""Idealized rigid-body quad simulation. World up is +Z, body +X is forward."""
import numpy as np
from scipy.spatial.transform import Rotation
from .pid import PID

ARM = .225/np.sqrt(2)
POINTS = ARM*np.array([[1,1,0],[1,-1,0],[-1,-1,0],[-1,1,0]])
MIX = np.array([[1,-1,1],[-1,-1,-1],[-1,1,1],[1,1,-1]])


def simulate(kp=.38, seconds=8):
    dt, mass = .005, 1.2
    inertia = np.array([.023,.023,.04])
    position = np.array([0.,0.,1.])
    velocity, rate = np.zeros(3),np.zeros(3)
    attitude = Rotation.identity()
    thrust = np.full(4,mass*9.81/4)
    loops = [PID(kp,.04,.12,.65) for _ in range(3)]
    for i in range(round(seconds/dt)):
        t = i*dt
        target = np.deg2rad([8*(1<t<3), -6*(4<t<6),0])
        angles = attitude.as_euler("xyz")
        u = np.array([p.step(a,b,dt) for p,a,b in zip(loops,target,angles)])
        collective = mass*(9.81+4*(1-position[2])-2*velocity[2])/4
        request = np.clip(collective+MIX@u,0,6)
        thrust += dt/.045*(request-thrust)
        moment = (MIX.T@thrust)*[ARM,ARM,.012]
        accel = attitude.apply([0,0,sum(thrust)])/mass-[0,0,9.81]-.25*velocity
        yield np.r_[t,position,angles,target,thrust]
        velocity += accel*dt
        position += velocity*dt
        rate += dt*(moment-np.cross(rate,inertia*rate)-.025*rate)/inertia
        attitude = attitude*Rotation.from_rotvec(rate*dt)


def animate(data):
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    fig = plt.figure(figsize=(11,6))
    ax = fig.add_subplot(121,projection="3d")
    trace = fig.add_subplot(222)
    trace.plot(data[:,0],np.rad2deg(data[:,4:6]))
    trace.plot(data[:,0],np.rad2deg(data[:,7:9]),"--")
    trace.set_ylabel("Roll and pitch (deg)")
    path = fig.add_subplot(224)
    path.plot(data[:,1],data[:,2],color="teal")
    path.set(xlabel="East (m)",ylabel="North (m)")
    mark, = path.plot([],[],"ro")
    cursor = trace.axvline(0,color="black")
    ax.set(xlim=(-.3,.3),ylim=(-.3,.3),zlim=(-.3,.3))
    ax.set_box_aspect((1,1,1))
    arms = [ax.plot([],[],[],lw=4,marker="o",color=c)[0]
            for c in ("orange","orange","teal","teal")]
    def draw(i):
        row = data[i]
        ends = Rotation.from_euler("xyz",row[4:7]).apply(POINTS)
        for line,pt in zip(arms,ends):
            line.set_data_3d(*np.vstack([np.zeros(3),pt]).T)
        mark.set_data([row[1]],[row[2]])
        cursor.set_xdata([row[0]]*2)
        ax.set_title(f"Body view   {row[0]:.2f} s    z {row[3]:.2f} m")
    movie = FuncAnimation(fig,draw,frames=range(0,len(data),8),interval=40)
    fig.canvas.mpl_connect("key_press_event",lambda e:
        movie.pause() if e.key==" " else movie.resume())
    plt.show()


if __name__ == "__main__":
    import sys
    for gain in (.22,.38,.55):
        data = np.array(list(simulate(gain)))
        print(gain,"roll tracking RMSE (degrees)",np.rad2deg(np.mean((data[:,4]-data[:,7])**2)**.5))
    if "--headless" not in sys.argv:
        animate(np.array(list(simulate())))
