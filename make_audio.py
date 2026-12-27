#!/usr/bin/env python3
"""Procedural cinematic soundtrack for THE LAST GUARDIAN (24s, 48kHz stereo).
Rain bed + dawn drone + riser + synced impacts + dawn pad. Pure numpy."""
import numpy as np, wave

SR = 48000
DUR = 24.0
N = int(SR * DUR)
t = np.arange(N) / SR
L = np.zeros(N); R = np.zeros(N)

rng = np.random.default_rng(777)

def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))

def place(sig, at, gain=1.0, pan=0.0):
    """pan: -1 left, +1 right"""
    i0 = int(at * SR)
    n = min(len(sig), N - i0)
    if n <= 0: return
    gl = gain * (1 - pan) * 0.7071 + gain * 0.5 * pan * 0  # keep simple below
    lg = gain * np.sqrt((1 - pan) / 2 + 0.5) if pan >= 0 else gain * np.sqrt((1 + pan) / 2)
    rg = gain * np.sqrt((1 + pan) / 2) if pan >= 0 else gain * np.sqrt((1 - pan) / 2)
    L[i0:i0+n] += sig[:n] * lg
    R[i0:i0+n] += sig[:n] * rg

def fft_filter(x, lo=None, hi=None, soft=0.02):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1/SR)
    m = np.ones_like(f)
    if lo:
        m *= 1/(1+np.exp(-(f-lo*0.5)/ (lo*soft+1)))
    if hi:
        m *= 1/(1+np.exp((f-hi*1.15)/ (hi*soft+1)))
    return np.fft.irfft(X*m, len(x))

# ---------- 1) rain bed (deterministic noise) ----------
rain = rng.standard_normal(N)
rain = fft_filter(rain, lo=350, hi=6500)
rain /= np.max(np.abs(rain)) + 1e-9
fade = np.minimum(sstep := (np.clip(t/2.2,0,1)), np.clip((DUR-t)/2.0,0,1))
L += rain * 0.045 * fade
R += np.roll(rain, int(SR*0.013)) * 0.045 * fade

# ---------- 2) dawn drone ----------
drone = (np.sin(2*np.pi*55*t) + 0.7*np.sin(2*np.pi*55.7*t+0.3)
         + 0.35*np.sin(2*np.pi*110*t) + 0.5*np.sin(2*np.pi*27.5*t+1.1))
lfo = 0.75 + 0.25*np.sin(2*np.pi*0.13*t)
fadein = np.clip(t/4.0, 0, 1)
d_gain = 0.055 * fadein * lfo
L += drone * d_gain; R += drone * d_gain

# ---------- 3) riser into climax (15.0 -> 17.6) ----------
a, b = 15.0, 17.65
ia, ib = int(a*SR), int(b*SR)
n = ib - ia
tt = np.arange(n)/SR
sw = (b-a)
f_sweep = 140 * (2 ** (tt/sw * 2.6))     # 140 -> ~700 Hz
phase = 2*np.pi*np.cumsum(f_sweep)/SR
riser_tone = np.sin(phase) * (tt/sw)**1.6
riser_noise = rng.standard_normal(n)
riser_noise = fft_filter(riser_noise, lo=420, hi=3800)
riser_noise *= (tt/sw)**2.2
riser = (0.6*riser_tone + 0.8*riser_noise)
riser *= (1 - np.clip((tt - sw*0.94)/ (sw*0.06), 0, 1))  # cut at end
place(riser, a, 0.16)

# ---------- 4) impacts ----------
def kick(f0=85, f1=32, dur=0.42, noise_amp=0.4):
    n = int(dur*SR); tt = np.arange(n)/SR
    f = f1 + (f0-f1)*np.exp(-tt*9)
    ph = 2*np.pi*np.cumsum(f)/SR
    body = np.sin(ph) * env_exp(n, dur*0.3)
    ns = rng.standard_normal(n) * env_exp(n, 0.045) * noise_amp
    ns = fft_filter(ns, lo=180, hi=4200)
    return body + ns

def whoosh(dur=0.5, f0=300, f1=1400):
    n = int(dur*SR); tt = np.arange(n)/SR
    ns = rng.standard_normal(n)
    f = f0 + (f1-f0)*np.sin(np.pi*tt/dur)
    X = np.fft.rfft(ns); fr = np.fft.rfftfreq(n, 1/SR)
    X *= np.exp(-((fr-f.max()*0.6)/(f.max()*0.4))**2)
    ns = np.fft.irfft(X, n)
    w = np.sin(np.pi*tt/dur)**1.5
    return ns * w

def metal_ring(dur=1.4):
    n = int(dur*SR); tt = np.arange(n)/SR
    r = (0.6*np.sin(2*np.pi*2360*t[:n]) + 0.4*np.sin(2*np.pi*3720*t[:n]+0.7)
         + 0.3*np.sin(2*np.pi*1180*t[:n]+0.2))
    return r * env_exp(n, dur*0.28)

for i, at in enumerate([10.0, 10.85, 11.7, 12.55, 13.4]):
    place(kick(70+i*4, 30, 0.36, 0.35), at, 0.30, pan=((i%3)-1)*0.25)

place(kick(95, 26, 0.55, 0.5), 14.3, 0.42)          # landing
place(whoosh(0.55, 250, 1500), 14.62, 0.30)          # leap
place(whoosh(0.5, 1600, 300), 16.2, 0.26)            # spin windup
place(kick(105, 24, 0.8, 0.55), 16.8, 0.60)          # SPIN HIT (during slow-mo)
place(metal_ring(1.5), 16.82, 0.16)
place(kick(80, 28, 0.5, 0.4), 17.86, 0.34)           # snap out of slow-mo
place(kick(60, 22, 0.9, 0.3), 23.35, 0.30)           # final soft boom

# ---------- 5) dawn pad (19.2 -> end) ----------
ia = int(19.2*SR); n = N - ia
tp = np.arange(n)/SR
pad = (np.sin(2*np.pi*110*tp) + 0.8*np.sin(2*np.pi*220*tp+0.2)
       + 0.6*np.sin(2*np.pi*261.63*tp+0.5) + 0.5*np.sin(2*np.pi*329.63*tp+0.9)
       + 0.4*np.sin(2*np.pi*493.88*tp+1.3))
pad = fft_filter(pad, lo=90, hi=2400)
pad_env = np.clip(tp/2.2, 0, 1)**1.5 * np.clip((DUR-19.2-tp)/1.6, 0, 1)
L[ia:] += pad * 0.05 * pad_env
R[ia:] += np.roll(pad, int(SR*0.009)) * 0.05 * pad_env

# ---------- master ----------
mix = np.stack([L, R], axis=1)
mix = np.tanh(mix * 1.15)            # gentle glue
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 10 ** (-1.5/20)               # -1.5 dBFS
pcm = (mix * 32767).astype(np.int16)

with wave.open("/tmp/sm12/audio.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("AUDIO OK /tmp/sm12/audio.wav", pcm.shape)
