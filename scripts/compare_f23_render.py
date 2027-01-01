#!/usr/bin/env python3
"""Compare private Focus 23 source interval with a Farfield preset render.

Uses one optional stereo-linked RMS gain and reports both unadjusted and
adjusted level differences. Does not export audio or claim perceptual matches.
"""
from __future__ import annotations
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

try:
    from scripts._research_output import check_output, write_report
except ModuleNotFoundError:  # Running python scripts/<name>.py directly.
    from _research_output import check_output, write_report

BANDS = ((20,80),(80,120),(120,200),(200,500),(500,1000),(1000,4000),(4000,8000),(8000,16000))


def read_window(path:Path,start_s:float,duration_s:float)->tuple[np.ndarray,int]:
    with sf.SoundFile(path) as f:
        if f.channels!=2:raise ValueError('expected 2 channels')
        sample_rate=f.samplerate
        start=round(start_s*sample_rate); count=round(duration_s*sample_rate)
        if count<=0 or start<0 or start+count>f.frames:raise ValueError('window outside audio')
        f.seek(start)
        return f.read(count,dtype='float64',always_2d=True),sample_rate


def powers_and_stereo(x:np.ndarray,sr:int)->dict:
    fft_size=min(65536,len(x)); overlap=fft_size//2
    freq,p_l=signal.welch(x[:,0],fs=sr,nperseg=fft_size,noverlap=overlap)
    _,p_r=signal.welch(x[:,1],fs=sr,nperseg=fft_size,noverlap=overlap)
    _,cross=signal.csd(x[:,0],x[:,1],fs=sr,nperseg=fft_size,noverlap=overlap)
    msc=np.abs(cross)**2/np.maximum(p_l*p_r,1e-30)
    df=freq[1]-freq[0]
    out={}
    for lo,hi in BANDS:
        if hi>=sr/2:continue
        idx=(freq>=lo)&(freq<hi)
        pw=[float(p_l[idx].sum()*df),float(p_r[idx].sum()*df)]
        out[f'{lo}-{hi}']={'power_fs2_LR':pw,'median_msc':float(np.median(msc[idx]))}
    return out


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-pcm',type=Path,required=True)
    p.add_argument('--render',type=Path,required=True)
    p.add_argument('--source-start',type=float,required=True)
    p.add_argument('--render-start',type=float,default=0)
    p.add_argument('--duration',type=float,default=60)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    check_output(p, args.output, args.source_pcm, args.render)
    a,sr=read_window(args.source_pcm,args.source_start,args.duration)
    b,sr_b=read_window(args.render,args.render_start,args.duration)
    if sr!=sr_b:raise ValueError('source and render sampling rates differ')
    if not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('nonfinite audio')
    source= powers_and_stereo(a,sr)
    render= powers_and_stereo(b,sr)
    gain = np.sqrt(np.mean(a*a)/np.mean(b*b)) if np.mean(b*b)>0 else 1
    aligned=powers_and_stereo(b*gain,sr)
    bands={}
    for key in source:
        aa=np.maximum(source[key]['power_fs2_LR'],1e-30)
        bb=np.maximum(render[key]['power_fs2_LR'],1e-30)
        cc=np.maximum(aligned[key]['power_fs2_LR'],1e-30)
        bands[key]={
            'unadjusted_render_minus_source_power_db_LR':[float(v) for v in 10*np.log10(bb/aa)],
            'linked_rms_matched_render_minus_source_power_db_LR':[float(v) for v in 10*np.log10(cc/aa)],
            'source_median_msc':source[key]['median_msc'],
            'render_median_msc':render[key]['median_msc'],
        }
    result={'schema_version':'1.0','source_label':args.source_pcm.name,'render_label':args.render.name,
            'source_window_s':[args.source_start,args.source_start+args.duration],
            'render_window_s':[args.render_start,args.render_start+args.duration],
            'linked_rms_matched_gain_db':float(20*np.log10(gain)),
            'unadjusted_source_rms_LR':[float(v) for v in np.sqrt(np.mean(a*a,axis=0))],
            'unadjusted_render_rms_LR':[float(v) for v in np.sqrt(np.mean(b*b,axis=0))],
            'band_comparisons':bands,
            'limitations':['Gain-matched diagnostics cannot verify absolute source loudness.',
                           'Stochastic bed waveforms are not expected to cancel.',
                           'Original source may contain residual music/narration.']}
    write_report(args.output, result)
    print(f'wrote {args.output}; optional linked RMS-match gain = {result["linked_rms_matched_gain_db"]:+.3f} dB')
    return 0


if __name__=='__main__':raise SystemExit(main())
