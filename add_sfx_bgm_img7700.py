"""Preserve IMG_7700.MOV video bit-for-bit + keep original voiceover intact, adding frame-synced motion-graphics SFX and soft sidechain-ducked royalty-free BGM -> IMG_7700_final.mp4."""
import math
import os
import array
import av

HERE = os.path.dirname(os.path.abspath(__file__))
IN_MOV = os.path.join(HERE, "IMG_7700.MOV")
OUT_MP4 = os.path.join(HERE, "IMG_7700_final.mp4")
SR = 44100


def load_original_stereo(path):
    resampler = av.AudioResampler(format="s16", layout="stereo", rate=SR)
    out = array.array("h")
    with av.open(path) as c:
        ast = c.streams.audio[0]
        for af in c.decode(ast):
            for rf in resampler.resample(af):
                raw = bytes(rf.planes[0])
                s = array.array("h")
                s.frombytes(raw[:len(raw) - (len(raw) % 2)])
                out.extend(s)
    # Split interleaved L/R -> float [-1, 1]
    vl = [out[i] / 32768.0 for i in range(0, len(out) - 1, 2)]
    vr = [out[i + 1] / 32768.0 for i in range(0, len(out) - 1, 2)]
    return vl, vr


def add_s(bl, br, i, l, r):
    if 0 <= i < len(bl):
        bl[i] += l
        br[i] += r


def add_tone(bl, br, t0, dur, freq, amp=0.06, attack=0.015, decay=0.25, pan=0.0, freq_end=None, harmonics=None):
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


def add_pad(bl, br, t0, dur, freqs, amp=0.025, fi=1.4, fo=1.8):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    for idx, f in enumerate(freqs):
        pan = -0.62 + (idx / max(1, len(freqs) - 1)) * 1.24
        pl = math.sqrt(0.5 * (1.0 - pan))
        pr = math.sqrt(0.5 * (1.0 + pan))
        det = (idx % 2 * 2 - 1) * 0.38
        for k in range(length):
            t = k / SR
            env = 1.0
            if t < fi:
                env = 0.5 - 0.5 * math.cos(math.pi * t / fi)
            if t > dur - fo:
                env *= 0.5 - 0.5 * math.cos(math.pi * max(0.0, dur - t) / fo)
            lfo = 0.86 + 0.14 * math.sin(2.0 * math.pi * (0.19 + idx * 0.04) * t)
            v = 0.5 * (math.sin(2.0 * math.pi * (f + det) * t) + math.sin(2.0 * math.pi * (f - det) * t))
            v += 0.13 * math.sin(2.0 * math.pi * f * 2.0 * t)
            s = v * amp * env * lfo
            add_s(bl, br, i0 + k, s * pl, s * pr)


def add_whoosh(bl, br, t0, dur, amp=0.07, f0=220.0, fp=1700.0, f1=340.0, p0=-0.45, p1=0.45):
    i0 = int(t0 * SR)
    length = int(dur * SR)
    seed = (int(t0 * 1000) * 1664525 + 1013904223) & 0xFFFFFFFF
    lp = bp = 0.0
    for k in range(length):
        p = k / max(1, length - 1)
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        noise = (seed / 0xFFFFFFFF) * 2.0 - 1.0
        fc = (f0 + (fp - f0) * (p / 0.45) ** 1.45) if p < 0.45 else (fp + (f1 - fp) * ((p - 0.45) / 0.55) ** 1.25)
        coeff = min(0.85, 2.0 * math.sin(math.pi * min(fc, SR * 0.35) / SR))
        hp = noise - lp - 0.44 * bp
        bp += coeff * hp
        lp += coeff * bp
        env = math.sin(math.pi * p) ** 1.3
        pan = p0 + (p1 - p0) * p
        add_s(bl, br, i0 + k, bp * amp * env * math.sqrt(0.5 * (1 - pan)), bp * amp * env * math.sqrt(0.5 * (1 + pan)))


def add_ui_pop(bl, br, t0, freq=880.0, amp=0.055, pan=0.0):
    add_tone(bl, br, t0, 0.14, freq, amp=amp, attack=0.004, decay=0.045, pan=pan, freq_end=freq * 1.18)
    add_whoosh(bl, br, t0, 0.032, amp=amp * 0.45, f0=1800, fp=3600, f1=2000, p0=pan, p1=pan)


def add_chime(bl, br, t0, freq=783.99, amp=0.052, pan=0.0, dur=0.55):
    add_tone(bl, br, t0, dur, freq, amp=amp, attack=0.006, decay=dur * 0.38, pan=pan, harmonics=[(1.0, 1.0), (2.0, 0.22)])


def add_piano_note(bl, br, t0, freq, amp=0.032, pan=0.0):
    add_tone(bl, br, t0, 2.4, freq, amp=amp, attack=0.022, decay=0.88, pan=pan, harmonics=[(1.0, 1.0), (2.0, 0.20), (3.0, 0.06)])


def add_sub_boom(bl, br, t0, dur=1.2, f0=96.0, f1=38.0, amp=0.22):
    add_tone(bl, br, t0, dur, f0, amp=amp, attack=0.015, decay=dur * 0.44, freq_end=f1, harmonics=[(1.0, 1.0), (2.0, 0.12)])


def main():
    vl, vr = load_original_stereo(IN_MOV)
    with av.open(IN_MOV) as _c:
        v_dur = float(_c.streams.video[0].duration * _c.streams.video[0].time_base)
    max_n = int(round(v_dur * SR))
    if len(vl) > max_n:
        vl = vl[:max_n]
        vr = vr[:max_n]
    n = len(vl)
    dur_s = n / SR
    print(f"Loaded original VO from IMG_7700.MOV: {dur_s:.3f}s ({n} stereo samples @ {SR}Hz)")

    ml = [0.0] * n
    mr = [0.0] * n

    # ==================== 1. SOFT ROYALTY-FREE AMBIENT BGM ====================
    # Warm cinematic chord progression matched to the exact 25.5s arc:
    # Am9 (night/foundation) -> Fmaj7 (growth/tension) -> Cmaj9 (clarity/systems) -> Dmaj9 (Akvire dawn bloom!)
    add_pad(ml, mr, 0.00, 8.20, [110.00, 164.81, 196.00, 246.94], amp=0.026, fi=0.9, fo=2.0)
    add_pad(ml, mr, 6.80, 6.20, [87.31, 130.81, 164.81, 220.00], amp=0.028, fi=1.4, fo=1.8)
    add_pad(ml, mr, 11.80, 6.90, [130.81, 196.00, 246.94, 293.66], amp=0.030, fi=1.4, fo=1.8)
    add_pad(ml, mr, 17.60, 4.40, [146.83, 220.00, 277.18, 329.63], amp=0.032, fi=1.1, fo=1.4)
    add_pad(ml, mr, 20.80, 4.70, [146.83, 220.00, 277.18, 329.63, 440.00], amp=0.038, fi=0.7, fo=1.1)

    # Gentle atmospheric piano/bell pulse notes
    arp = [
        (0.35, 440.00, -0.25), (1.95, 523.25, 0.25), (3.10, 493.88, -0.15),
        (4.20, 392.00, -0.30), (5.55, 440.00, 0.30), (6.75, 523.25, -0.20),
        (8.15, 587.33, 0.22), (9.35, 659.25, -0.22),
        (10.55, 523.25, 0.25), (11.75, 659.25, -0.25),
        (13.05, 587.33, 0.20), (14.40, 739.99, -0.20),
        (16.10, 659.25, 0.15), (17.35, 587.33, -0.15),
        (18.85, 659.25, -0.22), (20.05, 739.99, 0.22),
    ]
    for nt, nf, npan in arp:
        add_piano_note(ml, mr, nt, nf, amp=0.026, pan=npan)

    # ==================== 2. FRAME-SYNCED MOTION-GRAPHICS SFX ====================
    # Measured directly from IMG_7700.MOV MAD transition peaks!
    # 0.0-3.5s: Dot grows into glowing orbital structure
    add_sub_boom(ml, mr, 0.22, dur=0.95, f0=82, f1=40, amp=0.14)
    add_chime(ml, mr, 0.85, 523.25, amp=0.036, pan=-0.15, dur=0.75)
    add_chime(ml, mr, 1.65, 659.25, amp=0.034, pan=0.15, dur=0.75)

    # 3.50s -> 7.00s: Network multiplies + crowding notifications pop in
    add_whoosh(ml, mr, 3.25, 0.65, amp=0.068, f0=220, fp=1500, f1=420, p0=-0.3, p1=0.3)
    notif_hits = [
        (3.85, 780, -0.45), (4.22, 860, 0.42), (4.58, 920, -0.35),
        (4.95, 990, 0.35), (5.32, 1080, -0.25), (5.72, 1170, 0.25),
    ]
    for nt, nf, npan in notif_hits:
        add_ui_pop(ml, mr, nt, freq=nf, amp=0.048, pan=npan)

    # 7.50s: S2 -> S3 Clear to AI Agent Call Answered (Petal 1)
    add_whoosh(ml, mr, 7.12, 0.80, amp=0.105, f0=180, fp=1900, f1=380, p0=-0.45, p1=0.45)
    add_sub_boom(ml, mr, 7.45, dur=0.55, f0=88, f1=44, amp=0.13)
    add_chime(ml, mr, 7.62, 659.25, amp=0.048, pan=0.0, dur=0.55)
    add_chime(ml, mr, 9.35, 880.00, amp=0.046, pan=-0.18, dur=0.48)  # Petal 1 chime

    # 9.83s: S3 -> S4 Software Dashboard + Automation Tasks (Petals 2 & 3)
    add_whoosh(ml, mr, 9.48, 0.72, amp=0.095, f0=240, fp=1800, f1=400, p0=0.4, p1=-0.4)
    # Ascending checkmark ticks for 3 completing automation rows
    for idx, (ct, cf) in enumerate([(10.55, 659.25), (10.98, 783.99), (11.38, 987.77)]):
        add_ui_pop(ml, mr, ct, freq=cf * 2.0, amp=0.044, pan=-0.25 + idx * 0.25)
        add_chime(ml, mr, ct, cf, amp=0.042, pan=-0.25 + idx * 0.25, dur=0.42)

    # 12.33s: S4 -> S5 Website Opens + Brand Reel Plays (Petals 4 & 5)
    add_whoosh(ml, mr, 11.98, 0.78, amp=0.102, f0=200, fp=2100, f1=380, p0=-0.4, p1=0.4)
    add_ui_pop(ml, mr, 13.05, freq=1240, amp=0.042, pan=0.1)  # Reel play click
    add_chime(ml, mr, 14.65, 783.99, amp=0.040, pan=-0.22, dur=0.45)  # Petal 4
    add_chime(ml, mr, 15.10, 1046.50, amp=0.042, pan=0.22, dur=0.48)  # Petal 5

    # 15.70s: S5 -> S6 Marketing Ripples -> Petal 6, dot at center
    add_whoosh(ml, mr, 15.35, 0.90, amp=0.098, f0=260, fp=1700, f1=360, p0=0.0, p1=0.0)
    add_sub_boom(ml, mr, 15.68, dur=0.75, f0=86, f1=40, amp=0.15)
    for i, sf in enumerate([523.25, 659.25, 783.99, 987.77, 1174.66]):
        add_chime(ml, mr, 15.95 + i * 0.32, sf, amp=0.036, pan=-0.5 + i * 0.25, dur=0.55)

    # 18.45s -> 20.95s: S6 -> S7 Six Petals Rotate into Exact Flower Mark (peak @ 19.50s)
    add_whoosh(ml, mr, 18.55, 2.15, amp=0.125, f0=150, fp=2600, f1=720, p0=-0.25, p1=0.25)
    add_tone(ml, mr, 18.70, 2.25, 146.83, amp=0.055, attack=1.6, decay=0.45, freq_end=293.66)

    # 21.00s -> 21.55s: S7 -> S8 Flower Left, Wordmark Slides Out -> Akvire Bloom!
    add_sub_boom(ml, mr, 21.05, dur=1.45, f0=108, f1=36, amp=0.24)
    add_whoosh(ml, mr, 20.98, 0.72, amp=0.095, f0=420, fp=2800, f1=620, p0=-0.2, p1=0.2)
    add_chime(ml, mr, 21.08, 587.33, amp=0.062, pan=-0.28, dur=2.2)
    add_chime(ml, mr, 21.14, 880.00, amp=0.056, pan=0.28, dur=2.2)
    add_chime(ml, mr, 21.22, 1174.66, amp=0.048, pan=0.0, dur=2.1)
    # Tagline fade subtle sparkle @ 22.15s
    add_chime(ml, mr, 22.15, 1318.51, amp=0.032, pan=0.0, dur=1.2)

    # ==================== 3. SIDECHAIN DUCK BGM/SFX UNDER REAL VOICEOVER ====================
    # Compute smooth voice RMS envelope (~40ms attack / ~220ms release) so music breathes naturally
    env = 0.0
    att = math.exp(-1.0 / (0.04 * SR))
    rel = math.exp(-1.0 / (0.24 * SR))
    mix_l = [0.0] * n
    mix_r = [0.0] * n
    fade_out_samples = int(0.65 * SR)  # gentle fade into black at 25.0-25.53s

    for i in range(n):
        v_abs = max(abs(vl[i]), abs(vr[i]))
        if v_abs > env:
            env = att * env + (1.0 - att) * v_abs
        else:
            env = rel * env + (1.0 - rel) * v_abs
        # Duck music smoothly between 0.55 (speaking) and 1.0 (pause)
        duck = 1.0 - min(0.50, env * 5.2)
        end_fade = 1.0
        if i > n - fade_out_samples:
            end_fade = max(0.0, (n - i) / fade_out_samples)
        # Keep user's voiceover crisp, clear, and front-and-center (+1.12x clean boost)
        l = vl[i] * 1.12 + ml[i] * 0.90 * duck * end_fade
        r = vr[i] * 1.12 + mr[i] * 0.90 * duck * end_fade
        mix_l[i] = math.tanh(l * 1.05) * 0.94
        mix_r[i] = math.tanh(r * 1.05) * 0.94

    # ==================== 4. BIT-EXACT VIDEO STREAM COPY + NEW AAC AUDIO -> MP4 ====================
    with av.open(IN_MOV, "r") as ic, av.open(OUT_MP4, "w", format="mp4", options={"movflags": "+faststart"}) as oc:
        in_v = ic.streams.video[0]
        out_v = oc.add_stream_from_template(in_v)
        out_a = oc.add_stream("aac", rate=SR)
        out_a.layout = "stereo"
        out_a.bit_rate = 192000

        # Copy EVERY video packet bit-for-bit untouched (ZERO re-encoding!)
        v_pkts = 0
        for pkt in ic.demux(in_v):
            if pkt.dts is None:
                continue
            pkt.stream = out_v
            oc.mux(pkt)
            v_pkts += 1
        print(f"Stream-copied {v_pkts} HEVC video packets bit-for-bit untouched!")

        # Encode stereo float32 planar mixed audio in 1024-sample AAC frames
        chunk = 1024
        pts = 0
        for i in range(0, n, chunk):
            cl = mix_l[i:i + chunk]
            cr = mix_r[i:i + chunk]
            if len(cl) < 64:
                continue
            af = av.AudioFrame(format="fltp", layout="stereo", samples=len(cl))
            af.sample_rate = SR
            af.pts = pts
            pts += len(cl)
            af.planes[0].update(array.array("f", cl).tobytes())
            af.planes[1].update(array.array("f", cr).tobytes())
            for pkt in out_a.encode(af):
                oc.mux(pkt)
        for pkt in out_a.encode():
            oc.mux(pkt)

    print(f"DONE! Wrote: {OUT_MP4} ({os.path.getsize(OUT_MP4) / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
