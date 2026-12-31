"""Procedural stereo soundtrack & SFX generator synced to the 24.0s Akvire logo reveal."""
import math
import wave
import struct
import os

SR = 44100
DURATION = 24.0
N = int(SR * DURATION)

buf_l = [0.0] * N
buf_r = [0.0] * N


def add_sample(i, l, r):
    if 0 <= i < N:
        buf_l[i] += l
        buf_r[i] += r


def add_tone(t0, dur, freq, amp=0.1, attack=0.02, decay=0.25, pan=0.0, freq_end=None, harmonics=None):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    pl = math.sqrt(0.5 * (1.0 - pan))
    pr = math.sqrt(0.5 * (1.0 + pan))
    phase = 0.0
    harm = harmonics or [(1.0, 1.0)]
    for k in range(length):
        t = k / SR
        p = t / dur
        f = freq if freq_end is None else (freq + (freq_end - freq) * p)
        phase += 2.0 * math.pi * f / SR
        # Smooth attack + exponential release
        env = 1.0
        if t < attack:
            env = t / max(attack, 1e-4)
        else:
            env = math.exp(-(t - attack) / max(decay, 1e-4))
        # Fade tail cleanly
        if p > 0.85:
            env *= (1.0 - p) / 0.15
        val = 0.0
        for mult, weight in harm:
            val += math.sin(phase * mult) * weight
        s = val * amp * env
        add_sample(i0 + k, s * pl, s * pr)


def add_pad_chord(t0, dur, freqs, amp=0.035, fade_in=1.2, fade_out=1.5):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    for fi, freq in enumerate(freqs):
        pan = -0.55 + (fi / max(1, len(freqs) - 1)) * 1.1
        pl = math.sqrt(0.5 * (1.0 - pan))
        pr = math.sqrt(0.5 * (1.0 + pan))
        detune = (fi % 2 * 2 - 1) * 0.45
        f1 = freq + detune
        f2 = freq - detune
        for k in range(length):
            t = k / SR
            env = 1.0
            if t < fade_in:
                env = 0.5 - 0.5 * math.cos(math.pi * t / fade_in)
            if t > dur - fade_out:
                env *= 0.5 - 0.5 * math.cos(math.pi * max(0.0, dur - t) / fade_out)
            # Slow organic shimmer
            trem = 0.88 + 0.12 * math.sin(2.0 * math.pi * (0.22 + fi * 0.05) * t)
            v = 0.5 * (math.sin(2.0 * math.pi * f1 * t) + math.sin(2.0 * math.pi * f2 * t))
            v += 0.18 * math.sin(2.0 * math.pi * freq * 2.0 * t)
            s = v * amp * env * trem
            add_sample(i0 + k, s * pl, s * pr)


def add_whoosh(t0, dur, amp=0.09, f_lo=220.0, f_peak=1800.0, f_hi=360.0, pan_start=-0.5, pan_end=0.5):
    """Bandpass-swept deterministic noise whoosh."""
    i0 = int(t0 * SR)
    length = int(dur * SR)
    # Deterministic LCG noise
    seed = (int(t0 * 1000) * 1664525 + 1013904223) & 0xFFFFFFFF
    lp = 0.0
    bp = 0.0
    for k in range(length):
        p = k / max(1, length - 1)
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        noise = ((seed / 0xFFFFFFFF) * 2.0 - 1.0)
        # Triangle sweep frequency
        if p < 0.45:
            fc = f_lo + (f_peak - f_lo) * (p / 0.45) ** 1.5
        else:
            fc = f_peak + (f_hi - f_peak) * ((p - 0.45) / 0.55) ** 1.3
        f_coeff = min(0.85, 2.0 * math.sin(math.pi * min(fc, SR * 0.35) / SR))
        q = 0.42
        hp = noise - lp - q * bp
        bp += f_coeff * hp
        lp += f_coeff * bp
        env = math.sin(math.pi * p) ** 1.35
        pan = pan_start + (pan_end - pan_start) * p
        pl = math.sqrt(0.5 * (1.0 - pan))
        pr = math.sqrt(0.5 * (1.0 + pan))
        s = bp * amp * env
        add_sample(i0 + k, s * pl, s * pr)


def add_click(t0, amp=0.14, fc=2600.0, pan=0.0):
    add_tone(t0, 0.065, fc, amp=amp * 0.55, attack=0.002, decay=0.016, pan=pan, freq_end=fc * 0.55)
    add_whoosh(t0, 0.035, amp=amp * 0.65, f_lo=fc * 0.6, f_peak=fc * 1.4, f_hi=fc * 0.8, pan_start=pan, pan_end=pan)


def add_sub_boom(t0, dur=1.2, f_start=92.0, f_end=38.0, amp=0.34):
    add_tone(t0, dur, f_start, amp=amp, attack=0.012, decay=dur * 0.42, pan=0.0, freq_end=f_end, harmonics=[(1.0, 1.0), (2.0, 0.12)])


def build_audio(out_path):
    # ---- Ambient evolving bed (dark 9 PM -> warm morning -> luminous finale) ----
    add_pad_chord(0.0, 8.8, [110.0, 164.81, 220.0, 261.63], amp=0.022, fade_in=0.9, fade_out=2.2)       # Am7 night
    add_pad_chord(7.6, 8.5, [130.81, 196.0, 246.94, 329.63], amp=0.025, fade_in=1.8, fade_out=2.2)      # Cmaj7 build
    add_pad_chord(14.5, 6.2, [146.83, 220.0, 261.63, 329.63], amp=0.028, fade_in=1.6, fade_out=1.8)     # Dm9 momentum
    add_pad_chord(19.7, 4.3, [146.83, 220.0, 277.18, 329.63, 440.0], amp=0.036, fade_in=0.9, fade_out=1.1)  # Dmaj9 morning warmth

    # ---- Scene 1: 9 PM Notification pulses ----
    add_sub_boom(0.28, dur=0.75, f_start=76, f_end=42, amp=0.22)
    add_tone(0.46, 0.85, 880.0, amp=0.10, attack=0.006, decay=0.28, pan=-0.18, harmonics=[(1.0, 1.0), (1.5, 0.35), (2.0, 0.18)])
    add_tone(0.55, 0.90, 1318.5, amp=0.075, attack=0.006, decay=0.32, pan=0.18)
    add_sub_boom(1.26, dur=0.65, f_start=74, f_end=40, amp=0.18)

    # ---- Scene 2: AI Agent Waveform -> Calendar Lock ----
    add_whoosh(2.22, 0.65, amp=0.11, f_lo=180, f_peak=1400, f_hi=420, pan_start=-0.3, pan_end=0.3)
    for i in range(6):
        add_tone(2.75 + i * 0.19, 0.32, 330 + (i % 3) * 110, amp=0.038, attack=0.03, decay=0.12, pan=-0.2 + i * 0.08)
    # Booked calendar lock chime
    add_tone(4.12, 0.65, 659.25, amp=0.10, attack=0.005, decay=0.22, pan=-0.1)
    add_tone(4.24, 0.78, 987.77, amp=0.11, attack=0.005, decay=0.28, pan=0.12)
    # Petal 1 fold
    add_click(5.15, amp=0.11, fc=2400, pan=-0.25)

    # ---- Scene 3: Website Iris Expand & 3D Fly-Through ----
    add_whoosh(5.45, 0.95, amp=0.14, f_lo=200, f_peak=2200, f_hi=520, pan_start=-0.5, pan_end=0.5)
    add_sub_boom(5.55, dur=0.55, f_start=86, f_end=48, amp=0.16)
    add_whoosh(6.65, 1.45, amp=0.18, f_lo=160, f_peak=2600, f_hi=280, pan_start=-0.7, pan_end=0.7)
    # Petal 2 fold
    add_click(8.25, amp=0.11, fc=2600, pan=0.25)

    # ---- Scene 4: Video Timeline Ticks -> Snap Into Reel ----
    for i in range(4):
        add_click(8.95 + i * 0.27, amp=0.095, fc=2100 + i * 260, pan=-0.3 + i * 0.2)
    # Magnetic snap into finished reel
    add_sub_boom(10.22, dur=0.5, f_start=110, f_end=48, amp=0.22)
    add_click(10.22, amp=0.18, fc=3000, pan=0.0)
    # Petal 3 fold
    add_click(11.25, amp=0.11, fc=2700, pan=0.35)

    # ---- Scene 5: Marketing Ripples & Lit Dots ----
    add_sub_boom(11.80, dur=0.95, f_start=82, f_end=38, amp=0.22)
    add_whoosh(11.82, 1.5, amp=0.11, f_lo=280, f_peak=1900, f_hi=420, pan_start=0.0, pan_end=0.0)
    sparkle_freqs = [523.25, 659.25, 783.99, 987.77, 1046.5, 1318.5, 1174.66, 880.0]
    for i, f in enumerate(sparkle_freqs):
        add_tone(12.25 + i * 0.20, 0.55, f, amp=0.052, attack=0.008, decay=0.22, pan=-0.55 + (i / 7) * 1.1)
    # Petal 4 fold
    add_click(14.15, amp=0.11, fc=2800, pan=-0.3)

    # ---- Scene 6: Automation Domino Cascade ----
    dom_times = [14.85, 15.25, 15.65, 16.05, 16.40]
    dom_freqs = [440.0, 523.25, 587.33, 659.25, 783.99]
    for i, (dt, df) in enumerate(zip(dom_times, dom_freqs)):
        pan = -0.5 + i * 0.25
        add_click(dt, amp=0.16, fc=2400 + i * 240, pan=pan)
        add_tone(dt, 0.55, df, amp=0.085, attack=0.006, decay=0.20, pan=pan)
    # Petal 5 fold
    add_click(16.95, amp=0.11, fc=2900, pan=0.2)

    # ---- Scene 7: Software Dashboard Pullback ----
    add_whoosh(17.30, 1.05, amp=0.15, f_lo=1200, f_peak=260, f_hi=650, pan_start=0.45, pan_end=-0.45)
    add_sub_boom(17.45, dur=0.8, f_start=90, f_end=42, amp=0.20)
    # Petal 6 fold
    add_click(19.70, amp=0.12, fc=3100, pan=0.0)

    # ---- Scene 8: Morning — Call Ready ----
    add_tone(20.18, 1.35, 587.33, amp=0.085, attack=0.015, decay=0.48, pan=-0.18)
    add_tone(20.28, 1.45, 880.0, amp=0.095, attack=0.015, decay=0.52, pan=0.18, harmonics=[(1.0, 1.0), (2.0, 0.2)])

    # ---- Scene 9: Finale — 6 Petals Converge + Dot Pierces Center + Light Sweep + "Akvire" ----
    # Cinematic riser
    add_whoosh(21.45, 0.96, amp=0.22, f_lo=160, f_peak=2900, f_hi=1100, pan_start=0.0, pan_end=0.0)
    add_tone(21.48, 0.92, 146.83, amp=0.11, attack=0.65, decay=0.2, pan=0.0, freq_end=293.66)

    # Exact center-pierce boom & light sweep shimmer @ 22.38s!
    add_sub_boom(22.38, dur=1.55, f_start=118, f_end=36, amp=0.38)
    add_whoosh(22.36, 0.85, amp=0.16, f_lo=300, f_peak=3200, f_hi=650, pan_start=-0.2, pan_end=0.2)
    add_tone(22.40, 1.55, 587.33, amp=0.095, attack=0.04, decay=0.72, pan=-0.25, harmonics=[(1.0, 1.0), (2.0, 0.25)])
    add_tone(22.44, 1.52, 880.00, amp=0.085, attack=0.06, decay=0.70, pan=0.25, harmonics=[(1.0, 1.0), (1.5, 0.2)])
    add_tone(22.50, 1.46, 1174.66, amp=0.075, attack=0.08, decay=0.68, pan=0.0)

    # Soft limiter & final master fade-out
    peak = max(max(abs(x) for x in buf_l), max(abs(x) for x in buf_r), 1e-6)
    norm = min(1.0, 0.88 / peak)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for i in range(N):
            # Clean gentle fade in/out
            env = 1.0
            if i < int(0.08 * SR):
                env = i / (0.08 * SR)
            elif i > N - int(0.55 * SR):
                env = (N - i) / (0.55 * SR)
            l = math.tanh(buf_l[i] * norm * 1.15) * env * 0.92
            r = math.tanh(buf_r[i] * norm * 1.15) * env * 0.92
            frames.extend(struct.pack("<hh", int(max(-1.0, min(1.0, l)) * 32767), int(max(-1.0, min(1.0, r)) * 32767)))
        wf.writeframes(bytes(frames))
    print(f"Wrote stereo audio: {out_path} ({DURATION:.1f}s @ {SR}Hz)")


if __name__ == "__main__":
    build_audio(os.path.join(os.path.dirname(__file__), "akvire-audio.wav"))
