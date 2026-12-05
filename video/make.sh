#!/bin/sh
# Builds video/out/ceiling-demo.mp4: voice clips (ElevenLabs) + a live recording of the real app, in sync.
# Needs: the server on localhost:8000, ELEVENLABS_API_KEY in .env, ffmpeg, node with Playwright.
set -e
cd "$(dirname "$0")/.."
.venv/bin/python video/tts.py
node video/record.mjs
.venv/bin/python - <<'EOF'
import json, subprocess
t = json.load(open("video/out/timeline.json"))
args = ["ffmpeg", "-y", "-v", "error", "-i", "video/out/raw.webm"]
parts = []
for i, s in enumerate(t["scenes"], 1):
    args += ["-i", f"video/voice/{s['n']}.mp3"]
    parts.append(f"[{i}:a]adelay={s['at_ms']}|{s['at_ms']}[a{i}]")
n = len(t["scenes"])
mix = "".join(f"[a{i}]" for i in range(1, n + 1)) + f"amix=inputs={n}:normalize=0:dropout_transition=0[a]"
args += ["-filter_complex", ";".join(parts + [mix]), "-map", "0:v", "-map", "[a]",
         "-t", f"{t['end_ms'] / 1000:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-r", "30", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "video/out/ceiling-demo.mp4"]
subprocess.run(args, check=True)
print("wrote video/out/ceiling-demo.mp4")
EOF
