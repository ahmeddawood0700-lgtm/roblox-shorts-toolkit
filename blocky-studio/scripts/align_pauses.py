"""Word timings without a speech model: matches the pauses in the recording to the script.
usage: python align_pauses.py <narration.wav> <script.txt> <words.json> [--min-gap 0.12] [--db -38]
Finds the silent gaps in the voice, splits it into speech chunks, then (dynamic programming) assigns consecutive script
words to each chunk so every chunk's length fits its syllables and chunk edges fall on punctuation. Inside a chunk,
words get time in proportion to their syllables. Use when align.py cannot download its model; accurate to about a word
inside long phrases, exact at pauses. Output has the same format as align.py."""
import sys, json, re, subprocess, argparse
import numpy as np, imageio_ffmpeg

ap = argparse.ArgumentParser()
ap.add_argument("wav"); ap.add_argument("script"); ap.add_argument("out")
ap.add_argument("--min-gap", type=float, default=0.12); ap.add_argument("--db", type=float, default=None)
a = ap.parse_args()
SR, HOP = 16000, 160  # 10 ms frames
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", a.wav, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
n = len(x) // HOP
db = 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(axis=1)) + 1e-9)
db = np.convolve(db, np.ones(3) / 3, mode="same")
thr = a.db if a.db is not None else max(np.percentile(db, 10) + 10, np.percentile(db, 95) - 38)
loud = db > thr
# speech chunks: loud runs separated by quiet runs of at least min-gap
chunks, i = [], 0
while i < n:
    if loud[i]:
        j = i
        while j < n and loud[j]: j += 1
        if chunks and (i - chunks[-1][1]) * HOP / SR < a.min_gap: chunks[-1][1] = j
        else: chunks.append([i, j])
        i = j
    else: i += 1
chunks = [(s * HOP / SR, e * HOP / SR) for s, e in chunks if (e - s) * HOP / SR >= 0.06]

NUM = {"7:42": "seven forty two", "300": "three hundred"}
def syl(w):
    w = NUM.get(re.sub(r"[^\w:]", "", w), w).lower()
    return sum(max(1, len(re.findall(r"[aeiouy]+", p)) - (1 if p.endswith("e") and len(p) > 3 and not p.endswith("le") else 0)) for p in re.findall(r"[a-z']+", w)) or 1
words = [w for w in open(a.script, encoding="utf-8").read().split() if re.search(r"[A-Za-z0-9]", w)]
S = np.array([syl(w) for w in words], float)
cs = np.concatenate([[0], np.cumsum(S)])
endp = [2.0 if w.rstrip('"”').endswith((".", "!", "?")) else 1.0 if w.endswith((",", ";", ":")) else 0.0 for w in words]
dur = np.array([e - s for s, e in chunks])
rate = dur.sum() / S.sum()  # seconds per syllable while speaking
K, N = len(chunks), len(words)
INF = 1e18
cost = np.full((K + 1, N + 1), INF); back = np.zeros((K + 1, N + 1), int)
cost[0, 0] = 0
for k in range(1, K + 1):
    d = dur[k - 1]
    for j in range(0, N + 1):
        best, bi = cost[k - 1, j] + 4.0 * d * d + 0.5, j  # empty chunk (breath, noise): penalised
        for i in range(max(0, j - 40), j):
            if cost[k - 1, i] >= INF: continue
            exp = (cs[j] - cs[i]) * rate
            c = cost[k - 1, i] + ((d - exp) / (0.35 + 0.25 * exp)) ** 2 + (0 if endp[j - 1] else 1.5) * (j < N)
            if c < best: best, bi = c, i
        cost[k, j], back[k, j] = best, bi
assign, j = [], N
for k in range(K, 0, -1):
    i = back[k, j]; assign.append((k - 1, i, j)); j = i
assign.reverse()
times = [None] * N
for k, i, j in assign:
    if j <= i: continue
    s, e = chunks[k]; t = s; tot = cs[j] - cs[i]
    for w in range(i, j):
        d = (e - s) * S[w] / tot; times[w] = (t, t + d); t += d
bad = [(k, i, j) for k, i, j in assign if j > i and abs(dur[k] - (cs[j] - cs[i]) * rate) > 0.45 * max(0.6, (cs[j] - cs[i]) * rate)]
json.dump({"speech_end": round(chunks[-1][1], 3), "words": [{"w": w, "t": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(words, times)]}, open(a.out, "w", encoding="utf-8"), indent=1)
print(f"{N} words in {K} speech chunks (threshold {thr:.1f} dB), {rate * 1000:.0f} ms per syllable, {sum(1 for _, i, j in assign if j == i)} empty chunks, {len(bad)} chunks with an unusual pace")
for k, i, j in bad: print(f"  check {chunks[k][0]:.2f}-{chunks[k][1]:.2f} s: {' '.join(words[i:j])}")
