// sycamore-diagrams.jsx — SVG diagram components for Project Sycamore

const DC = {
  bg: 'oklch(0.97 0.015 90)',
  surface: 'oklch(0.93 0.02 155)',
  card: 'oklch(0.96 0.012 155)',
  text: 'oklch(0.18 0.08 148)',
  muted: 'oklch(0.46 0.07 152)',
  green: 'oklch(0.38 0.14 145)',
  greenDim: 'oklch(0.78 0.09 145)',
  amber: 'oklch(0.56 0.14 68)',
  amberDim: 'oklch(0.88 0.08 72)',
  slate: 'oklch(0.36 0.09 225)',
  slateDim: 'oklch(0.84 0.06 220)',
  border: 'oklch(0.86 0.025 152)',
};

function DroneTopView({ size = 380 }) {
  return (
    <svg viewBox="0 0 420 420" width={size} height={size} style={{ overflow: 'visible' }}>
      <defs>
        <radialGradient id="dtv-core" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={DC.green} stopOpacity="0.35" />
          <stop offset="100%" stopColor={DC.green} stopOpacity="0" />
        </radialGradient>
        <radialGradient id="dtv-wing" cx="25%" cy="50%" r="75%">
          <stop offset="0%" stopColor={DC.greenDim} stopOpacity="0.9" />
          <stop offset="100%" stopColor={DC.green} stopOpacity="0.15" />
        </radialGradient>
        <filter id="dtv-glow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="4" result="blur" />
          <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
        <marker id="dtv-arr" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
          <path d="M0,0 L0,6 L6,3z" fill={DC.muted} />
        </marker>
        <marker id="dtv-arr-amber" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
          <path d="M0,0 L0,6 L6,3z" fill={DC.amber} />
        </marker>
      </defs>

      {/* Rotation sweep arc */}
      <circle cx="210" cy="215" r="155" fill="none" stroke={DC.green} strokeWidth="0.5" strokeDasharray="5 8" opacity="0.2" />
      <circle cx="210" cy="215" r="115" fill="none" stroke={DC.border} strokeWidth="0.5" opacity="0.4" />

      {/* Rotation direction arrow */}
      <path d="M 340 135 A 148 148 0 0 1 360 215" fill="none" stroke={DC.green} strokeWidth="1.2" strokeDasharray="4 4" markerEnd="url(#dtv-arr)" opacity="0.4" />
      <text x="355" y="125" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.5">autorotation</text>

      {/* Wing body — samara shape */}
      <path
        d="M 222 202 C 268 162, 338 134, 382 144 C 408 151, 410 178, 388 194 C 356 214, 285 220, 222 218 Z"
        fill="url(#dtv-wing)"
        stroke={DC.green}
        strokeWidth="1.5"
        opacity="0.95"
      />

      {/* Wing aerodynamic riblines */}
      {[[248, 198, 252, 214], [278, 180, 282, 214], [312, 162, 316, 210], [346, 148, 350, 202]].map(([x1,y1,x2,y2], i) => (
        <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={DC.green} strokeWidth="0.7" opacity="0.35" />
      ))}

      {/* Pyroelectric coating indicator on underside */}
      <path d="M 225 218 C 278 228, 348 220, 386 200" fill="none" stroke={DC.amber} strokeWidth="2.5" strokeDasharray="6 3" opacity="0.65" />
      <text x="270" y="242" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">pyroelectric skin</text>

      {/* Nose propeller at wing tip */}
      <circle cx="388" cy="162" r="7" fill={DC.amber} opacity="0.85" filter="url(#dtv-glow)" />
      <ellipse cx="388" cy="148" rx="4.5" ry="12" fill={DC.amber} opacity="0.55" transform="rotate(-20,388,148)" />
      <ellipse cx="401" cy="162" rx="4.5" ry="12" fill={DC.amber} opacity="0.55" transform="rotate(70,401,162)" />
      <text x="398" y="142" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">nose prop</text>

      {/* Core glow */}
      <circle cx="210" cy="215" r="50" fill="url(#dtv-core)" />

      {/* Ferrofluid bearing rings */}
      <circle cx="210" cy="215" r="42" fill={DC.surface} stroke={DC.border} strokeWidth="1" />
      <circle cx="210" cy="215" r="38" fill="none" stroke={DC.slate} strokeWidth="2.5" strokeDasharray="8 5" opacity="0.7" />
      <text x="264" y="175" fill={DC.slate} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">ferrofluid</text>
      <text x="264" y="186" fill={DC.slate} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">bearing</text>
      <line x1="260" y1="183" x2="240" y2="200" stroke={DC.slate} strokeWidth="0.8" opacity="0.5" />

      {/* Core body */}
      <circle cx="210" cy="215" r="30" fill={DC.card} stroke={DC.green} strokeWidth="1.5" />
      <circle cx="210" cy="215" r="20" fill={DC.surface} stroke={DC.green} strokeWidth="0.8" opacity="0.6" />
      <circle cx="210" cy="215" r="8" fill={DC.green} opacity="0.75" filter="url(#dtv-glow)" />

      {/* Core label */}
      <text x="210" y="262" textAnchor="middle" fill={DC.text} fontSize="10" fontFamily="IBM Plex Mono">decoupled core</text>
      <line x1="210" y1="246" x2="210" y2="256" stroke={DC.muted} strokeWidth="0.8" />

      {/* Induction rail indicator */}
      <path d="M 180 195 A 30 30 0 0 0 180 235" fill="none" stroke={DC.green} strokeWidth="2" strokeDasharray="4 3" opacity="0.6" />
      <text x="118" y="200" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">induction</text>
      <text x="118" y="211" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">rails</text>
      <line x1="173" y1="208" x2="148" y2="208" stroke={DC.green} strokeWidth="0.8" opacity="0.5" />

      {/* Laser receiver on top */}
      <rect x="198" y="175" width="24" height="8" rx="2" fill={DC.slateDim} stroke={DC.slate} strokeWidth="1" opacity="0.8" />
      <text x="210" y="168" textAnchor="middle" fill={DC.slate} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.7">laser rx</text>
      <line x1="210" y1="170" x2="210" y2="175" stroke={DC.slate} strokeWidth="0.8" opacity="0.5" />
    </svg>
  );
}

function EnergyTriadDiagram({ width = 560, height = 340 }) {
  const nodes = [
    { x: 280, y: 54, label: 'PYROELECTRIC\nSKIN', sub: '60–150 mW', color: DC.amber, arr: 'et-arr-a', lx: 280, ly: 106, ex: 280, ey: 148 },
    { x: 460, y: 240, label: 'REGENERATIVE\nINDUCTION', sub: 'spin kinetic → elec', color: DC.green, arr: 'et-arr', lx: 418, ly: 234, ex: 334, ey: 218 },
    { x: 280, y: 310, label: 'LASER POWER\nBEAMING', sub: 'optical → electric', color: DC.slate, arr: 'et-arr-s', lx: 280, ly: 258, ex: 280, ey: 262 },
    { x: 100, y: 240, label: 'DEPLETED\nURANIUM', sub: '⚠ hypothesis', color: 'oklch(0.45 0.10 30)', arr: 'et-arr-du', lx: 142, ly: 234, ex: 226, ey: 218 },
  ];

  return (
    <svg viewBox="0 0 560 370" width={width} height={height}>
      <defs>
        <marker id="et-arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
          <path d="M0,0 L0,7 L7,3.5z" fill={DC.green} opacity="0.7" />
        </marker>
        <marker id="et-arr-a" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
          <path d="M0,0 L0,7 L7,3.5z" fill={DC.amber} opacity="0.7" />
        </marker>
        <marker id="et-arr-s" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
          <path d="M0,0 L0,7 L7,3.5z" fill={DC.slate} opacity="0.7" />
        </marker>
        <marker id="et-arr-du" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">
          <path d="M0,0 L0,7 L7,3.5z" fill="oklch(0.45 0.10 30)" opacity="0.7" />
        </marker>
      </defs>

      {/* Central payload node */}
      <circle cx="280" cy="200" r="58" fill={DC.surface} stroke={DC.border} strokeWidth="1.5" />
      <circle cx="280" cy="200" r="46" fill="white" stroke={DC.green} strokeWidth="1.2" opacity="0.7" />
      <text x="280" y="194" textAnchor="middle" fill={DC.text} fontSize="12" fontFamily="IBM Plex Mono" fontWeight="600">SENSOR</text>
      <text x="280" y="209" textAnchor="middle" fill={DC.text} fontSize="12" fontFamily="IBM Plex Mono" fontWeight="600">PAYLOAD</text>
      <text x="280" y="225" textAnchor="middle" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">70–150 mW</text>

      {/* Connection lines */}
      <line x1="280" y1="106" x2="280" y2="142" stroke={DC.amber} strokeWidth="1.8" markerEnd="url(#et-arr-a)" />
      <line x1="418" y1="227" x2="334" y2="215" stroke={DC.green} strokeWidth="1.8" markerEnd="url(#et-arr)" />
      <line x1="280" y1="258" x2="280" y2="262" stroke={DC.slate} strokeWidth="1.8" markerEnd="url(#et-arr-s)" />
      <line x1="142" y1="227" x2="226" y2="215" stroke="oklch(0.45 0.10 30)" strokeWidth="1.8" markerEnd="url(#et-arr-du)" strokeDasharray="5 3" />

      {/* Nodes */}
      {nodes.map((n, i) => {
        const duColor = 'oklch(0.45 0.10 30)';
        const c = n.color;
        const lines = n.label.split('\n');
        return (
          <g key={i}>
            <circle cx={n.x} cy={n.y} r={50} fill="white" stroke={c} strokeWidth={i===3 ? 1.5 : 1.8} strokeDasharray={i===3 ? '6 3' : 'none'} />
            {i===3 && <circle cx={n.x} cy={n.y} r={50} fill="none" stroke={c} strokeWidth="1.5" strokeDasharray="6 3" />}
            <text x={n.x} y={n.y - 8} textAnchor="middle" fill={c} fontSize="10" fontFamily="IBM Plex Mono" fontWeight="600">{lines[0]}</text>
            <text x={n.x} y={n.y + 6} textAnchor="middle" fill={c} fontSize="10" fontFamily="IBM Plex Mono" fontWeight="600">{lines[1]}</text>
            <text x={n.x} y={n.y + 22} textAnchor="middle" fill={DC.muted} fontSize="8.5" fontFamily="IBM Plex Mono">{n.sub}</text>
          </g>
        );
      })}
    </svg>
  );
}

function LayerStackDiagram({ width = 560, height = 260 }) {
  const layers = [
    { label: 'CMC Outer Shield', sub: 'Ceramic Matrix Composite · structural · up to 1200°C', color: DC.slate, h: 42 },
    { label: 'Pyroelectric Film', sub: 'PMN-PT / PVDF-TrFE · primary energy conversion', color: DC.amber, h: 38 },
    { label: 'Electrode Array', sub: 'Flexible Pt thin-film · segmented charge collection', color: DC.green, h: 32 },
    { label: 'Aerogel Buffer', sub: 'Thermal insulation · preserves ΔT cycling fidelity', color: DC.muted, h: 36 },
    { label: 'Inner Airframe', sub: 'Structural composite', color: DC.border, h: 30 },
  ];
  const leftPad = 30;
  const barX = 160;
  const barW = width - barX - 20;
  let y = 16;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height}>
      <defs>
        <marker id="ls-flame" markerWidth="12" markerHeight="12" refX="6" refY="12" orient="auto">
          <path d="M6,0 L10,8 L6,6 L2,8Z" fill={DC.amber} />
        </marker>
      </defs>

      {/* Heat flux arrows on left */}
      <text x={leftPad} y={24} fill={DC.amber} fontSize="10" fontFamily="IBM Plex Mono" opacity="0.75">FIRE</text>
      <text x={leftPad} y={37} fill={DC.amber} fontSize="10" fontFamily="IBM Plex Mono" opacity="0.75">FRONT</text>
      {[0,1,2,3].map(i => (
        <line key={i} x1={leftPad + 8} y1={50 + i * 44} x2={leftPad + 8} y2={80 + i * 44}
          stroke={DC.amber} strokeWidth="1.2" opacity={0.7 - i * 0.12} markerEnd="url(#ls-flame)" />
      ))}

      {/* Layers */}
      {layers.map((layer, i) => {
        const elem = (
          <g key={i}>
            <rect x={barX} y={y} width={barW} height={layer.h} rx="3"
              fill={DC.card} stroke={layer.color} strokeWidth="1.5" />
            <rect x={barX} y={y} width={7} height={layer.h} rx="2 0 0 2"
              fill={layer.color} opacity="0.85" />
            <text x={barX + 16} y={y + layer.h / 2 - 4}
              fill={DC.text} fontSize="11" fontFamily="'Source Sans 3', sans-serif" fontWeight="600">{layer.label}</text>
            <text x={barX + 16} y={y + layer.h / 2 + 10}
              fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">{layer.sub}</text>
          </g>
        );
        y += layer.h + 5;
        return elem;
      })}

      {/* Temperature gradient indicator */}
      <text x={width - 18} y={20} textAnchor="middle" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.6">800°C</text>
      <line x1={width - 18} y1={24} x2={width - 18} y2={228} stroke={DC.amber} strokeWidth="1" opacity="0.2" strokeDasharray="3 3" />
      <text x={width - 18} y={238} textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono" opacity="0.6">~120°C</text>
    </svg>
  );
}

function TimelineDiagram({ width = 820, height = 310 }) {
  const phases = [
    { name: 'Ph.1', label: 'Aerodynamic Design & CFD Modeling', start: 1, end: 9, color: DC.green },
    { name: 'Ph.2', label: 'Ferrofluid Bearing & Decoupled Core', start: 4, end: 12, color: DC.amber },
    { name: 'Ph.3', label: 'Pyroelectric Skin Fabrication & Bench Testing', start: 6, end: 18, color: DC.slate },
    { name: 'Ph.4', label: 'Regenerative Induction & Power Conditioning', start: 12, end: 20, color: DC.green },
    { name: 'Ph.5', label: 'Core Hardening & Thermal Validation', start: 14, end: 24, color: DC.amber },
    { name: 'Ph.6', label: 'Swarm Integration & Field Testing', start: 20, end: 30, color: DC.slate },
    { name: 'Diss.', label: 'Manuscript, Defense & Transition-to-Practice', start: 24, end: 36, color: DC.muted },
  ];
  const totalM = 36;
  const lPad = 52;
  const rPad = 24;
  const tPad = 28;
  const rowH = 34;
  const barH = 18;
  const chartW = width - lPad - rPad;
  const xS = (m) => lPad + ((m - 1) / (totalM - 1)) * chartW;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height}>
      {/* Grid lines */}
      {[1, 6, 12, 18, 24, 30, 36].map(m => (
        <g key={m}>
          <line x1={xS(m)} y1={tPad - 10} x2={xS(m)} y2={tPad + phases.length * rowH + 4}
            stroke={DC.border} strokeWidth="1" strokeDasharray="3 5" />
          <text x={xS(m)} y={tPad - 14} textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">M{m}</text>
        </g>
      ))}

      {/* Bars */}
      {phases.map((p, i) => {
        const y = tPad + i * rowH;
        const x1 = xS(p.start);
        const x2 = xS(p.end);
        return (
          <g key={i}>
            <text x={lPad - 6} y={y + rowH / 2 + 4} textAnchor="end"
              fill={p.color} fontSize="9" fontFamily="IBM Plex Mono" fontWeight="600">{p.name}</text>
            <rect x={x1} y={y + (rowH - barH) / 2} width={x2 - x1} height={barH} rx="3"
              fill={p.color} opacity="0.18" />
            <rect x={x1} y={y + (rowH - barH) / 2} width="5" height={barH} rx="2"
              fill={p.color} opacity="0.9" />
            <text x={x1 + 10} y={y + rowH / 2 + 4}
              fill={DC.text} fontSize="9.5" fontFamily="'Source Sans 3', sans-serif">{p.label}</text>
          </g>
        );
      })}
    </svg>
  );
}

function PowerBudgetChart({ width = 500, height = 260 }) {
  const rows = [
    { label: 'Edge Processor', draw: 200, pyro: 150, color: DC.slate },
    { label: 'Mesh Radio', draw: 150, pyro: 150, color: DC.green },
    { label: 'Thermal Sensor (IR)', draw: 50, pyro: 50, color: DC.amber },
    { label: 'IMU + Orientation', draw: 20, pyro: 20, color: DC.amber },
  ];
  const maxVal = 230;
  const lPad = 148;
  const rPad = 60;
  const tPad = 36;
  const rowH = 48;
  const barH = 13;
  const chartW = width - lPad - rPad;
  const xS = (v) => (v / maxVal) * chartW;

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height}>
      {/* Legend */}
      <rect x={lPad} y={10} width={10} height={8} rx="1" fill={DC.muted} opacity="0.25" />
      <text x={lPad + 14} y={18} fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">Power draw (mW)</text>
      <rect x={lPad + 140} y={10} width={10} height={8} rx="1" fill={DC.green} opacity="0.7" />
      <text x={lPad + 154} y={18} fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">Pyro coverage</text>

      {rows.map((row, i) => {
        const y = tPad + i * rowH;
        const pct = Math.round((row.pyro / row.draw) * 100);
        return (
          <g key={i}>
            <text x={lPad - 8} y={y + rowH / 2 + 3} textAnchor="end"
              fill={DC.text} fontSize="10.5" fontFamily="'Source Sans 3', sans-serif">{row.label}</text>
            {/* Draw bar */}
            <rect x={lPad} y={y + (rowH - barH * 2 - 3) / 2}
              width={xS(row.draw)} height={barH} rx="2"
              fill={row.color} opacity="0.18" />
            <text x={lPad + xS(row.draw) + 5} y={y + (rowH - barH * 2 - 3) / 2 + barH - 1}
              fill={DC.muted} fontSize="8.5" fontFamily="IBM Plex Mono">{row.draw}mW</text>
            {/* Coverage bar */}
            <rect x={lPad} y={y + (rowH - barH * 2 - 3) / 2 + barH + 3}
              width={xS(row.pyro)} height={barH} rx="2"
              fill={row.color} opacity="0.72" />
            <text x={lPad + xS(row.pyro) + 5} y={y + (rowH - barH * 2 - 3) / 2 + barH * 2 + 2}
              fill={row.color} fontSize="8.5" fontFamily="IBM Plex Mono">{pct}%</text>
          </g>
        );
      })}
    </svg>
  );
}

function ModeDiagram({ width = 760, height = 260 }) {
  return (
    <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height}>
      <defs>
        <marker id="md-arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L0,8 L8,4z" fill={DC.amber} />
        </marker>
        <marker id="md-arr2" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L0,8 L8,4z" fill={DC.muted} />
        </marker>
        <marker id="md-arr3" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,0 L0,8 L8,4z" fill={DC.green} />
        </marker>
      </defs>

      {/* ── BOX 1: Active / Fixed-Wing ── */}
      <rect x="10" y="50" width="195" height="150" rx="8" fill={DC.card} stroke={DC.amber} strokeWidth="1.8" />
      <rect x="10" y="50" width="195" height="28" rx="8 8 0 0" fill={DC.amberDim} />
      <text x="107" y="69" textAnchor="middle" fill={DC.amber} fontSize="11" fontFamily="IBM Plex Mono" fontWeight="700">ACTIVE MODE</text>
      {/* Fixed-wing silhouette */}
      <g transform="translate(107,118) scale(0.9)">
        {/* fuselage */}
        <rect x="-38" y="-5" width="76" height="10" rx="5" fill={DC.amber} opacity="0.5" />
        {/* main wings */}
        <rect x="-8" y="-28" width="16" height="56" rx="4" fill={DC.amber} opacity="0.35" />
        {/* tail */}
        <rect x="26" y="-14" width="10" height="28" rx="3" fill={DC.amber} opacity="0.3" />
        {/* nose prop */}
        <circle cx="-38" cy="0" r="5" fill={DC.amber} opacity="0.7" />
      </g>
      <text x="107" y="168" textAnchor="middle" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">Fixed-wing flight</text>
      <text x="107" y="182" textAnchor="middle" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">Propeller-powered · cruise</text>

      {/* ── ARROW 1: fold trigger ── */}
      <path d="M 208 125 L 278 125" fill="none" stroke={DC.amber} strokeWidth="1.8" markerEnd="url(#md-arr)" />
      <text x="243" y="113" textAnchor="middle" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono">motor off /</text>
      <text x="243" y="124" textAnchor="middle" fill={DC.amber} fontSize="9" fontFamily="IBM Plex Mono">harvest cmd</text>

      {/* ── BOX 2: Wing Morphing (center) ── */}
      <rect x="282" y="50" width="190" height="150" rx="8" fill={DC.card} stroke={DC.border} strokeWidth="1.5" strokeDasharray="6 4" />
      <text x="377" y="78" textAnchor="middle" fill={DC.muted} fontSize="10" fontFamily="IBM Plex Mono" fontWeight="600">WING MORPHING</text>
      {/* Folding wing icon — two positions overlaid */}
      <g transform="translate(377,125)">
        {/* Original fixed wing (fading) */}
        <rect x="-35" y="-22" width="12" height="44" rx="3" fill={DC.amber} opacity="0.18" />
        <rect x="-35" y="-4" width="70" height="8" rx="4" fill={DC.amber} opacity="0.18" />
        {/* Folded samara wing (emerging) */}
        <path d="M0,0 C8,-18 28,-28 44,-22 C52,-18 52,-8 44,0 C30,6 14,8 0,0Z"
          fill={DC.greenDim} stroke={DC.green} strokeWidth="1.2" opacity="0.75" />
        <circle cx="0" cy="0" r="7" fill={DC.card} stroke={DC.green} strokeWidth="1.2" />
        {/* Fold arrow */}
        <path d="M -30,-18 C -20,-10 -10,0 0,0" fill="none" stroke={DC.muted} strokeWidth="1" strokeDasharray="3 2" markerEnd="url(#md-arr2)" opacity="0.6" />
      </g>
      <text x="377" y="175" textAnchor="middle" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">Wing folds → samara shape</text>
      <text x="377" y="188" textAnchor="middle" fill={DC.green} fontSize="9.5" fontFamily="IBM Plex Mono">autorotation initiates</text>

      {/* ── ARROW 2: autorotation active ── */}
      <path d="M 475 125 L 545 125" fill="none" stroke={DC.green} strokeWidth="1.8" markerEnd="url(#md-arr3)" />
      <text x="510" y="113" textAnchor="middle" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">spin</text>
      <text x="510" y="124" textAnchor="middle" fill={DC.green} fontSize="9" fontFamily="IBM Plex Mono">established</text>

      {/* ── BOX 3: Passive / Samara ── */}
      <rect x="550" y="50" width="195" height="150" rx="8" fill={DC.card} stroke={DC.green} strokeWidth="1.8" />
      <rect x="550" y="50" width="195" height="28" rx="8 8 0 0" fill={DC.greenDim} />
      <text x="647" y="69" textAnchor="middle" fill={DC.green} fontSize="11" fontFamily="IBM Plex Mono" fontWeight="700">PASSIVE MODE</text>
      {/* Samara silhouette */}
      <g transform="translate(647,118)">
        <path d="M0,0 C10,-22 34,-34 54,-26 C64,-20 64,-8 52,0 C36,8 16,10 0,0Z"
          fill={DC.greenDim} stroke={DC.green} strokeWidth="1.5" opacity="0.85" />
        <circle cx="0" cy="0" r="9" fill={DC.card} stroke={DC.green} strokeWidth="1.5" />
        <circle cx="0" cy="0" r="4" fill={DC.green} opacity="0.7" />
        {/* Rotation arc */}
        <path d="M -40,-20 A 44 44 0 0 1 10,42" fill="none" stroke={DC.green} strokeWidth="1" strokeDasharray="4 3" markerEnd="url(#md-arr3)" opacity="0.45" />
      </g>
      <text x="647" y="168" textAnchor="middle" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">Autorotation · sensors on</text>
      <text x="647" y="182" textAnchor="middle" fill={DC.green} fontSize="9.5" fontFamily="IBM Plex Mono">pyro + induction harvest</text>

      {/* Return arrow bottom */}
      <path d="M 550 215 C 460 238, 290 238, 205 215" fill="none"
        stroke={DC.muted} strokeWidth="1.4" markerEnd="url(#md-arr2)" strokeDasharray="5 3" />
      <text x="377" y="248" textAnchor="middle" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">wing unfolds → resume fixed-wing flight</text>
    </svg>
  );
}

function PyroEquation({ width = 520, height = 140 }) {
  return (
    <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height}>
      <rect x="0" y="0" width={width} height={height} rx="8" fill={DC.card} stroke={DC.border} strokeWidth="1" />

      {/* Equation */}
      <text x={width / 2} y="42" textAnchor="middle" fill={DC.amber} fontSize="26" fontFamily="'Cormorant Garamond', Georgia, serif" fontStyle="italic">
        I&#x209A; = p · A · dT/dt
      </text>
      <line x1="40" y1="52" x2={width - 40} y2="52" stroke={DC.border} strokeWidth="1" />

      {/* Labels */}
      <text x="60" y="72" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">I&#x209A;</text>
      <text x="110" y="72" fill={DC.text} fontSize="9.5" fontFamily="IBM Plex Mono">= pyroelectric current (A)</text>

      <text x="60" y="88" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">p</text>
      <text x="110" y="88" fill={DC.text} fontSize="9.5" fontFamily="IBM Plex Mono">= pyroelectric coefficient (C/m²·K)</text>

      <text x="60" y="104" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">A</text>
      <text x="110" y="104" fill={DC.text} fontSize="9.5" fontFamily="IBM Plex Mono">= electrode area (m²)</text>

      <text x="60" y="120" fill={DC.muted} fontSize="9.5" fontFamily="IBM Plex Mono">dT/dt</text>
      <text x="110" y="120" fill={DC.text} fontSize="9.5" fontFamily="IBM Plex Mono">= rate of temperature change (K/s) — wildfire provides 50–200 K/s</text>
    </svg>
  );
}

function SwarmDiagram({ width = 520, height = 260 }) {
  const drones = [
    { x: 260, y: 80, label: 'Wing-1', primary: true },
    { x: 140, y: 160, label: 'Wing-2', primary: false },
    { x: 380, y: 155, label: 'Wing-3', primary: false },
    { x: 180, y: 240, label: 'Wing-4', primary: false },
    { x: 340, y: 235, label: 'Wing-5', primary: false },
  ];
  const links = [[0,1],[0,2],[1,3],[2,4],[1,4],[2,3]];

  return (
    <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height}>
      {/* Mesh links */}
      {links.map(([a,b], i) => (
        <line key={i}
          x1={drones[a].x} y1={drones[a].y}
          x2={drones[b].x} y2={drones[b].y}
          stroke={DC.green} strokeWidth="1" opacity="0.3" strokeDasharray="4 4" />
      ))}

      {/* Drone nodes */}
      {drones.map((d, i) => (
        <g key={i}>
          <circle cx={d.x} cy={d.y} r={d.primary ? 30 : 24} fill={DC.card} stroke={d.primary ? DC.amber : DC.green} strokeWidth={d.primary ? 2 : 1.5} />
          <circle cx={d.x} cy={d.y} r={d.primary ? 10 : 7} fill={d.primary ? DC.amber : DC.green} opacity="0.65" />
          <text x={d.x} y={d.y + (d.primary ? 44 : 36)} textAnchor="middle"
            fill={d.primary ? DC.amber : DC.muted} fontSize="9" fontFamily="IBM Plex Mono">{d.label}</text>
        </g>
      ))}

      {/* Ground station */}
      <rect x="212" y="308" width="96" height="28" rx="4" fill={DC.surface} stroke={DC.slate} strokeWidth="1.5" />
      <text x="260" y="327" textAnchor="middle" fill={DC.slate} fontSize="10" fontFamily="IBM Plex Mono">GROUND STATION</text>
      <line x1="260" y1="308" x2="260" y2="270" stroke={DC.slate} strokeWidth="1" strokeDasharray="4 3" opacity="0.5" />

      {/* Labels */}
      <text x="10" y="15" fill={DC.muted} fontSize="9" fontFamily="IBM Plex Mono">"WING" mesh formation · low-latency fire-front coverage</text>
    </svg>
  );
}

Object.assign(window, {
  DroneTopView, EnergyTriadDiagram, LayerStackDiagram, TimelineDiagram,
  PowerBudgetChart, ModeDiagram, PyroEquation, SwarmDiagram, DC
});
