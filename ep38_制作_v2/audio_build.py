#!/usr/bin/env python3
"""EP38 v2 audio: synthesize SFX (pop/accent/slide/thud), mix under BGM,
two-pass loudnorm to -14 LUFS / TP -1.5, fade out last 0.8s, mux, verify."""
import os, subprocess, sys, json, re

BASE = os.path.dirname(os.path.abspath(__file__))
SEG = f"{BASE}/segments"
BGM = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_立案与改稿过程/audio/EP38_BGM_MonkeysSpinningMonkeys_71.4-99.7.m4a")
EV = json.load(open(f"{SEG}/sfx_events.json"))
SR = 48000

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print("FAIL:", " ".join(str(c) for c in cmd[:6]), r.stderr[-700:])
        sys.exit(1)
    return r

# ---- synthesize SFX (mono wav) ----
SFX = {
    # pop: sine sweep 600->200Hz, 0.09s, fast decay
    "pop":    ("sin(2*PI*600*(1-exp(-15.7*t))/15.7)*exp(-26*t)", 0.09, 0.12),
    # accent: bright pip 1100->600, 0.10s
    "accent": ("sin(2*PI*1100*(1-exp(-8.5*t))/8.5)*exp(-20*t)", 0.10, 0.20),
    # slide: soft downward whistle 750->280, 0.28s, raised-cosine envelope
    "slide":  ("sin(2*PI*750*(1-exp(-3.52*t))/3.52)*sin(PI*t/0.28)", 0.28, 0.10),
    # thud: low 130->55, 0.20s
    "thud":   ("sin(2*PI*130*(1-exp(-4.3*t))/4.3)*exp(-15*t)", 0.20, 0.25),
}
for name, (expr, dur, vol) in SFX.items():
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", f"aevalsrc='{expr}':s={SR}:d={dur}",
         "-af", f"volume={vol},aformat=channel_layouts=stereo",
         f"{SEG}/sfx_{name}.wav"])

# ---- mix ----
inputs = ["-i", BGM]
fc = ["[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,aresample=48000[mus]"]
labels = []
idx = 1
def add_sfx(name, when_ms, label):
    global idx
    inputs.extend(["-i", f"{SEG}/sfx_{name}.wav"])
    fc.append(f"[{idx}:a]adelay={when_ms}:all=1[{label}]")
    labels.append(f"[{label}]")
    idx += 1

for i, t in enumerate(EV["pops"]):
    add_sfx("pop", int(t * 1000), f"p{i}")
add_sfx("accent", int(EV["accent_C1"] * 1000), "acc")
add_sfx("slide", int(EV["slide_C4"] * 1000), "sli")
add_sfx("thud", int(EV["thud_C6"] * 1000), "thu")
fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0[sfx]")
fc.append("[mus][sfx]amix=inputs=2:normalize=0[mix]")
mix = f"{SEG}/mix_raw.wav"
run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
     "-map", "[mix]", "-t", "28.24", mix])

# ---- loudnorm pass 1: measure ----
def parse_loudnorm(stderr):
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr)
    return json.loads(blocks[-1])

r = run(["ffmpeg", "-i", mix, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"], )
m = parse_loudnorm(r.stderr)
print("measured:", {k: m[k] for k in ("input_i", "input_tp", "input_lra")})

# ---- loudnorm pass 2: apply + fade out ----
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
      f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
      f":offset={m['target_offset']}:linear=true,afade=t=out:st=27.44:d=0.8")
aud = f"{SEG}/audio_final.wav"
run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-af", ln, "-ar", "48000", aud])

# ---- mux ----
final = f"{BASE}/final/EP38_成片_v2.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", f"{SEG}/silent_v2.mp4", "-i", aud,
     "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-t", "28.24", "-movflags", "+faststart", final])
print("MUXED", final)

# ---- verify ----
r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames",
         "-of", "json", final])
print(json.dumps(json.loads(r.stdout), indent=1))
r = subprocess.run(["ffmpeg", "-i", final, "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True)
mm = parse_loudnorm(r.stderr)
print("FINAL loudness:", {k: mm[k] for k in ("input_i", "input_tp", "input_lra")})
