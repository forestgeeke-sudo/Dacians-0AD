#!/usr/bin/env python3
"""Original procedural Dacian SFX sketches; requires numpy, scipy, ffmpeg."""
import argparse, pathlib, subprocess
import numpy as np
from scipy import signal
from scipy.io import wavfile
SR=44100

def time(d): return np.arange(round(SR*d))/SR
def noise(r,t,lo,hi):
    return signal.sosfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),r.normal(size=len(t)))
def strike(t, f, decay):
    return np.sin(2*np.pi*f*t)*np.exp(-t/decay)
def place(x,y,start):
    k=round(start*SR); n=min(len(y),len(x)-k)
    if n>0: x[k:k+n]+=y[:n]
def horn(r,d,base):
    t=time(d); breath=noise(r,t,350,2700)
    bend=base*(1-.052*np.exp(-t/.09)+.006*np.sin(2*np.pi*5.1*t)+.003*np.sin(2*np.pi*1.8*t))
    phase=2*np.pi*np.cumsum(bend)/SR
    env=(1-np.exp(-t/.07))*np.minimum(1,np.maximum(0,(d-t)/.17))
    return env*(sum(np.sin(phase*k+.14*k*np.sin(2*np.pi*2.4*t))/(k**1.15) for k in range(1,9))*0.45 + .14*breath)
def drum(r,d=.44,f=112):
    t=time(d); phase=2*np.pi*np.cumsum(f*(1+.55*np.exp(-t/.027)))/SR
    return .75*np.sin(phase)*np.exp(-t/.095)+.2*strike(t,f*1.63,.065)+.35*noise(r,t,220,3300)*np.exp(-t/.035)
def metal(r,d=.65,f=620):
    t=time(d)
    return .48*sum(strike(t,f*k,dec)/i for i,(k,dec) in enumerate([(1,.19),(1.47,.26),(2.13,.18),(3.31,.12),(4.72,.07),(6.1,.045)],1))+.72*noise(r,t,1200,9700)*np.exp(-t/.014)
def wood(r,d=.27):
    t=time(d)
    return .7*noise(r,t,170,2400)*np.exp(-t/.022)+.36*strike(t,184,.035)+.27*strike(t,439,.024)
def finish(x,level):
    n=min(len(x)//2,round(SR*.015)); x=x.copy()
    x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n)
    return x*10**(level/20)/max(np.max(np.abs(x)),1e-9)
def effect(name,r):
    p=r.uniform(.95,1.05)
    if name=='war_horn':
        x=np.zeros(len(time(2.05))); place(x,horn(r,.70,146.8*p),0); place(x,horn(r,1.12,196*p),.78)
    elif name=='falx_swing':
        t=time(.48); env=(t/.13)**3*np.exp(3*(1-t/.13))
        x=.7*noise(r,t,550,5700)*env
        place(x,.24*metal(r,.26,780*p),.17)
    elif name=='shield_impact':
        t=time(.49); x=.8*wood(r,.49)+.27*metal(r,.49,410*p)
    elif name=='smithy_select':
        x=np.zeros(len(time(1.35)))
        place(x,metal(r,.58,660*p),.03); place(x,.74*metal(r,.65,610*p),.40); place(x,.49*wood(r),.87)
    elif name=='house_complete':
        x=np.zeros(len(time(1.35))); place(x,wood(r),.03); place(x,.84*drum(r,.45,130*p),.24)
        place(x,.35*horn(r,.64,220*p),.53)
    elif name=='civic_centre_select':
        x=np.zeros(len(time(1.1))); place(x,.72*drum(r,.38,103*p),.03); place(x,.47*horn(r,.68,164.8*p),.19)
    else: raise ValueError(name)
    return finish(x, -5 if name in ('war_horn','house_complete') else -9)

NAMES=['war_horn','falx_swing','shield_impact','smithy_select','house_complete','civic_centre_select']
def main():
    cli=argparse.ArgumentParser(); cli.add_argument('--out',type=pathlib.Path,default=pathlib.Path('audio_sketches')); args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    sequence=[]
    for i,name in enumerate(NAMES):
        for v in range(3):
            x=effect(name,np.random.default_rng(8700+i*100+v))
            wav=args.out/f'{name}_{v+1:02}.wav'; ogg=wav.with_suffix('.ogg')
            wavfile.write(wav,SR,np.int16(x*32767))
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-c:a','libvorbis','-q:a','5',str(ogg)],check=True)
            if v==0: sequence.extend([x,np.zeros(SR)])
    montage=args.out/'Dacian_SFX_Prototype_01.mp3'
    tmp=args.out/'preview.wav'
    wavfile.write(tmp,SR,np.int16(np.concatenate(sequence)*32767))
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(tmp),'-c:a','libmp3lame','-q:a','2',str(montage)],check=True)
    tmp.unlink()
if __name__=='__main__': main()
