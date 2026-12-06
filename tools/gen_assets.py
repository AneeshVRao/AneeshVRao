"""Generates the SVG panels for the AneeshVRao profile README.

Theme: a two-channel oscilloscope. CH1 (green) is the main trace, CH2 (amber) is the accent.
Edit the content blocks below, run `python tools/gen_assets.py` from the repo root,
then commit the files in ./assets.
"""
import math
import os
from xml.sax.saxutils import escape as esc

OUT = "assets"
W = 830

BG = "#050b08"
PANEL = "#08130e"
GRID = "#123323"
GRID_MAJOR = "#1d4a33"
CH1 = "#3dff8f"      # green phosphor
CH1_DIM = "#1f9c57"
CH2 = "#ffb547"      # amber
TEXT = "#d8f5e4"
MUTED = "#6f9a82"
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'DejaVu Sans Mono',monospace"

BASE_CSS = """
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
.blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
.pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.35}}
.fade{opacity:0;animation:fade .6s ease forwards}@keyframes fade{to{opacity:1}}
"""

DEFS = f"""<defs>
<pattern id="minor" width="16.6" height="16.6" patternUnits="userSpaceOnUse"><path d="M16.6 0H0V16.6" fill="none" stroke="{GRID}" stroke-width="1" stroke-opacity=".55"/></pattern>
<filter id="glow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="vign" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>
</defs>"""


PREVIEW = os.environ.get("PREVIEW") == "1"   # static render for previews (no animation)


def save(name, w, h, body, css=""):
    if PREVIEW:
        css, base = "", ""
    else:
        base = BASE_CSS
    os.makedirs(os.path.dirname(f"{OUT}/{name}") or OUT, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'font-family="{FONT}"><style>{base}{css}</style>{DEFS}{body}</svg>')
    with open(f"{OUT}/{name}.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def t(x, y, s, size=14, fill=TEXT, weight="normal", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def frame(w, h, label_l="", label_r="", dot=True):
    """Scope bezel: panel, minor grid, top status bar, corner ticks."""
    out = [f'<rect width="{w}" height="{h}" rx="10" fill="{BG}"/>',
           f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="url(#minor)"/>',
           f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="none" stroke="{GRID_MAJOR}"/>']
    if label_l or label_r:
        out.append(f'<rect x="1" y="1" width="{w-2}" height="30" rx="9" fill="{PANEL}"/>')
        out.append(f'<line x1="1" y1="31" x2="{w-1}" y2="31" stroke="{GRID_MAJOR}"/>')
        out.append(t(18, 21, label_l, 11, MUTED, extra='letter-spacing="1.5"'))
        if label_r:
            lx = w - 18 - text_w(label_r, 11, 1.5)
            if dot:
                out.append(f'<circle cx="{lx-14:.0f}" cy="16" r="4" fill="{CH1}" class="pulse"/>')
            out.append(t(f"{lx:.0f}", 21, label_r, 11, MUTED, extra='letter-spacing="1.5"'))
    return "".join(out)


def loop_wave(length, yc, amp, bursts=3, seed=0.0, n=700):
    """One seamless period of a speech-like signal over `length` px; tile it twice and scroll."""
    pts = []
    for i in range(n + 1):
        u = i / n
        env = abs(math.sin(math.pi * bursts * u)) ** 1.6 * (0.45 + 0.55 * abs(math.sin(2 * math.pi * 2 * u + seed)))
        y = env * (0.6 * math.sin(2 * math.pi * 90 * u + seed) + 0.4 * math.sin(2 * math.pi * 57 * u + 2 * seed))
        pts.append((length * u, yc - amp * y))
    return pts


def wave_path(pts, dx=0):
    return "M" + " L".join(f"{x + dx:.1f},{y:.0f}" if False else f"{x + dx:.0f},{y:.1f}" for x, y in pts)


def beam_trace(tid, x0, x1, yc, amp, color, secs, bursts=3, seed=0.0, ghost=None):
    """Oscilloscope beam: a bright dot draws the wave and the line fades out behind it like
    phosphor, so nothing is shown ahead of the dot. Repeats forever."""
    d = wave_path(loop_wave(x1 - x0, yc, amp, bursts, seed), x0)
    pid = f"{tid}w"
    out = [f'<defs><path id="{pid}" d="{d}" pathLength="1"/></defs>']
    # (trail length as a fraction of the sweep, opacity, width, glow)
    layers = [(0.70, .10, 1.6, False), (0.45, .22, 1.6, False), (0.25, .45, 1.6, False),
              (0.12, 1.0, 1.7, True), (0.12, .18, 6, False)]
    tail = max(a for a, *_ in layers)
    if PREVIEW:
        g = [f'<g fill="none" stroke="{color}">']
        for a_, op, sw, glow in layers:
            g.append(f'<use href="#{pid}" xlink:href="#{pid}" stroke-opacity="{op}" stroke-width="{sw}" '
                     f'stroke-dasharray="{a_} 3" stroke-dashoffset="{a_ - 0.8:.3f}"'
                     f'{" filter=\"url(#glow)\"" if glow else ""}/>')
        g.append('</g>')
        # dot at 80% of the sweep for the still preview
        return out[0] + "".join(g)
    g = [f'<g fill="none" stroke="{color}">']
    for a_, op, sw, glow in layers:
        # head position p runs 0 -> 1 + tail so the tail drains off the end; offset = a - p
        g.append(f'<use href="#{pid}" xlink:href="#{pid}" stroke-opacity="{op}" stroke-width="{sw}" '
                 f'stroke-dasharray="{a_} 3" stroke-dashoffset="{a_}"{" filter=\"url(#glow)\"" if glow else ""}>'
                 f'<animate attributeName="stroke-dashoffset" values="{a_};{a_ - 1 - tail:.3f}" dur="{secs}s" '
                 f'repeatCount="indefinite" calcMode="linear"/></use>')
    g.append('</g>')
    k = 1 / (1 + tail)  # fraction of the cycle the dot spends on screen
    dot = (f'<circle r="3.5" fill="#eafff2" filter="url(#glow)">'
           f'<animateMotion dur="{secs}s" repeatCount="indefinite" calcMode="linear" '
           f'keyPoints="0;1;1" keyTimes="0;{k:.4f};1"><mpath href="#{pid}" xlink:href="#{pid}"/></animateMotion>'
           f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{k-0.001:.4f};{k:.4f};1" '
           f'dur="{secs}s" repeatCount="indefinite"/></circle>')
    return "".join(out + g) + dot


# character width budget: GitHub renders these with whatever monospace the viewer has,
# and some are wider than the preview font, so size everything for 0.66em per character.
CW = 0.68


def text_w(s, size, ls=0.0):
    return len(s) * (size * CW + ls)


def wrap(s, width):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = w_
        else:
            cur = f"{cur} {w_}" if cur else w_
    if cur:
        lines.append(cur)
    return lines


# ─────────────────────────── HEADER ───────────────────────────
def header():
    w, h = W, 390
    css = """
.d1{animation-delay:.2s}.d2{animation-delay:.5s}.d3{animation-delay:.8s}.d4{animation-delay:1.1s}.d5{animation-delay:1.4s}
"""
    b = [frame(w, h, "CH1 · 48 kHz · NODE: NIT-WARANGAL", "SIGNAL LOCKED")]
    # centre graticule
    b.append(f'<line x1="1" y1="{h-92}" x2="{w-1}" y2="{h-92}" stroke="{GRID_MAJOR}" stroke-dasharray="2 4"/>')
    b.append(t(44, 72, "$ whoami", 13, CH1_DIM, extra='class="fade d1"'))
    b.append(t(44, 118, "ANEESH VENKATESHA RAO", 36, CH1, "bold",
               extra='filter="url(#glow)" letter-spacing="2" class="fade d2"'))
    lines = [
        ("ECE student at NIT Warangal, class of 2028", "d3"),
        ("co-founder of Uktam.ai, offline voice translation for India", "d4"),
        ("looking for SWE and AI/ML internships in 2027", "d5"),
    ]
    for i, (s, d) in enumerate(lines):
        y = 152 + i * 24
        b.append(f'<g class="fade {d}">{t(44, y, ">>", 14, CH2)}{t(72, y, s, 14, TEXT)}</g>')
    b.append(f'<rect x="44" y="{152 + 3*24 - 13}" width="9" height="16" fill="{CH1}" class="blink"/>')
    # trace: scrolls forever
    b.append(beam_trace("hb", 24, w - 24, h - 92, 46, CH1, 8, bursts=3, seed=1.3))
    # measurement bar
    b.append(f'<line x1="1" y1="{h-30}" x2="{w-1}" y2="{h-30}" stroke="{GRID_MAJOR}"/>')
    b.append(t(18, h - 11, "speech in, translation out, all on the phone", 11, MUTED, extra='letter-spacing="1"'))
    b.append(t(w - 18, h - 11, "TRIG ▲ CH1", 11, CH2, anchor="end", extra='letter-spacing="1"'))
    save("header", w, h, "".join(b), css)


# ─────────────────────────── SECTION TITLES ───────────────────────────
def section(name, title, ch, idx):
    w, h = W, 56
    col = CH1 if ch == 1 else CH2
    b = [f'<rect width="{w}" height="{h}" rx="8" fill="{BG}"/>',
         f'<rect x="14" y="16" width="40" height="22" rx="3" fill="{col}"/>',
         t(34, 32, f"CH{ch}", 12, BG, "bold", anchor="middle"),
         t(68, 33, title, 20, TEXT, "bold"),
         f'<line x1="14" y1="47" x2="{w-14}" y2="47" stroke="{GRID_MAJOR}"/>',
         f'<line x1="14" y1="47" x2="{68 + text_w(title, 20):.0f}" y2="47" stroke="{col}" stroke-width="2"/>',
         t(w - 16, 33, f"// {idx:02d}", 12, MUTED, anchor="end")]
    save(name, w, h, "".join(b))


# ─────────────────────────── LINKS ───────────────────────────
LINKS = [
    ("linkedin", "LinkedIn", "in/aneesh-venkatesha-rao"),
    ("portfolio", "Portfolio", "aneesh.codes"),
    ("email", "Email", "aneeshvrao2017@gmail.com"),
    ("uktam", "Uktam.ai", "Google Play"),
]


def links():
    w, h = 205, 64
    for key, label, sub in LINKS:
        b = [f'<rect x="1" y="1" width="{w-6}" height="{h-2}" rx="7" fill="{PANEL}" stroke="{GRID_MAJOR}"/>',
             f'<rect x="1" y="1" width="4" height="{h-2}" rx="2" fill="{CH2 if key=="uktam" else CH1}"/>',
             t(18, 28, label, 15, TEXT, "bold"),
             t(18, 48, sub if len(sub) <= 25 else sub[:24] + "…", 11, MUTED),
             t(w - 20, 28, "↗", 15, CH1 if key != "uktam" else CH2, anchor="end")]
        save(f"links/{key}", w, h, "".join(b))


# ─────────────────────────── READOUTS ───────────────────────────
READOUTS = [
    ("UKTAM.AI", "9 langs", "offline Indic speech pipeline"),
    ("YC × SYMPHONY", "Top 50", "of 2,000+ voice AI entries"),
    ("SIH 2025", "1 / 1,360", "finalist teams"),
    ("CONTEXTCRAFT", "80% hit", "at 3.88 s P50 latency"),
]


def readouts():
    w, h = W, 138
    css = ".fade{animation-duration:.5s}"
    b = [frame(w, h)]
    cw = (w - 40) / 4
    for i, (lab, val, sub) in enumerate(READOUTS):
        x = 20 + i * cw
        col = CH1 if i % 2 == 0 else CH2
        b.append('<g>')
        if i:
            b.append(f'<line x1="{x}" y1="22" x2="{x}" y2="{h-22}" stroke="{GRID_MAJOR}" stroke-dasharray="2 3"/>')
        b.append(t(x + 16, 38, lab, 11, MUTED, extra='letter-spacing="1.5"'))
        b.append(t(x + 16, 72, val, 26, col, "bold", extra='filter="url(#glow)"'))
        per = int((cw - 26) / (11 * CW))
        for j, ln in enumerate(wrap(sub, per)[:2]):
            b.append(t(x + 16, 96 + j * 16, ln, 11, TEXT))
        b.append("</g>")
    save("readouts", w, h, "".join(b), css)


# ─────────────────────────── PROJECT CARDS ───────────────────────────
CARDS = [
    ("uktam", "Uktam.ai", "LIVE ON GOOGLE PLAY", 2,
     "Translates speech between 9 Indian languages entirely on the phone, so it works without internet. I co-founded it, built the website, run Android QA and am porting it to iOS.",
     "Sherpa-ONNX · llama.cpp · Android · SwiftUI"),
    ("contextcraft", "ContextCraft", "ON PYPI · SOLO", 1,
     "A code search engine I built alone. It splits code by function with tree-sitter, mixes vector and keyword search, then reranks. 80% hit rate at 3.88 s P50.",
     "Python · FastAPI · PostgreSQL · Next.js"),
    ("humanify", "Humanify", "LIVE SAAS", 1,
     "Rewrites AI-generated text so it sounds like a person wrote it. Live, with sign-in and a paid Pro plan through Razorpay.",
     "Next.js · TypeScript · Supabase · Razorpay"),
    ("riskmesh", "RiskMesh", "RAZORPAY AI BUILDATHON", 2,
     "Spots groups of accounts working together to abuse payments and passes them to an analyst. Uses graph features, XGBoost and GraphSAGE on a benchmark where labels can't leak.",
     "Python · FastAPI · XGBoost · React"),
    ("shabdsetu", "ShabdSetu", "SIH 2025 FINALIST", 2,
     "A language learning app for 10+ Indian languages, built by our team of six. It uses IndicTrans2 and Whisper, scores your pronunciation as you speak, and answers most requests in under 50 ms.",
     "Next.js · FastAPI · IndicTrans2 · Whisper"),
    ("dev-saarathi", "Dev-Saarathi", "VS CODE · TEAM PROJECT", 1,
     "A VS Code extension that answers coding questions in 11 Indian languages, typed or spoken. It reads your open file, pulls context with RAG and can drop the code it writes into the editor.",
     "TypeScript · AWS Bedrock · Transcribe · Lambda"),
    ("hearing-aid", "Real-Time Hearing Aid", "DSP LAB · TEAM OF 3", 1,
     "A 48 kHz hearing aid on a TI C6748 board with two modes: a 5-band filter bank and FFT overlap-add. Output matches the Python reference within 2e-5 at 10.5% CPU.",
     "C · Code Composer Studio · Python · MATLAB"),
    ("bayesian-imc", "Bayesian IMC Core", "DCD LAB · TEAM OF 3", 2,
     "Bayesian inference inside memory, in Verilog. SRAM weights, LFSR sampling and a Kogge-Stone popcount give an 8-sample mean and a confidence score.",
     "Verilog · Xilinx Vivado"),
]


# cards that link somewhere public (ShabdSetu's repo is private)
LINKED = {"uktam", "contextcraft", "humanify", "riskmesh", "dev-saarathi", "hearing-aid", "bayesian-imc"}


def cards():
    w, h = 415, 250
    for key, title, tag, ch, desc, tech in CARDS:
        col = CH1 if ch == 1 else CH2
        b = [f'<rect x="4" y="4" width="{w-12}" height="{h-12}" rx="9" fill="{BG}"/>',
             f'<rect x="4" y="4" width="{w-12}" height="{h-12}" rx="9" fill="url(#minor)" opacity=".6"/>',
             f'<rect x="4.5" y="4.5" width="{w-13}" height="{h-13}" rx="9" fill="none" stroke="{GRID_MAJOR}"/>',
             f'<path d="M4.5 40 V13.5 Q4.5 4.5 13.5 4.5 H40" fill="none" stroke="{col}" stroke-width="2"/>',
             t(24, 40, title, 19, col, "bold", extra='filter="url(#glow)"'),
             t(w - 28, 40, "↗" if key in LINKED else "", 17, col, anchor="end")]
        tw = text_w(tag, 11, 1.2) + 24
        b.append(f'<rect x="24" y="52" width="{tw:.0f}" height="22" rx="3" fill="none" stroke="{col}" stroke-opacity=".7"/>')
        b.append(t(34, 67, tag, 11, col, extra='letter-spacing="1.2"'))
        per_line = int((w - 24 - 40) / (12.5 * CW))
        lines = wrap(desc, per_line)
        assert len(lines) <= 5, (key, len(lines))
        for i, line in enumerate(lines):
            b.append(t(24, 98 + i * 19, line, 12.5, TEXT))
        b.append(f'<line x1="24" y1="{h-44}" x2="{w-28}" y2="{h-44}" stroke="{GRID_MAJOR}" stroke-dasharray="2 3"/>')
        b.append(t(24, h - 22, tech, 11.5, MUTED))
        save(f"card-{key}", w, h, "".join(b))


# ─────────────────────────── STACK ───────────────────────────
STACK = [
    ("languages", ["Python", "TypeScript", "JavaScript", "C++", "C", "Go", "SQL", "Verilog"]),
    ("ai / ml", ["PyTorch", "LangChain", "RAG", "pgvector", "XGBoost", "Sherpa-ONNX"]),
    ("backend", ["FastAPI", "Node.js", "PostgreSQL", "Redis", "Docker", "AWS"]),
    ("frontend", ["React", "Next.js", "Tailwind CSS", "Supabase"]),
    ("hardware", ["Vivado", "Vitis HLS", "TI C6748 / CCS", "MATLAB", "FPGA"]),
]


def stack():
    w = W
    x_start, x_max, chip_h, line_gap = 138, W - 24, 26, 34
    layout, y = [], 34
    for r, (lab, items) in enumerate(STACK):
        x, rows, placed = x_start, 1, []
        for it in items:
            bw = text_w(it, 12.5) + 22
            if x + bw > x_max:
                x, rows = x_start, rows + 1
            placed.append((it, x, y + (rows - 1) * line_gap, bw))
            x += bw + 10
        layout.append((r, lab, y, placed))
        y += rows * line_gap + 8
    h = y + 18
    b = [frame(w, h)]
    for r, lab, y0, placed in layout:
        col = CH1 if r % 2 == 0 else CH2
        b.append(t(24, y0 + 21, lab, 12, MUTED))
        b.append(t(118, y0 + 21, "›", 14, col))
        for it, x, yy, bw in placed:
            b.append(f'<rect x="{x:.0f}" y="{yy+3}" width="{bw:.0f}" height="{chip_h}" rx="4" fill="{PANEL}" stroke="{col}" stroke-opacity=".55"/>')
            b.append(t(f"{x + bw / 2:.0f}", yy + 21, it, 12.5, TEXT, anchor="middle"))
    save("stack", w, h, "".join(b))


# ─────────────────────────── FOOTER ───────────────────────────
def footer():
    w = W
    top, bar, pad, bh = 31, 30, 14, 74
    h = top + pad + bh + pad + bar
    yc = top + pad + bh / 2
    b = [frame(w, h, "CH1 + CH2 · OPEN CHANNEL", "LISTENING")]
    b.append(beam_trace("f1", 24, w - 24, yc, 34, CH1, 8, bursts=3, seed=0.4))
    b.append(beam_trace("f2", 24, w - 24, yc, 20, CH2, 5, bursts=2, seed=2.1))
    bw = 560
    bx, by = (w - bw) / 2, yc - bh / 2
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="{BG}" fill-opacity=".94" stroke="{GRID_MAJOR}"/>')
    b.append(t(w / 2, by + 30, "Building something in voice AI, edge AI or dev tools?", 14, TEXT, "bold", anchor="middle"))
    b.append(t(w / 2, by + 54, "I'd like to hear about it: aneeshvrao2017@gmail.com", 12, CH1, anchor="middle"))
    b.append(f'<line x1="1" y1="{h-bar}" x2="{w-1}" y2="{h-bar}" stroke="{GRID_MAJOR}"/>')
    b.append(t(18, h - 11, "your voice shouldn't depend on a signal", 11, MUTED, extra='letter-spacing="1"'))
    b.append(t(w - 18, h - 11, "aneesh.codes", 11, CH2, anchor="end", extra='letter-spacing="1"'))
    save("footer", w, h, "".join(b))


if __name__ == "__main__":
    header()
    for i, (n, ttl, ch) in enumerate([("h-links", "links", 2), ("h-signal", "signal readout", 1),
                                      ("h-projects", "projects", 2), ("h-stack", "stack", 1)], start=1):
        section(n, ttl, ch, i)
    links()
    readouts()
    cards()
    stack()
    footer()
    print("assets written to", OUT)
