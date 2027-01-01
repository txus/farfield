#!/usr/bin/env python3
"""Analyze decoded stereo audio for source-specific Farfield comparisons.

Read-only: no source samples or invertible spectrum is published. Produces
windowed, aggregated carrier estimates, continuum statistics and coverage.

Input convention: decode the original MP3 using FFmpeg as native-rate stereo
PCM_F32LE WAV, e.g.:
  ffmpeg -nostdin -i source.mp3 -c:a pcm_f32le source-f32.wav

The numerical evidence does not establish a listener state or which components
were intentionally synthesized, and low-activity intervals may include speech.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

try:
    from scripts._research_output import check_output, write_report
except ModuleNotFoundError:  # Running python scripts/<name>.py directly.
    from _research_output import check_output, write_report

BANDS = ((20,80),(80,120),(120,200),(200,500),(500,1000),(1000,4000),(4000,8000),(8000,16000))
CANDIDATE_RADIUS_HZ = 0.12
CENSUS_REDUCTION = 15
CENSUS_WINDOW_S = 60
CANDIDATES = {
    "early_ground_L": 49.75,
    "early_ground_R": 50.50,
    "early_delta_L": 99.25,
    "early_delta_R": 100.75,
    "early_theta_198": 197.98,
    "early_theta_202": 201.98,
    "late_ground_L": 49.75,
    "late_ground_R": 50.50,
    "late_delta_L": 199.24,
    "late_delta_R": 200.73,
    "late_110_a": 109.85,
    "late_110_b": 110.58,
    "late_220_a": 219.70,
    "late_220_b": 221.15,
    "possible_hum_120": 120.00,
}


def sha256_file(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def read_frames(f:sf.SoundFile,start_s:float,length_s:float)->np.ndarray:
    sr=f.samplerate; start=round(start_s*sr); count=round(length_s*sr)
    if start<0 or count<=0 or start+count>f.frames: raise ValueError('window outside decoded source')
    f.seek(start);x=f.read(count,dtype='float64',always_2d=True)
    if len(x)!=count or x.shape[1]!=2 or not np.isfinite(x).all():raise ValueError('invalid source PCM')
    return x


def measure_continuum(x:np.ndarray,fs:int)->dict:
    nperseg=min(65536,len(x)); noverlap=nperseg//2
    wfreq,lpsd=signal.welch(x[:,0],fs=fs,window='hann',nperseg=nperseg,noverlap=noverlap,detrend='constant',scaling='density')
    _,rpsd=signal.welch(x[:,1],fs=fs,window='hann',nperseg=nperseg,noverlap=noverlap,detrend='constant',scaling='density')
    _,cross=signal.csd(x[:,0],x[:,1],fs=fs,window='hann',nperseg=nperseg,noverlap=noverlap,detrend='constant',scaling='density')
    coherence=np.abs(cross)**2/np.maximum(lpsd*rpsd,1e-30)
    df=wfreq[1]-wfreq[0]
    result={}
    for lo,hi in BANDS:
        idx=(wfreq>=lo)&(wfreq<hi)&(wfreq<=fs/2)
        if idx.sum()<3:continue
        powers=[float(lpsd[idx].sum()*df),float(rpsd[idx].sum()*df)]
        result[f'{lo}-{hi}']={
           'mixed_band_power_fs_squared_LR':powers,
           'mixed_band_power_dbfs_LR':[float(10*np.log10(max(p,1e-30))) for p in powers],
           'median_magnitude_squared_coherence':float(np.median(coherence[idx])),
           'band_ild_L_minus_R_db':float(10*np.log10(max(powers[0],1e-30)/max(powers[1],1e-30))),
        }
    return result


def candidate_fit(spectrum: np.ndarray, frequency_axis: np.ndarray, windowed: np.ndarray,
                  sample_rate: float, window_normalization: float, reference: float,
                  limit: float = CANDIDATE_RADIUS_HZ) -> dict:
    """Refine a spectral peak quadratically, then project with its complex phase.

    This bounded FFT estimator avoids expensive whole-window optimizations.
    The fit is a representative stationary sinusoid; drift is assessed by
    comparing disjoint source windows, not hidden in decimal precision.
    """
    magnitudes = np.sum(np.abs(spectrum) ** 2, axis=1)
    indices = np.flatnonzero(np.abs(frequency_axis-reference) <= limit)
    indices = indices[(indices > 0) & (indices < len(frequency_axis)-1)]
    if not len(indices): raise ValueError("candidate outside FFT frequency range")
    peak = int(indices[np.argmax(magnitudes[indices])])
    vals = np.log(np.maximum(magnitudes[peak-1:peak+2], 1e-50))
    denom = vals[0] - 2 * vals[1] + vals[2]
    offset = 0.5 * (vals[0] - vals[2]) / denom if denom != 0 else 0.0
    offset = float(np.clip(offset,-0.5,0.5))
    refined_hz = float(frequency_axis[peak] + offset * (frequency_axis[1]-frequency_axis[0]))
    time = np.arange(len(windowed), dtype=np.float64)/sample_rate
    complex_amplitude = window_normalization * np.einsum('i,ij->j',
        np.exp(-2j*np.pi*refined_hz*time),windowed)
    levels = 20*np.log10(np.maximum(np.abs(complex_amplitude),1e-12))
    # Local continuum diagnostic: same Hann amplitude scale, roughly 2 Hz
    # around the line but excluding the line's main lobe. Treat lines close
    # to this floor as uncertain even if a quadratic peak was returned.
    neighborhood = (np.abs(frequency_axis - refined_hz) >= 0.18) & (np.abs(frequency_axis - refined_hz) <= 1.0)
    continuum = np.median(np.abs(spectrum[neighborhood, :]), axis=0) * window_normalization
    floor_dbfs = 20 * np.log10(np.maximum(continuum, 1e-12))
    c0,c1=complex_amplitude
    return {
        'nominal_hz':reference,'refined_hz':refined_hz,
        'peak_amplitude_dbfs_LR':[float(v) for v in levels],
        'local_median_amplitude_dbfs_LR':[float(v) for v in floor_dbfs],
        'line_above_local_median_db_LR':[float(v) for v in levels - floor_dbfs],
        'phase_L_minus_R_degrees':float((np.degrees(np.angle(c0/c1))+180)%360-180) if min(abs(c0),abs(c1))>1e-10 else None,
        'convention':'Quadratic interpolated Hann FFT peak + coherent complex projection, sinusoid peak amplitude',
    }


def full_track_census(f:sf.SoundFile,step_s:float=CENSUS_WINDOW_S)->list[dict]:
    sr=f.samplerate; count=int(step_s*sr); windows=[]
    for start in range(0,f.frames-count+1,count):
        f.seek(start);x=f.read(count,dtype='float64',always_2d=True)
        reduced=signal.resample_poly(x,1,CENSUS_REDUCTION,axis=0)
        effective_sr=sr/CENSUS_REDUCTION
        n=len(reduced); w=np.hanning(n)
        spec=np.fft.rfft(reduced*w[:,None],axis=0)*2/w.sum()
        freq=np.fft.rfftfreq(n,1/effective_sr)
        combined=np.max(np.abs(spec),axis=1)
        peaks,_=signal.find_peaks(combined,prominence=5e-5,distance=2)
        chosen=sorted((int(i) for i in peaks if 25<freq[i]<1200),key=lambda i:combined[i],reverse=True)[:18]
        windows.append({
          'start_s':start/sr,'end_s':(start+count)/sr,
          'rms_LR':[float(v) for v in np.sqrt(np.mean(x*x,axis=0))],
          'top_tonal_peaks':[{'hz':round(float(freq[i]),4), 'peak_amplitude_dbfs_LR': [round(float(v),2) for v in 20*np.log10(np.maximum(np.abs(spec[i]),1e-12))]} for i in sorted(chosen,key=lambda i:freq[i])],
        })
    return windows


def parse_windows(value:str)->list[tuple[float,float]]:
    results=[]
    for item in value.split(','):
        a,b=item.split(':'); start=float(a);end=float(b)
        if not (0<=start<end):raise ValueError('invalid window '+item)
        results.append((start,end))
    if len(results)<1:raise ValueError('need at least one interval')
    return results


def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-pcm',type=Path,required=True,help='decoded native stereo floating-point WAV')
    parser.add_argument('--source-id',required=True,help='non-private source label')
    parser.add_argument('--original-sha256',required=True,help='original compressed source SHA-256')
    parser.add_argument('--windows',required=True,help='start:end,.. ranges in decoded seconds')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    check_output(parser, args.out, args.source_pcm)
    intervals=parse_windows(args.windows)
    with sf.SoundFile(args.source_pcm) as f:
        if f.channels!=2:raise ValueError('require true stereo audio')
        sr=f.samplerate
        reduction = 35 if sr % 35 == 0 else 1
        census=full_track_census(f)
        fit_windows=[]
        for start,end in intervals:
            x=read_frames(f,start,end-start)
            # Each window shares one downsampled FFT for all candidates.
            down = signal.resample_poly(x, 1, reduction, axis=0)
            reduced_sr = sr / reduction
            n = len(down)
            window = np.hanning(n)
            weighted = down * window[:, None]
            fft = np.fft.rfft(weighted, axis=0)
            frequency_axis = np.fft.rfftfreq(n, 1 / reduced_sr)
            projected = {name: candidate_fit(fft, frequency_axis, weighted, reduced_sr,
                                             2 / window.sum(), hz)
                         for name, hz in CANDIDATES.items()}
            fit_windows.append({
              'start_s':start,'end_s':end,'sample_start':round(start*sr),'sample_end':round(end*sr),
              'rms_LR':[float(v) for v in np.sqrt(np.mean(x*x,axis=0))],
              'continuum_and_stereo':measure_continuum(x,sr),
              'candidate_lines':projected,
            })
        evidence={
          'schema_version':'1.0',
          'source':{'label':args.source_id,'original_sha256':args.original_sha256,'decoded_sample_rate_hz':sr,'decoded_frames':f.frames,'duration_s':f.frames/sr,'channels':2},
          'analysis': {
              'census_window_s': CENSUS_WINDOW_S,
              'candidate_search_hz': f'nominal±{CANDIDATE_RADIUS_HZ}',
              'frequency_fit': 'quadratic interpolated Hann FFT peak and one complex projection',
              'spectral_power': 'Welch PSD density integrated over linear frequency bins, not peak height',
              'decimation': (
                  f'polyphase anti-aliased /{CENSUS_REDUCTION} for full census and '
                  + (f'/{reduction}' if reduction > 1 else 'native rate (/1)')
                  + ' for detailed candidates'
              ),
          },
          'census':census,
          'detailed_windows':fit_windows,
          'caveats':['Time origin follows the supplied PCM file.','Representative intervals may contain music/narration and therefore cannot uniquely identify original DSP components.','Candidate pair nomenclature is exploratory, not a proven binaural or neurological mechanism.','No source audio samples or invertible FFT coefficients are included.'],
        }
    write_report(args.out, evidence)
    print(f'Wrote {args.out} with {len(evidence["census"])} survey windows and {len(fit_windows)} detailed windows')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
