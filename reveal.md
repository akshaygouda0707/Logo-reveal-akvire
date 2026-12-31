# Reference Editing Style Breakdown — `reveal.md`

Frame-by-frame analysis of the **3 reference videos** unzipped from [`logo.zip`](file:///home/antigravity/akshaygouda0707/Logo-reveal-akvire/logo.zip) (note: the archive contains 3 MP4 clips, all `736×414` 16:9, `30 fps`, H.264 + stereo 44.1 kHz AAC):

| # | File | Brand / Concept | Duration | Frames | Audio Profile |
|---|------|-----------------|----------|--------|---------------|
| 1 | `1eeaf8a7286d6cd437d4407329425a48_720w.mp4` | **NeuraMade** — AI product & 3D card-ring logo reveal | `14.77s` | 443 | Continuous pad/bed (`avg RMS 0.117`), 6 soft hits |
| 2 | `955e97f86aa3673f6d10d8c450c8966e_720w.mp4` | **Gemini Helium** (Modern X Webs) — prompt-to-reveal bumper | `12.40s` | 372 | Steady swell + punchy accents (`avg RMS 0.133`), 20 onsets, fade at `11.0s` |
| 3 | `adf6aca49af70f01b0819345c63b166a_720w.mp4` | **IOMI** — full dark-mode SaaS / fintech product launch | `67.03s` | 2011 | Driving beat + crisp UI ticks (`avg RMS 0.200`), 227 sharp onsets |

> **Scope note on audio analysis:** Audio cues below are derived from acoustic waveform analysis (RMS energy envelopes, zero-crossing rate / spectral brightness estimates, and onset timestamps synced to video frame spikes) rather than subjective listening.

---

## 1. Cut Speed & Pacing

### Overall Rhythm
All three videos avoid hard, chaotic jump-cuts in favor of **continuous camera motion + shape morphs**, using brief high-contrast spikes only at major chapter breaks.

- **Video 1 — NeuraMade (`14.77s`, avg frame-diff `MAD 2.61`, 3 spikes):**
  - `0.00–1.30s` (39 f): Dark fade-in → mark + wordmark hero reveal over glowing bottom rim.
  - `1.30–2.43s` (34 f): Dashboard mockup rises from bottom with headline above (`Smart Control / Customised dashboard`).
  - `2.47s` (spike `MAD 47.3`): Fast radial zoom transition into concentric orbital ring (`New Updates`).
  - `2.50–4.97s` (74 f): ~2.5s orbital hold while icon nodes rotate smoothly around the center ring.
  - `5.00s` (spike `MAD 23.0`): Iris/blur transition into dark prompt bar scene (`Alex Swift`).
  - `5.00–8.50s` (105 f): ~3.5s chat prompt typing → AI Agent thinking dots → response card unfolds.
  - `8.53s` (spike `MAD 31.0`): Zoom-collapse into 3D glass card stack.
  - `8.53–11.80s` (98 f): ~3.3s cards fan into a 3D **6-sided rotating hexagon ring** (very close to the Akvire 6-petal concept).
  - `11.80–12.40s` (18 f): Fast convergence / wipe into bright glowing 4-point star (`11.87s`, f356) → star slides left.
  - `12.40–14.77s` (71 f): Final wordmark lockup + subtle bottom horizon glow & tagline hold (~2.4s).

- **Video 2 — Gemini Helium (`12.40s`, avg `MAD 3.18`, 1 major spike):**
  - `0.00–1.35s` (40 f): Large rainbow 4-point star scales down to icon size → `Gemini` wordmark emerges beside it.
  - `1.35–2.10s` (23 f): Planetary glowing horizon arc arcs up from bottom; frosted prompt pill materializes.
  - `2.10–3.95s` (56 f): Typewriter prompt (`Make the ocean fly.`) at ~10 chars/sec with blinking cursor.
  - `3.95–4.85s` (27 f): Smooth push-zoom directly into the circular send button; cursor moves in and clicks at `4.85–4.90s` (f146–147).
  - `4.90–5.90s` (30 f, **exact 1.0s morph**): Click shockwave ring + horizontal anamorphic flare → circular mask morphs to rounded square (`5.20s`), rounded 16:9 card (`5.60s`), full-bleed hero (`5.90s`).
  - `5.90–7.50s` (48 f): Hero visual hold with subtle motion + bottom pill badge (`Like this?`).
  - `7.50–8.00s` (15 f, spike `MAD 30.9` at `7.80s`): Vertical lift-wipe reveals crisp blue horizon line underneath.
  - `8.00–10.00s` (60 f): Mark returns center (`8.10–8.50s`), shifts left as `Gemini Helium` blurs in letter-by-letter (`8.60–9.33s`).
  - `10.00–12.40s` (72 f): Quick swoosh transition (`10.27s`) to end credit mark (`Concept by Modern X Webs`) and hold to fade.

- **Video 3 — IOMI (`67.03s`, avg `MAD 2.22`, rhythmic UI chaptering):**
  - **Opening hook (`0.00–10.0s`)**: Fast kinetic word phrases (~1.8–2.5s per phrase: `Seeing ever` → `you` → `For most pe` → `that's not the case`) → dark logo lockup (`~10.0s`).
  - **Light/dark contrast flashes**: Very rare, deliberate inverted `#FFFFFF` beats at `5.00s` (`MAD 233.2`), `5.67s` (`MAD 215.2`), `49.33s–50.87s` (`MAD 227.7 / 242.1`), and `62.33s–66.97s` (`MAD 193.9`, final CTA slate).
  - **Product showcase cadence (`12–58s`)**: `2.5–4.5s` per UI module (Sidebar glide → Asset list → Radial bubble graph → Income/Expense bars → 3D tilted full dashboard → Add asset modal → AI insights dashboard → Chat prompt typing → AI response → Light-mode goal bar → Goal wizard → Toast confirmation `Goal successfully created`).
  - **Finale (`60–67s`)**: `One app. One system.` (`60s`, 2s hold) → Dark icon+wordmark over bottom green glow (`62s`) → Inverted white CTA (`Join Early Access.` + domain + star swoosh, `62.3–67.0s`).

### Codeable Pacing Rule (Target Formula)
- **Scene beat length**: `2.2s–3.5s` for standard visual beats; `0.5s–1.0s` for shape morph transitions; `2.0s–2.5s` hold for final logo lockup.
- **Zero static dead frames**: even during "holds", keep at least 1 subtle continuous motion (slow `scale 1.0 → 1.04`, ambient glow drift, subtle 3D `rotateY` oscillation, blinking cursor, or floating dust particles).

---

## 2. Animation Style & Easing

All three videos share a **high-damping cinematic motion language** — fast launch, silky long deceleration, zero cartoony bounce (except tiny click micro-presses).

| Technique | Seen In | Exact Code Parameters (HyperFrames / Remotion / CSS / GSAP) |
|-----------|---------|---------------------------------------------------------------|
| **Hero ease-out** | All 3 | `cubic-bezier(0.16, 1, 0.3, 1)` (GSAP: `expo.out` or `power4.out`), duration `0.7s–1.2s` |
| **Match-cut / morph ease** | V1, V2 | `cubic-bezier(0.65, 0, 0.35, 1)` (`power3.inOut`), duration `0.6s–1.0s` |
| **Micro-UI press** | V2 (`4.87s`) | `scale(1) → scale(0.92) → scale(1)` over `0.18s` with `power2.out` |
| **Shockwave ripple** | V2 (`4.90s`), Akvire | Expanding `border: 1.5px solid rgba(255,255,255,0.85)`, `scale 0.6 → 2.6`, `opacity 0.9 → 0` over `0.55s` |
| **Iris / pill-to-viewport morph** | V2 (`4.9–5.9s`) | Animate `clip-path` or container `width`, `height`, and `border-radius`: circle (`50%`) → rounded square (`28px`) → 16:9 rect (`20px`) → full bleed (`0px`) over `30 frames` (`1.0s`) |
| **3D card carousel / hex ring** | V1 (`8.5–11.8s`) | CSS `perspective: 1200px`, `transform-style: preserve-3d`; 6 cards at `rotateY(i * 60deg) translateZ(radius)` orbiting continuously while camera pitches down (`rotateX(-18deg)`) |
| **Converge-to-mark wipe** | V1 (`11.5–12.4s`) | Cards scale/pull inward while dark wing overlays sweep past camera, cutting seamlessly to bright glowing brand mark that slides left to make room for wordmark |
| **Blur-to-sharp wordmark** | V2 (`8.6–9.4s`), V1 | Per-character or per-word `filter: blur(12px) → blur(0px)`, `opacity 0 → 1`, `translateX(12px → 0)`, stagger `0.04s–0.06s` |
| **Typewriter input** | V1 (`5.5s`), V2 (`2.2–3.8s`), V3 (`42s`, `50s`) | Character reveal at `~10–14 chars/s` + blinking vertical caret (`opacity` step every `0.5s`) |
| **Vertical lift wipe** | V2 (`7.5–8.0s`) | Outgoing scene `translateY(0 → -100%)` over `0.5s` (`power3.inOut`), uncovering glowing horizon behind it |
| **Orbital satellite rings** | V1 (`2.5–4.9s`) | Concentric `1px` gradient rings with soft drop-shadow + circular icon badges positioned along orbits rotating opposite directions (`±12–20 deg/s`) |
| **Tilted 3D UI showcase** | V3 (`24–40s`, `52–56s`) | `rotateX(10deg) rotateY(-14deg) rotateZ(2deg)` floating above dark radial glow with shallow depth-of-field edge blur |

---

## 3. Caption & Typography Design

None of the three videos use cluttered social-media "subtitle blocks" — typography is **editorial, sparse, centered or split-balanced, and treated as a motion element itself**.

| Attribute | V1 (NeuraMade) | V2 (Gemini Helium) | V3 (IOMI) |
|-----------|----------------|--------------------|-----------|
| **Font family** | Geometric/neo-grotesque sans (Inter / Plus Jakarta Sans / Outfit) | Clean humanist/geometric sans (Product Sans / Plus Jakarta Sans / Inter) | Tight neo-grotesque sans (Inter / Geist / SF Pro Display) |
| **Headline weight** | SemiBold–Bold (`600–700`) | Medium (`500`) | Regular–Medium (`400–500`), tight tracking (`-0.03em`) |
| **Body / UI text** | Regular (`400`), muted 60–75% opacity | Regular (`400`), `rgba(255,255,255,0.72)` | Regular (`400`), muted gray `#A0A6A2` |
| **Headline size (at 1080p ref)** | `48–72px` (`~7–10%` of frame height); hero title `100–130px` | Wordmark `~64–76px`; prompt pill `~32–36px`; badge `~22px` | Kinetic hooks `~64–88px`; UI side-captions `~40–52px` |
| **Screen position** | Top-center over UI (`10–18%` Y), center in hero/lockup | Center (`50%` Y) for wordmark & prompt; bottom-center (`84–90%` Y) for badge | Center for hooks; left/right split (`x: 12%` or `76%`) beside UI cards; top-center over dashboards |
| **Highlight pattern** | **Dual-tone wordmark**: `Neura` white + `Made` magenta gradient | **Gradient tint on accent word**: `Gemini` white + `Helium` soft blue→lavender→peach gradient | **1–3 accent words per sentence**: base `#FFFFFF` + keyword(s) in brand `#56D075` (e.g. `AI that guides your **next**`, `**One app.** One system.`) |
| **Background behind text** | Never boxed rectangles; sits directly on dark space with faint ambient glow | Inside dark frosted pill (`backdrop-filter: blur(16px)`) only for prompt/badge | Directly on dark matte `#111111` or clean inverted `#FFFFFF` |

> **Recommended Akvire caption adaptation:** Keep captions concise (3–6 words max), tight neo-grotesque (`Inter` / `Plus Jakarta Sans` / `Space Grotesk`), `-0.025em` tracking, `#FFFFFF` primary with `#FC7B31` orange accent keywords (plus optional subtle bottom-safe-zone glass pill if paired with voiceover narration).

---

## 4. Background, Depth & UI Cards

### Signature Atmospheric Layering (Shared Across All 3)
1. **Base void**: Near-black tinted subtly toward the brand hue (not flat harsh `#000000` everywhere — V1 dark violet `#070008`, V2 midnight navy `#010207`, V3 charcoal `#111111`).
2. **Directional horizon / corner radial glows**: Huge blurred CSS radial gradients anchored at bottom-center, top-center, or opposite corners (`opacity: 0.35–0.75`, `filter: blur(80px–140px)`). In V2 (`1.4–10.0s`), a razor-thin curved glowing planetary horizon line separates foreground UI from upper darkness.
3. **Subtle micro-grid or floating dust particles**: Faint square UI grid (`rgba(255,255,255,0.03)`) behind dashboards (V1) and slow drifting bokeh/star specks (V1, V2).
4. **Shallow depth of field**: Background cards or distant dashboard edges get `filter: blur(2px–6px)` + lower opacity (`0.45–0.7`) so the active focal object pops sharply.

### Reusable UI Card Recipe (Frosted Glass Panel)
Observed closely in `v1_1eeaf_t09.00.png` and `v3_adf6a_t45.00.png`:
```css
.glass-panel {
  background: linear-gradient(
    145deg,
    rgba(255, 255, 255, 0.08) 0%,
    rgba(20, 20, 24, 0.62) 100%
  );
  backdrop-filter: blur(20px) saturate(140%);
  -webkit-backdrop-filter: blur(20px) saturate(140%);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 18px;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.18),        /* top rim highlight */
    0 0 0 1px rgba(var(--accent-rgb), 0.18),        /* razor accent ring */
    0 24px 64px rgba(0, 0, 0, 0.55),                /* deep 3D shadow */
    0 0 40px rgba(var(--accent-rgb), 0.16);         /* soft outer bloom */
}
```
### Specific UI Motifs Worth Reusing
- **Frosted pill prompt/notification bar** (V1, V2, V3): `border-radius: 999px`, inner soft gradient border + circular send/status icon on right + blinking caret.
- **Concentric orbital rings + glowing circular nodes** (V1 `3.0–4.5s`, V3 `18.0s`): great for Marketing ripples & Automation nodes.
- **Circular radial category bubbles with % pill tags** (V3 `18.0s`): clean `1.5px` colored border + top-center pill chip (`78%`, `32%`) + centered icon/metric.
- **Confirmation toast card** (V3 `58.0s`): centered dark card with hairline border, subtle top highlight, concise 2-line success copy (`Call ready`).
- **6-panel 3D ring** (V1 `9.0–11.8s`): six identical frosted-glass slabs tilted around a central axis with inner circular glow icons — ideal blueprint for compressing 6 services into 6 Akvire petals!

---

## 5. Color Palette

### Sampled Dominant Hex Codes (from quantized full-res keyframes)

| Reference | Deep Background | Mid / Glass Surface | Primary Accent | Bright Highlight / Glow | Text Primary |
|-----------|-----------------|---------------------|----------------|------------------------|--------------|
| **V1 — NeuraMade** | `#010102`, `#070008`, `#100013` | `#290540`, `#460F55` | `#7D2CB1`, `#740185`, `#842B9A` | `#8E50A6` → `#E455FF` (magenta bloom) | `#FFFFFF` |
| **V2 — Gemini Helium** | `#010207`, `#03040C` | `#080D26`, `#18244C` | `#506BC5`, `#6588D6` | `#9AC9F2`, `#D1DBF4`, `#EBB79A` (warm peach edge) | `#FFFFFF` / `#E2E7F4` |
| **V3 — IOMI** | `#000000`, `#111111`, `#0F1210` | `#1D231E`, `#29352C` | `#56D075`, `#588159`, `#5AAB61` | `#CAEBCF` / `#FFFFFF` (flash slate) | `#FFFFFF` (dark) / `#111111` (light) |

### Akvire Palette Translation (Keeping the Exact Same Luminance & Contrast Ratios)
| Role | Hex / CSS Value | Purpose |
|------|-----------------|---------|
| **Deep Void Base** | `#070709` → `#0D0A08` | Main canvas (cool-neutral obsidian warming toward ember brown at sunrise/morning) |
| **Card Glass Fill** | `rgba(22, 18, 16, 0.62)` | Frosted panels (subtle warm dark tint) |
| **Card Border Rim** | `rgba(255, 255, 255, 0.12)` + orange rim `rgba(252, 123, 49, 0.35)` | Crisp edge separation in 3D space |
| **Primary Signature Accent** | **`#FC7B31`** (user-specified) | Buyer's enquiry dot, glowing tracks, rim lights, active highlights, logo reveal bloom |
| **Secondary Warm Glow** | `#FF9E5E` (highlight core) / `#A83E0A` (deep falloff) | Multi-stop radial corner glows & sunrise transition |
| **Morning Warmth Tint** | `rgba(252, 123, 49, 0.22)` + `rgba(255, 198, 138, 0.14)` | Corner glows rising in the final "Morning / Call ready" beat |
| **Text Primary / Muted** | `#FFFFFF` / `#A8A29E` | High-legibility UI labels & captions |
| **Subtle Data Badge** | `rgba(252, 123, 49, 0.14)` border `rgba(252, 123, 49, 0.4)` | Example-data label & status chips (`Call ready`) |

---

## 6. Zooms & Camera Moves

Every clip treats the viewport as a **3D virtual camera gliding smoothly** rather than flat 2D slides:

1. **Continuous slow push-in (`1.0 → 1.06`)**: Applied during holds (V1 logo & dashboard, V3 analytics views) to keep the frame alive.
2. **Targeted button push-zoom (`1.0 → 2.4+`)**: In V2 (`3.95–4.85s`), camera zooms tightly onto the right edge of the prompt bar to emphasize the send click — keeps user attention pinned to the focal trigger.
3. **Zoom-out reveal (`1.8 → 1.0`)**: In V1 (`2.5–3.0s` orbital ring) and V3 (`24–26s`, `36–38s`), starting close on one UI detail and pulling back reveals the larger connected system (exact match for Akvire's Automation tracks → Software live dashboard pullback!).
4. **Fly-through Z-depth pass (`translateZ` + `opacity` fade)**: Moving through a layered panel into the next layer (`scale 0.85 → 2.8`, blur ramps up on passed layers).
5. **3D orbital tilt / crane up**: In V1 (`9.0–11.8s`), camera rises slightly while the 6 glass cards orbit inward to form a ring before collapsing into the center logo mark.
6. **Horizontal pan across UI cards**: In V3 (`42–46s`, `52–56s`), camera glides horizontally from a card to its companion kinetic caption.

---

## 7. Sound Effects & Audio Pacing

### Observed Acoustic Profile
- **V1 (`1eeaf`)**: Low, smooth ambient bed (`mean ZCR ~784 Hz`, only 6 gentle onsets at `0.20s`, `1.00s`, `7.25s`, `9.30s`, `11.90s`). Very minimal, sleek, atmospheric.
- **V2 (`955e9`)**: Clean melodic/cinematic swell with punchy low-end transitions (`mean ZCR ~606 Hz`, 20 onsets synced to key moments: `0.60s` star lock, `2.10–3.65s` typing pulse, `4.85–5.00s` click + iris expand, `5.80–6.10s` full-bleed drop, `8.50–9.75s` logo reveal shimmer, tail fade `11.0–12.0s`).
- **V3 (`adf6a`)**: Energetic electronic beat (`mean ZCR ~1189 Hz`, 227 crisp transients across 68s ≈ 3.3/sec, alternating quiet breakdowns `26–28s`, `32–34s`, `38–40s`, `44–46s` with loud impact drops `30s`, `36s`, `42s`, `48s`, `54–66s`).

### Code-Generatable SFX Cue Sheet (Web Audio API / Python Synthesis)
You can synthesize every single sound cleanly in code (zero copyright issues) and mix with voiceover:
- **Sub-bass pulse / heartbeat (`55–90 Hz` sine envelope)**: Opening 9 PM enquiry dot pulse & final logo light sweep.
- **Soft glass chime / notification ping (`880 Hz + 1320 Hz` decaying sine)**: Phone notification arrival, calendar slot lock, `Call ready` morning card.
- **Crisp UI tick / domino click (filtered noise burst `8–18 ms` @ `2.2–4 kHz`)**: Automation track domino triggers & typewriter pulses.
- **Airy whoosh / camera pass (bandpass white noise sweep `200 Hz → 2400 Hz → 400 Hz`, `0.4–0.9s`)**: Browser fly-through, film-frame snap, camera pullback, petal rotation.
- **Warm cinematic riser (`120 Hz → 900 Hz` detuned pad + noise, `1.2s`)**: Building into the 6-petal Akvire logo convergence.
- **Logo bloom shimmer (`C5-G5-D6` airy chord swell + soft sub hit)**: Dot passes through center → soft orange light sweep → `Akvire` lockup.

---

## 8. Reusable HyperFrames / Remotion Code Patterns

### A. Single Continuous 3D Camera Rig (No Slide Cuts)
```css
.stage {
  position: relative;
  width: 1920px;
  height: 1080px;
  overflow: hidden;
  background: #070709;
  perspective: 1400px;
}
.camera {
  position: absolute;
  inset: 0;
  transform-style: preserve-3d;
  will-change: transform;
  /* Drive x, y, z, scale, rotateX, rotateY continuously from time t */
}
```

### B. Glow & Depth Layers (Matches V1 + V2 + V3)
```css
.corner-glow {
  position: absolute;
  width: 900px;
  height: 900px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(252,123,49,0.42) 0%, rgba(168,62,10,0.16) 42%, transparent 72%);
  filter: blur(80px);
  pointer-events: none;
}
```

### C. Deterministic Frame-Accurate Timeline (GSAP / HyperFrames compatible)
- Keep all animations deterministic as a pure function of `t` (in seconds) or `frame / fps` — no `setTimeout`, no CSS transitions triggered asynchronously, no unseeded `Math.random()`.
- Use `expo.out` (`1 - 2^(-10*p)`) for snaps/reveals and `power3.inOut` for continuous camera legs and morphs.
- Use SVG paths with normalized viewBox for the **orange dot → waveform → calendar slot → 3D browser → timeline → ripples → glowing tracks → dashboard → 6 petals → Akvire mark** so every transition stays razor-sharp at 1080p/4K.

### D. Mapping Reference Techniques to the Akvire Journey

| Beat | Akvire Prompt Scene | Reference Technique Applied |
|------|---------------------|-----------------------------|
| 1 | **9 PM** — dot pulses inside phone notification | V2 glowing dark void + frosted notification pill + soft rim light |
| 2 | **AI Agent** — dot → voice waveform → booked calendar slot | V1 AI chat/agent glow + smooth SVG morph + V2 micro-press lock |
| 3 | **Website** — slot expands into 3D layered browser, camera flies through | V2 pill-to-viewport morph (`border-radius` + scale) + V1/V3 3D layered cards (`translateZ`) |
| 4 | **Video** — layers become film frames snapping into finished reel | V3 fast rhythmic UI snaps + subtle camera dolly |
| 5 | **Marketing** — reel sends ripples outward, lighting up new dots | V1 concentric orbital rings + V2 click shockwave ripple |
| 6 | **Automation** — dots ride glowing tracks triggering domino reminders | V3 sleek dark hairline connectors + glowing pulse packets + toast pings |
| 7 | **Software** — pullback reveals tracks form one live dashboard (*example data*) | V3 full dashboard pullback + V3 KPI bubbles & progress bars + clear `Example data` badge |
| 8 | **Morning** — dark warms with corner glows, card reads `Call ready` | V2 warm horizon + V3 centered confirmation toast card |
| 9 | **Finale** — 6 petals rotate into logo mark, dot passes center, light sweep, `Akvire` | V1 6-panel 3D hexagon ring → luminous mark convergence + V2 blur-to-sharp wordmark reveal |
