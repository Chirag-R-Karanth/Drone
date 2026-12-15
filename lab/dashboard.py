"""Desktop monitor. Run python -m lab.dashboard for a synthetic session."""
import argparse
import csv
import time
from collections import deque
from contextlib import ExitStack
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
from scipy.spatial.transform import Rotation
from .twin import Twin, FIELDS, parse, demo, replay
from .flight import POINTS


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--port")
    source.add_argument("--replay")
    parser.add_argument("--record")
    args = parser.parse_args()
    with ExitStack() as stack:
        port = None
        if args.port:
            import serial
            port = stack.enter_context(serial.Serial(args.port,115200,timeout=0))
        stream = replay(args.replay) if args.replay else demo()
        writer = None
        if args.record:
            out = stack.enter_context(open(args.record,"x",newline=""))
            writer = csv.writer(out)
            writer.writerow(FIELDS)
        twin = Twin()
        history = deque(maxlen=400)
        fig = plt.figure(figsize=(13,8),facecolor="#edf3fa")
        fig.subplots_adjust(top=.88,hspace=.48,wspace=.34)
        fig.suptitle("UNO   /   "+(args.port or args.replay or "SYNTHETIC DEMO"),fontsize=16)
        ax = fig.add_subplot(221,projection="3d")
        ax.set(xlim=(-.27,.27),ylim=(-.27,.27),zlim=(-.27,.27),title="Attitude   /   heading fixed")
        ax.set_box_aspect((1,1,1))
        ax.set_axis_off()
        arms = [ax.plot([],[],[],lw=5,marker="o",color=c)[0]
                for c in ("darkorange","darkorange","teal","teal")]
        horizon = fig.add_axes([.08,.51,.11,.19])
        horizon.set(xlim=(-1,1),ylim=(-1,1),xticks=[],yticks=[],facecolor="skyblue")
        horizon.set_aspect("equal")
        ground = horizon.fill([-3,3,3,-3],[0,0,-3,-3],color="#965d35")[0]
        horizon.plot([-.35,.35],[0,0],"w",lw=3)
        charts = []
        for pos,title,columns,labels in [
              (222,"Tilt (deg)",[1,9,2],["Complementary","Kalman roll","Pitch"]),
              (223,"Acceleration (g)",[3,4,5],["X","Y","Z"]),
              (224,"Gyro (deg/s)",[6,7,8],["Roll","Pitch","Yaw"])]:
            plot = fig.add_subplot(pos,title=title)
            lines = [plot.plot([],[],label=name)[0] for name in labels]
            plot.legend(ncol=3,fontsize=8)
            plot.grid(alpha=.2)
            charts.append((plot,lines,columns))
        info = fig.text(.05,.035,"Waiting for samples",fontsize=11)
        pending = bytearray()
        last = time.monotonic()
        def update(_):
            nonlocal last
            if port:
                pending.extend(port.read(port.in_waiting))
                batch = []
                while b"\n" in pending:
                    line,_,tail = pending.partition(b"\n")
                    pending[:] = tail
                    try:
                        batch.append(parse(line.decode("ascii")))
                    except (ValueError,UnicodeError):
                        continue
                if len(pending)>512:
                    pending.clear()
                if not batch:
                    if time.monotonic()-last>1:
                        info.set_text("No valid bench data for one second")
                    return
            else:
                batch = [next(stream,None)]
                if batch[0] is None:
                    movie.event_source.stop()
                    return
            last = time.monotonic()
            for row in batch:
                if writer:
                    writer.writerow(row)
                if history and row[0]<=history[-1][0]:
                    history.clear()
                history.append(twin.step(row))
            if writer:
                out.flush()
            data = np.asarray(history)
            r,p = row[1:3]
            rot = Rotation.from_euler("xy",[r,-p],degrees=True)
            for arm,point in zip(arms,rot.apply(POINTS)):
                arm.set_data_3d(*np.vstack([np.zeros(3),point]).T)
            a = np.deg2rad(-r)
            ground.set_xy(np.array([[-3,0],[3,0],[3,-4],[-3,-4]])@
                          [[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]-[0,p/35])
            for plot,lines,cols in charts:
                for line,col in zip(lines,cols):
                    line.set_data(data[:,0],data[:,col])
                plot.relim()
                plot.autoscale_view()
            power = "Power unavailable" if None in row[10:] else (
                f"{row[10]:.2f} V   {row[11]:.2f} A   {twin.energy.wh:.3f} Wh   {twin.energy.mah:.1f} mAh")
            status = "Gravity accepted" if history[-1][-1] else "Acceleration rejected"
            info.set_text(f"{status}    |    IMU {row[9]:.1f} C   peak {history[-1][10]:.1f} C    |    {power}")
        movie = FuncAnimation(fig,update,interval=20,cache_frame_data=False)
        plt.show()


if __name__ == "__main__":
    main()
