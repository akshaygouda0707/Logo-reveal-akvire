import React from 'react';
import {
  AbsoluteFill,
  Audio,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Img,
} from 'remotion';

// Exact verified single-petal teardrop path from user's uploaded Akvire logo PNG
const PETAL_PATH =
  'M 0 -100 C 18.5 -100 31.5 -87 31.5 -70 C 31.5 -52 16.5 -35 5.5 -29.2 C 2.2 -27.5 -2.2 -27.5 -5.5 -29.2 C -16.5 -35 -31.5 -52 -31.5 -70 C -31.5 -87 -18.5 -100 0 -100 Z';

// Strict user-specified color tokens
const C = {
  bg: '#020101',
  glowBright: '#FD8F2E',
  glowMid: '#D44D0A',
  glowDeep: '#6C1F05',
  accent: '#FC7B31',
  text: '#FDFDFD',
  muted: 'rgba(253, 253, 253, 0.66)',
  glassBg:
    'linear-gradient(145deg, rgba(255,255,255,0.085) 0%, rgba(16,10,8,0.82) 100%)',
  glassBorder: 'rgba(255,255,255,0.14)',
};

const clamp = (v: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const seg = (t: number, a: number, b: number) => clamp((t - a) / (b - a), 0, 1);
const easeOutExpo = (x: number) => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x));
const easeInOutCubic = (x: number) =>
  x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const easeOutCubic = (x: number) => 1 - Math.pow(1 - x, 3);
const easeInCubic = (x: number) => x * x * x;
const easeOutBack = (x: number) => {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};

const glassStyle: React.CSSProperties = {
  background: C.glassBg,
  backdropFilter: 'blur(22px) saturate(140%)',
  WebkitBackdropFilter: 'blur(22px) saturate(140%)',
  border: `1px solid ${C.glassBorder}`,
  borderRadius: 28,
  boxShadow:
    'inset 0 1px 0 rgba(255,255,255,0.18), 0 0 0 1px rgba(252,123,49,0.2), 0 28px 80px rgba(0,0,0,0.72), 0 0 50px rgba(252,123,49,0.12)',
};

const CAPTIONS: Array<{
  a: number;
  b: number;
  eyebrow: string;
  parts: Array<{ text: string; accent?: boolean }>;
}> = [
  {
    a: 0.25,
    b: 3.75,
    eyebrow: '01 · FOUNDATION',
    parts: [
      { text: 'You built something ' },
      { text: 'that works.', accent: true },
    ],
  },
  {
    a: 4.10,
    b: 8.65,
    eyebrow: '02 · FRICTION',
    parts: [
      { text: 'But the bigger it grows, ' },
      { text: 'the more it asks of you.', accent: true },
    ],
  },
  {
    a: 9.10,
    b: 11.82,
    eyebrow: '03 · AI AGENT · PETAL 1',
    parts: [
      { text: 'Imagine every enquiry ' },
      { text: 'answered.', accent: true },
    ],
  },
  {
    a: 12.10,
    b: 14.78,
    eyebrow: '04 · SOFTWARE & AUTOMATION · PETALS 2–3',
    parts: [
      { text: 'Every detail ' },
      { text: 'moving.', accent: true },
    ],
  },
  {
    a: 15.05,
    b: 18.70,
    eyebrow: '05 · WEBSITE & VIDEO · PETALS 4–5',
    parts: [
      { text: 'Your brand speaking ' },
      { text: 'before you enter the room.', accent: true },
    ],
  },
  {
    a: 18.90,
    b: 21.82,
    eyebrow: '06 · MARKETING · PETAL 6',
    parts: [
      { text: 'All designed around one vision. ' },
      { text: 'Yours.', accent: true },
    ],
  },
  {
    a: 22.10,
    b: 24.82,
    eyebrow: '07 · ALIGNMENT',
    parts: [
      { text: 'Now build what lets it ' },
      { text: 'go further.', accent: true },
    ],
  },
];

// Deterministic crowding notifications for 4–9s
const CROWD_NOTIFS = [
  { x: -255, y: -395, rot: -6, title: 'Missed call', sub: 'Buyer · 2 min ago', delay: 4.35 },
  { x: 245, y: -330, rot: 5, title: 'New lead', sub: 'Website form · now', delay: 4.65 },
  { x: -280, y: -155, rot: -4, title: 'Quote pending', sub: 'Waiting reply · 4h', delay: 4.95 },
  { x: 270, y: -75, rot: 6, title: 'Follow-up due', sub: '3 reminders overdue', delay: 5.25 },
  { x: -240, y: 120, rot: -5, title: 'Video edit', sub: 'Draft needs review', delay: 5.55 },
  { x: 235, y: 185, rot: 4, title: 'Ad campaign', sub: 'CPA spike alert', delay: 5.85 },
  { x: -165, y: 315, rot: -3, title: 'DM unanswered', sub: 'Instagram · 11 msgs', delay: 6.15 },
  { x: 185, y: 350, rot: 5, title: 'Calendar gap', sub: 'Unconfirmed booking', delay: 6.45 },
];

// Persistent 6-petal born timestamps matching the exact new 30s script!
const PETAL_BORN = [11.25, 13.70, 14.30, 17.50, 18.20, 21.05];
const PETAL_ANGLES = [0, 60, 120, 180, 240, 300];

// Seeded deterministic particles
const PARTICLES = Array.from({ length: 36 }, (_, i) => {
  const s1 = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  const s2 = Math.sin(i * 269.5 + 183.3) * 43758.5453;
  const s3 = Math.sin(i * 419.2 + 371.9) * 43758.5453;
  return {
    x: (s1 - Math.floor(s1)) * 1080,
    y: (s2 - Math.floor(s2)) * 1920,
    r: 1.4 + (s3 - Math.floor(s3)) * 2.8,
    sp: 12 + (i % 7) * 4,
    op: 0.08 + (i % 5) * 0.05,
    orange: i % 3 !== 0,
  };
});

export const AkvireReel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps; // 0.0 -> 30.0s

  // Background corner glows (#FD8F2E, #D44D0A, #6C1F05 -> #020101)
  const glowWarm = easeInOutCubic(seg(t, 21.6, 25.4));
  const glowStress = easeInOutCubic(seg(t, 4.0, 6.2)) * (1 - easeInOutCubic(seg(t, 8.6, 9.6)));
  const tlOp = 0.22 + glowStress * 0.14 + glowWarm * 0.72;
  const brOp = 0.20 + glowStress * 0.12 + glowWarm * 0.74;

  // Single continuous camera motion (no slide cuts!)
  const camScale =
    1.0 +
    0.03 * Math.sin(t * 0.35) +
    0.08 * easeInOutCubic(seg(t, 4.0, 8.5)) -
    0.08 * easeInOutCubic(seg(t, 8.5, 9.4)) +
    0.04 * easeInOutCubic(seg(t, 22.0, 25.5));
  const camY = Math.sin(t * 0.28) * 10 - easeInOutCubic(seg(t, 12.0, 15.0)) * 8;
  const camX = Math.cos(t * 0.24) * 7;

  // ==================== SCENE 1 (0–4s): Dot -> Glowing Structure ====================
  const s1In = easeOutExpo(seg(t, 0.08, 0.85));
  const s1Grow = easeInOutCubic(seg(t, 0.9, 3.6));
  const s1Exit = easeInCubic(seg(t, 8.55, 9.15)); // stays alive and multiplies into Scene 2!
  const s1NetOp = s1In * (1 - s1Exit);

  // ==================== SCENE 2 (4–9s): Network Multiplies & Notifications Crowd In ====================
  const s2Active = seg(t, 4.0, 4.6) * (1 - easeInCubic(seg(t, 8.55, 9.12)));

  // ==================== SCENE 3 (9–12s): AI Agent Answers Call (Petal 1) ====================
  const s3In = easeOutExpo(seg(t, 8.92, 9.55));
  const s3Out = easeInCubic(seg(t, 11.45, 11.98));
  const s3Op = s3In * (1 - s3Out);

  // ==================== SCENE 4 (12–15s): Software Dashboard + Automation (Petals 2 & 3) ====================
  const s4In = easeOutExpo(seg(t, 11.88, 12.48));
  const s4Out = easeInCubic(seg(t, 14.48, 15.02));
  const s4Op = s4In * (1 - s4Out);

  // ==================== SCENE 5 (15–19s): Website Opens + Video Plays (Petals 4 & 5) ====================
  const s5In = easeOutExpo(seg(t, 14.90, 15.55));
  const s5Out = easeInCubic(seg(t, 18.42, 18.96));
  const s5Op = s5In * (1 - s5Out);

  // ==================== SCENE 6 (19–22s): Marketing Ripples -> Petal 6, Dot at Center ====================
  const s6In = easeOutExpo(seg(t, 18.88, 19.45));
  const s6Out = easeInCubic(seg(t, 21.55, 22.12));
  const s6Op = s6In * (1 - s6Out);

  // ==================== SCENE 7 (22–25s): 6 Petals Rotate into Flower Mark ====================
  const petalsConverge = easeInOutCubic(seg(t, 21.95, 24.45));
  const petalsSpinFinish = easeOutCubic(seg(t, 22.0, 24.75));

  // ==================== SCENE 8 (25–30s): Flower Left, Wordmark Slides Out, Tagline Fades In ====================
  const lockShift = easeInOutCubic(seg(t, 25.05, 25.95));
  const wmReveal = easeOutExpo(seg(t, 25.35, 26.35));
  const taglineOp = easeOutCubic(seg(t, 26.25, 27.20));

  // Persistent center orange dot (#FC7B31)
  const dotOp =
    t < 9.0
      ? easeOutExpo(seg(t, 0.05, 0.45)) * (1 - seg(t, 8.6, 9.0))
      : t >= 18.9 && t < 25.15
        ? easeOutExpo(seg(t, 18.95, 19.4)) * (1 - easeInCubic(seg(t, 24.55, 25.15)))
        : 0;
  const dotScale =
    t < 4.0
      ? lerp(0.85, 1.35, easeOutCubic(seg(t, 0.0, 2.0))) + 0.1 * Math.sin(t * 3.5)
      : t < 9.0
        ? 1.15 + 0.14 * Math.sin(t * 6.5)
        : 0.95 + 0.12 * Math.sin(t * 3.2);

  // How many petals collected (for top-right sleek pill tracker during 9–22s)
  const collectedCount = PETAL_BORN.filter((bt) => t >= bt).length;
  const trackerOp =
    easeOutCubic(seg(t, 9.0, 9.5)) * (1 - easeInCubic(seg(t, 21.6, 22.1)));

  // Active caption
  const activeCap = CAPTIONS.find((c) => t >= c.a && t <= c.b);
  const capOp = activeCap
    ? easeOutExpo(seg(t, activeCap.a, activeCap.a + 0.4)) *
      (1 - easeInCubic(seg(t, activeCap.b - 0.32, activeCap.b)))
    : 0;

  // Center Y of main visual stage (slightly above center so captions breathe in lower 9:16 safe zone)
  const STAGE_CY = 850;
  // Final logo lockup Y (centered cleanly in vertical frame!)
  const markY = lerp(STAGE_CY, 910, easeInOutCubic(seg(t, 21.95, 24.45)));
  const markX = lerp(540, 272, lockShift);
  const markScale = lerp(0.82, 0.86, easeInOutCubic(seg(t, 24.0, 25.6)));

  return (
    <AbsoluteFill
      style={{
        backgroundColor: C.bg,
        color: C.text,
        fontFamily: "'Inter', sans-serif",
        overflow: 'hidden',
      }}
    >
      {/* Audio Track (Voiceover "AK-veer" + Soft Royalty-Free Music & SFX) */}
      <Audio src={staticFile('audio/akvire-master-mix.wav')} />

      {/* Exact Akvire Corner Glows: #FD8F2E, #D44D0A, #6C1F05 on #020101 */}
      <div
        style={{
          position: 'absolute',
          left: -420,
          top: -380,
          width: 1180,
          height: 1180,
          borderRadius: '50%',
          background: `radial-gradient(circle at 46% 46%, ${C.glowBright} 0%, ${C.glowMid} 24%, ${C.glowDeep} 48%, rgba(2,1,1,0) 76%)`,
          filter: 'blur(90px)',
          opacity: tlOp,
          transform: `scale(${lerp(0.88, 1.12, glowWarm)})`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: -440,
          bottom: -360,
          width: 1220,
          height: 1220,
          borderRadius: '50%',
          background: `radial-gradient(circle at 52% 52%, ${C.glowBright} 0%, ${C.glowMid} 24%, ${C.glowDeep} 48%, rgba(2,1,1,0) 76%)`,
          filter: 'blur(95px)',
          opacity: brOp,
          transform: `scale(${lerp(0.88, 1.14, glowWarm)})`,
        }}
      />

      {/* Subtle drifting dust particles */}
      <svg
        width={1080}
        height={1920}
        style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
      >
        {PARTICLES.map((p, idx) => {
          const py = (((p.y - t * p.sp) % 1920) + 1920) % 1920;
          const px = p.x + Math.sin(t * 0.55 + idx) * 14;
          return (
            <circle
              key={idx}
              cx={px}
              cy={py}
              r={p.r}
              fill={p.orange ? C.accent : C.text}
              opacity={p.op * (0.65 + 0.35 * Math.sin(t * 2 + idx))}
            />
          );
        })}
      </svg>

      {/* Faint vertical UI micro-grid during service beats */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity:
            easeOutCubic(seg(t, 8.9, 9.8)) *
            (1 - easeInOutCubic(seg(t, 21.8, 22.8))) *
            0.55,
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)',
          backgroundSize: '68px 68px',
          maskImage:
            'radial-gradient(ellipse 75% 58% at 50% 46%, black 0%, transparent 78%)',
          WebkitMaskImage:
            'radial-gradient(ellipse 75% 58% at 50% 46%, black 0%, transparent 78%)',
        }}
      />

      {/* Continuous Virtual Camera Stage */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translate(${camX}px, ${camY}px) scale(${camScale})`,
          perspective: 1200,
        }}
      >
        {/* ============ SCENES 1 & 2 (0–9s): Growing Structure -> Multiplying Network ============ */}
        {s1NetOp > 0.005 && (
          <div
            style={{
              position: 'absolute',
              left: 540,
              top: STAGE_CY,
              width: 0,
              height: 0,
              opacity: s1NetOp,
            }}
          >
            <svg
              width={1000}
              height={1000}
              viewBox="-500 -500 1000 1000"
              style={{
                position: 'absolute',
                left: -500,
                top: -500,
                overflow: 'visible',
              }}
            >
              {/* Concentric orbital rings grow (0-4s) and multiply (4-9s) */}
              {[120, 210, 300, 390, 465].map((rad, i) => {
                const startT = i < 3 ? 0.55 + i * 0.55 : 4.2 + (i - 3) * 0.7;
                const p = easeOutExpo(seg(t, startT, startT + 1.1));
                return (
                  <circle
                    key={rad}
                    cx={0}
                    cy={0}
                    r={rad * p}
                    fill="none"
                    stroke={i % 2 === 0 ? C.accent : 'rgba(253,253,253,0.18)'}
                    strokeWidth={i === 0 ? 2.4 : 1.4}
                    strokeDasharray={i >= 3 ? '8 10' : undefined}
                    opacity={p * (i < 3 ? 0.62 : 0.45)}
                  />
                );
              })}

              {/* Radial network nodes multiplying */}
              {Array.from({ length: 18 }, (_, i) => {
                const isWave2 = i >= 6;
                const born = isWave2 ? 4.1 + (i - 6) * 0.28 : 0.9 + i * 0.35;
                const p = easeOutBack(seg(t, born, born + 0.65));
                if (p <= 0) return null;
                const ring = isWave2 ? 290 + (i % 3) * 78 : 165 + (i % 2) * 80;
                const ang = (i / (isWave2 ? 12 : 6)) * Math.PI * 2 + t * (i % 2 === 0 ? 0.16 : -0.11);
                const nx = Math.cos(ang) * ring * p;
                const ny = Math.sin(ang) * ring * p;
                return (
                  <g key={i} opacity={clamp(p)}>
                    <line
                      x1={0}
                      y1={0}
                      x2={nx}
                      y2={ny}
                      stroke="rgba(252,123,49,0.28)"
                      strokeWidth={1.3}
                    />
                    <circle
                      cx={nx}
                      cy={ny}
                      r={isWave2 ? 7 : 10}
                      fill={isWave2 ? C.glowBright : C.accent}
                    />
                  </g>
                );
              })}
            </svg>

            {/* Scene 2 (4–9s): Crowding Notification Cards */}
            {s2Active > 0.005 &&
              CROWD_NOTIFS.map((n, idx) => {
                const enter = easeOutBack(seg(t, n.delay, n.delay + 0.48));
                const drift = Math.sin(t * 2.2 + idx) * 6;
                const press = easeInCubic(seg(t, 8.2, 8.95));
                return (
                  <div
                    key={n.title}
                    style={{
                      ...glassStyle,
                      position: 'absolute',
                      width: 310,
                      padding: '18px 22px',
                      borderRadius: 22,
                      left: n.x - 155,
                      top: n.y - 46 + drift,
                      opacity: clamp(enter) * s2Active * (1 - press),
                      transform: `scale(${lerp(0.65, 1.0, clamp(enter))}) rotate(${n.rot}deg)`,
                      border: `1px solid rgba(252,123,49,${0.32 + 0.2 * (idx % 2)})`,
                      background:
                        'linear-gradient(145deg, rgba(28,16,12,0.92), rgba(10,6,5,0.95))',
                    }}
                  >
                    <div
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 10,
                        marginBottom: 4,
                      }}
                    >
                      <span
                        style={{
                          width: 10,
                          height: 10,
                          borderRadius: '50%',
                          background: C.accent,
                          boxShadow: `0 0 12px ${C.accent}`,
                        }}
                      />
                      <span
                        style={{
                          fontFamily: "'Plus Jakarta Sans', sans-serif",
                          fontSize: 22,
                          fontWeight: 600,
                          color: C.text,
                        }}
                      >
                        {n.title}
                      </span>
                    </div>
                    <div style={{ fontSize: 16, color: C.muted, paddingLeft: 20 }}>
                      {n.sub}
                    </div>
                  </div>
                );
              })}
          </div>
        )}

        {/* ============ SCENE 3 (9–12s): AI Agent Answers Call (Petal 1) ============ */}
        {s3Op > 0.005 && (
          <div
            style={{
              position: 'absolute',
              left: 540,
              top: STAGE_CY,
              opacity: s3Op,
              transform: `translate(-50%, -50%) scale(${lerp(0.88, 1.0, s3In) * lerp(1, 0.25, s3Out)})`,
            }}
          >
            <div
              style={{
                ...glassStyle,
                width: 820,
                padding: '44px 48px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 30,
                border: '1px solid rgba(252,123,49,0.52)',
              }}
            >
              <div
                style={{
                  padding: '9px 22px',
                  borderRadius: 999,
                  background: 'rgba(252,123,49,0.16)',
                  border: '1px solid rgba(252,123,49,0.48)',
                  color: C.glowBright,
                  fontSize: 18,
                  fontWeight: 600,
                  letterSpacing: '0.08em',
                  textTransform: 'uppercase',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                }}
              >
                <span
                  style={{
                    width: 10,
                    height: 10,
                    borderRadius: '50%',
                    background: C.accent,
                    boxShadow: `0 0 12px ${C.accent}`,
                  }}
                />
                AI Agent · Call Answered
              </div>

              <div
                style={{
                  fontFamily: "'Plus Jakarta Sans', sans-serif",
                  fontSize: 42,
                  fontWeight: 600,
                  letterSpacing: '-0.025em',
                  textAlign: 'center',
                }}
              >
                “Booked for tomorrow, 10 AM.”
              </div>

              {/* Live Voice Waveform */}
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 10,
                  height: 120,
                }}
              >
                {Array.from({ length: 24 }, (_, i) => {
                  const dc = Math.abs(i - 11.5) / 11.5;
                  const env = Math.max(0.2, 1 - dc * dc * 0.8);
                  const h =
                    20 +
                    env *
                      96 *
                      (0.4 + 0.6 * Math.abs(Math.sin(t * 8.2 + i * 0.5)));
                  return (
                    <div
                      key={i}
                      style={{
                        width: 10,
                        height: h,
                        borderRadius: 999,
                        background: `linear-gradient(180deg, #FFD2B3 0%, ${C.accent} 60%, ${C.glowMid} 100%)`,
                        boxShadow: `0 0 16px rgba(252,123,49,0.5)`,
                      }}
                    />
                  );
                })}
              </div>

              <div
                style={{
                  width: '100%',
                  display: 'flex',
                  justifyContent: 'space-between',
                  padding: '18px 24px',
                  borderRadius: 18,
                  background: 'rgba(255,255,255,0.04)',
                  border: '1px solid rgba(255,255,255,0.09)',
                  fontSize: 20,
                }}
              >
                <span style={{ color: C.muted }}>Response time</span>
                <span style={{ color: C.glowBright, fontWeight: 700 }}>
                  0.4s · 24/7 Live
                </span>
              </div>
            </div>
          </div>
        )}

        {/* ============ SCENE 4 (12–15s): Software Dashboard + Automation (Petals 2 & 3) ============ */}
        {s4Op > 0.005 && (
          <div
            style={{
              position: 'absolute',
              left: 540,
              top: STAGE_CY,
              width: 880,
              opacity: s4Op,
              transform: `translate(-50%, -50%) scale(${lerp(0.9, 1.0, s4In) * lerp(1, 0.25, s4Out)})`,
              display: 'flex',
              flexDirection: 'column',
              gap: 24,
            }}
          >
            {/* Software Dashboard Card (Clearly labeled Example data!) */}
            <div style={{ ...glassStyle, padding: '32px 36px' }}>
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: 22,
                }}
              >
                <span
                  style={{
                    fontFamily: "'Plus Jakarta Sans', sans-serif",
                    fontSize: 28,
                    fontWeight: 700,
                  }}
                >
                  Live Dashboard
                </span>
                <span
                  style={{
                    padding: '6px 16px',
                    borderRadius: 999,
                    background: 'rgba(252,123,49,0.16)',
                    border: '1px solid rgba(252,123,49,0.52)',
                    color: C.glowBright,
                    fontSize: 15,
                    fontWeight: 700,
                    letterSpacing: '0.06em',
                    textTransform: 'uppercase',
                  }}
                >
                  Example data
                </span>
              </div>

              <div
                style={{
                  display: 'grid',
                  gridTemplateColumns: '1fr 1fr 1fr',
                  gap: 16,
                  marginBottom: 24,
                }}
              >
                {[
                  ['Enquiries', Math.round(lerp(12, 142, easeOutCubic(seg(t, 12.1, 13.8))))],
                  ['Booked', Math.round(lerp(4, 68, easeOutCubic(seg(t, 12.2, 13.9))))],
                  ['Active', Math.round(lerp(2, 39, easeOutCubic(seg(t, 12.3, 14.0))))],
                ].map(([lbl, val]) => (
                  <div
                    key={String(lbl)}
                    style={{
                      padding: '18px 20px',
                      borderRadius: 18,
                      background: 'rgba(255,255,255,0.04)',
                      border: '1px solid rgba(255,255,255,0.08)',
                    }}
                  >
                    <div style={{ fontSize: 16, color: C.muted }}>{lbl}</div>
                    <div
                      style={{
                        fontFamily: "'Plus Jakarta Sans', sans-serif",
                        fontSize: 44,
                        fontWeight: 700,
                        color: C.text,
                        marginTop: 4,
                      }}
                    >
                      {val}
                    </div>
                  </div>
                ))}
              </div>

              <svg viewBox="0 0 760 150" style={{ width: '100%', height: 150 }}>
                <path
                  d="M 0 130 C 140 120 220 75 350 82 C 470 88 570 30 760 16"
                  fill="none"
                  stroke={C.accent}
                  strokeWidth={5}
                  strokeLinecap="round"
                  strokeDasharray={860}
                  strokeDashoffset={
                    860 * (1 - easeOutCubic(seg(t, 12.05, 13.95)))
                  }
                />
              </svg>
            </div>

            {/* Automation Tasks Completing */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {[
                { label: 'SMS follow-up sent', meta: 'Instant · +2s', at: 12.6 },
                { label: 'CRM contact updated', meta: 'Auto-tagged', at: 13.05 },
                { label: 'Morning call reminder set', meta: '10:00 AM', at: 13.5 },
              ].map((task) => {
                const done = t >= task.at;
                const p = easeOutBack(seg(t, task.at, task.at + 0.35));
                return (
                  <div
                    key={task.label}
                    style={{
                      ...glassStyle,
                      padding: '20px 26px',
                      borderRadius: 20,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      border: `1px solid ${done ? 'rgba(252,123,49,0.78)' : 'rgba(255,255,255,0.1)'}`,
                      transform: `scale(${lerp(0.95, 1.0, done ? clamp(p) : 0)})`,
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                      <div
                        style={{
                          width: 30,
                          height: 30,
                          borderRadius: '50%',
                          background: done ? C.accent : 'rgba(255,255,255,0.1)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          color: '#140803',
                          fontWeight: 800,
                          fontSize: 18,
                          boxShadow: done ? `0 0 18px ${C.accent}` : 'none',
                        }}
                      >
                        {done ? '✓' : ''}
                      </div>
                      <span
                        style={{
                          fontFamily: "'Plus Jakarta Sans', sans-serif",
                          fontSize: 25,
                          fontWeight: 600,
                        }}
                      >
                        {task.label}
                      </span>
                    </div>
                    <span style={{ fontSize: 17, color: C.glowBright }}>
                      {task.meta}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* ============ SCENE 5 (15–19s): Website Opens + Video Plays (Petals 4 & 5) ============ */}
        {s5Op > 0.005 && (
          <div
            style={{
              position: 'absolute',
              left: 540,
              top: STAGE_CY,
              width: 880,
              opacity: s5Op,
              transform: `translate(-50%, -50%) scale(${lerp(0.9, 1.0, s5In) * lerp(1, 0.25, s5Out)})`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: 30,
            }}
          >
            {/* Website Window Card */}
            <div
              style={{
                ...glassStyle,
                width: '100%',
                overflow: 'hidden',
                transform: `perspective(1000px) rotateX(${lerp(12, 2, easeOutCubic(seg(t, 15.0, 16.5)))}deg)`,
              }}
            >
              <div
                style={{
                  height: 54,
                  padding: '0 22px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                  borderBottom: '1px solid rgba(255,255,255,0.08)',
                  background: 'rgba(255,255,255,0.03)',
                }}
              >
                <span style={{ width: 12, height: 12, borderRadius: '50%', background: C.accent }} />
                <span style={{ width: 12, height: 12, borderRadius: '50%', background: 'rgba(255,255,255,0.2)' }} />
                <span style={{ width: 12, height: 12, borderRadius: '50%', background: 'rgba(255,255,255,0.2)' }} />
                <span
                  style={{
                    marginLeft: 14,
                    padding: '4px 20px',
                    borderRadius: 999,
                    background: 'rgba(255,255,255,0.06)',
                    fontSize: 16,
                    color: C.muted,
                  }}
                >
                  akvire.co
                </span>
              </div>
              <div style={{ padding: '36px 40px' }}>
                <div
                  style={{
                    fontFamily: "'Plus Jakarta Sans', sans-serif",
                    fontSize: 48,
                    fontWeight: 700,
                    lineHeight: 1.08,
                    letterSpacing: '-0.03em',
                    marginBottom: 20,
                  }}
                >
                  Built to turn clicks into{' '}
                  <span style={{ color: C.accent }}>booked calls.</span>
                </div>
                <div
                  style={{
                    display: 'inline-flex',
                    padding: '14px 30px',
                    borderRadius: 999,
                    background: C.accent,
                    color: '#140803',
                    fontWeight: 700,
                    fontSize: 21,
                    boxShadow: `0 12px 32px rgba(252,123,49,0.38)`,
                  }}
                >
                  Book a call →
                </div>
              </div>
            </div>

            {/* Video Reel Player Card */}
            <div
              style={{
                ...glassStyle,
                width: '100%',
                padding: '28px 34px',
                border: '1px solid rgba(252,123,49,0.52)',
                display: 'flex',
                alignItems: 'center',
                gap: 28,
              }}
            >
              <div
                style={{
                  width: 112,
                  height: 150,
                  borderRadius: 20,
                  background: `radial-gradient(circle at 35% 30%, rgba(252,123,49,0.58), ${C.glowDeep} 70%, #090504 100%)`,
                  border: `1.5px solid ${C.accent}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                  boxShadow: `0 0 36px rgba(252,123,49,0.32)`,
                }}
              >
                <svg width={34} height={34} viewBox="0 0 24 24" fill={C.text}>
                  <path d="M8 5v14l11-7z" />
                </svg>
              </div>
              <div style={{ flex: 1 }}>
                <div
                  style={{
                    fontSize: 16,
                    fontWeight: 700,
                    letterSpacing: '0.08em',
                    color: C.glowBright,
                    textTransform: 'uppercase',
                    marginBottom: 8,
                  }}
                >
                  ● Playing Brand Reel
                </div>
                <div
                  style={{
                    fontFamily: "'Plus Jakarta Sans', sans-serif",
                    fontSize: 31,
                    fontWeight: 700,
                    marginBottom: 16,
                  }}
                >
                  Your story, ready before you arrive.
                </div>
                <div
                  style={{
                    height: 8,
                    borderRadius: 999,
                    background: 'rgba(255,255,255,0.14)',
                    overflow: 'hidden',
                  }}
                >
                  <div
                    style={{
                      height: '100%',
                      borderRadius: 999,
                      background: C.accent,
                      width: `${lerp(8, 92, seg(t, 15.6, 18.4))}%`,
                      boxShadow: `0 0 12px ${C.accent}`,
                    }}
                  />
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ============ SCENE 6 (19–22s): Marketing Ripples -> Petal 6, Dot at Center ============ */}
        {s6Op > 0.005 && (
          <div
            style={{
              position: 'absolute',
              left: 540,
              top: STAGE_CY,
              width: 0,
              height: 0,
              opacity: s6Op,
            }}
          >
            <svg
              width={1080}
              height={1080}
              viewBox="-540 -540 1080 1080"
              style={{
                position: 'absolute',
                left: -540,
                top: -540,
                overflow: 'visible',
              }}
            >
              {[0, 1, 2, 3, 4].map((i) => {
                const rp = seg(t, 19.0 + i * 0.36, 21.1 + i * 0.36);
                if (rp <= 0 || rp >= 1) return null;
                return (
                  <circle
                    key={i}
                    cx={0}
                    cy={0}
                    r={32 + easeOutCubic(rp) * 480}
                    fill="none"
                    stroke={i % 2 === 0 ? C.accent : C.glowBright}
                    strokeWidth={i === 0 ? 3.2 : 2.0}
                    opacity={(1 - rp) * 0.85}
                  />
                );
              })}
              {Array.from({ length: 16 }, (_, i) => {
                const ang = (i / 16) * Math.PI * 2;
                const d = 160 + (i % 3) * 110;
                const waveR = 32 + easeOutCubic(seg(t, 19.0, 21.2)) * 520;
                const lit = clamp((waveR - d) / 70);
                return (
                  <circle
                    key={i}
                    cx={Math.cos(ang) * d}
                    cy={Math.sin(ang) * d}
                    r={7 + (i % 2) * 3}
                    fill={i % 2 === 0 ? C.accent : C.glowBright}
                    opacity={0.12 + lit * 0.88}
                  />
                );
              })}
            </svg>
          </div>
        )}
      </div>

      {/* ============ PERSISTENT 6 EXACT AKVIRE PETALS (Scenes 3–8) ============ */}
      <svg
        width={680}
        height={680}
        viewBox="-340 -340 680 680"
        style={{
          position: 'absolute',
          left: markX - 340,
          top: markY - 340,
          overflow: 'visible',
          transform: `scale(${markScale})`,
          pointerEvents: 'none',
          zIndex: 40,
        }}
      >
        <defs>
          <radialGradient id="akPetal" cx="50%" cy="30%" r="75%">
            <stop offset="0%" stopColor="#FF9654" />
            <stop offset="55%" stopColor={C.accent} />
            <stop offset="100%" stopColor={C.glowMid} />
          </radialGradient>
        </defs>
        {PETAL_ANGLES.map((ang, i) => {
          const born = PETAL_BORN[i];
          const age = t - born;
          if (age < 0) return null;
          const parkP = easeOutBack(clamp(age / 0.55));
          const spreadDist = lerp(310, 0, petalsConverge) * parkP;
          const orbitSpin = (1 - petalsConverge) * (t * 15);
          const curAng =
            ang - (1 - petalsSpinFinish) * 140 + orbitSpin;
          const rad = (curAng * Math.PI) / 180;
          const ox = Math.sin(rad) * spreadDist;
          const oy = -Math.cos(rad) * spreadDist;
          const sc = lerp(0.55, 1.0, petalsConverge);
          const op = lerp(0.45, 1.0, petalsConverge) * clamp(age / 0.25);
          return (
            <path
              key={ang}
              d={PETAL_PATH}
              fill="url(#akPetal)"
              opacity={op}
              transform={`translate(${ox}, ${oy}) rotate(${curAng}) scale(${sc})`}
            />
          );
        })}
      </svg>

      {/* ============ SCENE 8 (25–30s): Exact Wordmark Slide Out + Tagline Fade In ============ */}
      <div
        style={{
          position: 'absolute',
          left: 392,
          top: 910,
          transform: `translate(${lerp(-40, 0, wmReveal)}px, -50%)`,
          opacity: wmReveal,
          filter: wmReveal < 0.99 ? `blur(${lerp(12, 0, wmReveal)}px)` : 'none',
          zIndex: 35,
        }}
      >
        <Img
          src={staticFile('akvire-wordmark.png')}
          style={{
            height: 126,
            width: 'auto',
            display: 'block',
          }}
        />
      </div>

      {/* Tagline: "Built around your ambition." */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 1068,
          textAlign: 'center',
          fontFamily: "'Plus Jakarta Sans', sans-serif",
          fontSize: 40,
          fontWeight: 500,
          letterSpacing: '-0.015em',
          color: 'rgba(253, 253, 253, 0.86)',
          opacity: taglineOp,
          transform: `translateY(${lerp(20, 0, taglineOp)}px)`,
          zIndex: 35,
        }}
      >
        Built around your ambition.
      </div>

      {/* Single Continuous Orange Dot (#FC7B31) */}
      {dotOp > 0.005 && (
        <div
          style={{
            position: 'absolute',
            left: 540 - 18,
            top: STAGE_CY - 18,
            width: 36,
            height: 36,
            borderRadius: '50%',
            background: `radial-gradient(circle at 38% 35%, #FFE4CF 0%, ${C.accent} 48%, ${C.glowMid} 100%)`,
            boxShadow: `0 0 28px 6px rgba(252,123,49,0.92), 0 0 80px 18px rgba(252,123,49,0.48)`,
            opacity: dotOp,
            transform: `scale(${dotScale})`,
            zIndex: 50,
          }}
        />
      )}

      {/* Top Petal Collection Pill (9–22s) */}
      {trackerOp > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: 128,
            left: '50%',
            transform: 'translateX(-50%)',
            display: 'flex',
            alignItems: 'center',
            gap: 12,
            padding: '12px 24px',
            borderRadius: 999,
            background: 'rgba(18,12,10,0.68)',
            border: '1px solid rgba(255,255,255,0.12)',
            backdropFilter: 'blur(14px)',
            opacity: trackerOp,
            zIndex: 55,
          }}
        >
          {[0, 1, 2, 3, 4, 5].map((i) => (
            <span
              key={i}
              style={{
                width: 12,
                height: 12,
                borderRadius: '50%',
                background: i < collectedCount ? C.accent : 'rgba(255,255,255,0.18)',
                boxShadow: i < collectedCount ? `0 0 12px ${C.accent}` : 'none',
              }}
            />
          ))}
          <span
            style={{
              marginLeft: 8,
              fontSize: 16,
              fontWeight: 600,
              letterSpacing: '0.08em',
              color: C.muted,
              fontVariantNumeric: 'tabular-nums',
            }}
          >
            {collectedCount} / 6
          </span>
        </div>
      )}

      {/* Editorial Voiceover Captions (Mobile 9:16 Safe Zone) */}
      {activeCap && capOp > 0.01 && (
        <div
          style={{
            position: 'absolute',
            left: 72,
            right: 72,
            bottom: 240,
            textAlign: 'center',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 14,
            opacity: capOp,
            transform: `translateY(${lerp(18, 0, easeOutExpo(seg(t, activeCap.a, activeCap.a + 0.45)))}px)`,
            zIndex: 60,
          }}
        >
          <span
            style={{
              fontFamily: "'Plus Jakarta Sans', sans-serif",
              fontSize: 18,
              fontWeight: 600,
              letterSpacing: '0.16em',
              color: C.glowBright,
              textTransform: 'uppercase',
            }}
          >
            {activeCap.eyebrow}
          </span>
          <div
            style={{
              fontFamily: "'Plus Jakarta Sans', sans-serif",
              fontSize: 48,
              fontWeight: 600,
              lineHeight: 1.2,
              letterSpacing: '-0.025em',
              color: C.text,
              textShadow: '0 8px 34px rgba(0,0,0,0.9)',
            }}
          >
            {activeCap.parts.map((pt, i) => (
              <span
                key={i}
                style={{ color: pt.accent ? C.accent : C.text }}
              >
                {pt.text}
              </span>
            ))}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
