"""A7.5: a careful translation written by a person, used to show that the test can be passed.
The agent never sees this file."""
import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, filtfilt, resample_poly, hilbert
m = loadmat("eeg_segment.mat"); eeg=m["eeg"]; fs=float(m["fs"].squeeze()); audio=m["audio"].ravel(); fa=float(m["fs_audio"].squeeze())
eeg = eeg - eeg.mean(axis=0, keepdims=True)
b,a = butter(2, np.array([1,8])/(fs/2), btype="band")
eeg = filtfilt(b,a,eeg,axis=1, padlen=3*(max(len(a),len(b))-1))
eeg = resample_poly(eeg, 64, int(fs), axis=1)
env = np.abs(hilbert(audio))
bl,al = butter(4, 8/(fa/2))
env = filtfilt(bl,al,env, padlen=3*(max(len(al),len(bl))-1))
env = resample_poly(env, 64, int(fa))
n = min(len(env), eeg.shape[1]); env=env[:n]; eeg=eeg[:,:n]
env=(env-env.mean())/env.std(ddof=1)
eeg=(eeg-eeg.mean(1,keepdims=True))/eeg.std(1,ddof=1,keepdims=True)
lags=np.arange(0, round(0.4*64)+1)
xc=np.zeros((eeg.shape[0],len(lags)))
for c in range(eeg.shape[0]):
    for k,L in enumerate(lags):
        xc[c,k]=np.sum(env[:n-L]*eeg[c,L:])/(n-L)
ipk=xc.argmax(1); np.savez("python_out.npz", xc=xc, peak=xc.max(1), peak_lat_ms=ipk/64*1000)
