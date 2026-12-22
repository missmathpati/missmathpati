"""Draws the images on my profile.  pip install fonttools uharfbuzz && python assets/build.py"""
import io, math, random
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
CORAL, PINK, VIOLET, AQUA, INK, MUTE = "#FF8A5C", "#FF5C9A", "#9B7BFF", "#5FE0F0", "#FFFFFF", "#A9BACB"
ACHIEVEMENTS = [
    ("Award", "Best in Show", "Chosen over every UChicago", "data science capstone team", CORAL),
    ("Academics", "Gold Medalist", "Rank 1 of 120 in", "computer engineering", PINK),
    ("Leadership", "Founder & Chairperson", "First ACM Women chapter", "at my university", VIOLET),
    ("Speaking", "Top 1000 Speaker", "Picked from thousands across", "India, Super Speaker Season 2", AQUA),
    ("Research", "Published in IEEE", "Detecting cyberbullying with", "machine learning", CORAL),
    ("Invention", "Copyright holder", "MedsXplore, registered with", "the Government of India", PINK),
]

class Face:
    """Text becomes outlines, so it looks the same everywhere."""
    def __init__(self, name):
        f = TTFont(OUT / "source" / name); f.flavor = None; b = io.BytesIO(); f.save(b)
        self.tt, self.gs, self.order, self.upm = f, f.getGlyphSet(), f.getGlyphOrder(), f["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(b.getvalue()))
    def shape(self, s):
        buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(self.hb, buf)
        return list(zip(buf.glyph_infos, buf.glyph_positions))
    def __call__(self, s, x, y, size, fill, end=False, track=0):
        k = size / self.upm; g = self.shape(s)
        if end: x -= sum(p.x_advance * k + track for _, p in g)
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for i, p in g:
            self.gs[self.order[i.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y))); x += p.x_advance * k + track
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'
BOLD, TEXT = Face("manrope-700.woff"), Face("manrope-500.woff")

def svg(W, H, title, defs, css, body):
    title = title.replace("&", "&amp;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H+12}" width="{W}" height="{H+12}" role="img"><title>{title}</title><defs>'
            f'<clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0A0E1A"/><stop offset="1" stop-color="#0D2438"/></linearGradient>{defs}</defs>'
            f'<style>{css}</style><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{"".join(body)}</g></svg>')

def smooth(a, b, t):
    t = min(1, max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t)

def thread(j, n, box, phase):
    """One line: wanders in a knot on the left, then falls into step with the others."""
    x0, y0, x1, y1 = box; W, H = x1 - x0, y1 - y0; R = random.Random(j * 31 + 5)
    p = [R.uniform(0, math.tau) for _ in range(4)]; f = [R.uniform(2.2, 4.6) for _ in range(4)]
    u = j / (n - 1) - .5; pts = []; N = 64
    for i in range(N + 1):
        t = i / N; knot = 1 - smooth(.30, .66, t); inn = smooth(0, .10, t)
        x = x0 + W * (.02 + .30 * smooth(0, .42, t) + .74 * smooth(.30, 1, t) * t)
        x += knot * W * .135 * (math.sin(math.tau * f[0] * t + p[0] + phase) + .45 * math.sin(math.tau * f[1] * 1.6 * t + p[1]))
        y = (y0 + y1) / 2 + knot * H * .33 * (math.sin(math.tau * f[2] * t + p[2] - phase * .8) + .42 * math.sin(math.tau * f[3] * 1.7 * t + p[3]))
        calm = smooth(.34, .74, t); ribbon = math.sin(2.1 + t * 5.2 + phase * .5)
        y += calm * (u * H * (.16 + .42 * abs(ribbon) * (1 - .55 * t)) + H * .15 * math.sin(t * 5.4 + phase * .35 - .6))
        pts.append((x, y))
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for a, b in zip(pts[1:], pts[2:]): d += f"Q{a[0]:.0f} {a[1]:.0f} {(a[0]+b[0])/2:.1f} {(a[1]+b[1])/2:.1f}"
    return d + f"L{pts[-1][0]:.0f} {pts[-1][1]:.1f}"

def hero(mobile):
    W, H = (400, 400) if mobile else (846, 360); n = 26 if mobile else 38
    box = (30, 168, W + 60, H - 22) if mobile else (70, 138, W + 90, H - 26)
    defs = f'<linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" x2="{W}">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in ((0, CORAL), (.22, PINK), (.48, VIOLET), (.75, AQUA), (1, "#C8F7FF"))) + "</linearGradient>"
    o = ['<g fill="none" stroke="url(#g)" stroke-linecap="round">']
    for j in range(n):
        s = [thread(j, n, box, q) for q in (0, .55, 1.1)]
        o.append(f'<path stroke-width="{1.5 if j%5==0 else 1}" opacity="{.95 if j%5==0 else .55}" d="{s[0]}"><animate attributeName="d" dur="16s" repeatCount="indefinite" calcMode="spline" keyTimes="0;.25;.5;.75;1" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1" values="{s[0]};{s[1]};{s[2]};{s[1]};{s[0]}"/></path>')
    o.append("</g>")
    if mobile:
        o += [BOLD("Akanksha Mathpati", 24, 54, 34, INK, track=-.6), TEXT("AI Engineer & Data Scientist", 25, 86, 19, MUTE), BOLD("Embark. Embrace. Empower.", 25, 118, 17, AQUA)]
    else:
        o += [BOLD("Akanksha Mathpati", 36, 70, 44, INK, track=-.9), TEXT("AI Engineer & Data Scientist", 38, 104, 20, MUTE), BOLD("Embark. Embrace. Empower.", W - 36, 104, 18, AQUA, end=True)]
    return svg(W, H, "Akanksha Mathpati, AI Engineer & Data Scientist. Embark. Embrace. Empower. A tangle of coloured lines settles into one clear stream.", defs, "", o)

def achievements(mobile):
    cols, cw, ch, W = (2, 200, 124, 400) if mobile else (3, 270, 122, 846); px, py = (22, 14) if mobile else (36, 16); H = ch * (6 // cols) + py + 6; o = []
    for i, (k, t, a, b, c) in enumerate(ACHIEVEMENTS):
        x, y = px + (i % cols) * (cw - (6 if mobile else 0)), py + (i // cols) * ch; s = 12.4 if mobile else 14.5
        o += [BOLD(k, x, y + 26, 13 if mobile else 14, c), BOLD(t, x, y + 52, 15.6 if mobile else 20, INK, track=-.2), TEXT(a, x, y + 75, s, MUTE), TEXT(b, x, y + 94, s, MUTE)]
    return svg(W, H, "Achievements. " + ". ".join(f"{t}: {a} {b}" for _, t, a, b, _ in ACHIEVEMENTS), "", "", o)

PROJECTS = [
    ("50,000+ people", "Phoenix AI", ["The University of Chicago's AI platform.", "I worked on finding the right answer in", "a sea of policy documents."], AQUA),
    ("54% to 82% expert agreement", "Nevara", ["Turns sales calls into coaching reports,", "tested against expert coaches until the", "two lined up."], PINK),
    ("Best in Show, UChicago capstone", "Map freshness, with HERE", ["Finds the places on a map that have", "quietly gone out of date."], CORAL),
    ("In progress at ChiEAC", "IEP and 504 plan assistant", ["AI agents that work together to check a", "student's support plan against policy", "and disability law."], VIOLET),
]
def line(d, c, w=1.4, o=1, extra=""): return f'<path fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}" stroke-linecap="round" d="{d}"{extra}/>'
def dot(x, y, r, c, inner=""): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}">{inner}</circle>'
def travel(d, c, dur, begin=0, r=3): return f'<circle r="{r}" fill="{c}"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{d}"/></circle>'

def art(n, W, H):
    """A small moving picture of what each project does, W by H."""
    R = random.Random(n + 3); o = []
    if n == 0:                                   # many questions, one answer
        ex, ey = W - 62, H / 2
        for j in range(22):
            y = 8 + j * (H - 16) / 21; d = f"M-4 {y:.1f}C{W*.42:.0f} {y:.1f} {W*.5:.0f} {ey} {ex} {ey}"
            o.append(line(d, (VIOLET, AQUA, PINK)[j % 3], 1.2, .6))
            if j % 4 == 1: o.append(travel(d, "#E9FBFF", 4.5, -j * .7, 2.4))
        o += [f'<circle cx="{ex}" cy="{ey}" r="11" fill="none" stroke="{AQUA}" stroke-width="1.5"><animate attributeName="r" values="10;24" dur="2.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".9;0" dur="2.6s" repeatCount="indefinite"/></circle>', dot(ex, ey, 8, "#E9FBFF")]
    elif n == 1:                                 # two judgements that come into line
        def wave(side, k): 
            pts = [(x, H / 2 + side * 27 * (1 - smooth(.1, .85, x / W)) + (1 - .55 * smooth(.2, .9, x / W)) * 13 * math.sin(x / 21 + side * .9 * (1 - smooth(.2, .8, x / W)) + k)) for x in range(-4, int(W) + 9, 8)]
            return "M" + "L".join(f"{x} {y:.1f}" for x, y in pts)
        for side, c in ((-1, PINK), (1, AQUA)):
            v = [wave(side, k * math.tau / 8) for k in range(9)]
            for w, op in ((9, .13), (2.4, 1)):
                o.append(line(v[0], c, w, op)[:-2] + f'><animate attributeName="d" dur="7s" repeatCount="indefinite" values="{";".join(v)}"/></path>')
    elif n == 2:                                 # a city, with stale places found
        for k in range(9): o.append(line(f"M{k*W/8-30:.0f} {H+4}L{k*W/8+34:.0f} -4", "#4B7A96", 1, .5))
        for k in range(4): o.append(line(f"M-4 {14+k*30}C{W*.3:.0f} {4+k*30} {W*.6:.0f} {30+k*30} {W+4} {12+k*30}", "#4B7A96", 2.2 if k == 1 else 1, .55))
        k = 0
        for a in range(8):
            for b in range(3):
                x, y = 26 + a * (W - 50) / 7 + R.uniform(-9, 9), 20 + b * 35 + R.uniform(-6, 6)
                if (a, b) in ((1, 1), (4, 0), (5, 2), (7, 1)):
                    o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="none" stroke="{CORAL}" stroke-width="1.8"><animate attributeName="r" values="5;18" dur="3.2s" begin="{-k*.8}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="3.2s" begin="{-k*.8}s" repeatCount="indefinite"/></circle>' + dot(x, y, 5, CORAL)); k += 1
                else: o.append(dot(x, y, 2.8, "#7FB9CE"))
    else:                                        # agents that weave into one plan
        cs = (CORAL, PINK, VIOLET, AQUA)
        for j, c in enumerate(cs):
            pts = []
            for x in range(-4, int(W) + 9, 8):
                t_ = x / W; amp = 38 * (1 - smooth(.55, .95, t_)); pts.append((x, H / 2 + amp * math.sin(x / 34 + j * math.tau / 4) + (j - 1.5) * 5 * smooth(.6, .95, t_)))
            d = "M" + "L".join(f"{x} {y:.1f}" for x, y in pts); o += [line(d, c, 2.6, .95), travel(d, "#FFFFFF", 6, -j * 1.5, 3.4)]
    return "".join(o)

def work(mobile):
    cols, cw, ch, gap = (1, 400, 256, 12) if mobile else (2, 416, 262, 14); W = cols * cw + (cols - 1) * gap; rows = 4 // cols; H = rows * ch + (rows - 1) * gap; ah = 108; o = []
    for i, (res, name, desc, c) in enumerate(PROJECTS):
        x, y = (i % cols) * (cw + gap), (i // cols) * (ch + gap); tx = 24; ty = ah + (28 if mobile else 34); step = 20 if mobile else 21
        o.append(f'<g transform="translate({x} {y})" clip-path="url(#k)"><rect width="{cw}" height="{ch}" fill="url(#bg)"/>{art(i, cw, ah)}'
                 + BOLD(res, tx, ty, 14, c) + BOLD(name, tx, ty + 28, 21, INK, track=-.3) + "".join(TEXT(l, tx, ty + 53 + q * step, 15, MUTE) for q, l in enumerate(desc)) + "</g>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H+12}" width="{W}" height="{H+12}" role="img"><title>' + ". ".join(f"{n}: {' '.join(d)} {r}" for r, n, d, _ in PROJECTS) +
            f'</title><defs><clipPath id="k"><rect width="{cw}" height="{ch}" rx="12"/></clipPath><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0A0E1A"/><stop offset="1" stop-color="#0D2438"/></linearGradient></defs>{"".join(o)}</svg>')

TOOLS = [
    ("Explore", ["Python", "SQL", "R", "PySpark", "BigQuery", "Tableau"], CORAL),
    ("Model", ["PyTorch", "TensorFlow", "scikit-learn", "XGBoost", "NLP"], PINK),
    ("Build", ["LangGraph", "LangChain", "Azure OpenAI", "Vertex AI", "RAG", "Agents"], "#C084FC"),
    ("Evaluate", ["MLflow", "RAGAS", "LLM as judge", "Expert review", "Error analysis"], "#8FA8FF"),
    ("Ship", ["FastAPI", "Docker", "AWS", "Azure", "GCP", "GitHub Actions"], AQUA),
]
def tools(mobile):
    W, H = (400, 470) if mobile else (846, 292); n = 9; o = []; paths = []
    xs = [92 + i * 162 for i in range(5)]
    for j in range(n):                           # loose at the start, one line by the end
        u = j / (n - 1) - .5; pts = []; L = H if mobile else W
        for a in range(-6, L + 13, 9):
            t_ = a / L; loose = 1 - smooth(.05, .95, t_)
            off = loose * (13 if mobile else 25) * math.sin(a / 27 + j * 2.1) * (.4 + abs(u) * 1.3) + u * (5 if mobile else 8)
            pts.append((34 + off, a) if mobile else (a, 58 + off + 7 * math.sin(a / 120)))
        paths.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)); o.append(line(paths[-1], "url(#g)", 1.4, .75))
    o += [travel(paths[j], "#FFFFFF", 9, -b, 2.8) for j, b in ((1, 0), (4, 3), (7, 6))]
    for i, (stage, names, c) in enumerate(TOOLS):
        if mobile:
            y = 48 + i * 88; o += [dot(34, y, 13, "#0B1422"), dot(34, y, 8, c), BOLD(stage, 74, y + 6, 19, INK)]
            o += [TEXT(", ".join(names[k:k + 3]) + ("," if k == 0 else ""), 74, y + 29 + (k // 3) * 20, 14.5, MUTE) for k in (0, 3)]
        else:
            x = xs[i] - 56; y = 58 + 7 * math.sin((x + 9) / 120)
            o += [dot(x + 9, y, 14, "#0B1422"), dot(x + 9, y, 9, c), BOLD(stage, x, 122, 20, INK, track=-.2)] + [TEXT(t_, x, 150 + k * 22.5, 15, MUTE) for k, t_ in enumerate(names)]
    ax = 'x1="0" x2="0" y1="0" y2="%d"' % H if mobile else 'x1="0" x2="%d"' % W
    defs = f'<linearGradient id="g" gradientUnits="userSpaceOnUse" {ax}>' + "".join(f'<stop offset="{k/4}" stop-color="{c}"/>' for k, (_, _, c) in enumerate(TOOLS)) + "</linearGradient>"
    return svg(W, H, "How I work, and the tools I use. " + ". ".join(f"{a}: {', '.join(b)}" for a, b, _ in TOOLS), defs, "", o)

for m in (False, True):
    s = "-mobile" if m else ""
    (OUT / f"hero{s}.svg").write_text(hero(m)); (OUT / f"achievements{s}.svg").write_text(achievements(m))
    (OUT / f"work{s}.svg").write_text(work(m)); (OUT / f"tools{s}.svg").write_text(tools(m))
