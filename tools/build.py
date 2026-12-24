"""Builds the profile panels in assets/. Standard library only.

    python tools/build.py

Edit the content below and run it again. The Suzeu tag, date, size and
fingerprint are read from GitHub on every run, and every linked repo is checked.
Lettering is outlined from IBM Plex Mono (SIL Open Font License 1.1).
"""
import json
import math
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = "usmaanimran"

# ── content ──────────────────────────────────────────────────────────────────

DOSSIER = [  # key, value (one string per line on narrow screens)
    ("BASE", ["Colombo, Sri Lanka"]),
    ("STUDY", ["Computer science, IIT"]),
    ("FIELD", ["Machine learning,", "autonomous systems"]),
    ("ALSO", ["The occasional CTF"]),
]
INDEX = [  # asset name, repo, label, line (37 characters at most), language
    ("handoff", "handoff.io", "handoff.io", "Reads a repo, writes the handoff.", "TypeScript"),
    ("vectorlock", "vectorLock-mvp", "vectorLock", "Routes a simulated fleet. A* in C.", "C, TypeScript"),
    ("vita", "VIta_ALpha-", "VIta Alpha", "Scores Sri Lankan news for risk.", "Python"),
    ("sync", "Sync", "Sync", "Social network, ranks its own feed.", "TypeScript"),
]
RELEASES = "suzeu-releases"
RECORD = [  # event, type, result
    ("Codemania V6.0", "National final", "9th overall"),
    ("IEEEXtreme 19.0", "24 hours", "Top 10% globally"),
    ("CyberQuest 2026", "CTF", "26th"),
    ("ModelX", "AI/ML", "University finalist"),
]
CHANNELS = [("linkedin", "LINKEDIN", "↗"), ("releases", "SUZEU RELEASES", "↓"), ("source", "SOURCE", "↗")]

# ── palette ──────────────────────────────────────────────────────────────────

BG, BONE, ASH, SLATE, LINE, RED = "#0b0e13", "#e9e6de", "#959ba5", "#767d89", "#2b313a", "#c4483d"

# ── drawing ──────────────────────────────────────────────────────────────────

GLYPHS = json.loads((ROOT / "tools/glyphs.json").read_text(encoding="utf-8"))
WIDE, NARROW = 846, 340  # GitHub's README column on desktop, and about a phone's


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


class Panel:
    def __init__(self, w, h, edges="tblr"):
        self.w, self.h, self.body, self.used, self.css = w, h, [], {}, ""
        # bleeds past the edge so stacked panels never show a seam
        self.add(f'<path fill="{BG}" d="M-4 -4H{n(w + 4)}V{h + 4}H-4z"/>')
        r, b = w - .5, h - .5
        sides = {"t": f"M0 .5H{n(w)}", "b": f"M0 {b}H{n(w)}", "l": f"M.5 0V{h}", "r": f"M{n(r)} 0V{h}"}
        self.path("".join(sides[e] for e in edges), LINE)
        for v, y, s in (("t", 5.5, 1), ("b", b - 5, -1)):  # corner brackets, inset
            for e, x, q in (("l", 5.5, 1), ("r", r - 5, -1)):
                if v in edges and e in edges:
                    self.path(f"M{n(x)} {n(y + 8 * s)}V{n(y)}H{n(x + 8 * q)}", ASH)

    def add(self, s):
        self.body.append(s)

    def path(self, d, stroke, width=1, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}"{extra}/>')

    def text(self, x, y, s, size=14, fill=BONE, weight=400, anchor="start", track=0):
        step = 600 + track * 1000 / size
        width = (len(s) * step - track * 1000 / size) * size / 1000
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        uses = []
        for i, c in enumerate(s):
            if c != " ":
                gid = f"{'a' if weight == 400 else 'b'}{ord(c):x}"
                self.used[gid] = GLYPHS[str(weight)][c]
                uses.append(f'<use href="#{gid}" x="{n(i * step)}"/>')
        k = f"{size / 1000:.4f}".rstrip("0")
        self.add(f'<g aria-label="{s}" fill="{fill}" transform="translate({n(x)} {n(y)}) scale({k} -{k})">{"".join(uses)}</g>')
        return x + width

    def head(self, number, title, note, pad):
        small = self.w == NARROW
        end = self.text(pad, 27, f"[ {number} // {title} ]", 11 if small else 12, BONE, 500, track=.4 if small else 1)
        start = self.w - pad
        if note:
            start -= len(note) * (6.3 if small else 7.6) + 14
            self.text(self.w - pad, 27, note, 10.5 if small else 11, SLATE, anchor="end", track=0 if small else 1)
        if start - end > 30:
            self.path(f"M{n(end + 14)} 23.5H{n(start)}", LINE)

    def save(self, name, wide=None):
        defs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in sorted(self.used.items()))
        css = f"\n<style>{self.css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if self.css else ""
        suffix = "" if (self.w == WIDE if wide is None else wide) else "-narrow"
        (ROOT / "assets" / f"{name}{suffix}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(self.w)}" height="{self.h}" viewBox="0 0 {n(self.w)} {self.h}" preserveAspectRatio="none">'
            f"{css}\n<defs>{defs}</defs>\n" + "\n".join(self.body) + "\n</svg>\n", encoding="utf-8", newline="\n")


# ── hero ─────────────────────────────────────────────────────────────────────

MORSE = dict(A=".-", E=".", G="--.", H="....", I="..", K="-.-", L=".-..", M="--", N="-.", O="---", T="-")
WATER = "TALKINGTOTHEMOON"
ORBIT = "nobody"


def morse_dash(letter):
    """Path length and dash array: a dot is 1, a dash is 3, a gap is 1."""
    code = MORSE[letter]
    if code == ".":
        return 3, "0 1 1 1"
    units = [u for c in code for u in (1, 1 if c == "." else 3)][1:]
    return sum(units), " ".join(map(str, units))


def polar(r, deg):
    a = math.radians(deg - 90)
    return f"{n(r * math.cos(a))} {n(r * math.sin(a))}"


def hero(w):
    wide = w == WIDE
    h, cx, cy, s, pad = (580, 423, 168, 1, 28) if wide else (452, 170, 138, .7, 16)
    bar = h - (62 if wide else 74)
    p = Panel(w, h)
    p.css = (".w path{animation:d 9s ease-in-out calc(var(--i)*-.6s) infinite}@keyframes d{50%{opacity:.35}}"
             ".r{animation:r 240s linear infinite}.q{animation:r 180s linear infinite reverse}@keyframes r{to{transform:rotate(360deg)}}"
             f".s{{animation:s 14s linear infinite}}@keyframes s{{0%{{transform:translateY(-90px)}}70%,to{{transform:translateY({bar}px)}}}}"
             ".b{animation:b 3.2s ease-in-out infinite}@keyframes b{50%{opacity:.25}}")
    slope, y0, y1 = .6, cy + 78 * s, cy + 300 * s
    cell = w / (18 if wide else 10)
    p.add(f'<defs><radialGradient id="glow"><stop stop-color="#aab4c4" stop-opacity=".17"/><stop offset=".45" stop-color="#7d8899" stop-opacity=".05"/><stop offset="1" stop-color="#7d8899" stop-opacity="0"/></radialGradient>'
          f'<linearGradient id="sweep" x2="0" y2="1"><stop stop-color="{BONE}" stop-opacity="0"/><stop offset="1" stop-color="{BONE}" stop-opacity=".05"/></linearGradient>'
          f'<pattern id="grid" width="{n(cell)}" height="{n(cell)}" patternUnits="userSpaceOnUse"><path d="M0 .5H{n(cell)}M.5 0V{n(cell)}" stroke="{BONE}" stroke-opacity=".045"/></pattern>'
          f'<pattern id="crt" width="4" height="3" patternUnits="userSpaceOnUse"><path d="M0 .5H4" stroke="{BONE}" stroke-opacity=".028"/></pattern>'
          f'<mask id="sky"><path fill="#fff" d="M0 0H{w}V{h}H0z"/><path d="M{cx} {n(cy)}L{n(cx + (h - cy) * slope * 1.09)} {h}H{n(cx - (h - cy) * slope * 1.09)}z"/><circle cx="{cx}" cy="{cy}" r="{n(66 * s)}" fill="#fff"/></mask>'
          f'<clipPath id="frame"><path d="M1 1H{w - 1}V{bar}H1z"/></clipPath></defs>')
    p.add(f'<g clip-path="url(#frame)"><path fill="url(#grid)" d="M0 0H{w}V{bar}H0z"/><circle cx="{cx}" cy="{cy}" r="{n(300 * s)}" fill="url(#glow)"/>')

    # orbits, eye and reticle: everything here gives way to the pyramid
    lid, half = 104 * s, 226 * s
    bow = (half ** 2 + lid ** 2) / (2 * lid)
    p.add(f'<g mask="url(#sky)"><g transform="translate({cx} {cy})" fill="none" stroke="{BONE}">')
    for r, o in ((66, .5), (92, .22), (150, .13), (212, .1), (286, .07)):
        p.add(f'<circle r="{n(r * s)}" stroke-opacity="{o}"/>')
    p.add(f'<circle r="{n(97 * s)}" stroke-opacity=".4" stroke-width="{n(5 * s)}" pathLength="360" stroke-dasharray=".7 4.3" stroke-dashoffset=".35"/>')
    p.add(f'<circle r="{n(100 * s)}" stroke-opacity=".75" stroke-width="{n(11 * s)}" pathLength="360" stroke-dasharray=".8 29.2" stroke-dashoffset=".4"/>')
    for q in (1, -1):  # two lids, drawn only near the corners
        p.add(f'<path stroke-opacity=".34" pathLength="100" stroke-dasharray="21 58 21 0" d="M{n(-half)} 0A{n(bow)} {n(bow)} 0 0 {(q + 1) // 2} {n(half)} 0"/>')
    bits = "".join(f"{ord(c):08b}" for c in ORBIT)
    arc, r = 360 / len(bits), 124 * s
    d = "".join(f"M{polar(r, i * arc + .8)}A{n(r)} {n(r)} 0 0 1 {polar(r, (i + 1) * arc - .8)}" for i, b in enumerate(bits) if b == "1")
    p.add(f'<g class="r"><path stroke-opacity=".42" stroke-width="{n(2.4 * s)}" d="{d}"/><circle r="{n(1.8 * s)}" cy="{n(-r - 7 * s)}" fill="{BONE}" fill-opacity=".8" stroke="none"/></g>')
    inner, reach = 142 * s, (cx - pad - 8 if wide else cx - 14)
    ticks = "".join(f"M{q * x:.0f} -{t}V{t}" for q in (1, -1) for i, x in enumerate(range(int(half + 22 * s), int(reach), 11)) for t in ((4 if i % 4 == 0 else 2),))
    p.add(f'<path stroke-opacity=".32" d="M{n(half + 8 * s)} 0H{n(reach)}M{n(-half - 8 * s)} 0H{n(-reach)}M0 {n(-inner)}V{n(-cy + 16)}{ticks}"/>')
    p.add("</g></g>")

    # aperture and moon
    p.add(f'<g transform="translate({cx} {cy})"><g class="q" fill="none" stroke="{BONE}" stroke-opacity=".42">')
    ri, ro = 41 * s, 66 * s
    lean = math.degrees(math.acos(ri / ro))
    p.add(f'<path d="{"".join(f"M{polar(ro, a)}L{polar(ri, a + lean)}" for a in range(0, 360, 40))}"/></g>')
    r1, r2, o = 28 * s, 25.2 * s, 1.7 * s
    p.add(f'<circle r="{n(34 * s)}" fill="{BG}"/><path fill="{BONE}" fill-rule="evenodd" d="M{n(-r1)} 0a{n(r1)} {n(r1)} 0 1 0 {n(2 * r1)} 0a{n(r1)} {n(r1)} 0 1 0 {n(-2 * r1)} 0z'
          f'M{n(-r2 - .8 * s)} {n(-o)}a{n(r2)} {n(r2)} 0 1 0 {n(2 * r2)} 0a{n(r2)} {n(r2)} 0 1 0 {n(-2 * r2)} 0z"/></g>')

    # the water
    rows, y, last = [], y0, len(WATER) - 1
    gaps = [9.5 + 8.5 * i / last for i in range(last)]
    fit = (y1 - y0) / sum(gaps)
    for i, c in enumerate(WATER):
        half_row, (length, dash) = (y - cy) * slope, morse_dash(c)
        rows.append(f'<path style="--i:{i}" d="M{n(cx - half_row)} {n(y)}h{n(2 * half_row)}" pathLength="{length}" stroke-dasharray="{dash}" stroke-width="{n((1.1 + 1.7 * i / last) * (1 if wide else .85))}"/>')
        if i in (3, 7, 11, 15):
            p.text(cx + half_row * 1.09 + 10 * s, y + 3, f"{i + 1:02}", 9 if wide else 8, SLATE)
        y += gaps[i] * fit if i < last else 0
    p.add(f'<g class="w" fill="none" stroke="{BONE}">{"".join(rows)}</g>')
    foot = y1 + 16 * s
    a, b = (y0 - 8 * s - cy) * slope * 1.09, (foot - cy) * slope * 1.09
    p.path(f"M{n(cx - a)} {n(y0 - 8 * s)}L{n(cx - b)} {n(foot)}H{n(cx + b)}L{n(cx + a)} {n(y0 - 8 * s)}", BONE, 1, ' stroke-opacity=".26"')
    p.add(f'<g class="s"><path fill="url(#sweep)" d="M0 0H{w}V90H0z"/><path stroke="{BONE}" stroke-opacity=".16" d="M0 90H{w}"/></g>')
    p.add(f'<path fill="url(#crt)" d="M0 0H{w}V{bar}H0z"/></g>')

    # telemetry and title block
    size, t = (11, .8) if wide else (9.5, 0)
    top = 36 if wide else 26
    p.text(pad, top, "COLOMBO // 06.92°N 79.86°E" if wide else "06.92°N 79.86°E", size, ASH, track=t)
    end = p.w - pad
    p.text(end, top, "ACCESS: PUBLIC", size, ASH, anchor="end", track=t)
    p.add(f'<circle class="b" cx="{n(end - 14 * (size * .6 + t) - 8)}" cy="{n(top - size * .35)}" r="{3 if wide else 2.6}" fill="{RED}"/>')
    p.path(f"M0 {bar + .5}H{w}", LINE)
    if wide:
        p.text(cx, bar + 39, "USMAAN IMRAN", 20, BONE, 500, "middle", 11)
    else:
        p.text(cx, bar + 33, "USMAAN IMRAN", 15, BONE, 500, "middle", 8)
    low = bar + (36 if wide else 58)
    p.text(pad, low, "OPENED 2024.05.24", size, SLATE, track=t)
    p.text(end, low, "SIGNAL: 16 ROWS", size, SLATE, anchor="end", track=t)
    p.save("hero")


# ── sections ─────────────────────────────────────────────────────────────────

def dossier(w):
    wide = w == WIDE
    lines = sum(1 if wide else len(v) for _, v in DOSSIER)
    p = Panel(w, 190 if wide else 132 + 23 * lines)
    p.css = ".c{animation:c 1.3s steps(1) infinite}@keyframes c{50%{opacity:0}}"
    pad = 24 if wide else 16
    p.head("01", "DOSSIER", "1 SUBJECT", pad)
    if wide:
        p.text(pad, 82, "$ whoami", 14, ASH)
        p.text(pad, 118, USER, 26, BONE, 500)
        end = p.text(pad, 154, "$", 14, ASH)
        p.path("M282.5 62V164", LINE)
        x, y, step, value_x, size = 312, 79, 27, 420, 14
    else:
        p.text(pad, 66, "$ whoami", 12.5, ASH)
        end = p.text(pad, 94, USER, 21, BONE, 500) - 2
        p.path(f"M{pad} 110.5H{w - pad}", LINE)
        x, y, step, value_x, size = pad, 135, 23, 84, 13
    p.add(f'<rect class="c" x="{n(end + 8)}" y="{142 if wide else 78}" width="{8 if wide else 10}" height="{15 if wide else 18}" fill="{BONE}"/>')
    for key, value in DOSSIER:
        end = p.text(x, y, key, 11 if wide else 10.5, SLATE, track=1)
        p.path(f"M{n(end + 9)} {y - 3.5}H{value_x - 10}", SLATE, 1, ' stroke-dasharray="1 5" stroke-opacity=".8"')
        for line in ([" ".join(value)] if wide else value):
            p.text(value_x, y, line, size)
            y += step
    p.save("dossier")


def index(w):
    wide = w == WIDE
    pad = 24 if wide else 16
    p = Panel(w, 42, "tlr")
    p.head("02", "INDEX", f"{len(INDEX)} ENTRIES", pad)
    p.save("index-head")
    for i, (asset, _, label, line, language) in enumerate(INDEX, 1):
        p = Panel(w, 56 if wide else 66, "lr")
        p.path(f"M{pad} .5H{w - pad}", LINE)
        if wide:
            p.text(pad, 33, f"{i:02}", 12, SLATE)
            p.text(66, 34, label, 16, BONE, 500)
            p.text(216, 33.5, line, 14, ASH)
            p.text(766, 33, language, 12, SLATE, anchor="end")
            p.text(w - pad, 33.5, "[↗]", 14, BONE, anchor="end")
        else:
            p.text(pad, 28, f"{i:02}", 11, SLATE)
            p.text(44, 28, label, 15, BONE, 500)
            p.text(44, 49, line, 12.3, ASH)
            p.text(w - pad, 28, "[↗]", 13, BONE, anchor="end")
        p.save(f"index-{asset}")
    p = Panel(w, 42, "blr")
    p.path(f"M{pad} .5H{w - pad}", LINE)
    p.text(pad, 26, "// additional repos unlisted", 12 if wide else 11, SLATE)
    p.save("index-foot")


def release(w, r):
    wide = w == WIDE
    pad = 24 if wide else 16
    p = Panel(w, 206 if wide else 256)
    p.css = ".b{animation:b 3.2s ease-in-out infinite}@keyframes b{50%{opacity:.25}}"
    p.head("03", "RELEASE DROP — SUZEU", r["tag"] if wide else "", pad)
    bars = lambda x, y, gap, high: p.path("".join(f"M{n(x + i * gap)} {y}v-{n(2 + int(c, 16) / 15 * high)}" for i, c in enumerate(r["sha"])), ASH, 1, ' stroke-opacity=".75"')
    if wide:
        p.add(f'<circle class="b" cx="{pad + 4}" cy="87" r="4" fill="{RED}"/>')
        end = p.text(pad + 20, 97, "SUZEU", 29, BONE, 500, track=3)
        p.text(end + 16, 97, "// ANDROID CLIENT", 14, ASH, track=1)
        p.text(pad + 20, 126, "Music client for Android. Distributed as an APK.", 14, ASH)
        p.add(f'<path d="M632.5 66.5H821.5V124.5H632.5z" fill="{BONE}" fill-opacity=".045" stroke="{SLATE}"/>')
        for x, y, a, b in ((632.5, 66.5, 1, 1), (821.5, 66.5, -1, 1), (632.5, 124.5, 1, -1), (821.5, 124.5, -1, -1)):
            p.path(f"M{x} {y + 9 * b}V{y}H{x + 9 * a}", BONE)
        p.text(727, 100, "[ ↓ RELEASES ]", 14, BONE, 500, "middle", .6)
        p.path(f"M{pad} 154.5H{w - pad}", LINE)
        x = pad
        for key, value in (("TAG", r["tag"]), ("DATED", r["date"]), ("SIZE", r["size"])):
            x = p.text(x, 184, key, 11, SLATE, track=1) + 9
            x = p.text(x, 184, value, 13, BONE) + 30
        bars(w - pad - 63 * 5, 187, 5, 14)
    else:
        p.add(f'<circle class="b" cx="{pad + 4}" cy="65" r="3.6" fill="{RED}"/>')
        end = p.text(pad + 18, 73, "SUZEU", 23, BONE, 500, track=2)
        p.text(end + 11, 73, "// ANDROID CLIENT", 11.5, ASH)
        p.text(pad, 99, "Music client for Android, as an APK.", 13, ASH)
        for x, key, value in ((pad, "TAG", r["tag"]), (112, "DATED", r["date"]), (w - pad - 58, "SIZE", r["size"])):
            p.text(x, 128, key, 9.5, SLATE, track=1)
            p.text(x, 145, value, 12.5, BONE)
        bars(pad + .5, 176, (w - 2 * pad - 1) / 63, 13)
        p.add(f'<path d="M{pad}.5 192.5H{w - pad - .5}V238.5H{pad}.5z" fill="{BONE}" fill-opacity=".045" stroke="{SLATE}"/>')
        for x, y, a, b in ((pad + .5, 192.5, 1, 1), (w - pad - .5, 192.5, -1, 1), (pad + .5, 238.5, 1, -1), (w - pad - .5, 238.5, -1, -1)):
            p.path(f"M{x} {y + 9 * b}V{y}H{x + 9 * a}", BONE)
        p.text(w / 2, 220.5, "[ ↓ RELEASES ]", 14, BONE, 500, "middle", .6)
    p.save("release")


def record(w):
    wide = w == WIDE
    pad, step = (24, 34) if wide else (16, 46)
    top = 82 if wide else 46
    p = Panel(w, top + step * len(RECORD) + (8 if wide else 4))
    p.head("04", "RECORD", f"{len(RECORD)} ENTRIES", pad)
    if wide:
        for x, label, anchor in ((66, "EVENT", "start"), (330, "TYPE", "start"), (w - pad, "RESULT", "end")):
            p.text(x, 68, label, 11, SLATE, anchor=anchor, track=1)
    for i, (event, kind, result) in enumerate(RECORD):
        y = top + i * step
        p.path(f"M{pad} {y + .5}H{w - pad}", LINE)
        base = y + (22 if wide else 21)
        p.text(pad, base, f"{i + 1:02}", 12 if wide else 11, SLATE)
        p.text(66 if wide else 44, base, event, 14 if wide else 13)
        p.text(w - pad, base, result, 14 if wide else 13, BONE, 500, "end")
        if wide:
            end = p.text(330, base, kind, 14, ASH)
            p.path(f"M{n(end + 14)} {base - 3.5}H{n(w - pad - len(result) * 8.4 - 14)}", SLATE, 1, ' stroke-dasharray="1 5" stroke-opacity=".7"')
        else:
            p.text(44, base + 16, kind, 10.5, SLATE)
    p.save("record")


def channels(w):
    wide = w == WIDE
    pad = 24 if wide else 16
    p = Panel(w, 42, "tlr")
    p.head("05", "CHANNELS", f"{len(CHANNELS)} OUT", pad)
    p.save("channels-head")
    cell = w / len(CHANNELS)
    for i, (asset, label, arrow) in enumerate(CHANNELS):
        p = Panel(cell, 58 if wide else 64, "b" + ("l" if i == 0 else "") + ("r" if i == len(CHANNELS) - 1 else ""))
        p.path(f"M0 .5H{n(cell)}", LINE)
        if i:
            p.path(f"M.5 0V{p.h}", LINE)
        if wide:
            p.text(pad, 34, label, 13, BONE, 500, track=1)
            p.text(cell - pad, 34, f"[{arrow}]", 14, ASH, anchor="end")
        else:
            p.text(cell / 2, 28, label, 11, BONE, 500, "middle")
            p.text(cell / 2, 48, f"[{arrow}]", 12, ASH, anchor="middle")
        p.save(f"channel-{asset}", wide)


# ── live data ────────────────────────────────────────────────────────────────

def api(path):
    with urllib.request.urlopen(f"https://api.github.com/repos/{USER}/{path}", timeout=20) as reply:
        return json.load(reply)


def latest_release():
    r = api(f"{RELEASES}/releases/latest")
    apk = next(a for a in r["assets"] if a["name"].endswith(".apk"))
    return {"tag": r["tag_name"], "date": r["published_at"][:10].replace("-", "."),
            "size": f"{apk['size'] / 2**20:.0f} MB", "sha": apk["digest"].removeprefix("sha256:")}


if __name__ == "__main__":
    for repo in [r for _, r, *_ in INDEX] + [RELEASES]:
        assert api(repo)["full_name"] == f"{USER}/{repo}", f"{repo} was renamed"
    suzeu = latest_release()
    (ROOT / "assets").mkdir(exist_ok=True)
    for width in (WIDE, NARROW):
        hero(width), dossier(width), index(width), release(width, suzeu), record(width), channels(width)
    print(f"Suzeu {suzeu['tag']}, {suzeu['date']}, {suzeu['size']}")
