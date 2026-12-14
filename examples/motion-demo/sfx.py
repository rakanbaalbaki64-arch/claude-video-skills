# Synthesised SFX track (no samples, CC0 by construction), synced to scene.html cues.
import numpy as np, wave, sys
SR, DUR = 48000, 9.0
rng = np.random.default_rng(7)
out = np.zeros((int(SR * DUR), 2))

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); sig = sig[: len(out) - i] * gain
    out[i:i + len(sig), 0] += sig * (1 - max(0, pan)); out[i:i + len(sig), 1] += sig * (1 + min(0, pan))

def env(n, a, d):  # attack/decay in seconds
    tt = np.arange(n) / SR
    return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / d)

def lp(x, k):  # one-pole lowpass, k in 0..1 (per-sample or scalar)
    y = np.zeros_like(x); s = 0.0; k = np.broadcast_to(k, x.shape)
    for i in range(len(x)): s += k[i] * (x[i] - s); y[i] = s
    return y

def boom(len_s=1.6, f0=95, f1=38):
    n = int(len_s * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 9); ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env(n, 0.002, 0.45)
    click = lp(rng.standard_normal(n), 0.25) * env(n, 0.0005, 0.02)
    return np.tanh(1.6 * (body + 0.6 * click))

def hit(len_s=0.5):
    n = int(len_s * SR); tt = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (60 + 120 * np.exp(-tt * 30)) * tt) * env(n, 0.001, 0.12)
    snap = lp(rng.standard_normal(n), 0.5) * env(n, 0.0005, 0.04)
    return np.tanh(1.4 * (thump + 0.5 * snap))

def whoosh(len_s=0.5, up=True):
    n = int(len_s * SR); x = np.linspace(0, 1, n)
    k = 0.02 + 0.35 * (x if up else 1 - x) ** 2
    shape = np.sin(np.pi * x) ** 2
    return lp(rng.standard_normal(n), k) * shape * 1.8

def riser(len_s=1.0):
    n = int(len_s * SR); x = np.linspace(0, 1, n)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * x ** 2) / SR) * 0.25
    noise = lp(rng.standard_normal(n), 0.02 + 0.3 * x ** 2) * 0.9
    return (tone + noise) * x ** 2.2

def pop(f=900, len_s=0.09):
    n = int(len_s * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + f * 1.5 * np.exp(-tt * 60)) * tt) * env(n, 0.0005, 0.025)

def tick(f=2600):
    n = int(0.03 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * env(n, 0.0003, 0.006)

def glitch(len_s=0.25):
    n = int(len_s * SR); x = rng.standard_normal(n)
    x = np.round(x * 3) / 3  # bitcrush
    gate = (np.sin(2 * np.pi * 37 * np.arange(n) / SR) > 0).astype(float)
    return x * gate * 0.5 + np.sign(np.sin(2 * np.pi * 180 * np.arange(n) / SR)) * 0.15 * gate

def shimmer(len_s=1.8):
    n = int(len_s * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for f in (1318, 1760, 2093, 2637):
        s += np.sin(2 * np.pi * f * tt + rng.random() * 6) * (0.5 + 0.5 * np.sin(2 * np.pi * (3 + rng.random() * 3) * tt))
    return s * 0.08 * np.minimum(1, tt / 0.4) * np.minimum(1, (len_s - tt) / 0.5)

# --- cue sheet (matches visual peaks in scene.html) ---
add(boom(), 0.05, 0.9); add(hit(), 0.05, 0.6)          # NOBODY
add(hit(), 0.65, 0.75)                                  # DREW
add(hit(), 1.25, 0.9); add(boom(1.2, 80, 34), 1.25, 0.6)  # THIS. + flash
add(whoosh(0.3, True), 1.45, 0.25)                      # underline
add(whoosh(0.45, True), 1.95, 0.8, pan=-0.4)            # whip out
add(boom(1.8, 70, 30), 2.4, 0.8)                        # ring world
add(shimmer(1.9), 2.45, 1.0)
add(pop(700), 2.6, 0.5)                                  # FRAME pops
add(riser(0.35), 4.25, 0.6)                              # into cards
add(whoosh(0.35, False), 4.6, 0.6)
for k in range(4): add(tick(2000 + k * 250), 4.75 + k * 0.15, 0.5)   # shuffles
for i in range(8): add(pop(600 + i * 90), 5.4 + i * 0.055, 0.45, pan=(-0.3 if i % 2 == 0 else 0.3))
add(whoosh(0.4, True), 5.35, 0.5)
add(riser(0.6), 6.15, 0.55)                              # build
add(glitch(0.26), 6.7, 0.7)                              # glitch slice
for i in range(6): add(tick(3000 - i * 200), 6.9 + i * 0.07, 0.35)  # letters
add(boom(2.0, 100, 32), 7.55, 1.0); add(hit(), 7.55, 0.7)          # DIRECTOR lands
add(whoosh(0.4, True), 7.8, 0.2)

out /= max(1e-9, np.abs(out).max()) / 0.9
pcm = (out * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', sys.argv[1])
