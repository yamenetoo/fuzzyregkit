"""Generate the fuzzyregkit logos (docs/logo/*.svg, *.png) for the Python and R editions.

The language badge is plain lettering on a neutral shape: the official Python and R logos are
trademarks of their owners and are deliberately not reproduced.
Usage: python tools/make_logo.py   (needs cairosvg)
"""
import base64
import io
import pathlib

import cairosvg

OUT = pathlib.Path(__file__).resolve().parents[1] / "docs" / "logo"
OUT.mkdir(parents=True, exist_ok=True)
ASSETS = OUT / "assets"


def _img(path, size=420):
    """Upscale a user-supplied logo (LANCZOS) and return a PNG data URI."""
    from PIL import Image
    im = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


FONT = "DejaVu Sans, Liberation Sans, Arial, sans-serif"
NAVY, BLUE, ORANGE = "#0b2a5b", "#0b5ebf", "#f5a623"


def svg(lang: str, accent: str) -> str:
    badge = {"Python": ("Py", "#2b6cb0", "#f2c230"), "R": ("R", "#5c6f8a", "#9db4d3"), "Python & R": ("Py", "#2b6cb0", "#f2c230")}[lang]
    def one(cx, cy, r, txt, c1, c2, fs):
        gid = "badge-r" if txt == "R" else "badge-python"
        return (f'<g id="{gid}"><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#g{txt})"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fff" stroke-width="10"/>'
                f'<text x="{cx}" y="{cy + fs * 0.35:.0f}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="{fs}" fill="{c2}">{txt}</text></g>')
    if lang == "Python & R" and (ASSETS / "python-28px.png").exists():
        def pic(cx, cy, d, gid, f):
            return f'<g id="{gid}"><image x="{cx - d / 2}" y="{cy - d / 2}" width="{d}" height="{d}" href="{_img(ASSETS / f)}"/></g>'
        badges = pic(1235, 365, 210, "badge-python", "python-28px.png") + pic(515, 190, 210, "badge-r", "r-28px.png")
    elif lang == "Python & R":
        badges = one(1235, 365, 105, "Py", "", "#f2c230", 92) + one(515, 190, 105, "R", "", "#9db4d3", 110)
    elif lang == "R":
        badges = one(1235, 365, 105, "R", "", "#9db4d3", 110)
    else:
        badges = one(1235, 365, 105, "Py", "", "#f2c230", 92)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1536 1024" width="1536" height="1024">
<defs>
  <linearGradient id="gb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5aa0f2" stop-opacity=".75"/><stop offset="1" stop-color="#cfe3fb" stop-opacity=".25"/></linearGradient>
  <linearGradient id="go" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ORANGE}" stop-opacity=".8"/><stop offset="1" stop-color="#fde4b8" stop-opacity=".25"/></linearGradient>
  <linearGradient id="band" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#79b0f4" stop-opacity=".25"/><stop offset="1" stop-color="#79b0f4" stop-opacity=".55"/></linearGradient>
  <linearGradient id="gPy" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2b6cb0"/><stop offset="1" stop-color="{NAVY}"/></linearGradient><linearGradient id="gR" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5c6f8a"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
</defs>
<rect width="1536" height="1024" fill="#fff"/>
<!-- swooshes -->
<path d="M340 300 C230 400 235 540 360 585 C560 640 900 600 1130 440 C960 530 640 590 420 560 C300 540 270 430 340 300Z" fill="{NAVY}"/>
<path d="M915 135 C1100 70 1300 70 1335 190 C1350 250 1320 280 1295 300 C1330 220 1290 150 1180 125 C1100 108 990 115 915 135Z" fill="{NAVY}"/>
<!-- axes -->
<path d="M388 520 V190" stroke="{NAVY}" stroke-width="7" fill="none"/><path d="M370 200 L388 150 L406 200Z" fill="{NAVY}"/>
<path d="M388 522 H1060" stroke="{NAVY}" stroke-width="7" fill="none"/><path d="M1050 504 L1092 522 L1050 540Z" fill="{NAVY}"/>
<text x="296" y="215" font-family="{FONT}" font-style="italic" font-size="64" fill="{NAVY}">ỹ</text>
<text x="1104" y="556" font-family="{FONT}" font-style="italic" font-size="64" fill="{NAVY}">x</text>
<!-- trapezoidal fuzzy numbers -->
<path d="M408 520 L500 270 H556 L690 520Z" fill="url(#gb)" stroke="#4d93e8" stroke-width="3"/>
<path d="M535 520 L650 218 H730 L880 520Z" fill="url(#gb)" stroke="#4d93e8" stroke-width="3" opacity=".9"/>
<path d="M690 520 L820 160 H880 L1035 520Z" fill="url(#go)" stroke="{ORANGE}" stroke-width="3"/>
<g stroke-dasharray="9 8" stroke-width="3"><path d="M530 270 V520" stroke="#4d93e8"/><path d="M700 215 V520" stroke="#4d93e8"/><path d="M855 160 V520" stroke="{ORANGE}"/></g>
<!-- band and regression curve -->
<path d="M398 420 C560 410 700 330 860 285 C960 258 1030 215 1092 172 V348 C1030 330 960 330 860 350 C700 395 560 500 398 500Z" fill="url(#band)"/>
<path d="M398 465 C560 465 650 410 740 358 C830 310 910 275 990 261 C1030 254 1060 250 1092 247" stroke="{NAVY}" stroke-width="6" fill="none"/>
<g fill="{NAVY}"><circle cx="517" cy="453" r="12"/><circle cx="650" cy="399" r="12"/><circle cx="740" cy="358" r="12"/><circle cx="868" cy="298" r="12"/><circle cx="990" cy="261" r="12"/></g>
<!-- language badge(s) (neutral, not the official logos) -->
{badges}
<!-- wordmark -->
<text x="170" y="790" font-family="{FONT}" font-weight="bold" font-size="215" letter-spacing="-6"><tspan fill="{NAVY}">fuzzy</tspan><tspan fill="{BLUE}">regkit</tspan></text>
<path d="M160 866 H250" stroke="{NAVY}" stroke-width="4"/><path d="M1286 866 H1376" stroke="{NAVY}" stroke-width="4"/>
<text x="768" y="884" text-anchor="middle" font-family="{FONT}" font-size="54" fill="{NAVY}">Fuzzy Regression in {lang.replace('&', '&amp;')}</text>
</svg>"""


for lang, tag in (("Python", "python"), ("R", "r"), ("Python & R", "python-r")):
    s = svg(lang, BLUE)
    (OUT / f"logo-{tag}.svg").write_text(s)
    cairosvg.svg2png(bytestring=s.encode(), write_to=str(OUT / f"logo-{tag}.png"), output_width=1536)
    cairosvg.svg2png(bytestring=s.encode(), write_to=str(OUT / f"logo-{tag}-small.png"), output_width=400)
print("logos written to", OUT)
