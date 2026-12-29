"""잔잔한 배경 음악을 코드로 만든다 (저작권 없는 자체 제작).

사용법: python3 make_music.py <길이(초)> <출력.wav>
Am - F - C - G 화음 패드(코드당 6초) + 1.5초마다 가벼운 종소리.
가장 낮은 음도 100 Hz 이상으로 둔다 (휴대폰 스피커 떨림 방지).
"""
import sys
import wave

import numpy as np

L = float(sys.argv[1])
out = sys.argv[2]
sr = 48000
n = int(sr * L)
t = np.arange(n) / sr


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


chords = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
dur = 6.0
pad = np.zeros(n)
for k in range(int(L / dur) + 1):
    ch = chords[k % 4]
    st = k * dur
    s = int(max(0, st - 1.5) * sr)
    e = min(n, int((st + dur + 1.5) * sr))
    if s >= n:
        break
    tt = t[s:e] - st
    env = np.clip((tt + 1.5) / 2.5, 0, 1) * np.clip((dur + 1.5 - tt) / 2.5, 0, 1)
    env = np.sin(env * np.pi / 2) ** 2
    for m in ch:
        for det in (-0.12, 0.12):
            ph = 2 * np.pi * hz(m) * (1 + det / 100) * tt
            pad[s:e] += env * (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)) * 0.06
    f = hz(ch[0] - 12) if hz(ch[0] - 12) >= 100 else hz(ch[0])
    pad[s:e] += env * np.sin(2 * np.pi * f * tt) * 0.05

bell = np.zeros(n)
for j in range(int(L / 1.5)):
    st = j * 1.5
    ch = chords[int(st // dur) % 4]
    m = ch[(j * 2) % 4] + 12
    s = int(st * sr)
    e = min(n, s + int(3 * sr))
    tt = t[s:e] - st
    bell[s:e] += np.exp(-tt * 1.6) * np.sin(2 * np.pi * hz(m) * tt) * np.minimum(1, tt * 200) * 0.05

mix = pad + bell
y = np.zeros_like(mix)
a = np.exp(-2 * np.pi * 3500 / sr)
acc = 0.0
for i in range(n):
    acc = (1 - a) * mix[i] + a * acc
    y[i] = acc
y *= np.minimum(1, np.minimum(t / 0.3, (L - t) / 1.5))
y = y / np.abs(y).max() * 0.5
st = np.stack([y, np.roll(y, int(0.012 * sr))], 1)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
