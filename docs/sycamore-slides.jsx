// sycamore-slides.jsx — Slide content components for Project Sycamore

const S = {
  slide: {
    width: '100%', height: '100%', position: 'relative',
    background: DC.bg, color: DC.text,
    fontFamily: "'Source Sans 3', sans-serif",
    display: 'flex', flexDirection: 'column',
    overflow: 'hidden',
  },
  padded: { padding: '72px 96px' },
  tag: {
    fontFamily: 'IBM Plex Mono', fontSize: 11,
    color: DC.green, letterSpacing: '0.12em',
    textTransform: 'uppercase', marginBottom: 16,
    opacity: 0.85,
  },
  h1: {
    fontFamily: "'Cormorant Garamond', Georgia, serif",
    fontSize: 72, fontWeight: 600, lineHeight: 1.1,
    color: DC.text, margin: 0, marginBottom: 24,
  },
  h2: {
    fontFamily: "'Cormorant Garamond', Georgia, serif",
    fontSize: 52, fontWeight: 600, lineHeight: 1.15,
    color: DC.text, margin: 0, marginBottom: 20,
  },
  h3: {
    fontFamily: "'Cormorant Garamond', Georgia, serif",
    fontSize: 36, fontWeight: 600, lineHeight: 1.2,
    color: DC.text, margin: 0, marginBottom: 12,
  },
  body: { fontSize: 18, lineHeight: 1.65, color: DC.text, margin: 0 },
  bodyMd: { fontSize: 16, lineHeight: 1.6, color: DC.muted, margin: 0 },
  label: { fontFamily: 'IBM Plex Mono', fontSize: 11, color: DC.muted, letterSpacing: '0.08em' },
  accent: { color: DC.green },
  accentAmber: { color: DC.amber },
  accentSlate: { color: DC.slate },
  rule: { width: 64, height: 2, background: DC.green, border: 'none', margin: '0 0 32px 0' },
  ruleAmber: { width: 64, height: 2, background: DC.amber, border: 'none', margin: '0 0 32px 0' },
  card: {
    background: 'oklch(1.0 0.008 155)',
    border: `1px solid ${DC.border}`,
    borderRadius: 8, padding: '24px 28px',
    boxShadow: '0 1px 4px oklch(0.18 0.08 148 / 0.06)',
  },
  cardGreen: {
    background: 'oklch(0.94 0.025 148)',
    border: `1px solid ${DC.green}`,
    borderRadius: 8, padding: '24px 28px',
    borderLeftWidth: 4,
    boxShadow: '0 1px 4px oklch(0.38 0.14 145 / 0.08)',
  },
  cardAmber: {
    background: 'oklch(0.96 0.018 75)',
    border: `1px solid ${DC.amber}`,
    borderRadius: 8, padding: '24px 28px',
    borderLeftWidth: 4,
    boxShadow: '0 1px 4px oklch(0.56 0.14 68 / 0.08)',
  },
  grid2: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 40, alignItems: 'start' },
  grid3: { display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 28, alignItems: 'start' },
  vertRule: { width: 1, background: DC.border, alignSelf: 'stretch' },
  chip: {
    display: 'inline-block', fontFamily: 'IBM Plex Mono', fontSize: 10,
    padding: '3px 10px', borderRadius: 3, marginRight: 8,
  },
};

function SlideWrapper({ children, style = {} }) {
  return (
    <div style={{ ...S.slide, ...style }}>
      <div style={{ position:'absolute', left:0, top:0, bottom:0, width:5, background:DC.green, opacity:0.7 }} />
      {children}
    </div>
  );
}

function Corner({ text }) {
  return (
    <div style={{
      position: 'absolute', top: 36, right: 60,
      fontFamily: 'IBM Plex Mono', fontSize: 10,
      color: DC.muted, opacity: 0.45, letterSpacing: '0.1em',
    }}>PROJECT SYCAMORE</div>
  );
}

function GreenLine() {
  return <div style={{ width: 56, height: 2, background: DC.green, marginBottom: 28 }} />;
}
function AmberLine() {
  return <div style={{ width: 56, height: 2, background: DC.amber, marginBottom: 28 }} />;
}

// ── Inline source citations (verified source library) ───────────────────────
const CITES = {
  'Stable samara-spin descent with no power input': '1, 2',
  'Generates lift and rotation simultaneously': '1, 3',
  'Core stays stable while wing rotates — our payload model': '6',
  'Maximizes time-of-flight through the dispersal zone': '2',
  'On motor-off or harvest command, wings fold into the samara shape — triggering autorotation': '4, 8',
  'Folded samara configuration autorotates stably — the optimal energy-harvesting descent state': '1, 5',
  'Central sensor/battery mass isolated from spinning wing via ferrofluid bearing — stable pointing throughout': '6',
  'Autorotation spin established': '1',
  'Wing unfolds to resume fixed-wing flight': '4, 8',
  'Core orientation locked while aero-body spins freely at samara-rotation rate': '6',
  'Local thermal imagery inference for spot-fire detection and rate-of-spread calculation': '17, 18, 20',
  'Passive descent + autorotation geometry': '1, 2',
  'Fixed-wing → samara transition fold lines': '4, 8',
  'CFD aerodynamics + ferrofluid bearing system': '1, 3',
  'Core hardening validation + swarm field testing': '9, 10',
  'CFD simulation results with validated turbulence models': '3',
  'Controlled burn field validation metrics': '21, 22',
  'Run CFD models for wing-to-nose-prop weight ratio optimization': '1, 2',
};

function Cite({ t, n }) {
  const num = n != null ? n : CITES[t];
  if (!num) return null;
  return (
    <sup style={{
      fontFamily: 'IBM Plex Mono, monospace', fontSize: '0.62em', fontWeight: 600,
      color: (window.DC && window.DC.green) || '#2f7d4f', marginLeft: 3,
      verticalAlign: 'super', letterSpacing: 0, whiteSpace: 'nowrap',
    }}>[{num}]</sup>
  );
}

// ── SLIDE 1 — Title ──────────────────────────────────────────────────────────
function Slide01Title() {
  return (
    <SlideWrapper style={{ background: 'transparent' }}>
      {/* Appalachian backdrop SVG */}
      <svg style={{ position:'absolute', inset:0, width:'100%', height:'100%' }} viewBox="0 0 1920 1080" preserveAspectRatio="xMidYMid slice">
        <defs>
          <linearGradient id="sky-grad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="oklch(0.82 0.06 195)" />
            <stop offset="35%" stopColor="oklch(0.75 0.08 175)" />
            <stop offset="65%" stopColor="oklch(0.60 0.09 160)" />
            <stop offset="100%" stopColor="oklch(0.42 0.11 152)" />
          </linearGradient>
          <linearGradient id="ridge1-grad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="oklch(0.52 0.09 168)" />
            <stop offset="100%" stopColor="oklch(0.44 0.10 158)" />
          </linearGradient>
          <linearGradient id="ridge2-grad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="oklch(0.40 0.11 155)" />
            <stop offset="100%" stopColor="oklch(0.32 0.11 150)" />
          </linearGradient>
          <linearGradient id="ridge3-grad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="oklch(0.28 0.10 148)" />
            <stop offset="100%" stopColor="oklch(0.20 0.09 148)" />
          </linearGradient>
          <linearGradient id="fg-grad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="oklch(0.16 0.09 148)" />
            <stop offset="100%" stopColor="oklch(0.10 0.06 148)" />
          </linearGradient>
          <filter id="ridge-blur1">
            <feGaussianBlur stdDeviation="3" />
          </filter>
          <filter id="ridge-blur2">
            <feGaussianBlur stdDeviation="1.5" />
          </filter>
          {/* Mist overlay */}
          <linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="oklch(0.88 0.03 190)" stopOpacity="0" />
            <stop offset="45%" stopColor="oklch(0.80 0.04 185)" stopOpacity="0.18" />
            <stop offset="60%" stopColor="oklch(0.75 0.04 180)" stopOpacity="0.08" />
            <stop offset="100%" stopColor="oklch(0.70 0.04 175)" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Sky */}
        <rect width="1920" height="1080" fill="url(#sky-grad)" />

        {/* Distant ridge 1 — farthest, lightest, most blue */}
        <path d="M0,560 C120,510 240,490 380,500 C500,510 580,480 700,488 C820,496 900,470 1040,478 C1180,486 1280,465 1400,472 C1520,479 1640,460 1760,468 C1860,474 1920,462 1920,462 L1920,1080 L0,1080Z"
          fill="url(#ridge1-grad)" filter="url(#ridge-blur1)" opacity="0.85" />

        {/* Distant ridge 2 */}
        <path d="M0,610 C80,575 200,558 320,568 C440,578 540,548 660,558 C780,568 880,540 1020,552 C1160,564 1260,538 1380,548 C1500,558 1620,535 1740,544 C1840,551 1920,538 1920,538 L1920,1080 L0,1080Z"
          fill="url(#ridge2-grad)" filter="url(#ridge-blur2)" />

        {/* Mid ridge */}
        <path d="M0,660 C60,625 160,605 280,618 C400,631 500,608 620,620 C740,632 860,606 980,618 C1100,630 1220,608 1340,618 C1460,628 1580,605 1700,616 C1820,626 1920,612 1920,612 L1920,1080 L0,1080Z"
          fill="url(#ridge3-grad)" />

        {/* Near ridge — left peak cluster */}
        <path d="M0,720 C40,680 120,650 200,665 C280,680 340,655 420,668 C500,681 560,658 640,670 C720,682 780,660 860,672 C920,681 960,668 1000,672 L1000,1080 L0,1080Z"
          fill="url(#fg-grad)" />

        {/* Near ridge — right peak cluster */}
        <path d="M900,680 C980,645 1080,622 1180,638 C1280,654 1360,630 1480,642 C1600,654 1720,630 1840,640 C1900,645 1920,638 1920,638 L1920,1080 L900,1080Z"
          fill="url(#fg-grad)" />

        {/* Foreground treeline — left */}
        <path d="M0,820 C30,790 80,780 130,788 C180,796 220,782 270,790 C320,798 360,784 410,792 C460,800 500,786 540,794 L540,1080 L0,1080Z"
          fill="oklch(0.12 0.07 148)" />

        {/* Foreground treeline — right */}
        <path d="M1380,812 C1440,780 1520,768 1600,776 C1680,784 1740,770 1800,778 C1860,786 1900,774 1920,778 L1920,1080 L1380,1080Z"
          fill="oklch(0.12 0.07 148)" />

        {/* Mist layer across ridges */}
        <rect width="1920" height="1080" fill="url(#mist)" />

        {/* Left dark overlay for text legibility */}
        <linearGradient id="text-overlay" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="oklch(0.88 0.03 180)" stopOpacity="0.88" />
          <stop offset="55%" stopColor="oklch(0.85 0.03 178)" stopOpacity="0.72" />
          <stop offset="100%" stopColor="oklch(0.85 0.03 178)" stopOpacity="0" />
        </linearGradient>
        <rect width="1920" height="1080" fill="url(#text-overlay)" />
      </svg>

      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center', paddingLeft:108, position:'relative' }}>
        {/* Leaf icon */}
        <div style={{ marginBottom:28 }}>
          <svg width="52" height="52" viewBox="0 0 52 52">
            <circle cx="26" cy="26" r="26" fill="oklch(0.28 0.12 148)" opacity="0.5" />
            <text x="26" y="34" textAnchor="middle" fontSize="28" fill="oklch(0.35 0.14 148)">🍁</text>
          </svg>
        </div>

        <div style={{ ...S.tag, color:'oklch(0.32 0.12 148)', fontSize:13 }}>A Vision for Persistent Wildfire Intelligence</div>
        <h1 style={{ ...S.h1, fontSize:86, color:'oklch(0.18 0.10 148)', textShadow:'0 2px 12px oklch(0.70 0.06 180 / 0.3)' }}>
          Project<br />
          <span style={{ color:'oklch(0.24 0.13 148)' }}>Sycamore</span>
        </h1>
        <div style={{ ...S.body, fontSize:24, color:'oklch(0.20 0.10 148)', marginBottom:48, maxWidth:720 }}>
          A Biomimetic Morphing-Wing UAV for Persistent Wildfire<br />
          Monitoring via Extreme-Environment Energy Harvesting
        </div>

        <div style={{ display:'flex', gap:16, flexWrap:'wrap' }}>
          {['Bimodal Biomimicry','Wildfire Drone Vision','Long-Horizon Concept'].map(t => (
            <div key={t} style={{
              ...S.chip,
              background:'oklch(0.30 0.10 148 / 0.18)',
              border:'1px solid oklch(0.28 0.12 148)',
              color:'oklch(0.20 0.11 148)',
              padding:'6px 16px', fontSize:12,
            }}>{t}</div>
          ))}
        </div>
      </div>

      {/* Bottom right — drone SVG (tinted to match) */}
      <div style={{ position:'absolute', right:80, bottom:80, opacity:0.35, filter:'sepia(0.4) hue-rotate(100deg)' }}>
        <DroneTopView size={300} />
      </div>

      <div style={{ position:'absolute', bottom:36, left:108, fontFamily:'IBM Plex Mono', fontSize:11, color:'oklch(0.32 0.08 150)', opacity:0.65, position:'absolute' }}>
        Vision Brief · Draft v0.1 · June 2026 · Eastern Kentucky University
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 2 — The Problem ─────────────────────────────────────────────────────
function Slide02Problem() {
  const stats = [
    { val: '70,000+', label: 'wildfires per year\n(US average)', color: DC.amber },
    { val: '~45 min', label: 'typical UAV sortie\n(battery-limited)', color: DC.slate },
    { val: '0', label: 'UAVs rated for\nconvection-column ops', color: DC.green },
  ];
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 01 · Problem Statement</div>
        <h2 style={S.h2}>The Wildfire Monitoring Gap</h2>
        <GreenLine />
        <div style={{ ...S.body, maxWidth:820, marginBottom:52, color:DC.muted }}>
          Conventional battery-powered UAVs cannot sustain aerial presence over active wildfire fronts.
          The environment that demands the most continuous surveillance is precisely the one that
          destroys the tools we send into it.<Cite n="15, 16" />
        </div>
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:32 }}>
          {stats.map(st => (
            <div key={st.val} style={{ ...S.card, borderColor: st.color, borderLeftColor: st.color, borderLeftWidth:4 }}>
              <div style={{ fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:52, fontWeight:600, color:st.color, lineHeight:1 }}>{st.val}</div>
              <div style={{ ...S.label, marginTop:10, lineHeight:1.5, whiteSpace:'pre-line' }}>{st.label}</div>
            </div>
          ))}
        </div>
        <div style={{ ...S.cardGreen, marginTop:40, borderColor:DC.green, display:'flex', alignItems:'flex-start', gap:20 }}>
          <div style={{ color:DC.green, fontSize:22, marginTop:2 }}>→</div>
          <div style={{ ...S.body, fontSize:17 }}>
            <strong style={{ color:DC.text }}>The operational gap:</strong>{' '}
            <span style={{ color:DC.muted }}>
              No platform exists that can loiter passively inside a wildfire convection column,
              survive leading-edge thermal exposure, and continue transmitting sensor data after
              propulsion is exhausted.<Cite n="17" />
            </span>
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 3 — Nature's Solution ───────────────────────────────────────────────
function Slide03Nature() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:80, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 02 · Biomimetic Insight</div>
          <h2 style={S.h2}>Nature Already<br /><span style={S.accent}>Solved This</span></h2>
          <AmberLine />
          <div style={{ ...S.body, color:DC.muted, marginBottom:32, maxWidth:580 }}>
            <em style={{ color:DC.text, fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:22 }}>
              Acer pseudoplatanus
            </em>
            {' '}— the sycamore seed — achieves stable, unpowered descent via
            a single autorotating wing. The seed's "failure state" (falling) is its
            functional state (dispersal). Project Sycamore replicates this with a
            morphing fixed-wing UAV that <em>folds into</em> the samara shape.
          </div>

          <div style={{ display:'flex', flexDirection:'column', gap:16 }}>
            {[
              ['Passive autorotation', 'Stable samara-spin descent with no power input'],
              ['Single asymmetric wing', 'Generates lift and rotation simultaneously'],
              ['Decoupled seed mass', 'Core stays stable while wing rotates — our payload model'],
              ['Drag-optimized descent', 'Maximizes time-of-flight through the dispersal zone'],
            ].map(([title, desc]) => (
              <div key={title} style={{ display:'flex', gap:16, alignItems:'flex-start' }}>
                <div style={{ width:6, height:6, borderRadius:'50%', background:DC.green, marginTop:7, flexShrink:0 }} />
                <div>
                  <div style={{ ...S.body, fontSize:16, fontWeight:600, color:DC.text }}>{title}</div>
                  <div style={{ ...S.bodyMd, fontSize:14 }}>{desc}<Cite t={desc} /></div>
                </div>
              </div>
            ))}
          </div>

          <div style={{ ...S.cardAmber, marginTop:36, borderColor:DC.amber }}>
            <div style={{ ...S.label, color:DC.amber, marginBottom:8 }}>CORE BIOMIMETIC INSIGHT</div>
            <div style={{ ...S.body, fontSize:17, color:DC.muted }}>
              The drone's <strong style={{ color:DC.text }}>fail-safe mode</strong> (propulsion loss →
              autorotation) is also its <strong style={{ color:DC.text }}>optimized energy-harvest state.</strong>{' '}
              Failure and function are the same event.
            </div>
          </div>
        </div>

        <div style={{ display:'flex', flexDirection:'column', alignItems:'center', gap:20 }}>
          <DroneTopView size={340} />
          <div style={{ ...S.label, textAlign:'center', opacity:0.6 }}>
            Project Sycamore — top view<br />
            single-wing monopteron concept
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 4 — Platform Overview ───────────────────────────────────────────────
function Slide04Overview() {
  const systems = [
    { name:'Morphing-Wing Airframe', sub:'Fixed-wing cruise → folds to samara shape on demand', color:DC.green },
    { name:'Hardened Core', sub:'Zero-penetration · induction-sealed · no ports', color:DC.slate },
    { name:'Energy Harvesting Triad', sub:'Pyroelectric · regenerative induction · laser', color:DC.amber },
    { name:'Sensor Suite', sub:'Thermal IR · IMU · edge inference node', color:DC.green },
    { name:'Swarm Architecture', sub:'Mesh-networked "Wings" · multi-angle coverage', color:DC.slate },
    { name:'Ferrofluid Bearing', sub:'Thermal seal · decoupled core rotation', color:DC.amber },
  ];
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:'0 0 420px', display:'flex', flexDirection:'column', justifyContent:'center' }}>
          <div style={S.tag}>Section 03 · Platform Overview</div>
          <h2 style={S.h2}>One-Screen<br />Overview</h2>
          <GreenLine />
          <div style={{ ...S.body, color:DC.muted, marginBottom:36, fontSize:17 }}>
            A persistent, swarm-capable wildfire monitoring UAV that exploits
            the fire environment itself as its power source.
          </div>
          <div style={{ display:'flex', flexDirection:'column', gap:12 }}>
            {systems.map(s => (
              <div key={s.name} style={{ display:'flex', gap:14, alignItems:'flex-start' }}>
                <div style={{ width:3, borderRadius:2, background:s.color, marginTop:4, flexShrink:0, alignSelf:'stretch' }} />
                <div>
                  <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text }}>{s.name}</div>
                  <div style={{ ...S.bodyMd, fontSize:13 }}>{s.sub}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div style={{ flex:1, display:'flex', flexDirection:'column', gap:16 }}>
          {/* Status strip */}
          <div style={{ display:'flex', gap:12, marginBottom:8 }}>
            {[['Stage','Vision concept · early exploration',DC.muted],['Horizon','5–10 year ambition',DC.green],['Status','Architecture defined',DC.amber]].map(([k,v,c]) => (
              <div key={k} style={{ ...S.card, flex:1, padding:'14px 18px' }}>
                <div style={{ ...S.label, color:c, marginBottom:4 }}>{k}</div>
                <div style={{ ...S.body, fontSize:13, color:DC.text }}>{v}</div>
              </div>
            ))}
          </div>
          <EnergyTriadDiagram width={560} height={340} />
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 5 — Biomimetic Airframe ─────────────────────────────────────────────
function Slide05Airframe() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
          <div style={S.tag}>Section 04 · Airframe Architecture</div>
          <h2 style={S.h2}>Morphing-Wing<br /><span style={S.accent}>Bimodal Airframe</span></h2>
          <GreenLine />
          <div style={{ display:'flex', flexDirection:'column', gap:18 }}>
            {[
              { label:'Inspiration', val:'Acer pseudoplatanus — sycamore samara seed morphology', color:DC.green },
              { label:'Active Mode', val:'Conventional fixed-wing flight — wings extended, propeller-powered cruise and climb', color:DC.amber },
              { label:'Wing Morphing', val:'On motor-off or harvest command, wings fold into the samara shape — triggering autorotation', color:DC.green },
              { label:'Passive Mode', val:'Folded samara configuration autorotates stably — the optimal energy-harvesting descent state', color:DC.green },
              { label:'Decoupled Core', val:'Central sensor/battery mass isolated from spinning wing via ferrofluid bearing — stable pointing throughout', color:DC.slate },
              { label:'Key Insight', val:'Failure mode (propulsion loss) and energy-harvest mode are the same physical state', color:DC.amber },
            ].map(row => (
              <div key={row.label} style={{ display:'grid', gridTemplateColumns:'180px 1fr', gap:16, alignItems:'start' }}>
                <div style={{ ...S.label, color:row.color, paddingTop:2 }}>{row.label}</div>
                <div style={{ ...S.body, fontSize:16, color:DC.text }}>{row.val}<Cite t={row.val} /></div>
              </div>
            ))}
          </div>
        </div>
        <div style={{ flex:'0 0 400px', display:'flex', flexDirection:'column', alignItems:'center', gap:16 }}>
          <DroneTopView size={380} />
          <div style={{ ...S.label, textAlign:'center', opacity:0.55, lineHeight:1.6 }}>
            Abstract concept · single autorotating wing<br />
            ferrofluid-decoupled central core
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 6 — Two Modes ───────────────────────────────────────────────────────
function Slide06Modes() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 04 · Operational Modes</div>
        <h2 style={S.h2}>Fixed-Wing → Fold → Autorotate</h2>
        <GreenLine />
        <div style={{ marginBottom:20 }}>
          <ModeDiagram width={1040} height={260} />
        </div>
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:24, marginTop:4 }}>
          <div style={{ ...S.card, borderColor:DC.amber, borderLeftWidth:4, padding:'20px 22px' }}>
            <div style={{ ...S.label, color:DC.amber, marginBottom:10 }}>FIXED-WING TRIGGERS</div>
            <div style={{ display:'flex', flexDirection:'column', gap:7 }}>
              {['Launch · initial deployment','Repositioning between fire sectors','Altitude gain for laser recharge','Return-to-home on mission end'].map(t => (
                <div key={t} style={{ ...S.bodyMd, fontSize:15, lineHeight:1.5, display:'flex', gap:10, alignItems:'flex-start', padding:'3px 0' }}>
                  <span style={{ color:DC.amber, flexShrink:0 }}>→</span><span>{t}</span><Cite t={t} />
                </div>
              ))}
            </div>
          </div>
          <div style={{ ...S.card, borderColor:DC.border, padding:'20px 22px' }}>
            <div style={{ ...S.label, color:DC.muted, marginBottom:10 }}>MORPHING EVENT</div>
            <div style={{ display:'flex', flexDirection:'column', gap:7 }}>
              {['Motor-off command (intentional harvest)','Propulsion battery depletion (fail-safe)','Thermal overshoot safety maneuver','Wing fold: <1s transition target'].map(t => (
                <div key={t} style={{ ...S.bodyMd, fontSize:15, lineHeight:1.5, display:'flex', gap:10, alignItems:'flex-start', padding:'3px 0' }}>
                  <span style={{ color:DC.muted, flexShrink:0 }}>→</span><span dangerouslySetInnerHTML={{__html:t}} />
                </div>
              ))}
            </div>
          </div>
          <div style={{ ...S.card, borderColor:DC.green, borderLeftWidth:4, padding:'20px 22px' }}>
            <div style={{ ...S.label, color:DC.green, marginBottom:10 }}>SAMARA HARVEST MODE</div>
            <div style={{ display:'flex', flexDirection:'column', gap:7 }}>
              {['Autorotation spin established','Pyroelectric + induction harvesting active','Core decoupled · stable sensor pointing','Wing unfolds to resume fixed-wing flight'].map(t => (
                <div key={t} style={{ ...S.bodyMd, fontSize:15, lineHeight:1.5, display:'flex', gap:10, alignItems:'flex-start', padding:'3px 0' }}>
                  <span style={{ color:DC.green, flexShrink:0 }}>→</span><span>{t}</span><Cite t={t} />
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 7 — Decoupled Core ──────────────────────────────────────────────────
function Slide07Core() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 05 · Core Architecture</div>
          <h2 style={S.h2}>The Decoupled<br /><span style={{ color:DC.slate }}>Core System</span></h2>
          <div style={{ width:56, height:2, background:DC.slate, marginBottom:28 }} />
          <div style={{ ...S.body, color:DC.muted, marginBottom:32, maxWidth:580, fontSize:17 }}>
            The aerodynamic body rotates continuously during autorotation. The central core —
            carrying all sensors, compute, and power storage — remains stable in space,
            mechanically isolated by the ferrofluid bearing.
          </div>
          <div style={{ display:'flex', flexDirection:'column', gap:14 }}>
            {[
              { t:'Ferrofluid-lubricated spindle', d:'Friction reduction + particulate sealing under ash-laden high-temp conditions', c:DC.slate },
              { t:'Stable sensor pointing', d:'Core orientation locked while aero-body spins freely at samara-rotation rate', c:DC.green },
              { t:'Thermal isolation', d:'Ferrofluid jacket rated for ≥500 thermal cycles (30–200°C) per design target', c:DC.amber },
              { t:'Induction power transfer', d:'Power flows core→wing and wing→core across the bearing gap — no physical contact', c:DC.slate },
            ].map(row => (
              <div key={row.t} style={{ ...S.card, display:'flex', gap:16, alignItems:'flex-start' }}>
                <div style={{ width:3, background:row.c, alignSelf:'stretch', borderRadius:2, flexShrink:0 }} />
                <div>
                  <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text, marginBottom:4 }}>{row.t}</div>
                  <div style={{ ...S.bodyMd, fontSize:13 }}>{row.d}<Cite t={row.d} /></div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div style={{ flex:'0 0 340px', display:'flex', flexDirection:'column', alignItems:'center', gap:20 }}>
          {/* Abstract cross-section diagram */}
          <svg width="300" height="300" viewBox="0 0 300 300">
            <circle cx="150" cy="150" r="140" fill="none" stroke={DC.border} strokeWidth="1" strokeDasharray="6 8" />
            <ellipse cx="150" cy="150" rx="140" ry="30" fill="none" stroke={DC.green} strokeWidth="1.5" opacity="0.25" />
            <rect x="30" y="130" width="240" height="40" rx="4" fill={DC.greenDim} opacity="0.5" stroke={DC.green} strokeWidth="1.5" />
            <text x="150" y="122" textAnchor="middle" fill={DC.green} fontSize="11" fontFamily="IBM Plex Mono">autorotating wing</text>
            <circle cx="150" cy="150" r="46" fill={DC.card} stroke={DC.slate} strokeWidth="2.5" strokeDasharray="8 5" />
            <text x="150" y="172" textAnchor="middle" fill={DC.slate} fontSize="10" fontFamily="IBM Plex Mono">ferrofluid bearing</text>
            <circle cx="150" cy="150" r="28" fill={DC.surface} stroke={DC.amber} strokeWidth="1.5" />
            <circle cx="150" cy="150" r="14" fill={DC.amber} opacity="0.6" />
            <text x="150" y="220" textAnchor="middle" fill={DC.text} fontSize="10" fontFamily="IBM Plex Mono">stable core</text>
            <line x1="150" y1="208" x2="150" y2="178" stroke={DC.muted} strokeWidth="0.8" />
          </svg>
          <div style={{ ...S.label, textAlign:'center', opacity:0.55, lineHeight:1.6 }}>
            Schematic cross-section<br />wing rotates · core stays fixed
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 8 — Energy Harvesting Triad ────────────────────────────────────────
function Slide08Triad() {
  const rows = [
    { sys:'Regenerative Induction', mech:'Induction rails at wing/core interface', fn:'Autorotation kinetic energy → electrical', color:DC.green },
    { sys:'Pyroelectric Skin', mech:'PMN-PT + PVDF-TrFE underside coating', fn:'Thermal fluctuations (dT/dt) → electrical', color:DC.amber },
    { sys:'Laser Power Beaming', mech:'Topside laser receivers on core', fn:'Directed-energy from mothership/ground → electrical', color:DC.slate },
  ];
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:64, alignItems:'center' }}>
        <div style={{ flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
          <div style={S.tag}>Section 06 · Energy Systems</div>
          <h2 style={S.h2}>Energy Harvesting<br /><span style={S.accent}>Triad</span></h2>
          <GreenLine />
          <div style={{ ...S.body, color:DC.muted, marginBottom:32, fontSize:17 }}>
            Three independent and complementary conversion mechanisms, each
            exploiting a different physical phenomenon of the fire environment.
          </div>
          <div style={{ display:'flex', flexDirection:'column', gap:14 }}>
            {rows.map(row => (
              <div key={row.sys} style={{ ...S.card, borderLeftColor:row.color, borderLeftWidth:4 }}>
                <div style={{ display:'grid', gridTemplateColumns:'220px 1fr', gap:20 }}>
                  <div>
                    <div style={{ ...S.body, fontWeight:700, fontSize:16, color:row.color, marginBottom:4 }}>{row.sys}</div>
                    <div style={{ ...S.label, fontSize:10 }}>{row.mech}</div>
                  </div>
                  <div style={{ ...S.bodyMd, fontSize:14 }}>{row.fn}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div style={{ flex:'0 0 480px' }}>
          <EnergyTriadDiagram width={480} height={300} />
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 9 — Pyroelectric Theory ────────────────────────────────────────────
function Slide09PyroTheory() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 07 · Pyroelectric Subsystem</div>
        <h2 style={S.h2}>The Pyroelectric Effect</h2>
        <AmberLine />
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:48, alignItems:'start' }}>
          <div>
            <div style={{ ...S.body, color:DC.muted, marginBottom:28, fontSize:17 }}>
              Pyroelectric materials generate a transient charge in response to a{' '}
              <strong style={{ color:DC.text }}>temporal change in temperature (dT/dt)</strong> —
              not a static gradient. This distinguishes it from thermoelectric (Seebeck) systems,
              which require a sustained spatial ΔT.
            </div>
            <PyroEquation width={500} height={130} />
            <div style={{ marginTop:24, ...S.card, borderColor:DC.amber, borderLeftWidth:4 }}>
              <div style={{ ...S.label, color:DC.amber, marginBottom:8 }}>WHY WILDFIRES ARE IDEAL</div>
              <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
                {[
                  'Convective plume turbulence: rapid hot/cool oscillations',
                  'Radiative pulsing: flame-front oscillation → periodic flux spikes',
                  'Spotting events: localized thermal shock fronts',
                ].map(t => (
                  <div key={t} style={{ ...S.bodyMd, fontSize:14, display:'flex', gap:10 }}>
                    <span style={{ color:DC.amber, flexShrink:0 }}>·</span><span>{t}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
          <div>
            <div style={{ ...S.card, marginBottom:20 }}>
              <div style={{ ...S.label, color:DC.amber, marginBottom:12 }}>dT/dt AT WILDFIRE FRONT</div>
              {/* Mini chart */}
              <svg width="100%" viewBox="0 0 340 160">
                <line x1="30" y1="140" x2="310" y2="140" stroke={DC.border} strokeWidth="1" />
                <line x1="30" y1="10" x2="30" y2="140" stroke={DC.border} strokeWidth="1" />
                {/* Flame oscillation curve */}
                <path d="M30,130 C50,30 70,130 90,50 C110,20 130,130 150,40 C170,15 190,120 210,35 C230,20 250,125 270,45 C285,25 300,120 310,60"
                  fill="none" stroke={DC.amber} strokeWidth="2" opacity="0.85" />
                <text x="170" y="155" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">time</text>
                <text x="15" y="80" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono" transform="rotate(-90,15,80)">dT/dt</text>
                <text x="310" y="55" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono">50–200 K/s</text>
              </svg>
            </div>
            <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:14 }}>
              {[
                { label:'Ambient environment', val:'~2–5 K/s', color:DC.muted },
                { label:'Industrial process', val:'~10–20 K/s', color:DC.muted },
                { label:'Wildfire convection', val:'50–200 K/s', color:DC.amber },
                { label:'AGL range', val:'50–150 m', color:DC.green },
              ].map(i => (
                <div key={i.label} style={{ ...S.card, padding:'16px 18px' }}>
                  <div style={{ fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:28, fontWeight:600, color:i.color, lineHeight:1 }}>{i.val}</div>
                  <div style={{ ...S.label, marginTop:8, lineHeight:1.4 }}>{i.label}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 10 — Pyroelectric Skin Design ──────────────────────────────────────
function Slide10SkinDesign() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:64, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 07 · Pyroelectric Subsystem</div>
          <h2 style={S.h2}>Pyroelectric Skin<br /><span style={S.accentAmber}>Architecture</span></h2>
          <AmberLine />
          <div style={{ ...S.body, color:DC.muted, marginBottom:28, fontSize:17 }}>
            The harvesting layer is integrated into the ventral surface of the autorotation wing,
            directly exposed to upwelling thermal radiation and convective plume contact.
          </div>
          <div style={{ marginBottom:24 }}>
            <LayerStackDiagram width={560} height={240} />
          </div>
          <div style={{ ...S.card, borderColor:DC.amber, borderLeftWidth:4 }}>
            <div style={{ ...S.label, color:DC.amber, marginBottom:8 }}>HYBRID TILING STRATEGY</div>
            <div style={{ ...S.bodyMd, fontSize:15 }}>
              PMN-PT cells at structurally rigid wing-root zones (maximum power density) +
              PVDF-TrFE conformal films across flexible wing-tip region (broad-area coverage).
              Target: ≥40% improvement over single-material approaches.
            </div>
          </div>
        </div>
        <div style={{ flex:'0 0 340px', display:'flex', flexDirection:'column', gap:20 }}>
          {/* Wing cross-section showing skin placement */}
          <svg width="320" height="240" viewBox="0 0 320 240">
            <text x="160" y="18" textAnchor="middle" fill={DC.muted} fontSize="10" fontFamily="IBM Plex Mono">WING CROSS-SECTION</text>
            {/* Wing airfoil shape */}
            <path d="M 20 140 C 20 90, 160 60, 300 120 C 300 120, 220 150, 20 140 Z"
              fill={DC.greenDim} stroke={DC.green} strokeWidth="1.5" opacity="0.7" />
            {/* Pyroelectric skin on underside */}
            <path d="M 22 142 C 80 155, 180 158, 298 122"
              fill="none" stroke={DC.amber} strokeWidth="5" opacity="0.6" strokeLinecap="round" />
            {/* Laser receivers on top */}
            <path d="M 60 112 C 100 90, 180 80, 250 105"
              fill="none" stroke={DC.slate} strokeWidth="4" opacity="0.5" strokeLinecap="round" strokeDasharray="8 5" />
            {/* Labels */}
            <text x="160" y="175" textAnchor="middle" fill={DC.amber} fontSize="10" fontFamily="IBM Plex Mono">pyroelectric skin (ventral)</text>
            <text x="155" y="70" textAnchor="middle" fill={DC.slate} fontSize="10" fontFamily="IBM Plex Mono">laser receivers (dorsal)</text>
            {/* Fire heat arrows */}
            {[40,90,140,190,240,280].map(x => (
              <line key={x} x1={x} y1={218} x2={x} y2={190} stroke={DC.amber} strokeWidth="1" opacity="0.35" markerEnd="url(#dtv-arr-amber)" />
            ))}
            <text x="160" y="235" textAnchor="middle" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.5">fire front heat flux</text>
          </svg>
          <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
            {[
              { z:'Wing Root', mat:'PMN-PT', note:'Max power density', c:DC.amber },
              { z:'Wing Tip', mat:'PVDF-TrFE', note:'Broad coverage', c:DC.green },
            ].map(row => (
              <div key={row.z} style={{ ...S.card, padding:'14px 18px', display:'flex', justifyContent:'space-between', alignItems:'center' }}>
                <div>
                  <div style={{ ...S.body, fontSize:14, fontWeight:700, color:DC.text }}>{row.z}</div>
                  <div style={{ ...S.label, fontSize:10 }}>{row.mat}</div>
                </div>
                <div style={{ ...S.chip, background: `${row.c}22`, border:`1px solid ${row.c}`, color:row.c }}>{row.note}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 11 — Material Trade Study ──────────────────────────────────────────
function Slide11Materials() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 07 · Material Trade Study</div>
        <h2 style={S.h2}>PVDF-TrFE vs. PMN-PT</h2>
        <AmberLine />
        <div style={{ display:'grid', gridTemplateColumns:'1fr 48px 1fr', gap:0, alignItems:'start', marginBottom:32 }}>
          {/* PVDF-TrFE */}
          <div style={{ ...S.card, borderColor: DC.muted }}>
            <div style={{ ...S.label, color:DC.muted, marginBottom:12 }}>PVDF-TrFE POLYMER FILM</div>
            <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
              {[
                { k:'Pyroelectric coeff.', v:'~27 μC/m²·K', good:false },
                { k:'Curie temperature', v:'~100–135°C', good:false },
                { k:'Flexibility', v:'Highly conformal to wing', good:true },
                { k:'Mass', v:'Lightweight', good:true },
                { k:'Fabrication', v:'Thin-film deposition, scalable', good:true },
                { k:'Limitation', v:'Depolarizes above Curie temp — needs CMC attenuation', good:false },
              ].map(r => (
                <div key={r.k} style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', gap:12 }}>
                  <div style={{ ...S.label, fontSize:11 }}>{r.k}</div>
                  <div style={{ ...S.body, fontSize:14, color: r.good ? DC.green : DC.text, textAlign:'right' }}>{r.v}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Divider */}
          <div style={{ display:'flex', alignItems:'center', justifyContent:'center', paddingTop:60 }}>
            <div style={{ writing:'vertical-rl', color:DC.muted, fontSize:12, fontFamily:'IBM Plex Mono', opacity:0.5, transform:'rotate(0deg)', textAlign:'center', lineHeight:1 }}>vs</div>
          </div>

          {/* PMN-PT */}
          <div style={{ ...S.card, borderColor:DC.amber, borderLeftWidth:4 }}>
            <div style={{ ...S.label, color:DC.amber, marginBottom:12 }}>PMN-PT SINGLE CRYSTAL</div>
            <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
              {[
                { k:'Pyroelectric coeff.', v:'~1200–1800 μC/m²·K', good:true },
                { k:'Curie temperature', v:'~130–190°C', good:true },
                { k:'Flexibility', v:'Brittle — rigid cells only', good:false },
                { k:'Mass', v:'Heavier than polymer', good:false },
                { k:'Fabrication', v:'Complex · higher cost', good:false },
                { k:'Advantage', v:'50× higher charge yield per thermal cycle', good:true },
              ].map(r => (
                <div key={r.k} style={{ display:'flex', justifyContent:'space-between', alignItems:'flex-start', gap:12 }}>
                  <div style={{ ...S.label, fontSize:11 }}>{r.k}</div>
                  <div style={{ ...S.body, fontSize:14, color: r.good ? DC.amber : DC.text, textAlign:'right' }}>{r.v}</div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div style={{ ...S.cardGreen, borderColor:DC.green }}>
          <div style={{ ...S.label, color:DC.green, marginBottom:8 }}>PROPOSED HYBRID STRATEGY</div>
          <div style={{ ...S.body, fontSize:17, color:DC.muted }}>
            PMN-PT cells at rigid wing-root zones for maximum power density ·
            PVDF-TrFE conformal films across flexible wing-tip region for coverage ·
            Design target: <strong style={{ color:DC.green }}>≥40% total harvest yield improvement</strong> over single-material approach
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 22 — Parker Solar Probe Materials Precedent ────────────────────────
function Slide22PSP() {
  const layers = [
    {
      label: 'Al₂O₃ REFLECTIVE COATING',
      sub: 'Plasma-sprayed alumina ceramic · nanoscale dopants for whiteness stability · W interlayer (< 1 µm) prevents C-oxide reaction',
      temp: '1,371 °C front face',
      color: DC.amber,
      icon: '◈',
      relevance: 'Regulates solar absorption — analogous to Sycamore outer emissive coating controlling peak dT/dt seen by pyroelectric layer',
    },
    {
      label: 'C/C COMPOSITE FACESHEETS',
      sub: 'Carbon-carbon composite · < 2.5 mm thick per face · superior high-temp mechanical properties',
      temp: '1,370 → 316 °C gradient',
      color: DC.muted,
      icon: '▦',
      relevance: 'Fire-hardened structural skin — direct precedent for Sycamore\'s CMC outer airframe layer',
    },
    {
      label: 'CARBON FOAM CORE (ULTRAMET)',
      sub: '97% air by volume · density ~50–200 kg/m³ · k ≈ 0.06–0.20 W/(m·K) · 11.4 cm thick',
      temp: '316 °C → 29 °C',
      color: DC.green,
      icon: '⬡',
      relevance: 'Thermal attenuation buffer — same principle as Sycamore\'s CMC substrate protecting PVDF-TrFE from exceeding Curie temperature',
    },
    {
      label: '6-POINT STRUCTURAL ISOLATION',
      sub: 'TPS attaches to spacecraft truss at only six points · minimises conductive heat path to bus',
      temp: 'Instruments: ~29 °C',
      color: DC.slate,
      icon: '✦',
      relevance: 'Contact-minimised mount — mirrors Sycamore\'s decoupled core gimbal that thermally isolates avionics from the hot airframe',
    },
  ];

  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 07b · Space Heritage · Materials Precedent</div>
        <h2 style={S.h2}>Parker Solar Probe<br /><span style={S.accent}>TPS Material Stack</span></h2>
        <AmberLine />

        {/* Stack diagram + table side by side */}
        <div style={{ display:'grid', gridTemplateColumns:'200px 1fr', gap:40, alignItems:'start', marginBottom:28 }}>

          {/* Visual stack */}
          <div style={{ display:'flex', flexDirection:'column', gap:0, alignSelf:'center' }}>
            {[
              { bg:'oklch(0.72 0.12 72)', label:'Al₂O₃', sub:'reflective coat' },
              { bg:'oklch(0.25 0.01 240)', label:'C/C face', sub:'< 2.5 mm' },
              { bg:'oklch(0.38 0.02 240)', label:'Carbon foam', sub:'11.4 cm · 97% air', tall:true },
              { bg:'oklch(0.25 0.01 240)', label:'C/C face', sub:'< 2.5 mm' },
            ].map((layer, i) => (
              <div key={i} style={{
                background: layer.bg,
                height: layer.tall ? 64 : 22,
                borderRadius: i === 0 ? '4px 4px 0 0' : i === 3 ? '0 0 4px 4px' : 0,
                display:'flex', alignItems:'center', justifyContent:'space-between',
                padding:'0 10px',
                borderBottom: i < 3 ? '1px solid oklch(0.15 0 0 / 0.3)' : 'none',
              }}>
                <span style={{ fontFamily:'IBM Plex Mono', fontSize:10, color:'oklch(0.92 0.01 80)', fontWeight:600 }}>{layer.label}</span>
                <span style={{ fontFamily:'IBM Plex Mono', fontSize:9, color:'oklch(0.75 0.01 80)', opacity:0.8 }}>{layer.sub}</span>
              </div>
            ))}
            <div style={{ marginTop:8, fontFamily:'IBM Plex Mono', fontSize:9, color:DC.muted, textAlign:'center', lineHeight:1.5 }}>
              73 kg total · 2.3 m dia.<br/>4.5 in (11.4 cm) thick
            </div>
          </div>

          {/* Relevance table */}
          <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
            {layers.map((l, i) => (
              <div key={i} style={{ display:'grid', gridTemplateColumns:'16px 1fr', gap:12, alignItems:'start',
                background:'oklch(0.96 0.008 80)', borderRadius:8, padding:'12px 14px',
                borderLeft:`3px solid ${l.color}` }}>
                <div style={{ fontFamily:'IBM Plex Mono', fontSize:16, color:l.color, lineHeight:1 }}>{l.icon}</div>
                <div>
                  <div style={{ display:'flex', justifyContent:'space-between', alignItems:'baseline', marginBottom:3 }}>
                    <div style={{ ...S.label, fontSize:10, color:l.color }}>{l.label}</div>
                    <div style={{ fontFamily:'IBM Plex Mono', fontSize:10, color:DC.muted }}>{l.temp}</div>
                  </div>
                  <div style={{ ...S.body, fontSize:13, color:DC.muted, marginBottom:5, lineHeight:1.45 }}>{l.sub}</div>
                  <div style={{ fontFamily:'IBM Plex Mono', fontSize:11, color:DC.text, lineHeight:1.4 }}>
                    <span style={{ color:DC.green, fontWeight:600 }}>→ Sycamore: </span>{l.relevance}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Bottom callout */}
        <div style={{ ...S.card, borderColor:DC.amber, background:'oklch(0.96 0.01 72)', padding:'14px 20px', display:'grid', gridTemplateColumns:'1fr 1px 1fr 1px 1fr', gap:0 }}>
          {[
            { val:'1,371 °C', label:'Front face peak temp', c:DC.amber },
            { val:'|', label:'', c:DC.border },
            { val:'1,342 °C', label:'Temperature drop across 11.4 cm foam', c:DC.green },
            { val:'|', label:'', c:DC.border },
            { val:'475×', label:'Solar intensity vs Earth orbit', c:DC.muted },
          ].map((item, i) => (
            <div key={i} style={{ textAlign:'center', padding:'0 16px' }}>
              {item.val === '|'
                ? <div style={{ width:1, height:'100%', background:DC.border, margin:'0 auto' }}></div>
                : <>
                    <div style={{ fontFamily:'Cormorant Garamond', fontSize:28, fontWeight:600, color:item.c, lineHeight:1 }}>{item.val}</div>
                    <div style={{ ...S.label, fontSize:10, marginTop:4, color:DC.muted }}>{item.label}</div>
                  </>
              }
            </div>
          ))}
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 12 — Regenerative Induction ────────────────────────────────────────
function Slide12Induction() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 08 · Regenerative Induction</div>
          <h2 style={S.h2}>Spin-to-Electric<br /><span style={S.accent}>Conversion</span></h2>
          <GreenLine />
          <div style={{ ...S.body, color:DC.muted, marginBottom:28, fontSize:17 }}>
            Induction rails at the wing-core interface convert the continuous autorotation spin
            kinetic energy directly into electrical energy — with zero friction contact, no
            mechanical wear, and no seal penetration.
          </div>
          <div style={{ display:'flex', flexDirection:'column', gap:14 }}>
            {[
              { t:'Induction rail geometry', d:'Coil array at wing/bearing interface — optimized for autorotation RPM range' },
              { t:'Rectifier + supercapacitor', d:'AC → DC conversion; supercapacitor buffers burst output for sensor spikes' },
              { t:'No-contact design', d:'Power transfer across ferrofluid bearing gap — maintains zero-penetration chassis' },
              { t:'Synergy with pyroelectric', d:'Both harvest systems active simultaneously during autorotation descent' },
            ].map(row => (
              <div key={row.t} style={{ display:'flex', gap:16, alignItems:'flex-start' }}>
                <div style={{ width:6, height:6, borderRadius:'50%', background:DC.green, marginTop:6, flexShrink:0 }} />
                <div>
                  <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text }}>{row.t}</div>
                  <div style={{ ...S.bodyMd, fontSize:14 }}>{row.d}</div>
                </div>
              </div>
            ))}
          </div>
          <div style={{ ...S.card, marginTop:28, borderColor:DC.green, borderLeftWidth:4 }}>
            <div style={{ ...S.label, color:DC.green, marginBottom:8 }}>THE OPEN QUESTION</div>
            <div style={{ ...S.bodyMd, fontSize:15 }}>
              How much electrical energy can be recovered from autorotation spin via induction rails
              at the wing-core interface? — to be validated in Phase 4 bench testing.
            </div>
          </div>
        </div>
        {/* Induction diagram */}
        <div style={{ flex:'0 0 340px' }}>
          <svg width="320" height="360" viewBox="0 0 320 360">
            {/* Spinning wing ring */}
            <circle cx="160" cy="160" r="140" fill="none" stroke={DC.greenDim} strokeWidth="18" opacity="0.4" />
            <circle cx="160" cy="160" r="140" fill="none" stroke={DC.green} strokeWidth="1.5" strokeDasharray="10 10" opacity="0.6" />
            <text x="288" y="80" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">wing rotation</text>
            {/* Induction coils */}
            {[0,60,120,180,240,300].map(deg => {
              const rad = deg * Math.PI / 180;
              const x = 160 + 128 * Math.cos(rad);
              const y = 160 + 128 * Math.sin(rad);
              return <circle key={deg} cx={x} cy={y} r="8" fill={DC.greenDim} stroke={DC.green} strokeWidth="1.2" />;
            })}
            <text x="160" y="185" textAnchor="middle" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">induction rail</text>
            {/* Bearing gap */}
            <circle cx="160" cy="160" r="52" fill={DC.surface} stroke={DC.slate} strokeWidth="2.5" strokeDasharray="7 4" />
            <text x="160" y="115" textAnchor="middle" fill={DC.slate} fontSize="9" fontFamily="IBM Plex Mono">ferrofluid gap</text>
            {/* Core */}
            <circle cx="160" cy="160" r="36" fill={DC.card} stroke={DC.amber} strokeWidth="1.5" />
            <text x="160" y="155" textAnchor="middle" fill={DC.amber} fontSize="10" fontFamily="IBM Plex Mono">CORE</text>
            <text x="160" y="170" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">stable</text>
            {/* Power arrow */}
            <path d="M160,196 L160,230" stroke={DC.green} strokeWidth="2" markerEnd="url(#dtv-arr)" />
            <rect x="110" y="238" width="100" height="28" rx="4" fill={DC.card} stroke={DC.green} strokeWidth="1" />
            <text x="160" y="257" textAnchor="middle" fill={DC.green} fontSize="10" fontFamily="IBM Plex Mono">power out →</text>
          </svg>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 13 — Laser Power Beaming ───────────────────────────────────────────
function Slide13Laser() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 09 · Laser Power Beaming</div>
          <h2 style={S.h2}>Directed-Energy<br /><span style={{ color:DC.slate }}>Recharge Loop</span></h2>
          <div style={{ width:56, height:2, background:DC.slate, marginBottom:28 }} />
          <div style={{ ...S.body, color:DC.muted, marginBottom:28, fontSize:17 }}>
            Laser power beaming from a mothership UAV or ground station provides unlimited
            recharge capability for extended operations — creating a theoretically infinite power loop.
          </div>
          <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:20, marginBottom:24 }}>
            {[
              { t:'Receiver location', v:'Topside dorsal surface of core', c:DC.slate },
              { t:'Source', v:'Mothership UAV or ground station', c:DC.slate },
              { t:'Mode', v:'Active flight altitude — away from smoke', c:DC.green },
              { t:'Role', v:'Primary recharge at altitude (>200m AGL)', c:DC.amber },
            ].map(r => (
              <div key={r.t} style={{ ...S.card, padding:'16px 18px' }}>
                <div style={{ ...S.label, color:r.c, marginBottom:6 }}>{r.t}</div>
                <div style={{ ...S.body, fontSize:14, color:DC.text }}>{r.v}</div>
              </div>
            ))}
          </div>
          <div style={{ ...S.card, borderColor:DC.slate, borderLeftWidth:4 }}>
            <div style={{ ...S.label, color:DC.slate, marginBottom:8 }}>OPERATIONAL DOCTRINE</div>
            <div style={{ ...S.bodyMd, fontSize:15 }}>
              Laser recharging is the primary top-up mechanism at altitude (&gt;200m AGL) where
              pyroelectric harvest efficiency decreases. Pyroelectric + induction harvesting
              is optimized for low-altitude fire-front passes. The three systems operate complementarily
              across the full altitude range.
            </div>
          </div>
        </div>
        {/* Laser diagram */}
        <div style={{ flex:'0 0 340px' }}>
          <svg width="300" height="380" viewBox="0 0 300 380">
            {/* Mothership */}
            <rect x="90" y="20" width="120" height="36" rx="6" fill={DC.slateDim} stroke={DC.slate} strokeWidth="1.8" />
            <text x="150" y="44" textAnchor="middle" fill={DC.slate} fontSize="11" fontFamily="IBM Plex Mono">MOTHERSHIP</text>
            {/* Laser beam */}
            <line x1="150" y1="56" x2="150" y2="175" stroke={DC.slate} strokeWidth="3" opacity="0.5" strokeDasharray="6 4" />
            <polygon points="140,170 160,170 150,185" fill={DC.slate} opacity="0.7" />
            {/* Drone */}
            <circle cx="150" cy="215" r="40" fill={DC.card} stroke={DC.green} strokeWidth="1.8" />
            <circle cx="150" cy="215" r="18" fill={DC.surface} stroke={DC.slate} strokeWidth="1.2" />
            <circle cx="150" cy="215" r="8" fill={DC.slate} opacity="0.7" />
            <text x="150" y="270" textAnchor="middle" fill={DC.green} fontSize="10" fontFamily="IBM Plex Mono">SYCAMORE UAV</text>
            <text x="150" y="283" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">laser receiver topside</text>
            {/* Fire below */}
            <path d="M20,340 C60,310 100,345 140,315 C165,300 190,340 220,320 C245,305 270,338 280,330 L280,370 L20,370Z"
              fill={DC.amberDim} opacity="0.5" />
            <text x="150" y="358" textAnchor="middle" fill={DC.amber} fontSize="10" fontFamily="IBM Plex Mono">wildfire front</text>
            {/* Altitude labels */}
            <text x="14" y="220" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.6">&gt;200m</text>
            <line x1="10" y1="60" x2="10" y2="330" stroke={DC.border} strokeWidth="1" />
            <text x="14" y="60" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.6">high</text>
            <text x="14" y="330" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.6">low</text>
          </svg>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 14 — Power Budget ───────────────────────────────────────────────────
function Slide14PowerBudget() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 10 · Energy Budget</div>
        <h2 style={S.h2}>Power Budget Analysis</h2>
        <AmberLine />
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:48, alignItems:'start' }}>
          <div>
            <div style={{ ...S.card, marginBottom:20 }}>
              <div style={{ ...S.label, color:DC.amber, marginBottom:12 }}>HARVEST ESTIMATES (DESIGN TARGETS)</div>
              <div style={{ display:'flex', flexDirection:'column', gap:10 }}>
                {[
                  { src:'PMN-PT array (12 cells)', val:'50–120 mW', c:DC.amber },
                  { src:'PVDF-TrFE wing skin', val:'10–30 mW', c:DC.green },
                  { src:'Combined pyroelectric', val:'60–150 mW', c:DC.amber },
                  { src:'+ Regenerative induction', val:'TBD (Phase 4)', c:DC.muted },
                ].map(r => (
                  <div key={r.src} style={{ display:'flex', justifyContent:'space-between', alignItems:'center', gap:12 }}>
                    <div style={{ ...S.bodyMd, fontSize:14 }}>{r.src}</div>
                    <div style={{ fontFamily:'IBM Plex Mono', fontSize:14, color:r.c, fontWeight:600, flexShrink:0 }}>{r.val}</div>
                  </div>
                ))}
              </div>
            </div>
            <div style={{ ...S.card, marginBottom:20 }}>
              <div style={{ ...S.label, marginBottom:10 }}>HARVEST PARAMETERS (PMN-PT)</div>
              <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:8 }}>
                {[
                  ['Cell area','5 × 10 cm'],['Cell count','12'],
                  ['dT/dt','~100 K/s'],['ΔT/cycle','~80 K'],
                  ['Cycle freq.','~2 Hz',''],['Coeff.','~1200 μC/m²·K'],
                ].map(([k,v]) => (
                  <div key={k} style={{ display:'flex', flexDirection:'column' }}>
                    <div style={{ ...S.label, fontSize:10 }}>{k}</div>
                    <div style={{ fontFamily:'IBM Plex Mono', fontSize:13, color:DC.amber }}>{v}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
          <div>
            <PowerBudgetChart width={500} height={240} />
            <div style={{ ...S.cardGreen, marginTop:20, borderColor:DC.green }}>
              <div style={{ ...S.label, color:DC.green, marginBottom:8 }}>⚡ KEY INSIGHT</div>
              <div style={{ ...S.body, fontSize:16, color:DC.muted }}>
                Pyroelectric skin alone can sustain{' '}
                <strong style={{ color:DC.text }}>core sensing (thermal IR + IMU) indefinitely</strong>{' '}
                during passive autorotation. Combined with regenerative induction, the platform
                approaches <strong style={{ color:DC.green }}>sensor-level energy neutrality.</strong>
              </div>
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 15 — Hardened Core ──────────────────────────────────────────────────
function Slide15Hardening() {
  const features = [
    { t:'Zero-penetration chassis', d:'No physical ports (USB, power, data) — eliminates all ash/smoke ingress pathways', c:DC.slate },
    { t:'Induction power & data', d:'High-speed inductive coupling for charging and data offload across sealed boundary', c:DC.green },
    { t:'Vacuum-sealed encasement', d:'High-temperature composite or vacuum seal — rated for convective temps 300–800°C at altitude', c:DC.amber },
    { t:'Piezoelectric solid-state cooling', d:'No moving fans — thermal management via piezoelectric cooling elements only', c:DC.slate },
    { t:'Induction-sealed core target', d:'Electronics maintained below operating thresholds during sustained convection-column exposure', c:DC.green },
  ];
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 11 · Core Hardening</div>
          <h2 style={S.h2}>The Indestructible<br /><span style={{ color:DC.slate }}>Core</span></h2>
          <div style={{ width:56, height:2, background:DC.slate, marginBottom:28 }} />
          <div style={{ ...S.body, color:DC.muted, marginBottom:28, fontSize:17 }}>
            The sensor and compute payload must survive direct exposure to wildfire convection columns
            — temperatures of 300–800°C at 50–150m AGL — with zero smoke or ash ingress.
          </div>
          <div style={{ display:'flex', flexDirection:'column', gap:12 }}>
            {features.map(f => (
              <div key={f.t} style={{ ...S.card, display:'flex', gap:14, alignItems:'flex-start', padding:'16px 20px' }}>
                <div style={{ width:3, background:f.c, alignSelf:'stretch', borderRadius:2, flexShrink:0 }} />
                <div>
                  <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text, marginBottom:3 }}>{f.t}</div>
                  <div style={{ ...S.bodyMd, fontSize:13 }}>{f.d}<Cite t={f.d} /></div>
                </div>
              </div>
            ))}
          </div>
        </div>
        {/* Hardening diagram */}
        <div style={{ flex:'0 0 300px' }}>
          <svg width="280" height="360" viewBox="0 0 280 360">
            <text x="140" y="18" textAnchor="middle" fill={DC.muted} fontSize="10" fontFamily="IBM Plex Mono">CORE HARDENING LAYERS</text>
            {/* Outer shield */}
            <circle cx="140" cy="195" r="120" fill="none" stroke={DC.slate} strokeWidth="8" opacity="0.25" />
            <circle cx="140" cy="195" r="120" fill="none" stroke={DC.slate} strokeWidth="1.5" opacity="0.6" />
            <text x="250" y="100" fill={DC.slate} fontSize="9" fontFamily="IBM Plex Mono">CMC shield</text>
            {/* Vacuum seal */}
            <circle cx="140" cy="195" r="94" fill={DC.surface} stroke={DC.amber} strokeWidth="1.5" opacity="0.8" />
            <text x="248" y="135" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono">vacuum seal</text>
            {/* Piezo cooling */}
            {[0, 90, 180, 270].map(deg => {
              const r = deg * Math.PI / 180;
              const x = 140 + 76 * Math.cos(r);
              const y = 195 + 76 * Math.sin(r);
              return <rect key={deg} x={x-6} y={y-4} width={12} height={8} rx="2" fill={DC.greenDim} stroke={DC.green} strokeWidth="1" opacity="0.8" />;
            })}
            <text x="248" y="170" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">piezo cooling</text>
            {/* Inner core */}
            <circle cx="140" cy="195" r="52" fill={DC.card} stroke={DC.green} strokeWidth="2" />
            <text x="140" y="188" textAnchor="middle" fill={DC.green} fontSize="12" fontFamily="IBM Plex Mono" fontWeight="600">CORE</text>
            <text x="140" y="203" textAnchor="middle" fill={DC.muted} fontSize="10" fontFamily="IBM Plex Mono">sensors+compute</text>
            {/* Induction data port indicator */}
            <line x1="230" y1="195" x2="193" y2="195" stroke={DC.green} strokeWidth="2" strokeDasharray="4 3" />
            <text x="248" y="199" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">induction</text>
            <text x="248" y="210" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">data/power</text>
            {/* No-ports indicator */}
            <circle cx="140" cy="315" r="12" fill="none" stroke={DC.amber} strokeWidth="2" opacity="0.7" />
            <line x1="132" y1="307" x2="148" y2="323" stroke={DC.amber} strokeWidth="2" opacity="0.7" />
            <text x="162" y="320" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono">no physical ports</text>
          </svg>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 16 — Sensor Suite & Swarm ──────────────────────────────────────────
function Slide16Swarm() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 12 · Sensor Suite & Swarm</div>
          <h2 style={S.h2}>Sensor Intelligence<br /><span style={S.accent}>&amp; Swarm Coordination</span></h2>
          <GreenLine />
          <div style={{ display:'flex', flexDirection:'column', gap:14, marginBottom:24 }}>
            {[
              { t:'Edge processing node', d:'Local thermal imagery inference for spot-fire detection and rate-of-spread calculation', c:DC.green },
              { t:'Thermal IR camera', d:'Passive IR sensor suite — ~50 mW draw — fully sustained by pyroelectric harvest', c:DC.amber },
              { t:'IMU + orientation', d:'~20 mW — 100% pyroelectric coverage; maintains pointing accuracy through spin', c:DC.slate },
              { t:'Mesh radio', d:'Burst-mode TX — ~150 mW avg — 40–100% pyroelectric coverage with induction supplement', c:DC.green },
            ].map(f => (
              <div key={f.t} style={{ ...S.card, display:'flex', gap:14, alignItems:'flex-start', padding:'16px 20px' }}>
                <div style={{ width:3, background:f.c, alignSelf:'stretch', borderRadius:2, flexShrink:0 }} />
                <div>
                  <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text, marginBottom:3 }}>{f.t}</div>
                  <div style={{ ...S.bodyMd, fontSize:13 }}>{f.d}<Cite t={f.d} /></div>
                </div>
              </div>
            ))}
          </div>
          <div style={{ ...S.cardGreen, borderColor:DC.green }}>
            <div style={{ ...S.label, color:DC.green, marginBottom:8 }}>THE OPEN SWARM QUESTION</div>
            <div style={{ ...S.bodyMd, fontSize:15 }}>
              Can a mesh-networked "Wing" of monopteron drones provide real-time, multi-angle
              fire-front intelligence with acceptable latency for rate-of-spread prediction?<Cite n="9, 10, 12" />
            </div>
          </div>
        </div>
        <div style={{ flex:'0 0 400px' }}>
          <SwarmDiagram width={400} height={280} />
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 17 — Research Phases ────────────────────────────────────────────────
function Slide17Phases() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 13 · Path to Reality</div>
        <h2 style={S.h2}>Six-Phase Path to Flight</h2>
        <GreenLine />
        <div style={{ marginBottom:24 }}>
          <TimelineDiagram width={1040} height={290} />
        </div>
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr 1fr', gap:16 }}>
          {[
            { ph:'Ph.1–2', label:'Foundation', desc:'CFD aerodynamics + ferrofluid bearing system', color:DC.green },
            { ph:'Ph.3–4', label:'Energy Systems', desc:'Pyroelectric skin + regenerative induction bench testing', color:DC.amber },
            { ph:'Ph.5–6', label:'Integration', desc:'Core hardening validation + swarm field testing', color:DC.slate },
          ].map(p => (
            <div key={p.ph} style={{ ...S.card, borderColor:p.color, borderTopWidth:3, padding:'16px 18px' }}>
              <div style={{ fontFamily:'IBM Plex Mono', fontSize:11, color:p.color, marginBottom:6 }}>{p.ph} · {p.label}</div>
              <div style={{ ...S.bodyMd, fontSize:14 }}>{p.desc}<Cite t={p.desc} /></div>
            </div>
          ))}
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 18 — Validation Plan ────────────────────────────────────────────────
function Slide18Validation() {
  const items = [
    { step:'Bench Test', detail:'Fabricate 4-cell PMN-PT coupon on CMC substrate; measure charge output under propane-torch oscillation rig', phase:'Ph.3', c:DC.amber },
    { step:'CFD + Thermal Model', detail:'Integrate pyroelectric film thermal response into autorotation CFD — predict dT/dt profiles at 50–150m AGL', phase:'Ph.1–3', c:DC.green },
    { step:'Material Qualification', detail:'Accelerated aging: PVDF-TrFE films under 1000+ thermal cycles (30–130°C) — validate polarization stability', phase:'Ph.3', c:DC.amber },
    { step:'Power Conditioning Circuit', detail:'Rectifier + supercapacitor buffer design; size for pyroelectric output impedance', phase:'Ph.4', c:DC.green },
    { step:'Flight Test', detail:'Integrate pyroelectric skin into autorotation test article; controlled burn overflight at prescribed fire training exercise', phase:'Ph.6', c:DC.slate },
  ];
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 14 · Validation & Proof Plan</div>
        <h2 style={S.h2}>What Counts as Proof</h2>
        <GreenLine />
        <div style={{ display:'flex', flexDirection:'column', gap:14, marginBottom:28 }}>
          {items.map(item => (
            <div key={item.step} style={{ ...S.card, display:'grid', gridTemplateColumns:'200px 1fr 80px', gap:20, alignItems:'center', padding:'16px 20px' }}>
              <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text }}>{item.step}</div>
              <div style={{ ...S.bodyMd, fontSize:14 }}>{item.detail}</div>
              <div style={{ ...S.chip, background:`${item.c}18`, border:`1px solid ${item.c}`, color:item.c, textAlign:'center' }}>{item.phase}</div>
            </div>
          ))}
        </div>
        <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:16 }}>
          {[
            'CFD simulation results with validated turbulence models',
            'Bench-test data: pyroelectric charge output, induction rail efficiency',
            'Controlled burn field validation metrics',
            'Repeatable datasets and documented test protocols',
          ].map(t => (
            <div key={t} style={{ display:'flex', gap:10, alignItems:'flex-start' }}>
              <div style={{ width:6, height:6, borderRadius:'50%', background:DC.green, marginTop:6, flexShrink:0 }} />
              <div style={{ ...S.bodyMd, fontSize:14 }}>{t}<Cite t={t} /></div>
            </div>
          ))}
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 19 — Risks & Mitigations ───────────────────────────────────────────
function Slide19Risks() {
  const risks = [
    { risk:'Pyroelectric film depolarization from thermal overshoot', sev:'High', sev_c:DC.amber, mit:'CMC outer shield attenuates to ~120°C at film layer; embedded thermocouples trigger altitude-gain maneuver' },
    { risk:'Ash/soot fouling of underside surface reducing thermal coupling', sev:'Medium', sev_c:DC.muted, mit:'Hydrophobic nano-coating on CMC surface; centrifugal self-cleaning during autorotation spin' },
    { risk:'Low ΔT yield at higher altitudes (>200m AGL)', sev:'Medium', sev_c:DC.muted, mit:'Pyro harvest is supplemental at altitude; laser power beaming serves as primary recharge above 200m' },
    { risk:'PMN-PT mechanical fatigue from vibration/spin loads', sev:'Medium', sev_c:DC.muted, mit:'Elastomeric mounting isolators; confine PMN-PT cells to low-vibration wing-root zone' },
    { risk:'Ferrofluid bearing degradation under sustained thermal cycling', sev:'High', sev_c:DC.amber, mit:'Target: ≥500 cycles (30–200°C); validated in Phase 2 simulated-wildfire bench testing' },
  ];
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 15 · Risk Assessment</div>
        <h2 style={S.h2}>Technical Risks<br />&amp; Mitigations</h2>
        <AmberLine />
        <div style={{ display:'flex', flexDirection:'column', gap:12 }}>
          {risks.map(r => (
            <div key={r.risk} style={{ ...S.card, display:'grid', gridTemplateColumns:'80px 1fr 1fr', gap:20, alignItems:'start', padding:'16px 20px' }}>
              <div style={{ ...S.chip, background:`${r.sev_c}18`, border:`1px solid ${r.sev_c}`, color:r.sev_c, textAlign:'center', padding:'4px 8px' }}>{r.sev}</div>
              <div style={{ ...S.body, fontSize:14, color:DC.text }}>{r.risk}</div>
              <div style={{ ...S.bodyMd, fontSize:13 }}>{r.mit}</div>
            </div>
          ))}
        </div>
        <div style={{ ...S.label, marginTop:20, color:DC.muted, opacity:0.6 }}>
          ⚠ All design targets are UNVERIFIED until validated by bench test or simulation — see evidence hygiene note in primary document.
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 20 — Funding & Next Steps ──────────────────────────────────────────
function Slide20NextSteps() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', gap:72, alignItems:'center' }}>
        <div style={{ flex:1 }}>
          <div style={S.tag}>Section 16 · Realizing the Vision</div>
          <h2 style={S.h2}>From Vision<br /><span style={S.accent}>to Flight</span></h2>
          <GreenLine />
          <div style={{ display:'flex', flexDirection:'column', gap:12 }}>
            {[
              { label:'Prove the Core Physics', desc:'Bench-validate pyroelectric harvest + regenerative induction — the two claims the whole vision rests on', status:'First', c:DC.amber },
              { label:'Build the Coalition', desc:'Partner with fire agencies, UAV labs, and materials groups who share the persistent-monitoring ambition', status:'Early', c:DC.slate },
              { label:'Secure Backing', desc:'Align the vision to mission-driven funders in wildfire resilience, energy harvesting, and autonomous sensing', status:'Early', c:DC.green },
              { label:'Fly a Demonstrator', desc:'A single autorotating monopteron proving morphing flight + on-skin energy capture over a controlled burn', status:'Milestone', c:DC.muted },
              { label:'Scale to a Swarm', desc:'Mesh-networked “Wing” delivering real-time, multi-angle fire intelligence as a persistent aerial layer', status:'Horizon', c:DC.amber },
              { label:'Operational Deployment', desc:'A standing wildfire-watch capability that recharges from the very heat it monitors', status:'Vision', c:DC.green },
            ].map(item => (
              <div key={item.label} style={{ display:'flex', gap:16, alignItems:'flex-start' }}>
                <div style={{ ...S.chip, background:`${item.c}18`, border:`1px solid ${item.c}`, color:item.c, flexShrink:0, marginTop:2, minWidth:70, textAlign:'center', padding:'4px 8px', fontSize:10 }}>{item.status}</div>
                <div>
                  <div style={{ ...S.body, fontSize:15, fontWeight:700, color:DC.text }}>{item.label}</div>
                  <div style={{ ...S.bodyMd, fontSize:13 }}>{item.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div style={{ flex:'0 0 340px', display:'flex', flexDirection:'column', gap:20 }}>
          <div style={{ ...S.card, borderColor:DC.green, borderLeftWidth:4 }}>
            <div style={{ ...S.label, color:DC.green, marginBottom:10 }}>NEAR-TERM PROOF POINTS</div>
            <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
              {[
                'Refine ferrofluid lube control for central spindle',
                'Optimize induction rail efficiency for regenerative spin mode',
                'Run CFD models for wing-to-nose-prop weight ratio optimization',
                'Bench-test a first pyroelectric harvest coupon',
              ].map(t => (
                <div key={t} style={{ ...S.bodyMd, fontSize:14, display:'flex', gap:10 }}>
                  <span style={{ color:DC.green, flexShrink:0 }}>→</span><span>{t}</span><Cite t={t} />
                </div>
              ))}
            </div>
          </div>
          <div style={{ ...S.card, textAlign:'center', padding:'28px 24px' }}>
            <div style={{ fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:42, fontWeight:600, color:DC.green, lineHeight:1, marginBottom:12 }}>🍁</div>
            <div style={{ fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:22, color:DC.text, marginBottom:8 }}>Project Sycamore</div>
            <div style={{ ...S.label, color:DC.muted, lineHeight:1.5 }}>
              Vision Brief · Draft v0.1<br />
              June 2026 · Eastern Kentucky University
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 21 — Dual Biomimetic Inspiration ───────────────────────────────────
function Slide21DualBio() {
  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', justifyContent:'center' }}>
        <div style={S.tag}>Section 02b · Dual Biomimetic Inspiration</div>
        <h2 style={S.h2}>Two Species.<br /><span style={S.accent}>One Design.</span></h2>
        <GreenLine />
        <div style={{ display:'grid', gridTemplateColumns:'1fr 48px 1fr', gap:0, alignItems:'start', marginBottom:32 }}>

          {/* Sycamore column */}
          <div>
            <div style={{ ...S.card, borderColor:DC.green, borderTopWidth:3, marginBottom:16, padding:'28px 28px' }}>
              <div style={{ display:'flex', gap:24, alignItems:'flex-start', marginBottom:20 }}>
                {/* Sycamore SVG */}
                <svg width="100" height="120" viewBox="0 0 100 120">
                  <path d="M50,90 C56,60 74,40 86,28 C92,22 94,30 88,36 C80,44 68,56 62,90Z"
                    fill={DC.greenDim} stroke={DC.green} strokeWidth="1.5" />
                  <circle cx="50" cy="96" r="10" fill={DC.surface} stroke={DC.green} strokeWidth="1.5" />
                  <circle cx="50" cy="96" r="5" fill={DC.green} opacity="0.5" />
                  {/* Rotation arc */}
                  <path d="M30,70 A32 32 0 0 1 72,50" fill="none" stroke={DC.green} strokeWidth="1" strokeDasharray="3 2" markerEnd="url(#dtv-arr)" opacity="0.5" />
                  <text x="50" y="118" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">autorotation</text>
                </svg>
                <div>
                  <div style={{ fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:28, fontWeight:600, color:DC.green, marginBottom:6 }}>Acer pseudoplatanus</div>
                  <div style={{ ...S.label, color:DC.muted, marginBottom:12 }}>SYCAMORE SEED (SAMARA)</div>
                  <div style={{ ...S.body, fontSize:16, color:DC.muted }}>
                    Single asymmetric wing autorotates during descent —
                    stable, unpowered, energy-efficient fall.
                    <strong style={{ color:DC.text }}> Defines the passive harvest state.</strong>
                  </div>
                </div>
              </div>
              <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
                {[
                  { k:'Contribution', v:'Passive descent + autorotation geometry', c:DC.green },
                  { k:'Applied to', v:'Wing planform, harvest-mode flight dynamics', c:DC.green },
                  { k:'Key insight', v:'Failure = function', c:DC.green },
                ].map(r => (
                  <div key={r.k} style={{ display:'flex', gap:12 }}>
                    <div style={{ ...S.label, color:r.c, width:110, flexShrink:0 }}>{r.k}</div>
                    <div style={{ ...S.bodyMd, fontSize:14 }}>{r.v}<Cite t={r.v} /></div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Divider */}
          <div style={{ display:'flex', alignItems:'center', justifyContent:'center', paddingTop:80 }}>
            <div style={{ color:DC.muted, fontSize:22, fontFamily:'Cormorant Garamond, Georgia, serif', opacity:0.4 }}>+</div>
          </div>

          {/* Cicada column */}
          <div>
            <div style={{ ...S.card, borderColor:DC.amber, borderTopWidth:3, marginBottom:16, padding:'28px 28px' }}>
              <div style={{ display:'flex', gap:24, alignItems:'flex-start', marginBottom:20 }}>
                {/* Cicada wing fold SVG */}
                <svg width="100" height="120" viewBox="0 0 100 120">
                  {/* Body */}
                  <ellipse cx="50" cy="65" rx="10" ry="28" fill={DC.surface} stroke={DC.amber} strokeWidth="1.5" />
                  {/* Wings extended */}
                  <path d="M50,42 C44,30 22,28 14,38 C10,44 14,54 22,56 C32,58 44,54 50,50Z"
                    fill={DC.amberDim} stroke={DC.amber} strokeWidth="1.2" opacity="0.7" />
                  <path d="M50,42 C56,30 78,28 86,38 C90,44 86,54 78,56 C68,58 56,54 50,50Z"
                    fill={DC.amberDim} stroke={DC.amber} strokeWidth="1.2" opacity="0.7" />
                  {/* Fold crease lines on wings */}
                  <line x1="50" y1="42" x2="28" y2="50" stroke={DC.amber} strokeWidth="1" strokeDasharray="3 2" opacity="0.8" />
                  <line x1="50" y1="42" x2="72" y2="50" stroke={DC.amber} strokeWidth="1" strokeDasharray="3 2" opacity="0.8" />
                  <line x1="22" y1="42" x2="32" y2="52" stroke={DC.amber} strokeWidth="0.8" strokeDasharray="2 2" opacity="0.5" />
                  <line x1="78" y1="42" x2="68" y2="52" stroke={DC.amber} strokeWidth="0.8" strokeDasharray="2 2" opacity="0.5" />
                  {/* Fold arrow */}
                  <path d="M14,62 C10,72 14,80 22,82" fill="none" stroke={DC.amber} strokeWidth="1.2" strokeDasharray="3 2" markerEnd="url(#dtv-arr-amber)" opacity="0.6" />
                  <text x="50" y="118" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">fold crease</text>
                </svg>
                <div>
                  <div style={{ fontFamily:'Cormorant Garamond, Georgia, serif', fontSize:28, fontWeight:600, color:DC.amber, marginBottom:6 }}>Cicadoidea</div>
                  <div style={{ ...S.label, color:DC.muted, marginBottom:12 }}>CICADA WING FOLD</div>
                  <div style={{ ...S.body, fontSize:16, color:DC.muted }}>
                    Wings collapse flat over the body along specific vein crease lines —
                    rapid, reversible, structurally guided.
                    <strong style={{ color:DC.text }}> Defines the morphing mechanism.</strong>
                  </div>
                </div>
              </div>
              <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
                {[
                  { k:'Contribution', v:'Wing fold crease pattern + collapse mechanics', c:DC.amber },
                  { k:'Applied to', v:'Fixed-wing → samara transition fold lines', c:DC.amber },
                  { k:'Key insight', v:'Vein network guides fold geometry', c:DC.amber },
                ].map(r => (
                  <div key={r.k} style={{ display:'flex', gap:12 }}>
                    <div style={{ ...S.label, color:r.c, width:110, flexShrink:0 }}>{r.k}</div>
                    <div style={{ ...S.bodyMd, fontSize:14 }}>{r.v}<Cite t={r.v} /></div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Combined insight bar */}
        <div style={{ ...S.cardGreen, display:'flex', alignItems:'center', gap:24 }}>
          <div style={{ color:DC.green, fontSize:28, fontFamily:'Cormorant Garamond, Georgia, serif', flexShrink:0 }}>→</div>
          <div>
            <div style={{ ...S.label, color:DC.green, marginBottom:6 }}>COMBINED DESIGN PRINCIPLE</div>
            <div style={{ ...S.body, fontSize:17, color:DC.muted }}>
              <strong style={{ color:DC.text }}>Cicada fold mechanics</strong> guide how the fixed wings crease and collapse into the
              <strong style={{ color:DC.text }}> sycamore samara planform</strong> — combining insect origami precision
              with seed aerodynamics in a single morphing airframe.
            </div>
          </div>
        </div>
      </div>
    </SlideWrapper>
  );
}

// ── SLIDE 23 — References ────────────────────────────────────────────────────
function Slide23References() {
  const groups = [
    {
      title: 'Samara autorotation & morphing flight',
      refs: [
        ['1', 'Lentink et al. (2009). Leading-Edge Vortices Elevate Lift of Autorotating Plant Seeds. Science.', 'doi.org/10.1126/science.1174196'],
        ['2', 'Lee et al. (2014). Mechanism of autorotation flight of maple samaras (Acer palmatum). Experiments in Fluids.', 'doi.org/10.1007/s00348-014-1718-4'],
        ['3', 'Jung & Rezgui (2023). Sectional Leading Edge Vortex Lift and Drag Coefficients of Autorotating Samaras. Aerospace (MDPI).', 'doi.org/10.3390/aerospace10050414'],
        ['4', 'Win et al. (2021). Design and control of the first foldable single-actuator rotary wing micro aerial vehicle. Bioinspiration & Biomimetics (IOP).', 'doi.org/10.1088/1748-3190/ac253a'],
        ['5', 'Win et al. (2022). An Agile Samara-Inspired Single-Actuator Aerial Robot Capable of Autorotation and Diving. IEEE Transactions on Robotics.', 'doi.org/10.1109/TRO.2021.3091275'],
        ['6', 'Win et al. (2019). Dynamics and Control of a Collaborative and Separating Descent of Samara Autorotating Wings. IEEE Robotics and Automation Letters.', 'doi.org/10.1109/LRA.2019.2924837'],
        ['7', 'Ulrich et al. (2010). From falling to flying: the path to powered flight of a robotic samara nano air vehicle. Bioinspiration & Biomimetics (IOP).', 'doi.org/10.1088/1748-3182/5/4/045009'],
        ['8', 'Ducard & Allenspach (2021). Review of designs and flight control techniques of hybrid and convertible VTOL UAVs. Aerospace Science and Technology (Elsevier).', 'doi.org/10.1016/j.ast.2021.107035'],
      ],
    },
    {
      title: 'UAV swarm coordination',
      refs: [
        ['9', 'Saffre et al. (2022). Monitoring and Cordoning Wildfires with an Autonomous Swarm of UAVs. Drones (MDPI), 6(10):301.', 'doi.org/10.3390/drones6100301'],
        ['10', 'Julian & Kochenderfer (2019). Distributed Wildfire Surveillance with Autonomous Aircraft Using Deep RL. J. Guidance, Control, and Dynamics (AIAA), 42(8):1768–1778.', 'doi.org/10.2514/1.G004106'],
        ['11', 'Bailon-Ruiz et al. (2022). Real-time wildfire monitoring with a fleet of UAVs. Robotics and Autonomous Systems (Elsevier), 152:104071.', 'doi.org/10.1016/j.robot.2022.104071'],
        ['12', 'Seraj et al. (2022). Multi-UAV Planning for Cooperative Wildfire Coverage and Tracking with QoS Guarantees. Autonomous Agents and Multi-Agent Systems (Springer), 36(2):39.', 'doi.org/10.1007/s10458-022-09566-6'],
        ['13', 'Brambilla et al. (2013). Swarm robotics: a review from the swarm engineering perspective. Swarm Intelligence (Springer), 7(1):1–41.', 'doi.org/10.1007/s11721-012-0075-2'],
        ['14', 'Tang et al. (2023). Swarm intelligence algorithms for multiple UAV collaboration: a comprehensive review. Artificial Intelligence Review (Springer), 56:4295–4327.', 'doi.org/10.1007/s10462-022-10281-7'],
      ],
    },
    {
      title: 'Wildfire detection & monitoring',
      refs: [
        ['15', 'Akhloufi et al. (2021). Unmanned Aerial Vehicles for Wildland Fires: Sensing, Perception, Cooperation and Assistance. Drones (MDPI), 5(1):15.', 'doi.org/10.3390/drones5010015'],
        ['16', "O'Mara et al. (2024). Navigating the evolving landscape of wildfire management: A systematic review of decision support tools. Trees, Forests and People (Elsevier), 16:100575.", 'doi.org/10.1016/j.tfp.2024.100575'],
        ['17', 'Kumar et al. (2024). Wildfire and smoke early detection for drone applications: A light-weight deep learning approach. Engineering Applications of AI (Elsevier), art. 108977.', 'doi.org/10.1016/j.engappai.2024.108977'],
        ['18', 'Shamsoshoara et al. (2021). Aerial Imagery Pile Burn Detection using Deep Learning: the FLAME dataset. Computer Networks (Elsevier), 193:108001.', 'doi.org/10.1016/j.comnet.2021.108001'],
        ['19', 'Hopkins et al. (2024). FLAME 3 Dataset: Unleashing the Power of Radiometric Thermal UAV Imagery for Wildfire Management. arXiv (cs.CV).', 'arXiv:2412.02831'],
      ],
    },
    {
      title: 'Fire science & field operations',
      refs: [
        ['20', 'Andrews et al. (2018). The Rothermel surface fire spread model and associated developments: A comprehensive explanation. Gen. Tech. Rep. RMRS-GTR-371, USDA Forest Service.', 'doi.org/10.2737/RMRS-GTR-371'],
        ['21', 'Lawrence et al. (2023). The impact of UAS aerial ignition on prescribed fire: a case study in multiple ecoregions of Texas and Louisiana. Fire Ecology (Springer), 19:11.', 'doi.org/10.1186/s42408-023-00170-x'],
        ['22', 'Buchmann et al. (2024). Autonomous Drone Integration in Prescribed Fire Operations. NASA Technical Memorandum NASA/TM-20240010585; NASA Technical Reports Server (NTRS).', ''],
      ],
    },
  ];

  return (
    <SlideWrapper>
      <Corner />
      <div style={{ ...S.padded, flex:1, display:'flex', flexDirection:'column', paddingTop:56, paddingBottom:48 }}>
        <div style={S.tag}>Source Library · Verified References</div>
        <h2 style={{ ...S.h2, marginBottom:14 }}>References</h2>
        <div style={{ ...S.bodyMd, fontSize:14, maxWidth:1180, marginBottom:24, lineHeight:1.5 }}>
          Numbered sources back the [n]-marked claims. Energy-harvesting, pyroelectric, materials and
          thermal-protection figures remain unverified design targets — no source in the current library supports them.
        </div>
        <div style={{ columnCount:2, columnGap:56, flex:1 }}>
          {groups.map(g => (
            <div key={g.title} style={{ breakInside:'avoid', marginBottom:18 }}>
              <div style={{ ...S.label, color:DC.green, marginBottom:9, paddingBottom:6, borderBottom:`1px solid ${DC.green}33` }}>
                {g.title.toUpperCase()}
              </div>
              <div style={{ display:'flex', flexDirection:'column', gap:8 }}>
                {g.refs.map(([n, text, url]) => (
                  <div key={n} style={{ display:'grid', gridTemplateColumns:'24px 1fr', gap:8, alignItems:'baseline' }}>
                    <div style={{ fontFamily:'IBM Plex Mono', fontSize:12, fontWeight:600, color:DC.green }}>[{n}]</div>
                    <div style={{ fontSize:12.5, lineHeight:1.4, color:DC.text }}>
                      {text}
                      {url && <span style={{ fontFamily:'IBM Plex Mono', fontSize:11, color:DC.muted, marginLeft:5, wordBreak:'break-all' }}>{url}</span>}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </SlideWrapper>
  );
}


const ALL_SLIDES = [
  { id:'s01', Component: Slide01Title, label:'01 Title' },
  { id:'s02', Component: Slide02Problem, label:'02 The Problem' },
  { id:'s03', Component: Slide03Nature, label:"03 Nature's Solution" },
  { id:'s21', Component: Slide21DualBio, label:'04 Dual Biomimetic Inspiration' },
  { id:'s04', Component: Slide04Overview, label:'05 Platform Overview' },
  { id:'s05', Component: Slide05Airframe, label:'06 Biomimetic Airframe' },
  { id:'s06', Component: Slide06Modes, label:'07 Two Modes' },
  { id:'s07', Component: Slide07Core, label:'08 Decoupled Core' },
  { id:'s08', Component: Slide08Triad, label:'09 Energy Triad' },
  { id:'s09', Component: Slide09PyroTheory, label:'10 Pyroelectric Theory' },
  { id:'s10', Component: Slide10SkinDesign, label:'11 Skin Design' },
  { id:'s11', Component: Slide11Materials, label:'12 Material Trade Study' },
  { id:'s22', Component: Slide22PSP, label:'13 PSP Materials Precedent' },
  { id:'s12', Component: Slide12Induction, label:'14 Regen. Induction' },
  { id:'s13', Component: Slide13Laser, label:'14 Laser Beaming' },
  { id:'s14', Component: Slide14PowerBudget, label:'15 Power Budget' },
  { id:'s15', Component: Slide15Hardening, label:'16 Hardened Core' },
  { id:'s16', Component: Slide16Swarm, label:'17 Sensor & Swarm' },
  { id:'s17', Component: Slide17Phases, label:'18 Path to Flight' },
  { id:'s18', Component: Slide18Validation, label:'19 Validation Plan' },
  { id:'s19', Component: Slide19Risks, label:'20 Risks & Mitigations' },
  { id:'s20', Component: Slide20NextSteps, label:'21 From Vision to Flight' },
  { id:'s23', Component: Slide23References, label:'22 References' },
];

// Flow orderings (by slide id)
const FLOWS = {
  A: ['s01','s02','s03','s21','s04','s05','s06','s07','s08','s09','s10','s11','s22','s12','s13','s14','s15','s16','s17','s18','s19','s20','s23'],
  B: ['s01','s04','s05','s06','s07','s08','s09','s10','s11','s22','s12','s13','s14','s15','s16','s02','s03','s21','s17','s18','s19','s20','s23'],
  C: ['s01','s14','s09','s11','s22','s08','s10','s12','s13','s02','s03','s21','s04','s05','s06','s07','s15','s16','s17','s18','s19','s20','s23'],
};

Object.assign(window, { ALL_SLIDES, FLOWS, SlideWrapper, GreenLine, AmberLine, DC: window.DC || {} });
