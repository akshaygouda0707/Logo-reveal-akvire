"""Synthesize 30.0s calm ambient licensed-free music bed + SFX and mix with Edge TTS voiceover."""
import math
import os
import wave
import struct
import array
import av

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(HERE, "public", "audio")
SR = 44100
DURATION = 30.0
N = int(SR * DURATION)

# Exact voiceover placement synced to user's 30s script
VO_SCHEDULE = [
    ("vo_01.mp3", 0.35),   # 0-4s:  "You built something that works." (1.94s -> ends 2.29s)
    ("vo_02.mp3", 4.15),   # 4-9s:  "But the bigger it grows, the more it asks of you." (3.07s -> ends 7.22s)
    ("vo_03.mp3", 9.15),   # 9-12s: "Imagine every enquiry answered." (2.35s -> ends 11.50s)
    ("vo_04.mp3", 12.15),  # 12-15s:"Every detail moving." (1.87s -> ends 14.02s)
    ("vo_05.mp3", 15.10),  # 15-19s:"Your brand speaking before you enter the room." (2.64s -> ends 17.74s)
    ("vo_06.mp3", 18.92),  # 19-22s:"All designed around one vision. Yours." (2.88s -> ends 21.80s)
    ("vo_07.mp3", 22.15),  # 22-25s:"Now build what lets it go further." (2.23s -> ends 24.38s)
    ("vo_08.mp3", 25.20),  # 25-30s:"Akvire. Built around your ambition." (2.66s -> ends 27.86s)
]


def make_stereo():
    return [0.0] * N, [0.0] * N


def add_s(bl, br, i, l, r):
    if 0 <= i < N:
        bl[i] += l
        br[i] += r


def add_tone(bl, br, t0, dur, freq, amp=0.06, attack=0.02, decay=0.25, pan=0.0, freq_end=None, harmonics=None):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    pl = math.sqrt(0.5 * (1.0 - pan))
    pr = math.sqrt(0.5 * (1.0 + pan))
    phase = 0.0
    harm = harmonics or [(1.0, 1.0)]
    for k in range(length):
        t = k / SR
        p = t / max(dur, 1e-4)
        f = freq if freq_end is None else (freq + (freq_end - freq) * p)
        phase += 2.0 * math.pi * f / SR
        env = (t / max(attack, 1e-4)) if t < attack else math.exp(-(t - attack) / max(decay, 1e-4))
        if p > 0.85:
            env *= (1.0 - p) / 0.15
        v = sum(math.sin(phase * m) * w for m, w in harm) * amp * env
        add_s(bl, br, i0 + k, v * pl, v * pr)


def add_pad(bl, br, t0, dur, freqs, amp=0.026, fi=1.6, fo=2.0):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    for idx, f in enumerate(freqs):
        pan = -0.6 + (idx / max(1, len(freqs) - 1)) * 1.2
        pl = math.sqrt(0.5 * (1.0 - pan))
        pr = math.sqrt(0.5 * (1.0 + pan))
        det = (idx % 2 * 2 - 1) * 0.35
        for k in range(length):
            t = k / SR
            env = 1.0
            if t < fi:
                env = 0.5 - 0.5 * math.cos(math.pi * t / fi)
            if t > dur - fo:
                env *= 0.5 - 0.5 * math.cos(math.pi * max(0.0, dur - t) / fo)
            lfo = 0.86 + 0.14 * math.sin(2.0 * math.pi * (0.18 + idx * 0.04) * t)
            v = 0.5 * (math.sin(2.0 * math.pi * (f + det) * t) + math.sin(2.0 * math.pi * (f - det) * t))
            v += 0.14 * math.sin(2.0 * math.pi * f * 2.0 * t)
            s = v * amp * env * lfo
            add_s(bl, br, i0 + k, s * pl, s * pr)


def add_whoosh(bl, br, t0, dur, amp=0.07, f0=220.0, fp=1600.0, f1=340.0, p0=-0.4, p1=0.4):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    seed = (int(t0 * 1000) * 1664525 + 1013904223) & 0xFFFFFFFF
    lp = bp = 0.0
    for k in range(length):
        p = k / max(1, length - 1)
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        noise = (seed / 0xFFFFFFFF) * 2.0 - 1.0
        fc = (f0 + (fp - f0) * (p / 0.45) ** 1.4) if p < 0.45 else (fp + (f1 - fp) * ((p - 0.45) / 0.55) ** 1.2)
        coeff = min(0.85, 2.0 * math.sin(math.pi * min(fc, SR * 0.35) / SR))
        hp = noise - lp - 0.45 * bp
        bp += coeff * hp
        lp += coeff * bp
        env = math.sin(math.pi * p) ** 1.35
        pan = p0 + (p1 - p0) * p
        add_s(bl, br, i0 + k, bp * amp * env * math.sqrt(0.5 * (1 - pan)), bp * amp * env * math.sqrt(0.5 * (1 + pan)))


def add_soft_piano_note(bl, br, t0, freq, amp=0.038, pan=0.0):
    add_tone(bl, br, t0, 2.6, freq, amp=amp, attack=0.025, decay=0.95, pan=pan, harmonics=[(1.0, 1.0), (2.0, 0.22), (3.0, 0.06)])


def load_vo_mono(path):
    resampler = av.AudioResampler(format="s16", layout="mono", rate=SR)
    out = array.array("h")
    with av.open(path) as c:
        st = c.streams.audio[0]
        for f in c.decode(st):
            for rf in resampler.resample(f):
                raw = bytes(rf.planes[0])
                s = array.array("h")
                s.frombytes(raw[:len(raw) - (len(raw) % 2)])
                out.extend(s)
    return out


def write_wav(path, bl, br, gain=0.9):
    peak = max(max(abs(x) for x in bl), max(abs(x) for x in br), 1e-6)
    norm = min(1.0, gain / peak)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for i in range(N):
            env = 1.0
            if i < int(0.06 * SR):
                env = i / (0.06 * SR)
            elif i > N - int(0.8 * SR):
                env = (N - i) / (0.8 * SR)
            l = math.tanh(bl[i] * norm * 1.1) * env * 0.92
            r = math.tanh(br[i] * norm * 1.1) * env * 0.92
            buf.extend(struct.pack("<hh", int(max(-1.0, min(1.0, l)) * 32767), int(max(-1.0, min(1.0, r)) * 32767)))
        wf.writeframes(bytes(buf))


def main():
    # 1. Build clean voiceover stem (30.0s)
    vl, vr = make_stereo()
    for fn, t0 in VO_SCHEDULE:
        p = os.path.join(AUDIO_DIR, fn)
        samples = load_vo_mono(p)
        i0 = int(t0 * SR)
        for k, s in enumerate(samples):
            val = (s / 32768.0) * 0.95
            add_s(vl, vr, i0 + k, val, val)
    vo_wav = os.path.join(AUDIO_DIR, "akvire-voiceover.wav")
    write_wav(vo_wav, vl, vr, gain=0.88)

    # 2. Build soft royalty-free cinematic ambient music + subtle SFX stem
    ml, mr = make_stereo()
    # Warm harmonic progression: Am9 -> Fmaj7 -> Cmaj9 -> G6 -> Dmaj9 (dawn resolution)
    add_pad(ml, mr, 0.0, 9.5, [110.0, 164.81, 196.0, 246.94], amp=0.022, fi=1.2, fo=2.5)
    add_pad(ml, mr, 8.2, 7.6, [87.31, 130.81, 164.81, 220.0], amp=0.024, fi=1.8, fo=2.2)
    add_pad(ml, mr, 14.4, 7.8, [130.81, 196.0, 246.94, 293.66], amp=0.025, fi=1.8, fo=2.2)
    add_pad(ml, mr, 20.6, 5.4, [146.83, 220.0, 277.18, 329.63], amp=0.028, fi=1.4, fo=1.8)
    add_pad(ml, mr, 24.5, 5.5, [146.83, 220.0, 277.18, 329.63, 440.0], amp=0.032, fi=1.0, fo=1.4)

    # Gentle atmospheric piano/bell arpeggio pulses
    notes = [
        (0.5, 440.0, -0.25), (2.2, 523.25, 0.25),
        (4.5, 392.0, -0.3), (6.0, 440.0, 0.3), (7.3, 493.88, -0.15),
        (9.3, 523.25, 0.2), (10.8, 659.25, -0.2),
        (12.3, 587.33, 0.25), (13.6, 783.99, -0.25),
        (15.3, 659.25, 0.2), (16.8, 587.33, -0.2),
        (19.2, 523.25, 0.0), (20.6, 659.25, 0.2),
        (22.3, 587.33, -0.2), (23.7, 739.99, 0.2),
    ]
    for nt, nf, npan in notes:
        add_soft_piano_note(ml, mr, nt, nf, amp=0.024, pan=npan)

    # Subtle SFX synced to scene transitions (ducked gently under VO!)
    add_tone(ml, mr, 0.15, 0.9, 76, amp=0.08, attack=0.02, decay=0.4, freq_end=42)        # 0s dot glow
    for k in range(4):  # 4-9s crowding notifications soft ticks
        add_tone(ml, mr, 4.9 + k * 0.72, 0.18, 920 + k * 140, amp=0.028, attack=0.004, decay=0.06, pan=-0.35 + k * 0.23)
    add_whoosh(ml, mr, 8.75, 0.75, amp=0.065, p0=-0.3, p1=0.3)                            # 9s clear to AI agent
    add_tone(ml, mr, 11.4, 0.45, 783.99, amp=0.045, attack=0.006, decay=0.18)             # Petal 1
    add_whoosh(ml, mr, 11.9, 0.65, amp=0.055)                                             # 12s dashboard
    add_tone(ml, mr, 13.7, 0.38, 659.25, amp=0.042, attack=0.006, decay=0.15, pan=-0.2)   # Petal 2
    add_tone(ml, mr, 14.3, 0.42, 880.00, amp=0.044, attack=0.006, decay=0.16, pan=0.2)    # Petal 3
    add_whoosh(ml, mr, 14.9, 0.75, amp=0.058, p0=0.3, p1=-0.3)                            # 15s website + video
    add_tone(ml, mr, 17.5, 0.38, 659.25, amp=0.040, attack=0.006, decay=0.16, pan=-0.2)   # Petal 4
    add_tone(ml, mr, 18.2, 0.42, 987.77, amp=0.042, attack=0.006, decay=0.16, pan=0.2)    # Petal 5
    add_whoosh(ml, mr, 19.0, 0.95, amp=0.062)                                             # 19s marketing ripples
    add_tone(ml, mr, 21.1, 0.55, 1046.5, amp=0.045, attack=0.008, decay=0.24)             # Petal 6
    add_whoosh(ml, mr, 22.0, 1.3, amp=0.08, f0=180, fp=2200, f1=600)                      # 22s 6 petals rotate
    # 25s Akvire bloom chord + soft sub
    add_tone(ml, mr, 25.0, 1.5, 98, amp=0.13, attack=0.02, decay=0.55, freq_end=38)
    add_tone(ml, mr, 25.02, 2.6, 587.33, amp=0.052, attack=0.06, decay=1.0, pan=-0.25)
    add_tone(ml, mr, 25.06, 2.6, 880.00, amp=0.048, attack=0.08, decay=1.05, pan=0.25)
    add_tone(ml, mr, 25.12, 2.5, 1174.66, amp=0.040, attack=0.12, decay=1.0, pan=0.0)

    music_wav = os.path.join(AUDIO_DIR, "akvire-music.wav")
    write_wav(music_wav, ml, mr, gain=0.72)

    # 3. Mix VO (prominent) + Music/SFX (gentle side-ducked under voice!) into final preview MP3/WAV
    # Compute smooth voice activity envelope to duck music by ~40% whenever VO speaks
    xl, xr = make_stereo()
    win = int(0.08 * SR)
    for i in range(N):
        vo_abs = max(abs(vl[i]), abs(vr[i]))
        duck = 0.52 if vo_abs > 0.03 else 1.0
        xl[i] = vl[i] * 1.10 + ml[i] * 0.42 * duck
        xr[i] = vr[i] * 1.10 + mr[i] * 0.42 * duck
    mix_wav = os.path.join(AUDIO_DIR, "akvire-master-mix.wav")
    write_wav(mix_wav, xl, xr, gain=0.90)
    print("Wrote:", vo_wav, music_wav, mix_wav)


if __name__ == "__main__":
    main()
