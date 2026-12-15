"""Vibration spectrum and filtered trace for uniformly sampled signals."""
import numpy as np
from scipy.signal import butter, iirnotch, sosfiltfilt, tf2sos


def analyze(samples, fs=200, notch=65, cutoff=35):
    x = np.asarray(samples, dtype=float)
    if not (0 < cutoff < fs/2 and 0 < notch < fs/2 and x.ndim == 1 and len(x)>32):
        raise ValueError("Check sample count and Nyquist limits")
    window = np.hanning(len(x))
    spectrum = abs(np.fft.rfft((x-x.mean())*window))*2/window.sum()
    stages = np.vstack([tf2sos(*iirnotch(notch, 12, fs)),
                        butter(2,cutoff,fs=fs,output="sos")])
    return np.fft.rfftfreq(len(x),1/fs), spectrum, sosfiltfilt(stages,x)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="one sample per line, no header")
    parser.add_argument("--fs",type=float,default=200)
    parser.add_argument("--notch",type=float,default=65)
    parser.add_argument("--cutoff",type=float,default=35)
    args = parser.parse_args()
    f,amp,y = analyze(np.loadtxt(args.file),args.fs,args.notch,args.cutoff)
    np.savetxt("spectrum.csv",np.c_[f,amp],delimiter=",",header="Hz,amplitude")
    np.savetxt("filtered.csv",y)
