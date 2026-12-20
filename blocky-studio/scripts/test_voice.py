"""Robotic stand-in narration with exact word timings (no speech model needed).
Speaks each script word with espeak-ng, trims its silence and joins them with short gaps
(longer after . ! ? and ,), so words.json is known exactly instead of aligned.
usage: python test_voice.py <script.txt> <narration.wav> <words.json> [--wpm 188] [--voice en-us]
For tests only: the real video uses the user's recorded voice-over and align.py."""
import sys, json, re, subprocess, tempfile, os, wave, argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("wav"); ap.add_argument("words")
ap.add_argument("--wpm", type=int, default=188); ap.add_argument("--voice", default="en-us")
a = ap.parse_args()
SR = 48000
words = [w for w in open(a.script, encoding="utf-8").read().split() if re.sub(r"[^A-Za-z0-9']", "", w)]
tmp = tempfile.mkdtemp()

def speak(w):
    p = os.path.join(tmp, "w.wav")
    subprocess.run(["espeak-ng", "-v", a.voice, "-s", str(int(a.wpm * 1.15)), "-w", p, re.sub(r"[^A-Za-z0-9' -]", "", w)], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    loud = np.nonzero(np.abs(x) > 0.02)[0]
    return x[max(0, loud[0] - 200): loud[-1] + 400] if len(loud) else x

out, t, meta = [], 0.0, []
for w in words:
    x = speak(w)
    meta.append({"w": w, "t": round(t, 3), "end": round(t + len(x) / SR, 3)})
    out.append(x); t += len(x) / SR
    gap = 0.34 if w[-1] in ".!?" else 0.18 if w[-1] in ",;:" else 0.03
    out.append(np.zeros(int(gap * SR), np.float32)); t += gap
y = np.concatenate(out + [np.zeros(int(0.6 * SR), np.float32)])
y = (y / max(1e-6, np.abs(y).max()) * 0.8 * 32767).astype(np.int16)
with wave.open(a.wav, "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(y.tobytes())
json.dump({"speech_end": meta[-1]["end"], "words": meta}, open(a.words, "w", encoding="utf-8"), indent=1)
print(f"{len(words)} words, {meta[-1]['end']:.2f} s, {len(words) / meta[-1]['end'] * 60:.0f} wpm (test voice)")
