# Vice Replay video timing audit (Dec 7, 2026)

Maintenance asked for a targeted check of cumulative transitions, map-pin timing, narration and captions in the Vice
Replay renderer (`studio/make_video.py`, `studio/charts.py`). What If Arena and Maintenance finished their own
investigations, so they are not repeated here. ffmpeg 6.1.1.

**Result: no cumulative drift and no timing defect.** One minor readability note on very short map segments.

## How the timeline is built (code reading)
- Every segment is rendered as its own file. The narration is delayed 200 ms (`adelay=200|200`), padded and trimmed to
  the segment length (`dur = voice + pad`, 0.2 s on Shorts), and the picture is cut to the same `-t dur`.
- The segments are joined with the concat demuxer and stream copy. There are **no cross-fades** (`xfade`/`acrossfade`
  appear nowhere), so transitions never overlap segments and cannot shorten the timeline. Shorts use hard cuts; long
  videos dip to black inside each segment.
- `mix_audio` re-encodes only the audio (asplit, sidechain-ducked music, sfx, amix) with `-c:v copy`; `loudnorm` does the
  same. Sound-effect cut times come from each rendered file's real duration, not from the planned numbers.
- Captions are burned into each segment and word-aligned to that segment's own narration.

The one way this design could drift is if the audio re-encode squeezed out the tiny audio/video length differences at
each join. That was tested directly.

## Synthetic reproduction (same ffmpeg steps)
30 segments, 93 s, line lengths 1.8-4.6 s that are never frame-aligned. Each segment is one solid colour plus a 4 kHz
beep at the start of its line. The test went through the same steps as the renderer: per-segment render, concat with
stream copy, `mix_audio`, then `loudnorm`. Colour cuts were found with exact per-frame hashes and beep onsets with a
filtered silence detector. The expected beep is 200 ms after each cut.

| Variant | Beep after cut (min / max) | Trend along the video | Video / audio length |
|---|---|---|---|
| Voice only | 184.6 / 208.0 ms | -0.14 ms per segment (none) | 93.117 / 93.222 s |
| Voice + music + sfx | 184.6 / 208.0 ms | -0.15 ms per segment (none) | 93.117 / 93.222 s |

The offset moves in a bounded sawtooth of about ±15 ms around 200 ms (audio frames against 33 ms video frames). It
resets at joins and never accumulates. ±15 ms is well inside what viewers notice, since the commonly cited detectability
range is about +45 / -125 ms. The final audio runs about 0.1 s past the last frame (encoder padding at the end only).

## Real export
`gta6-military-base-jets-short.mp4` (booked 6 PM today): picture cuts at 3.754 s and 7.488 s against planned segment
starts of 3.73 and 7.47 s. The video stream starts 21 ms after the audio. Every cut is within one frame. QC captions vs
speech: PASS, 2% word error.

## Map-pin timing
The zoom card reaches the spot at 55% of its render length (`charts.map_frame`, rendered at segment length + 0.5 s).
Only then does the numbered pin appear and pulse. Across the 12 map-zoom segments in the 8 rendered Shorts that have
timing files:
- the pin appears 1.38-3.03 s into the segment;
- it stays on screen 0.63-1.97 s (median 1.66 s);
- only one segment is under 1 s: `gta6-garage-locations` segment 2, a 2.0 s line, where the pin shows for 0.63 s. The
  next segment shows the map again.

This is not a sync bug: the pin is tied to the segment, not to a word. Recommendation, not applied: keep map-zoom lines
at 2.5 s or longer when writing new episodes. Changing the renderer now would make every booked map Short stale and
force re-renders, for one short pin.

## Narration and captions
- Each line starts 200 ms after its cut.
- The gap between lines is about 0.4-0.46 s on Shorts (pad + delay).
- Captions inherit the segment anchor, so caption-to-voice sync follows the audio result above. The QC step already
  measures captions against speech on every render.

Re-run: save the script below as a file outside the repo and run `python timing_check.py <workdir> 30 none|music` (prints the offsets and the trend; about 2 minutes).

## Appendix: reproduction script
```python
"""Synthetic copy of studio/make_video.py's timing path: per-segment render (adelay 200 ms, apad, atrim to dur, -t dur,
libx264 -r 30 + aac 192k 48 kHz) -> concat demuxer -c copy -> mix_audio (asplit/sidechain/amix, -c:v copy) -> loudnorm
(-c:v copy). Each segment = one solid colour + a 4 kHz beep at the start of its 'voice'. Measures, in the FINAL file,
beep onset minus colour cut (expected 0.200 s for every segment): any growth along the video = cumulative drift."""
import json, random, re, subprocess, sys
from pathlib import Path
W = Path(sys.argv[1]).resolve(); W.mkdir(exist_ok=True); N = int(sys.argv[2]); MUSIC = sys.argv[3] == "music"
def run(c): subprocess.run(c, check=True, capture_output=True)
def dur(p): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)],capture_output=True,text=True).stdout)
ENC = ["-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-ar","48000","-ac","2"]
random.seed(7); cols = ["red","blue","green","yellow","white","purple"]; parts = []; t = 0.0; cuts = []
for i in range(N):
    vd = round(random.uniform(1.8, 4.6), 3)               # Kokoro/Piper line lengths are never frame-aligned
    v = W/f"v{i}.wav"; run(["ffmpeg","-y","-f","lavfi","-i",f"sine=f=4000:d=0.12,apad=whole_dur={vd}","-ar","24000",str(v)])
    d = round(vd + 0.2, 2); o = W/f"s{i}.mp4"
    fc = f"[0:v]fps=30[v];[1:a]adelay=200|200,apad,atrim=0:{d},aformat=sample_rates=48000:channel_layouts=stereo[a]"
    run(["ffmpeg","-y","-f","lavfi","-i",f"color=c={cols[i%6]}:s=180x320:r=30","-i",str(v),"-filter_complex",fc,
         "-map","[v]","-map","[a]","-t",str(d),*ENC,str(o)])
    parts.append(o); cuts.append(t); t += dur(o)
(W/"l.txt").write_text("".join(f"file '{p}'\n" for p in parts))
raw = W/"joined.mp4"; run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(W/"l.txt"),"-c","copy",str(raw)])
total = dur(raw); ins = ["-i",str(raw)]; fc = "[0:a]asplit=2[v][key];"; mix="[v]"; n=1
if MUSIC:
    m = W/"m.wav"; run(["ffmpeg","-y","-f","lavfi","-i","sine=f=220:d=7","-ar","44100",str(m)])
    ins += ["-stream_loop","-1","-i",str(m)]
    fc += (f"[1:a]volume=0.16,afade=t=in:d=0.8,afade=t=out:st={max(0,total-2.5)}:d=2.5,atrim=0:{total},"
           f"aformat=sample_rates=48000:channel_layouts=stereo[mraw];[mraw][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[m];")
    mix += "[m]"; n += 1
    s = W/"sfx.wav"; run(["ffmpeg","-y","-f","lavfi","-i",f"anullsrc=r=44100:cl=stereo:d={total}",str(s)])
    ins += ["-i",str(s)]; fc += f"[{n}:a]volume=0.55,aformat=sample_rates=48000:channel_layouts=stereo[s];"; mix += "[s]"; n += 1
else:
    fc += "[key]anullsink;"
fc += f"{mix}amix=inputs={n}:duration=first:normalize=0[a]"
mixed = W/"mixed.mp4"; run(["ffmpeg","-y",*ins,"-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k",str(mixed)])
final = W/"final.mp4"; run(["ffmpeg","-y","-i",str(mixed),"-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",str(final)])
def onsets(p):
    e = subprocess.run(["ffmpeg","-i",str(p),"-af","highpass=f=2500,highpass=f=2500,silencedetect=n=-40dB:d=0.05","-f","null","-"],capture_output=True,text=True).stderr
    return [float(x) for x in re.findall(r"silence_end: ([\d.]+)", e)]
def vcuts(p):
    o = subprocess.run(["ffmpeg","-v","error","-i",str(p),"-map","0:v","-vf","scale=1:1,format=rgb24","-fps_mode","passthrough","-f","framemd5","-"],capture_output=True,text=True).stdout
    tb = 1/30; cuts = []; last = None
    for ln in o.splitlines():
        if ln.startswith("#tb 0:"):
            a, b = ln.split(":")[1].strip().split("/"); tb = int(a)/int(b)
        if ln.startswith("#") or not ln.strip(): continue
        f = [x.strip() for x in ln.split(",")]
        if f[5] != last: cuts.append(int(f[2]) * tb); last = f[5]
    return cuts
res = {}
for name, p in (("joined", raw), ("final", final)):
    a, c = onsets(p), vcuts(p)
    off = [round(next(x for x in a if x > ck - 0.05) - ck, 4) for ck in c]
    k = range(len(off)); mk = sum(k)/len(off); mo = sum(off)/len(off)
    slope = sum((i-mk)*(o-mo) for i, o in zip(k, off)) / sum((i-mk)**2 for i in k)
    res[name] = {"slope_ms_per_segment": round(slope*1000, 3), "offsets": off, "cuts": len(c), "beeps": len(a), "offset_first": off[:3], "offset_last": off[-3:],
                 "min": min(off), "max": max(off), "drift_last_minus_first": round(off[-1] - off[0], 4),
                 "v_dur": float(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=duration","-of","csv=p=0",str(p)],capture_output=True,text=True).stdout),
                 "a_dur": float(subprocess.run(["ffprobe","-v","error","-select_streams","a:0","-show_entries","stream=duration","-of","csv=p=0",str(p)],capture_output=True,text=True).stdout)}
res["planned_cut_sum"] = round(t, 3)
print(json.dumps(res, indent=1))
```
