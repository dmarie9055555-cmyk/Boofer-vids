# the giant's words: a plain "Get up!" from the same free local tool, slowed down until nobody understands it (sound effect only)
import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample
H='/home/claude/voice/';k=Kokoro(H+'kokoro.onnx',H+'voices.bin');a,sr=k.create('Get up!',voice='af_bella',speed=.9)
a=np.asarray(a,float);e=np.abs(a)>.02;i=np.where(e)[0];a=a[max(0,i[0]-300):i[-1]+1500];print(len(a)/sr)
x=resample(a,int(1.30*48000)) ;x/=np.abs(x).max();sf.write('giant.wav',x,48000)
