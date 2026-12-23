#!/usr/bin/env python3
"""Portable source-only carrier-pair fitting for user-supplied recordings.

Example:
    python scripts/measure_f21_source.py --source /private/track.mp3 \
      --preset presets/focus-21-gv-intro.yaml --start 1200 --duration 120 \
      --output /tmp/source-measurement.json

Original published measurements were collected using FFmpeg's Soxr 4kHz
anti-aliased decode. This portable verifier uses scipy.resample_poly on
exact original decoded sample windows; small estimator differences may occur.
No PCM, private paths, or audio excerpts are written to output JSON.
"""
from __future__ import annotations
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np,soundfile as sf,yaml
from scipy import signal


def sha256(path: Path) -> str:
    digest=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            digest.update(block)
    return digest.hexdigest()


def read_resampled_window(path:Path,start:float,duration:float)->tuple[np.ndarray,int]:
    with sf.SoundFile(str(path)) as f:
        if f.channels!=2:raise ValueError('expected stereo recording')
        fs=f.samplerate
        first=round(start*fs); length=round(duration*fs)
        if first<0 or length<=0 or first+length>f.frames:raise ValueError('invalid time interval')
        f.seek(first)
        pcm=f.read(length,dtype='float64',always_2d=True)
    from math import gcd
    d=gcd(4000,fs)
    y=signal.resample_poly(pcm,4000//d,fs//d,axis=0)
    return y,4000


def fit_line(segment:np.ndarray,sr:int,nominal:float)->dict:
    n=len(segment);w=np.hanning(n)
    if n<100 or not 20<nominal<sr/2-5:raise ValueError('invalid fit range')
    spec=np.abs(np.fft.rfft(segment*w,n=6*n)) *2/w.sum()
    f=np.fft.rfftfreq(6*n,1/sr)
    idx=np.flatnonzero((f>=nominal-0.28)&(f<=nominal+0.28))
    if not len(idx):raise ValueError('empty fitting band')
    k=int(idx[np.argmax(spec[idx])]); k=max(1,min(k,len(f)-2))
    v=np.log(np.maximum(spec[k-1:k+2],1e-15))
    denom=v[0]-2*v[1]+v[2]
    adjustment=float(np.clip(0.5*(v[0]-v[2])/denom,-0.5,0.5)) if denom else 0
    frequency=float(f[k]+adjustment*(f[1]-f[0]))
    t=np.arange(n,dtype=float)/sr
    matrix=np.stack([np.sin(2*np.pi*frequency*t),np.cos(2*np.pi*frequency*t)],axis=1)
    coeff=np.linalg.lstsq(matrix*w[:,None],segment*w,rcond=None)[0]
    amplitude=float(np.linalg.norm(coeff))
    floor=spec[(abs(f-nominal)>1)&(abs(f-nominal)<4)]
    return {'frequency_hz':frequency,'peak_amplitude_dbfs':float(20*np.log10(max(amplitude,1e-15))),
            'local_snr_db':float(20*np.log10(max(amplitude,1e-15)/max(float(np.median(floor)),1e-15)))}


def measure(source:Path,preset:Path,start:float,duration:float)->dict:
    data=yaml.safe_load(preset.read_text())
    if data.get('fidelity')!='best-effort':raise ValueError('expected best-effort source profile')
    pcm,fs=read_resampled_window(source,start,duration)
    if round(duration/10)!=duration/10:raise ValueError('duration must be a multiple of 10s')
    fits={}
    for group in data['segments'][0]['groups']:
        pair=group['pairs'][0]
        obs=[]
        for sub in np.array_split(pcm,int(duration//10)):
            obs.append([fit_line(sub[:,0],fs,float(pair['left'])),fit_line(sub[:,1],fs,float(pair['right']))])
        fits[group['name']]={
            'median_frequency_hz_lr':[float(np.median([v[ch]['frequency_hz'] for v in obs])) for ch in (0,1)],
            'median_peak_amplitude_dbfs_lr':[float(np.median([v[ch]['peak_amplitude_dbfs'] for v in obs])) for ch in (0,1)],
            'median_snr_db_lr':[float(np.median([v[ch]['local_snr_db'] for v in obs])) for ch in (0,1)],
        }
    return {'source_basename':source.name,'source_sha256':sha256(source),'preset_name':data['name'],
            'window_seconds':[start,start+duration],'measurement_rate_hz':fs,'fits':fits,
            'limitations':'No source-derived audio or original stems are exported. Not a full source-to-render comparison.'}


def main()->int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,required=True)
    ap.add_argument('--preset',type=Path,required=True)
    ap.add_argument('--start',type=float,default=1200.0)
    ap.add_argument('--duration',type=float,default=120.0)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    result=measure(args.source,args.preset,args.start,args.duration)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print('wrote',args.output)
    return 0

if __name__=='__main__':raise SystemExit(main())
