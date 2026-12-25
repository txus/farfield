#!/usr/bin/env python3
"""Fit source-only MSS-like stage tones and periodic stereo motion.

The input FLACs remain on the local computer; no source audio or transcript
is exported. Only aggregate line-level, rotation, and texture measurements
are written to the requested JSON file. Example:

    python scripts/fit_gaia_mss_stages.py --source focus27=/private/afterlife.flac \
        --source focus34-35=/private/home.flac --output /tmp/mss-fits.json
"""
import argparse
import json
from pathlib import Path
import numpy as np
import soundfile as sf

LEVELS = {
    'focus27': {'minutes': [10,12,13,14,16,17,20,21,22,23], 'movement_min': 14,
        'pairs': {'theta_390':(390.0,394.0),'theta_494':(491.883,495.883),
            'theta_587':(585.332,589.332),'theta_988_reversed':(989.766,985.766),
            'high_2349':(2349.3,2349.35)}},
    'focus34-35': {'minutes':[10,12,13,14,15,16,17,18,19,20,21], 'movement_min':14,
        'pairs': {'ground_49':(48.5998,49.3992),
            'theta_196':(193.9976,197.9982),'theta_247':(244.7903,249.0927),
            'theta_294':(291.8160,295.5156),'beta_587':(579.0818,595.5797),
            'beta_784':(775.7445,792.2450),'beta_988':(979.5153,996.0215)}},
    'focus42': {'minutes':[10,11,13,14,17,19,20,22], 'movement_min':14,
        'pairs': {'delta_98':(97.2484,98.7492),'theta_196':(193.9976,197.9982),
            'theta_247':(244.9410,248.9422),'theta_294':(291.6647,295.6651),
            'seven_494':(490.2186,497.5476),'seven_587':(583.6631,590.9992),
            'seven_784':(780.3283,787.6580)}},
    'focus49': {'minutes':[10,11,13,14,15,17,18,19,22], 'movement_min':12,
        'pairs': {'ground_49':(48.85,49.15),'delta_98':(97.2484,98.7492),
            'theta_196':(193.9976,197.9982),'theta_247':(244.9410,248.9422),
            'theta_294':(291.6647,295.6651),'alpha_392':(386.9951,396.9950),
            'alpha_494':(488.8829,498.8806),'alpha_587':(582.3309,592.3318)}},
}


def fslice(f, hz, lo, hi):
    return slice(int(np.searchsorted(f, hz+lo)),int(np.searchsorted(f, hz+hi))+1)


def channel_amplitude(frequencies,fft,hz,ear,half_width=0.18):
    # Keep the legacy search grid for other recordings. A retuned member
    # must not pick up a bin just outside the requested narrow range.
    if half_width < 0.18:
        mask = slice(np.searchsorted(frequencies, hz - half_width),
                     np.searchsorted(frequencies, hz + half_width, side="right"))
    else:
        mask=fslice(frequencies,hz,-half_width,half_width)
    peak=np.abs(fft[mask,ear])
    return float(np.max(peak)) if len(peak) else 0.0


def window_pairs(path,starts,pairs,half_width=0.18):
    results={k:[] for k in pairs}
    line_results={k:[] for k in pairs}
    with sf.SoundFile(path) as src:
        sr=src.samplerate
        for minute in starts:
            duration=20
            src.seek(int((minute*60+20)*sr))
            audio=src.read(duration*sr,dtype='float32',always_2d=True)
            win=np.hanning(len(audio)).astype('float32')
            f=np.fft.rfftfreq(len(audio),1/sr)
            sp=np.fft.rfft(audio*win[:,None],axis=0)
            norm=2.0/win.sum()
            for name,(hz_l,hz_r) in pairs.items():
                # Sum over both ears and *both* frequency members, capturing
                # counter-rotating crossfeed from the opposite channel.
                mem_l=np.array([channel_amplitude(f,sp,hz_l,ear,half_width)*norm for ear in (0,1)])
                mem_r=np.array([channel_amplitude(f,sp,hz_r,ear,half_width)*norm for ear in (0,1)])
                rms=np.sqrt((sum(mem_l**2)+sum(mem_r**2))/2)
                results[name].append(float(rms))
                line_results[name].append({'L':np.round(mem_l,6).tolist(),'R':np.round(mem_r,6).tolist(),'source_minute':minute})
    return {k:{'median_amplitude':round(float(np.median(v)),8),
               'amplitude_dbfs':round(float(20*np.log10(max(1e-30,np.median(v)))),2),
               'q10_dbfs':round(float(20*np.log10(max(1e-30,np.quantile(v,0.1)))),2),
               'q90_dbfs':round(float(20*np.log10(max(1e-30,np.quantile(v,0.9)))),2)}
            for k,v in results.items()}


def fit_sine(t,y,period_s):
    X=np.column_stack([np.ones(len(t)),np.sin(2*np.pi*t/period_s),np.cos(2*np.pi*t/period_s)])
    coeff=np.linalg.lstsq(X,y,rcond=None)[0]
    fitted=X@coeff
    r2=1-float(np.sum((y-fitted)**2))/max(1e-30,float(np.sum((y-np.mean(y))**2)))
    return {'mean_db':float(coeff[0]),'amplitude_db':float(np.hypot(coeff[1],coeff[2])),
            'phase_deg':float(np.degrees(np.arctan2(coeff[2],coeff[1]))),'r2':r2,'n':len(t)}


def moving_fit(path,base_start,pairs):
    out={k:[] for k in pairs};texture=[]
    with sf.SoundFile(path) as src:
        sr=src.samplerate
        for t in np.arange(base_start,base_start+240,1.5):
            sec=4; src.seek(int(t*sr));a=src.read(sec*sr,dtype='float32',always_2d=True)
            window=np.hanning(len(a)).astype('float32')
            sp=np.fft.rfft(a*window[:,None],axis=0)
            freq=np.fft.rfftfreq(len(a),1/sr)
            for name,(hz_l,_) in pairs.items():
                mask=fslice(freq,hz_l,-0.55,0.55)
                peak=np.max(np.abs(sp[mask]),axis=0)
                ild=float(20*np.log10(max(1e-15,float(peak[0]))/max(1e-15,float(peak[1]))))
                out[name].append((t+2,ild))
            hi=(freq>=3000)&(freq<6000)
            energies=np.sum(np.abs(sp[hi])**2,axis=0)
            texture.append((t+2,float(10*np.log10(energies[0]/energies[1]))))
    fits={name:fit_sine(np.array(t),np.array(y),30) for name,values in out.items() for t,y in [(list(zip(*values))[0],list(zip(*values))[1])]}
    t,y=map(np.array,zip(*texture));fits['high_band_texture']=fit_sine(t,y,7.5)
    return fits

def parse_source_assignment(text: str) -> tuple[str, Path]:
    label, separator, filename = text.partition('=')
    if not separator or label not in LEVELS or not filename:
        raise argparse.ArgumentTypeError('Use focus27|focus34-35|focus42|focus49=PRIVATE_FILE_PATH')
    return label, Path(filename)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', action='append', required=True,
                        type=parse_source_assignment,
                        help='Repeat focus27=/path/to/privately-held.flac, etc.')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source_paths = dict(args.source)
    if len(source_paths) != len(args.source):
        parser.error('Duplicate level labels are not allowed')
    output = {}
    for label, path in source_paths.items():
        if not path.is_file():
            parser.error(f'Input not readable: {path.name}')
        with sf.SoundFile(path) as audio:
            if audio.channels != 2 or audio.samplerate != 48000:
                parser.error(f'{path.name} must be 48-kHz stereo')
        params = LEVELS[label]
        pairs = params['pairs']
        # The earlier and retuned Step 8 members are only ~0.15 Hz apart.
        # Restrict this fit so the other stage cannot supply the peak.
        width = 0.075 if label == 'focus34-35' else 0.18
        amplitudes = window_pairs(str(path), params['minutes'], pairs, width)
        ref = max(v['amplitude_dbfs'] for v in amplitudes.values())
        for v in amplitudes.values():
            v['relative_to_strongest_db'] = round(v['amplitude_dbfs'] - ref, 2)
        fits = moving_fit(str(path), params['movement_min'] * 60, pairs)
        output[label] = {
            'source_filename': path.name,
            'sample_rate_hz': 48000,
            'fit_window_minutes': params['minutes'],
            'relative_carriers': amplitudes,
            'rotation_texture_fits': fits,
            'limitations': 'Signal model candidate only; no source stem isolation or neural state attribution.',
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote numeric-only evidence for {len(output)} source(s) to {args.output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
