"""Turn each narration block in docs/VIDEO_NARRATION.md into video/voice/NN.mp3 (ElevenLabs). Skips clips that are already up to date."""
import hashlib, json, os, re, sys, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
VOICE = os.environ.get("ELEVEN_VOICE", "JBFqnCBsd6RMkjVDRZzb")   # George, a free default voice
MODEL = os.environ.get("ELEVEN_MODEL", "eleven_flash_v2_5")     # Flash: half the credits of multilingual v2
key = next((l.split("=", 1)[1].strip() for l in (ROOT / ".env").read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")), None)
if not key: sys.exit("ELEVENLABS_API_KEY is not in .env")
md = (ROOT / "docs/VIDEO_NARRATION.md").read_text()
blocks = re.findall(r"^## (\d\d) · [^\n]*\n\n(.+?)\n", md, re.M)
out = ROOT / "video/voice"; out.mkdir(parents=True, exist_ok=True)
spent = 0
for n, text in blocks:
    mp3, tag = out / f"{n}.mp3", out / f"{n}.txt"
    stamp = hashlib.sha256(f"{VOICE}|{MODEL}|{os.environ.get('ELEVEN_SPEED', '1.2')}|{text}".encode()).hexdigest()
    if mp3.exists() and tag.exists() and tag.read_text() == stamp:
        continue
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": MODEL, "voice_settings": {"stability": 0.5, "similarity_boost": 0.75, "speed": float(os.environ.get("ELEVEN_SPEED", "1.2"))}}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    mp3.write_bytes(urllib.request.urlopen(req, timeout=120).read()); tag.write_text(stamp); spent += len(text)
    print(f"{n}: generated ({len(text)} characters)")
print(f"done; {spent} characters sent this run")
