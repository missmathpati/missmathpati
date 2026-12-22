"""Builds the animated SVGs on my GitHub profile.

The project map is a small retrieval system, not a drawing:
  - each project is a short text description (PROJECTS)
  - descriptions and queries become TF-IDF vectors
  - project positions come from MDS on cosine distance, then labels are nudged apart
  - every query is scored against every project, and the top three light up

Edit PROJECTS or QUERIES, then run:
    pip install numpy fonttools uharfbuzz
    python assets/build.py
"""
import io, math, re
from collections import Counter
from pathlib import Path
import numpy as np
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent

PROJECTS = {
    "Phoenix AI": "enterprise generative ai platform for the university in production hybrid rag bm25 semantic retrieval reranking document search assistants azure openai docker",
    "Nevara": "sales coaching llm pipeline transcripts structured reports evaluation framework expert agreement prompt optimization fastapi aws lambda production",
    "IEP/504 assistant": "multi agent langgraph orchestration document extraction policy retrieval evidence grounded review human oversight",
    "Clinical SOAP": "clinical transcripts structured notes schema validation evidence verification hallucination evaluation human review llm",
    "HERE map freshness": "geospatial places change detection freshness scoring entity matching feature engineering predictive modeling machine learning at scale",
    "AskADS": "rag chatbot hybrid retrieval dense embeddings sparse reranking citations university documents",
    "Ask-Lumi": "multimodal rag product search images text clip embeddings faiss retrieval",
    "LawGPT": "legal documents rag multilingual semantic search llm assistant",
    "MedsXplore": "medicine labels ocr nlp entity matching multilingual extraction images",
    "Stack Overflow, 30 GB": "pyspark spark distributed nlp classification logistic regression machine learning at scale text",
    "Network anomalies": "network traffic anomaly detection isolation forest random forest classification machine learning",
    "Cyberbullying, IEEE": "cyberbullying detection nlp classification feature engineering machine learning evaluation research paper",
}
MOTTO = "Embark. Embrace. Empower."
QUERIES = [
    ("hybrid retrieval in production", "production hybrid retrieval rag bm25 reranking"),
    ("LLM evaluation with human review", "llm evaluation human review evidence expert agreement"),
    ("machine learning at scale", "machine learning at scale predictive modeling classification"),
]
THEMES = {
    "dark": dict(bg="#230B3B", ink="#FFF4E3", mute="#E3D3EE", line="#6B4688", dot="#CDB4DF", query="#FFFFFF", hit="#FFD84D",
                 shadow=["#FF4F8B", "#FF8A1F"],
                 bands=[["#C2185B", "#8E1D6B", "#5E1A78", "#3B1260"],      # one set of bands per search
                        ["#00757A", "#0B5788", "#33409A", "#371A6B"],
                        ["#B23A0E", "#A01F4A", "#741A68", "#421365"]]),
    "light": dict(bg="#FFD3E2", ink="#2A0A45", mute="#4B2A63", line="#D98BAE", dot="#6E3F8C", query="#2A0A45", hit="#8A0F4B",
                  shadow=["#FF4F8B", "#FF9A2E"],
                  bands=[["#FFD23F", "#FFB04A", "#FF9A8A", "#FFB5CF"],
                         ["#7FE3D4", "#A5DDF5", "#C9C6FF", "#EBC6F5"],
                         ["#FFB04A", "#FFD23F", "#D6EB7A", "#FFE3B0"]]),
}
STAGE = {   # fill colours for the pipeline
    "dark": dict(src="#5E1A78", bm="#8E1D6B", vec="#8E1D6B", rr="#C2185B", gen="#B23A0E", ver="#FFD84D", hum="#00757A"),
    "light": dict(src="#EBC6F5", bm="#C9C6FF", vec="#C9C6FF", rr="#A5DDF5", gen="#7FE3D4", ver="#FFD23F", hum="#FFB04A"),
}

# ---------- text as outlines, so it looks the same on every machine ----------
class Face:
    def __init__(self, name):
        f = TTFont(OUT / "fonts" / name); f.flavor = None
        b = io.BytesIO(); f.save(b)
        self.tt, self.gs, self.order = f, f.getGlyphSet(), f.getGlyphOrder()
        self.upm = f["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(b.getvalue()))
    def shape(self, s):
        buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        return list(zip(buf.glyph_infos, buf.glyph_positions))
    def width(self, s, size):
        return sum(p.x_advance for _, p in self.shape(s)) * size / self.upm
    def path(self, s, x, y, size, anchor="start"):
        k = size / self.upm
        if anchor != "start":
            x -= self.width(s, size) * (.5 if anchor == "middle" else 1)
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for i, p in self.shape(s):
            self.gs[self.order[i.codepoint]].draw(
                TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y)))
            x += p.x_advance * k
        return pen.getCommands()

DISPLAY, TEXT, BOLD = Face("gloock.woff"), Face("hanken-500.woff"), Face("hanken-600.woff")
def wordmark(s, x, y, size, c):
    d = DISPLAY.path(s, x, y, size); k = size / 100 * 2.6
    return "".join(f'<path fill="{col}" transform="translate({k*(2-i):.1f} {k*(2-i):.1f})" d="{d}"/>'
                   for i, col in enumerate(reversed(c["shadow"]))) + f'<path class="ink" d="{d}"/>'
def t(face, s, x, y, size, cls, anchor="start"):
    return f'<path class="{cls}" d="{face.path(s, x, y, size, anchor)}"/>'

# ---------- retrieval ----------
def vectors():
    docs = [re.findall(r"\w+", d.lower()) for d in PROJECTS.values()]
    vocab = sorted({w for d in docs for w in d})
    df = Counter(w for d in docs for w in set(d))
    idf = np.array([math.log((1 + len(docs)) / (1 + df[w])) + 1 for w in vocab])
    def vec(words):
        c = Counter(words); v = np.array([c[w] for w in vocab]) * idf
        return v / (np.linalg.norm(v) or 1)
    return np.array([vec(d) for d in docs]), np.array([vec(re.findall(r"\w+", q.lower())) for _, q in QUERIES])

D, Q = vectors()
SCORES = Q @ D.T
TOP = [list(np.argsort(-s)[:3]) for s in SCORES]

def mds():
    d2 = (1 - D @ D.T) ** 2; n = len(d2); J = np.eye(n) - 1 / n
    w, v = np.linalg.eigh(-.5 * J @ d2 @ J)
    p = v[:, ::-1][:, :2] * np.sqrt(np.maximum(w[::-1][:2], 0))
    # spread evenly by rank while keeping the neighbourhoods
    r = np.argsort(np.argsort(p, axis=0), axis=0) / (n - 1)
    lin = (p - p.min(0)) / np.ptp(p, axis=0)
    return .85 * r + .15 * lin

def layout(x0, y0, x1, y1, size):
    """Place dot+label boxes, then push overlapping ones apart."""
    names = list(PROJECTS)
    w = np.array([BOLD.width(f"{n}  0.00", size) + 18 for n in names]); h = size * 2.5
    p = mds(); p = np.c_[x0 + p[:, 0] * (x1 - x0 - w), y0 + p[:, 1] * (y1 - y0)]
    for _ in range(4000):
        moved = False
        for i in range(len(p)):
            for j in range(i):
                ox = min(p[i, 0] + w[i], p[j, 0] + w[j]) - max(p[i, 0], p[j, 0]) + 24
                oy = h - abs(p[i, 1] - p[j, 1])
                if ox > 0 and oy > 0:
                    moved = True
                    ax = 1 if oy < ox * 1.2 else 0
                    s = (1 if p[i, ax] >= p[j, ax] else -1) * min(ox, oy) * .3
                    p[i, ax] += s; p[j, ax] -= s
        p[:, 0] = np.clip(p[:, 0], x0, x1 - w); p[:, 1] = np.clip(p[:, 1], y0, y1)
        if not moved: break
    return p, w, h

def query_spot(p, w, h, top, box):
    """Closest free spot to the three results."""
    x0, y0, x1, y1 = box; best = None
    for x in np.arange(x0 - 4, x1 - 12, 4):
        for y in np.arange(y0 - 6, y1 + 6, 4):
            dx = np.maximum(np.maximum(p[:, 0] - 8 - x, x - p[:, 0] - w), 0)
            dy = np.maximum(abs(p[:, 1] - y) - h * .3, 0)
            if np.hypot(dx, dy).min() < 11: continue
            c = sum(np.hypot(p[i, 0] - x, p[i, 1] - y) for i in top)
            for i in top:                              # avoid lines that run through labels
                f = np.linspace(0, .97, 40)[:, None]; seg = np.array([x, y]) * (1 - f) + p[i] * f
                for j in range(len(p)):
                    inside = (seg[:, 0] > p[j, 0] + 6) & (seg[:, 0] < p[j, 0] + w[j]) & (abs(seg[:, 1] - p[j, 1]) < 10)
                    c += 400 * inside.any() * (2 if j in top else 1)
            if best is None or c < best[0]: best = (c, x, y)
    return best[1:]

# ---------- hero ----------
def hero(theme, mobile):
    c = THEMES[theme]; W, H = (400, 670) if mobile else (840, 520)
    n, step = len(QUERIES), 6; T = n * step
    o = []
    if mobile:
        size = 100
        s1 = size * (W - 6) / DISPLAY.width("Akanksha", size); s2 = size * (W - 6) / DISPLAY.width("Mathpati", size)
        s = min(s1, s2)
        o += [wordmark("Akanksha", 0, s * .82, s, c), wordmark("Mathpati", 0, s * 1.76, s, c),
              t(TEXT, "AI Engineer and Data Scientist", 2, s * 1.72 + 44, 21, "mute"),
              t(DISPLAY, MOTTO, 2, s * 1.72 + 76, 23, "hit")]
        top = s * 1.72 + 122; fs = 14; qs = 17
    else:
        s = 100 * (W - 10) / DISPLAY.width("Akanksha Mathpati", 100)
        o += [wordmark("Akanksha Mathpati", 0, s * .82, s, c),
              t(TEXT, "AI Engineer and Data Scientist", 3, s * .82 + 52, 23, "mute"),
              t(DISPLAY, MOTTO, W - 6, s * .82 + 52, 27, "hit", "end")]
        top = s * .82 + 108; fs = 15; qs = 18
    box = (8, top + 48, W - 4, H - 14)
    p, w, h = layout(*box, fs)
    o.append(f'<path class="rule" d="M0 {top-24:.0f}H{W}"/>')
    o.append(t(TEXT, "Search my work:", 2, top + 6, qs, "mute"))
    qx = 2 + TEXT.width("Search my work: ", qs) + 4
    if mobile: qx = 2
    qy = top + 6 + (24 if mobile else 0)
    if mobile: p[:, 1] = np.clip(p[:, 1] + 14, None, H - 10)

    discs = []
    for k, (label, _) in enumerate(QUERIES):          # links first, under the labels
        x, y = query_spot(p, w, h, TOP[k], box)
        R = [330, 245, 165, 90] if mobile else [470, 340, 220, 115]
        discs.append(f'<g class="q q{k}">' + "".join(
            f'<circle class="disc" style="transform-origin:{x:.0f}px {y:.0f}px;--d:{j*.09:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="{col}"/>'
            for j, (rad, col) in enumerate(zip(R, reversed(c["bands"][k])))) + "</g>")
        g = [t(BOLD, label, qx, qy, qs, "query")]
        for i in TOP[k]:
            L = math.hypot(p[i, 0] - x, p[i, 1] - y)
            g.append(f'<path class="link" style="--l:{L:.0f}" stroke-dasharray="{L:.0f}" d="M{x:.0f} {y:.0f}L{p[i,0]:.0f} {p[i,1]:.0f}"/>')
        g.append(f'<circle class="qdot" cx="{x:.0f}" cy="{y:.0f}" r="6"/><circle class="ring" cx="{x:.0f}" cy="{y:.0f}" r="12"/>')
        o.append(f'<g class="q q{k}">{"".join(g)}</g>')
    for i, name in enumerate(PROJECTS):
        hits = [k for k in range(n) if i in TOP[k]]
        x, y = p[i]
        lbl = lambda cls, f: t(f, name, x + 13, y + fs * .34, fs, cls)
        # stack one base layer per hit so any hit can hide it
        inner = f'<circle class="dot" cx="{x:.0f}" cy="{y:.0f}" r="4"/>' + lbl("mute", TEXT)
        for k in hits: inner = f'<g class="off off{k}">{inner}</g>'
        o.append(inner)
        for k in hits:
            sx = x + 13 + BOLD.width(name + "  ", fs)
            o.append(f'<g class="q q{k}"><circle class="hitdot" cx="{x:.0f}" cy="{y:.0f}" r="6"/>{lbl("ink", BOLD)}'
                     + t(BOLD, f"{SCORES[k][i]:.2f}", sx, y + fs * .34, fs, "hit") + "</g>")
    a, b = 100 / n, 100 * .5 / T
    css = f"""
.ink{{fill:{c['ink']}}}.mute{{fill:{c['mute']}}}.hit,.hitdot{{fill:{c['hit']}}}.query,.qdot{{fill:{c['query']}}}.dot{{fill:{c['dot']}}}
.rule{{stroke:{c['line']};stroke-width:1}}.link{{stroke:{c['hit']};stroke-width:2.2;fill:none}}.ring{{fill:none;stroke:{c['query']};stroke-width:1.4;opacity:.55}}
.q{{opacity:0;animation:show {T}s infinite}}.off{{animation:hide {T}s infinite}}.link{{animation:draw {T}s infinite}}
@keyframes grow{{0%{{transform:scale(0)}}{b*1.9:.2f}%{{transform:scale(1.05)}}{b*2.6:.2f}%,100%{{transform:scale(1)}}}}
.disc{{animation:grow {T}s infinite cubic-bezier(.2,.8,.3,1)}}
@keyframes show{{0%,{a-b:.2f}%{{opacity:1}}{a:.2f}%,{100-b:.2f}%{{opacity:0}}100%{{opacity:1}}}}
@keyframes hide{{0%,{a-b:.2f}%{{opacity:0}}{a:.2f}%,{100-b:.2f}%{{opacity:1}}100%{{opacity:0}}}}
@keyframes draw{{0%{{stroke-dashoffset:var(--l)}}{b*1.8:.2f}%,{a:.2f}%{{stroke-dashoffset:0}}{a+.01:.2f}%,100%{{stroke-dashoffset:var(--l)}}}}
""" + "".join(f".q{k},.off{k},.q{k} .link{{animation-delay:{k*step - (T if k else 0)}s}}.q{k} .disc{{animation-delay:calc({k*step - (T if k else 0)}s + var(--d))}}" for k in range(n)) + """
@media (prefers-reduced-motion:reduce){.q,.off,.link,.disc{animation:none}.q0{opacity:1}.off0{opacity:0}}"""
    title = f"Akanksha Mathpati, AI Engineer and Data Scientist. {MOTTO} A map of my projects answering three searches."
    return svg(W, H, title, css, discs + o, c["bg"])

def svg(W, H, title, css, body, bg):
    px, py = (22, 26) if W < 500 else (34, 34)
    r = f'x="{-px}" y="{-py}" width="{W+2*px}" height="{H+2*py}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-px} {-py} {W+2*px} {H+2*py}" width="{W+2*px}" height="{H+2*py}" role="img">'
            f'<title>{title}</title><style>{css}</style><clipPath id="c"><rect {r} rx="14"/></clipPath>'
            f'<g clip-path="url(#c)"><rect {r} fill="{bg}"/>{"".join(body)}</g></svg>')

# ---------- how I build ----------
def pipeline(theme, mobile):
    c = THEMES[theme]; o = []
    S = {"src": ("Documents", "parse, chunk"), "bm": ("BM25", "exact terms"), "vec": ("Embeddings", "meaning"),
         "rr": ("Rerank", "best evidence"), "gen": ("Generate", "typed output"), "ver": ("Verify", "claim by claim"), "hum": ("Review", "by a person")}
    if mobile:
        W, H = 400, 500
        P = dict(src=(200, 40), bm=(95, 130), vec=(305, 130), rr=(200, 220), gen=(200, 300), ver=(200, 380), hum=(200, 460)); fs, ss = 18, 14
        bw, bh = 150, 54
        E = [("src", "bm", "M200 67V85H95V103"), ("src", "vec", "M200 67V85H305V103"), ("bm", "rr", "M95 157V175H200V193"), ("vec", "rr", "M305 157V175H200V193"),
             ("rr", "gen", "M200 247V273"), ("gen", "ver", "M200 327V353"), ("ver", "hum", "M200 407V433")]
        loop, lt = "M275 380H322V300H275", (332, 336, "start")
        flow = ["M200 40V85H95V175H200V460", "M200 40V85H305V175H200V460"]
    else:
        W, H = 840, 210
        P = dict(src=(58, 95), bm=(204, 50), vec=(204, 140), rr=(350, 95), gen=(490, 95), ver=(630, 95), hum=(774, 95)); fs, ss = 17, 13.5
        bw, bh = 114, 54
        E = [("src", "bm", "M115 95H131V50H147"), ("src", "vec", "M115 95H131V140H147"), ("bm", "rr", "M261 50H277V95H293"), ("vec", "rr", "M261 140H277V95H293"),
             ("rr", "gen", "M407 95H433"), ("gen", "ver", "M547 95H573"), ("ver", "hum", "M687 95H717")]
        loop, lt = "M630 122V168H490V122", (560, 191, "middle")
        flow = ["M58 95H131V50H277V95H774", "M58 95H131V140H277V95H774"]
    o += [f'<path class="edge" d="{d}"/>' for *_, d in E]
    o.append(f'<path class="edge back" d="{loop}"/>')
    o.append(f'<path class="hit" d="{"M275 300l9 -5v10z" if mobile else "M490 122l-5 9h10z"}"/>')
    o += [f'<circle class="pulse" r="4.5"><animateMotion dur="7s" repeatCount="indefinite" path="{d}"/></circle>' for d in flow]
    o.append(f'<circle class="pulse gold" r="4.5"><animateMotion dur="3.5s" repeatCount="indefinite" path="{loop}"/></circle>')
    if mobile:
        o += [t(TEXT, "retry,", 330, 335, ss, "hit"), t(TEXT, "capped", 330, 352, ss, "hit")]
    else:
        o.append(t(TEXT, "unsupported claim: retry, with a cap", *lt[:2], ss, "hit", lt[2]))
    for k, (x, y) in P.items():
        o.append(f'<rect class="box{" key" if k == "ver" else ""}" x="{x-bw/2}" y="{y-bh/2}" width="{bw}" height="{bh}" rx="6" style="fill:{STAGE[theme][k]}"/>')
        o += [t(BOLD, S[k][0], x, y - 2, fs, "dark" if k == "ver" else "ink", "middle"), t(TEXT, S[k][1], x, y + 17, ss, "dark" if k == "ver" else "ink", "middle")]
    css = f""".ink{{fill:{c['ink']}}}.mute{{fill:{c['mute']}}}.hit{{fill:{c['hit']}}}.dark{{fill:#2A0A45}}
.edge{{fill:none;stroke:{c['dot']};stroke-width:1.5}}.back{{stroke:{c['hit']};stroke-dasharray:4 4}}.pulse{{fill:{c['query']}}}.gold{{fill:{c['hit']}}}
@media (prefers-reduced-motion:reduce){{.pulse{{display:none}}}}"""
    return svg(W, H, "Documents, then BM25 and embeddings in parallel, rerank, generate, verify with a capped retry loop, then human review.", css, o, c["bg"])

# ---------- closing stripes ----------
def stripes(theme):
    c = THEMES[theme]; W, H = 908, 120; cols = ["#C2185B", "#FF4F8B", "#FF8A1F", "#FFD23F", "#FFF4E3"]
    o = []
    for i, col in enumerate(cols):
        def wave(a):
            y = 24 + i * 18
            return f"M-20 {y+a}C150 {y-a*1.6} 300 {y-a*1.6} 454 {y}S760 {y+a*1.6} 930 {y-a}"
        o.append(f'<path fill="none" stroke="{col}" stroke-width="18.5" d="{wave(14)}"><animate attributeName="d" dur="9s" repeatCount="indefinite" '
                 f'calcMode="spline" keyTimes="0;.5;1" keySplines=".4 0 .6 1;.4 0 .6 1" values="{wave(14)};{wave(-14)};{wave(14)}"/></path>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
            f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{c["bg"]}"/>{"".join(o)}</g></svg>')

# ---------- achievements ----------
WALL = [   # art, title, two lines of detail, tile colours: ground, shape 1, shape 2, text
    ("medal", "Gold Medalist", ["Ranked first in the university,", "BTech, 9.99 / 10"], ("#FFD23F", "#FF8A1F", "#C2185B", "#2A0A45")),
    ("rosette", "Best in Show", ["UChicago data science capstone,", "with HERE Technologies"], ("#C2185B", "#FF8A1F", "#FFD23F", "#FFF4E3")),
    ("circle", "Women in tech", ["Founder and chair,", "RAIT ACM Women Chapter"], ("#5E1A78", "#FF4F8B", "#FFD23F", "#FFF4E3")),
    ("voice", "Top 1000 Speaker", ["Super Speaker,", "Season 2, India"], ("#00696E", "#FFD23F", "#7FE3D4", "#FFF4E3")),
    ("paper", "IEEE author", ["Published research on", "detecting cyberbullying"], ("#FF9A8A", "#C2185B", "#FFF4E3", "#2A0A45")),
    ("copy", "Copyright holder", ["MedsXplore, registered with", "the Government of India"], ("#33409A", "#7FE3D4", "#FF8A1F", "#FFF4E3")),
]
def art(kind, x, y, a, b, g):
    """Artwork centred on x, y, about 100 units wide."""
    C = lambda r, f, dx=0, dy=0, e="": f'<circle cx="{x+dx:.1f}" cy="{y+dy:.1f}" r="{r}" fill="{f}" {e}/>'
    if kind == "medal":
        return (f'<path fill="{b}" d="M{x-34} {y-90}h26l22 62h-26zM{x+34} {y-90}h-26l-22 62h26z"/>' + C(44, a, 0, 8) + C(35, g, 0, 8) + C(28, b, 0, 8)
                + t(DISPLAY, "1", x, y + 24, 44, "cream", "middle"))
    if kind == "rosette":
        pet = "".join(C(15, a if i % 2 else b, 38 * math.cos(i * math.pi / 6), 38 * math.sin(i * math.pi / 6)) for i in range(12))
        star = "L".join(f"{x+(20 if i%2==0 else 8.5)*math.sin(i*math.pi/5):.1f} {y-(20 if i%2==0 else 8.5)*math.cos(i*math.pi/5):.1f}" for i in range(10))
        return f'<g class="spin" style="transform-origin:{x}px {y}px">{pet}</g>' + C(33, "#FFF4E3") + f'<path fill="{g}" d="M{star}z"/>'
    if kind == "circle":      # people around a shared table
        out = C(47, "none", e=f'stroke="{b}" stroke-width="3"')
        ring = "".join(C(13, a if i % 2 else b, 47 * math.sin(i * math.pi / 3), -47 * math.cos(i * math.pi / 3)) for i in range(6))
        return f'<g class="spin" style="transform-origin:{x}px {y}px">{out}{ring}</g>' + C(20, "#FFF4E3") + C(10, a)
    if kind == "voice":
        return "".join(f'<rect class="bar" style="transform-origin:{x}px {y}px;animation-delay:{-i*.37:.2f}s" x="{x-52+i*15.5:.1f}" y="{y-h/2}" width="10" height="{h}" rx="5" fill="{a if i%2 else b}"/>'
                       for i, h in enumerate((30, 62, 92, 50, 100, 70, 36)))
    if kind == "paper":
        lines = "".join(f'<rect x="{x-24}" y="{y-14+i*13}" width="{w}" height="5" fill="{a}"/>' for i, w in enumerate((48, 40, 48, 28)))
        return f'<rect x="{x-28}" y="{y-54}" width="72" height="94" fill="{a}"/><rect x="{x-38}" y="{y-44}" width="76" height="94" fill="{b}"/><rect x="{x-24}" y="{y-32}" width="30" height="10" fill="#FF8A1F"/>{lines}'
    return C(50, b) + C(40, a) + C(30, g) + (f'<path fill="none" stroke="#FFF4E3" stroke-width="7" stroke-linecap="round" d="M{x+11} {y-10}A15 15 0 1 0 {x+11} {y+10}"/>')

def wall(theme, mobile):
    cols, tw, th, gap = (1, 400, 76, 8) if mobile else (3, 296, 84, 10)
    rows = math.ceil(len(WALL) / cols); W = cols * tw + (cols - 1) * gap; H = rows * th + (rows - 1) * gap; o = []
    for i, (kind, title, sub, (g, a, b, ink)) in enumerate(WALL):
        x, y = (i % cols) * (tw + gap), (i // cols) * (th + gap)
        o.append(f'<clipPath id="k{i}"><rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="12"/></clipPath><g clip-path="url(#k{i})"><rect x="{x}" y="{y}" width="{tw}" height="{th}" fill="{g}"/>')
        ax, ay, tx, ty, k = (x + 44, y + 38, x + 92, y + 29, .5) if mobile else (x + 41, y + 42, x + 80, y + 32, .52)
        ts, ss = (21, 14.5) if mobile else (20, 13.5)
        o.append(f'<g transform="translate({ax} {ay}) scale({k})">{art(kind, 0, 0, a, b, g)}</g>')
        o.append(f'<g fill="{ink}">' + t(DISPLAY, title, tx, ty, ts, "") + t(TEXT, sub[0], tx, ty + 19, ss, "") + t(TEXT, sub[1], tx, ty + 35, ss, "") + "</g></g>")
    css = """.cream{fill:#FFF4E3}.spin{animation:spin 40s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
.bar{animation:bar 1.9s ease-in-out infinite alternate}@keyframes bar{from{transform:scaleY(.45)}to{transform:scaleY(1)}}
@media (prefers-reduced-motion:reduce){.spin,.bar{animation:none}}"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>'
            + ". ".join(f"{t_}: {' '.join(d)}" for _, t_, d, _ in WALL) + f'</title><style>{css}</style>{"".join(o)}</svg>')
for m in (False, True):   # one version: the tiles carry their own colour, so they suit both themes
    (OUT / f"wall{'-mobile' if m else ''}.svg").write_text(wall("dark", m))

for th in THEMES:
    (OUT / f"stripes-{th}.svg").write_text(stripes(th))
    for m in (False, True):
        sfx = f"{th}{'-mobile' if m else ''}.svg"
        (OUT / f"map-{sfx}").write_text(hero(th, m)); (OUT / f"pipeline-{sfx}").write_text(pipeline(th, m))
if __name__ == "__main__":
    for (q, _), s, top in zip(QUERIES, SCORES, TOP):
        print(q, "->", [(list(PROJECTS)[i], round(float(s[i]), 2)) for i in top])
