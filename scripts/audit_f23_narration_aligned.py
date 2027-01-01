#!/usr/bin/env python3
"""Screen two Lifeline Focus 23 sources against narrator cues and known presets.

Produces source-safe measurement JSON only. Never copies or exports audio.
The matching of known carrier pairs is a *diagnostic*, not a Focus-state
classifier. Prefer the original stereo MP3s; a previously decoded 4 kHz
interleaved float32 file may be supplied using --raw-f32-4k.

Example:
  python scripts/audit_f23_narration_aligned.py \\
    --intro 'LL-Intro-F23.mp3' --intro-cue 18:55 \\
    --free-flow 'LL-Free-Flow-F23.mp3' --free-flow-cue 16:40 \\
    --reference-dir presets --output private/f23-narration-aligned.json
"""
from __future__ import annotations
import argparse
import hashlib
import math
import subprocess
import tempfile
from collections import OrderedDict
from pathlib import Path

import numpy as np
import yaml

try:
    from scripts._research_output import check_output, write_report
except ModuleNotFoundError:  # Running python scripts/<name>.py directly.
    from _research_output import check_output, write_report

SAMPLE_RATE = 4000
WINDOW_S = 45
HOP_S = 15
TOL_HZ = 0.13
FLOOR_DBFS = -68.0
MIN_CONTRAST_DB = 12.0

# These are source-derived F23 research candidates and known tape-era control
# coordinates. Their label does NOT assert a universal Focus state mapping.
TARGETS = OrderedDict([
    ('f21_ground_left', (49.75, 0)), ('f21_ground_right', (50.50, 1)),
    ('f21_delta_left', (99.25, 0)), ('f21_delta_right', (100.75, 1)),
    ('f21_theta200_left', (197.97, 0)), ('f21_theta200_right', (201.97, 1)),
    ('f21_theta250_left', (247.97, 0)), ('f21_theta250_right', (251.97, 1)),
    ('f21_theta300_left', (297.96, 0)), ('f21_theta300_right', (301.96, 1)),
    ('candidate_199_left', (199.22, 0)), ('candidate_200p7_right', (200.72, 1)),
    ('110a_left', (109.85, 0)), ('110a_right', (109.85, 1)),
    ('110b_left', (110.56, 0)), ('110b_right', (110.56, 1)),
    ('suspected_120_left', (120.0, 0)), ('suspected_120_right', (120.0, 1)),
])

PATTERNS = {
    'known_f21_ground_pair': ('f21_ground_left','f21_ground_right'),
    'known_f21_delta_pair': ('f21_delta_left','f21_delta_right'),
    'known_f21_theta200_pair': ('f21_theta200_left','f21_theta200_right'),
    'known_f21_theta250_pair': ('f21_theta250_left','f21_theta250_right'),
    'known_f21_theta300_pair': ('f21_theta300_left','f21_theta300_right'),
    'candidate_199_200p7_pair': ('candidate_199_left','candidate_200p7_right'),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for part in iter(lambda: f.read(1024 * 1024), b''):
            h.update(part)
    return h.hexdigest()


def seconds(value: str) -> int:
    values = value.split(':')
    if len(values) not in (2,3):
        raise ValueError('cue must be MM:SS or HH:MM:SS')
    nums = [int(x) for x in values]
    if any(x < 0 for x in nums) or any(x >= 60 for x in nums[-2:]):
        raise ValueError('invalid cue time '+value)
    if len(nums)==2:
        m,s=nums;return 60*m+s
    h,m,s=nums;return 3600*h+60*m+s


def open_pcm(source: Path, temporary: Path, raw: bool) -> np.ndarray:
    if raw:
        if source.stat().st_size % 8:
            raise ValueError('raw f32 data must have 2 interleaved channels')
        return np.memmap(source,dtype='<f4',mode='r').reshape(-1,2)
    output = temporary / 'decoded-stereo-4k.f32'
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',
                    '-threads','1','-i',str(source),'-map','0:a:0',
                    '-ar',str(SAMPLE_RATE),'-ac','2','-f','f32le','-y',str(output)],
                   check=True)
    return np.memmap(output,dtype='<f4',mode='r').reshape(-1,2)


def project(frequencies: np.ndarray, spectrum: np.ndarray, target: float,
            ear: int) -> dict:
    resolution=frequencies[1]-frequencies[0]
    lo=max(0,math.ceil((target-TOL_HZ)/resolution))
    hi=min(len(frequencies),math.floor((target+TOL_HZ)/resolution)+1)
    if hi<=lo:
        return {'present':False,'reason':'no bins within tolerance'}
    j=lo+int(np.argmax(spectrum[lo:hi,ear]))
    peak=float(spectrum[j,ear])
    floor_idx=np.flatnonzero((frequencies>=target-5)&(frequencies<=target+5)&
                                 (np.abs(frequencies-frequencies[j])>=0.4))
    floor=float(np.median(spectrum[floor_idx,ear])) if len(floor_idx) else 1e-15
    dbfs=20*math.log10(max(peak,1e-15))
    contrast=20*math.log10(max(peak,1e-15)/max(floor,1e-15))
    return {'present':bool(dbfs>=FLOOR_DBFS and contrast>=MIN_CONTRAST_DB),
            'peak_hz':round(float(frequencies[j]),5),
            'peak_amplitude_dbfs':round(dbfs,2),
            'local_contrast_db':round(contrast,2)}


def known_pairs(reference_dir: Path) -> dict[str,list[tuple[float,float]]]:
    """Extract the exact L/R pair forms in earlier Focus presets.

    This matches frequency *possibilities* across their full declared
    schedules. It does not identify which segment is active in the source.
    """
    out={}
    if not reference_dir.exists():
        return out
    for path in sorted(reference_dir.glob('focus-*.yaml')):
        if path.stem.startswith('focus-23'):
            continue
        data=yaml.safe_load(path.read_text(encoding='utf-8'))
        if not isinstance(data,dict):
            continue
        seen=set()
        for seg in data.get('segments',[]):
            for group in seg.get('groups',[]):
                high=group.get('high_ear','right')
                for pair in group.get('pairs',[]):
                    if 'left' in pair and 'right' in pair:
                        seen.add((float(pair['left']),float(pair['right'])))
                    elif 'center' in pair and 'beat' in pair and not isinstance(pair['beat'],dict):
                        c=float(pair['center']);b=float(pair['beat'])/2
                        seen.add((c+b,c-b) if high=='left' else (c-b,c+b))
        if seen:
            out[path.name]=sorted(seen)
    return out


def stage(t:int, cue:int, return_candidate:int) -> str:
    if t<cue-180:return 'earlier_preparation'
    if t<cue-45:return 'immediately_before'
    if t<cue+60:return 'narrated_entry_or_crossfade'
    if t<cue+180:return 'early_F23'
    if t<return_candidate:return 'candidate_F23_body'
    return 'possible_return_or_closing'


def inspect(source:Path, cue:int, return_candidate:int, raw:bool,
            references:dict) -> dict:
    with tempfile.TemporaryDirectory(prefix='f23-private-decode-') as d:
        audio=open_pcm(source,Path(d),raw)
        duration_s=len(audio)/SAMPLE_RATE
        taper=np.hanning(WINDOW_S*SAMPLE_RATE).astype('float32')
        freq=np.fft.rfftfreq(WINDOW_S*SAMPLE_RATE,1/SAMPLE_RATE)
        windows=[]
        for t in range(0,int(duration_s)-WINDOW_S+1,HOP_S):
            x=audio[t*SAMPLE_RATE:(t+WINDOW_S)*SAMPLE_RATE]
            fft=np.abs(np.fft.rfft(x*taper[:,None],axis=0))*2/float(taper.sum())
            cache={}
            def get(hz,ear):
                key=(round(hz,4),ear)
                if key not in cache:cache[key]=project(freq,fft,hz,ear)
                return cache[key]
            targets={key:get(hz,ear) for key,(hz,ear) in TARGETS.items()}
            matches={}
            for label,pairs in references.items():
                found=[]
                for left,right in pairs:
                    if get(left,0)['present'] and get(right,1)['present']:
                        found.append([round(left,4),round(right,4)])
                if found:matches[label]=found
            windows.append({'start_s':t,'end_s':t+WINDOW_S,'stage':stage(t,cue,return_candidate),
                            'targets':targets,'known_preset_pair_matches':matches})
        summaries={}
        for key in dict.fromkeys(w['stage'] for w in windows):
            subset=[w for w in windows if w['stage']==key]
            summary={'windows_overlapping':len(subset),'pairs_present':{},'single_lines_present':{},
                     'known_preset_fingerprint_windows':{}}
            for label,members in PATTERNS.items():
                summary['pairs_present'][label]=sum(
                    all(w['targets'][name]['present'] for name in members) for w in subset)
            for label in ('candidate_199_left','candidate_200p7_right','110a_left','110b_left'):
                summary['single_lines_present'][label]=sum(w['targets'][label]['present'] for w in subset)
            for label in references:
                count=sum(len(w['known_preset_pair_matches'].get(label,[]))>0 for w in subset)
                if count:summary['known_preset_fingerprint_windows'][label]=count
            summaries[key]=summary
        return {'source_name':source.name,'source_sha256':sha256(source),
                'decoded_duration_s':round(duration_s,4),'narration_F23_entry_s':cue,
                'possible_return_after_s':return_candidate,
                'window_s':WINDOW_S,'hop_s':HOP_S,'groups':summaries,'windows':windows}


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--intro',type=Path,required=True)
    p.add_argument('--free-flow',type=Path,required=True)
    p.add_argument('--intro-cue',default='18:55')
    p.add_argument('--free-flow-cue',default='16:40')
    p.add_argument('--return-candidate',default='35:30',help='acoustic screening cut, not narrator-confirmed')
    p.add_argument('--reference-dir',type=Path,default=Path('presets'))
    p.add_argument('--raw-f32-4k',action='store_true',help='inputs are private FFmpeg 4 kHz stereo interleaved float32 files')
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    check_output(p, args.output, args.intro, args.free_flow,
                 *args.reference_dir.glob("focus-*.yaml"))
    refs=known_pairs(args.reference_dir)
    annotated={'intro':(args.intro,seconds(args.intro_cue)),
               'free_flow':(args.free_flow,seconds(args.free_flow_cue))}
    result={'schema_version':'1.0',
            'status':'source-only narrator-aligned screening; not a Focus-state classifier or source/render fidelity proof',
            'reference_presets_scanned':{name:len(pairs) for name,pairs in refs.items()},
            'source_scan':{},
            'method':{'sample_rate_hz':SAMPLE_RATE,'window_seconds':WINDOW_S,'hop_seconds':HOP_S,
                      'min_peak_dbfs':FLOOR_DBFS,'min_local_contrast_db':MIN_CONTRAST_DB,
                      'max_nominal_freq_deviation_hz':TOL_HZ},
            'limitations':['Overlapping windows are not independent.',
                           'Known preset pair match is only one acoustic feature; many Focus levels reuse carriers.',
                           'Spectral peaks may be music, harmonics, or modulation sidebands.',
                           'The focus entry timestamps come from the user listening to narration; no ASR was trusted.',
                           'The apparent return boundary is a candidate and not narration-confirmed.']}
    for name,(path,cue) in annotated.items():
        print('Analyzing',name,'cue',cue,flush=True)
        result['source_scan'][name]=inspect(path,cue,seconds(args.return_candidate),args.raw_f32_4k,refs)
    write_report(args.output, result)
    print('Wrote',args.output)
    for name,v in result['source_scan'].items():
        print(name, v['narration_F23_entry_s'], {k:d['pairs_present'] for k,d in v['groups'].items() if k in ('earlier_preparation','candidate_F23_body')})
    return 0

if __name__=='__main__':raise SystemExit(main())
