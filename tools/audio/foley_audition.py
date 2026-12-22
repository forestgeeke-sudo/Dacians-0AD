# Fetch the exact public audition previews. Originals may require Freesound account.
import pathlib, urllib.request
sources = {
  "anvil_a": "https://cdn.freesound.org/previews/363/363169_5487341-hq.mp3",
  "anvil_b": "https://cdn.freesound.org/previews/270/270588_3094998-hq.mp3",
  "smithy": "https://cdn.freesound.org/previews/609/609757_11576705-hq.mp3",
  "door": "https://cdn.freesound.org/previews/393/393800_1654262-hq.mp3",
  "horn": "https://cdn.freesound.org/previews/223/223368_152878-hq.mp3",
  "war_pipe": "https://cdn.freesound.org/previews/539/539956_4366671-hq.mp3",
  "wood": "https://cdn.freesound.org/previews/494/494476_7667195-hq.mp3",
  "plank": "https://cdn.freesound.org/previews/857/857862_1038806-hq.mp3",
  "leather": "https://cdn.freesound.org/previews/108/108533_1795554-hq.mp3",
  "swing": "https://cdn.freesound.org/previews/733/733888_6703998-hq.mp3"
}
pathlib.Path('foley').mkdir(exist_ok=True)
for name,url in sources.items():
    p=pathlib.Path('foley')/(name+'.mp3')
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=45).read())

"""Foley audition from CC0 Freesound public previews; no original WAV claims."""
import pathlib, subprocess, json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=44100
root=pathlib.Path('foley')
out=root/'clips';out.mkdir(exist_ok=True)
def src(name,start,duration):
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(root/(name+'.mp3')),'-t',str(duration),'-ac','1','-ar',str(SR),'-f','f32le','-']),'<f4').copy()
    return sosfilt(butter(2,45,'highpass',fs=SR,output='sos'),x)
def normalize(x,db=-5,tail=.06):
    x=x.copy(); n=min(len(x)//3,round(SR*.008)); x[:n]*=np.linspace(0,1,n)
    n=min(len(x)//3,round(SR*tail)); x[-n:]*=np.linspace(1,0,n)
    return x*10**(db/20)/max(np.max(np.abs(x)),1e-9)
def blend(a,b,delay,level):
    x=np.zeros(max(len(a),round(delay*SR)+len(b))); x[:len(a)]+=a
    i=round(delay*SR);x[i:i+len(b)]+=b*level;return x
clips=[
('01_Anvil_two_strikes',src('anvil_a',.10,1.28),-6,.12),
('02_Working_smithy',src('smithy',5,1.57),-6,.16),
('03_Anvil_single',src('anvil_b',.37,.94),-7,.09),
('04_Wooden_door',src('door',3.53,1.55),-8,.12),
('05_Wooden_shield',blend(normalize(src('wood',.13,.65)),normalize(src('anvil_b',.40,.44)),.015,.19),-7,.10),
('06_Timber_placement',blend(normalize(src('plank',3.80,.70)),normalize(src('plank',11.50,.62)),.47,.72),-7,.13),
('07_Blade_swoosh',src('swing',0,.54),-10,.07),
('08_Leather_gear',src('leather',3.05,1.07),-10,.08),
('09_Actual_ram_horn',src('horn',.0,2.4),-8,.35),
('10_Pipe_horn_foley',src('war_pipe',0,3.4),-8,.45),
]
sequence=[]; entries=[]; cursor=0
for name,x,db,tail in clips:
    x=normalize(x,db,tail)
    wav=out/(name+'.wav'); wavfile.write(wav,SR,(x*32767).astype(np.int16))
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-c:a','libvorbis','-q:a','5',str(wav.with_suffix('.ogg'))],check=True)
    entries.append({'name':name,'start_s':round(cursor,2),'length_s':round(len(x)/SR,2)})
    sequence.extend([x,np.zeros(round(SR*.85))]);cursor+=len(x)/SR+.85
w=out/'montage.wav';wavfile.write(w,SR,(np.concatenate(sequence)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(w),'-c:a','libmp3lame','-q:a','2',str(root/'Dacian_Foley_Audition_01.mp3')],check=True);w.unlink()
(root/'audition_timestamps.json').write_text(json.dumps(entries,indent=2));print(json.dumps(entries,indent=2))
