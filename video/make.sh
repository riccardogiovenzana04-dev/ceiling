#!/bin/sh
# Builds video/out/ceiling-demo.mp4: the voice clips in video/voice/NN.mp3 (one per block of
# docs/VIDEO_NARRATION.md) plus a live recording of the real app, in sync.
# Needs: the server on localhost:8000, Google Chrome, ffmpeg, and the 12 clips.
# Clips: generated with ElevenLabs (voice "Ida Freeist", model eleven_v4). video/tts.py can regenerate them
# from an ELEVENLABS_API_KEY in .env if you prefer the API.
set -e
cd "$(dirname "$0")/.."
.venv/bin/python video/record.py
.venv/bin/python - <<'PY'
import json, subprocess
t = json.load(open("video/out/timeline.json"))
args = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "video/out/frames.txt"]
parts = []
for i, s in enumerate(t["scenes"], 1):
    args += ["-i", f"video/voice/{s['n']}.mp3"]
    parts.append(f"[{i}:a]adelay={max(0, s['at_ms'])}|{max(0, s['at_ms'])}[a{i}]")
n = len(t["scenes"])
mix = "".join(f"[a{i}]" for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0:dropout_transition=0[a]"
args += ["-filter_complex", ";".join(parts + [mix, "[0:v]scale=1920:1200:flags=lanczos,fps=30,format=yuv420p[v]"]),
         "-map", "[v]", "-map", "[a]", "-t", f"{t['end_ms'] / 1000:.2f}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", "video/out/ceiling-demo.mp4"]
subprocess.run(args, check=True)
print("wrote video/out/ceiling-demo.mp4")
PY
