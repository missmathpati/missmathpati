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
    ("Award", "Best in Show", "UChicago Capstone Showcase", "", CORAL),
    ("Academics", "Gold Medalist", "Rank 1 of 120, B.Tech", "Computer Engineering", PINK),
    ("Leadership", "Founder & Chairperson", "RAIT ACM Women Chapter", "", VIOLET),
    ("Speaking", "Top 1000 Speaker", "Super Speaker Season 2", "", AQUA),
    ("Research", "Published in IEEE", "Detecting cyberbullying with", "machine learning", CORAL),
    ("Invention", "Copyright holder", "MedsXplore, copyrighted by", "Government of India", PINK),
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
        o += [BOLD(k, x, y + 26, 13 if mobile else 14, c), BOLD(t, x, y + 52, 15.6 if mobile else 20, INK, track=-.2), TEXT(a, x, y + 75, s, MUTE)] + ([TEXT(b, x, y + 94, s, MUTE)] if b else [])
    return svg(W, H, "Achievements. " + ". ".join(f"{t}: {a} {b}".strip() for _, t, a, b, _ in ACHIEVEMENTS), "", "", o)

def line(d, c, w=1.4, o=1, extra=""): return f'<path fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}" stroke-linecap="round" d="{d}"{extra}/>'
def dot(x, y, r, c, inner=""): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}">{inner}</circle>'
def travel(d, c, dur, begin=0, r=3): return f'<circle r="{r}" fill="{c}"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{d}"/></circle>'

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
    (OUT / f"tools{s}.svg").write_text(tools(m))
