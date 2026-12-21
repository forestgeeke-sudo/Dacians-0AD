# Public CC0 audition preview downloads. Acquire original masters for production.
import pathlib, urllib.request
sources={
  "cry1": "https://cdn.freesound.org/previews/621/621342_13749321-hq.mp3",
  "cry2": "https://cdn.freesound.org/previews/621/621343_13749321-hq.mp3",
  "cry6": "https://cdn.freesound.org/previews/621/621336_13749321-hq.mp3",
  "group": "https://cdn.freesound.org/previews/621/621371_13749321-hq.mp3",
  "male_fight": "https://cdn.freesound.org/previews/511/511023_1484610-hq.mp3",
  "male_labor": "https://cdn.freesound.org/previews/841/841313_18316981-hq.mp3",
  "male_attack": "https://cdn.freesound.org/previews/517/517858_11074083-hq.mp3",
  "female_labor": "https://cdn.freesound.org/previews/507/507730_9875501-hq.mp3",
  "female_labor2": "https://cdn.freesound.org/previews/188/188363_3500514-hq.mp3"
}
pathlib.Path('voice').mkdir(exist_ok=True)
for name,url in sources.items():
    p=pathlib.Path('voice')/(name+'.mp3')
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=45).read())

import json,pathlib,subprocess,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
SR=44100; root=pathlib.Path('voice'); out=root/'clips';out.mkdir(exist_ok=True)
# name, source, start, duration, peak dB, end fade
cuts=[
('01_Single_warcry_A','cry1',1.27,3.84,-7,.12),
('02_Single_warcry_B','cry2',.83,4.19,-7,.13),
('03_Single_warcry_C','cry6',.32,4.51,-7,.14),
('04_Group_warcry','group',1.61,3.1,-9,.35),
('05_Fight_grunt_A','male_fight',.49,.31,-9,.035),
('06_Fight_grunt_B','male_fight',5.32,.32,-9,.035),
('07_Fight_grunt_C','male_fight',9.02,.4,-9,.045),
('08_Attack_grunt_A','male_attack',1.29,.49,-9,.05),
('09_Attack_grunt_B','male_attack',5.01,.48,-9,.05),
('10_Male_lifting_A','male_labor',2.77,.41,-11,.05),
('11_Male_lifting_B','male_labor',7.88,.49,-11,.05),
('12_Female_lifting_A','female_labor',0,.329,-11,.035),
('13_Female_lifting_B','female_labor2',.02,.55,-11,.055),
('14_Female_lifting_C','female_labor2',2.43,.5,-11,.055)]
seq=[]; rows=[]; cursor=0
for name,source,start,dur,db,fade in cuts:
 x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(root/(source+'.mp3')),'-t',str(dur),'-ac','1','-ar',str(SR),'-f','f32le','-']),'<f4').copy()
 x=sosfilt(butter(2,65,'highpass',fs=SR,output='sos'),x)
 n=min(len(x)//3,round(.008*SR));x[:n]*=np.linspace(0,1,n)
 n=min(len(x)//3,round(fade*SR));x[-n:]*=np.linspace(1,0,n)
 x*=10**(db/20)/max(np.max(np.abs(x)),1e-9)
 wav=out/(name+'.wav');wavfile.write(wav,SR,(x*32767).astype(np.int16))
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-c:a','libvorbis','-q:a','5',str(wav.with_suffix('.ogg'))],check=True)
 rows.append(dict(name=name,source=source,start_s=round(cursor,2),duration=round(len(x)/SR,2)))
 seq.extend([x,np.zeros(round(SR*.7))]);cursor+=len(x)/SR+.7
tmp=out/'montage.wav'; wavfile.write(tmp,SR,(np.concatenate(seq)*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(tmp),'-c:a','libmp3lame','-q:a','2',str(root/'Dacian_Battle_Voice_Audition_01.mp3')],check=True);tmp.unlink()
(root/'timestamps.json').write_text(json.dumps(rows,indent=2));print(json.dumps(rows,indent=2))
