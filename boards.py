"""
Picture versions of the #crew-roster cards (roster and professions), drawn with Pillow.

The tracker builds plain data (crews, professions) and these functions turn it into PNG bytes.
If Pillow is missing, `available()` is False and the tracker falls back to the text cards.
"""
import io
import os

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:  # pragma: no cover - fallback path
    Image = None

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "art", "fonts")

CLASS_COLOR = {
    "Warrior": (199, 156, 110), "Paladin": (245, 140, 186), "Hunter": (171, 212, 115), "Rogue": (255, 245, 105),
    "Priest": (240, 240, 240), "Shaman": (0, 112, 222), "Mage": (105, 204, 240), "Warlock": (148, 130, 201),
    "Druid": (255, 125, 10),
}
GOLD = (222, 184, 95)
TAN = (190, 160, 110)
TEXT = (238, 233, 222)
SOFT = (196, 190, 180)
DIM = (150, 142, 132)
CARD = (37, 34, 31)
EDGE = (88, 64, 40)
ROLE_COLOR = {"TANK": (110, 160, 230), "HEAL": (110, 205, 125)}
GROUP_COLOR = {"Crafting": (196, 132, 64), "Gathering": (96, 160, 92), "Secondary": (120, 120, 150)}


def available():
    return Image is not None and os.path.exists(os.path.join(FONT_DIR, "DejaVuSans.ttf"))


def _font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def _fonts(s):
    return {
        "title": _font("DejaVuSerif-Bold.ttf", int(46 * s)),
        "sub": _font("DejaVuSerif-Bold.ttf", int(22 * s)),
        "stats": _font("DejaVuSans.ttf", int(21 * s)),
        "statsb": _font("DejaVuSans-Bold.ttf", int(21 * s)),
        "crew": _font("DejaVuSerif-Bold.ttf", int(26 * s)),
        "rank": _font("DejaVuSans.ttf", int(17 * s)),
        "main": _font("DejaVuSans-Bold.ttf", int(24 * s)),
        "mainsub": _font("DejaVuSans.ttf", int(17 * s)),
        "alt": _font("DejaVuSans.ttf", int(20 * s)),
        "altsub": _font("DejaVuSans.ttf", int(16 * s)),
        "badge": _font("DejaVuSans-Bold.ttf", int(21 * s)),
        "badgesm": _font("DejaVuSans-Bold.ttf", int(17 * s)),
        "tag": _font("DejaVuSans-Bold.ttf", int(15 * s)),
        "foot": _font("DejaVuSans.ttf", int(16 * s)),
        "prof": _font("DejaVuSans-Bold.ttf", int(19 * s)),
        "who": _font("DejaVuSans.ttf", int(19 * s)),
        "whob": _font("DejaVuSans-Bold.ttf", int(19 * s)),
    }


def _frame(w, h):
    im = Image.new("RGB", (w, h), (24, 22, 20))
    d = ImageDraw.Draw(im)
    for y in range(h):  # faint rock gradient, darker at the top like looking down a shaft
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=(22 + int(10 * t), 20 + int(8 * t), 19 + int(4 * t)))
    for i, col in enumerate([(66, 42, 24), (108, 70, 40), (142, 96, 56), (108, 70, 40), (66, 42, 24)]):
        d.rectangle([i * 3, i * 3, w - 1 - i * 3, h - 1 - i * 3], outline=col, width=3)
    # corner bolts
    for cx, cy in [(22, 22), (w - 23, 22), (22, h - 23), (w - 23, h - 23)]:
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(150, 120, 70), outline=(70, 50, 30))
    return im, d


def _pickaxe(d, x, y, s, col):
    """A small pickaxe: handle plus curved head."""
    d.line([(x - 12 * s, y + 12 * s), (x + 10 * s, y - 10 * s)], fill=(140, 100, 60), width=max(2, int(4 * s)))
    d.arc([x - 4 * s, y - 22 * s, x + 26 * s, y + 8 * s], 200, 320, fill=col, width=max(2, int(5 * s)))


def _header(d, w, s, f, title, stats):
    d.text((w // 2, int(64 * s)), title, font=f["title"], fill=GOLD, anchor="mm")
    tw = d.textlength(title, font=f["title"])
    _pickaxe(d, w // 2 - tw / 2 - 40 * s, int(66 * s), s, (190, 190, 200))
    _pickaxe(d, w // 2 + tw / 2 + 28 * s, int(66 * s), s, (190, 190, 200))
    d.text((w // 2, int(112 * s)), "Short Shaft Mining Co", font=f["sub"], fill=TAN, anchor="mm")
    # stats line: pairs of (bold value, label)
    parts = []
    for val, label in stats:
        parts += [(str(val), f["statsb"], TEXT), (" " + label, f["stats"], SOFT), ("     ", f["stats"], SOFT)]
    parts = parts[:-1]
    total = sum(d.textlength(t, font=fo) for t, fo, _ in parts)
    x = w / 2 - total / 2
    for t, fo, col in parts:
        d.text((x, int(152 * s)), t, font=fo, fill=col, anchor="lm")
        x += d.textlength(t, font=fo)
    d.line([(int(70 * s), int(184 * s)), (w - int(70 * s), int(184 * s))], fill=(112, 82, 46), width=2)
    return int(208 * s)


def _fit(d, text, font, maxw):
    if d.textlength(text, font=font) <= maxw:
        return text
    while text and d.textlength(text + "…", font=font) > maxw:
        text = text[:-1]
    return text + "…"


def render_roster(crews, stats, scale=1.0):
    """
    crews: [{"name": "Joe", "rank": "The Big Shaft", "chars": [{"level", "name", "cls", "spec", "role", "away"}]}]
    The first character of each crew is drawn large (the main). Returns PNG bytes.
    """
    s = scale
    f = _fonts(s)
    w = int(1200 * s)
    cols = 2
    gap = int(24 * s)
    margin = int(56 * s)
    colw = (w - 2 * margin - gap * (cols - 1)) // cols
    pad = int(24 * s)

    def crew_h(c):
        return int((70 + 66 + 36 * (len(c["chars"]) - 1) + 20) * s)

    rows = [crews[i:i + cols] for i in range(0, len(crews), cols)]
    body = sum(max(crew_h(c) for c in r) + gap for r in rows)
    h = int(208 * s) + body + int(50 * s)
    im, d = _frame(w, h)
    y = _header(d, w, s, f, "CREW ROSTER", stats)
    for r in rows:
        rh = max(crew_h(c) for c in r)
        for i, crew in enumerate(r):
            x = margin + i * (colw + gap)
            d.rounded_rectangle([x, y, x + colw, y + rh], int(10 * s), fill=CARD, outline=EDGE, width=2)
            d.text((x + pad, y + int(20 * s)), crew["name"].upper(), font=f["crew"], fill=GOLD)
            if crew.get("rank"):
                d.text((x + colw - pad, y + int(28 * s)), crew["rank"], font=f["rank"], fill=(176, 154, 120), anchor="ra")
            d.line([(x + pad, y + int(58 * s)), (x + colw - pad, y + int(58 * s))], fill=(72, 56, 40), width=1)
            cy = y + int(72 * s)
            for j, ch in enumerate(crew["chars"]):
                main = j == 0
                col = CLASS_COLOR.get(ch.get("cls"), (160, 160, 160))
                bw, bh = (int(50 * s), int(38 * s)) if main else (int(40 * s), int(28 * s))
                d.rounded_rectangle([x + pad, cy, x + pad + bw, cy + bh], int(6 * s), fill=col)
                d.text((x + pad + bw / 2, cy + bh / 2), str(ch.get("level") or "?"),
                       font=f["badge"] if main else f["badgesm"], fill=(22, 20, 18), anchor="mm")
                nx = x + pad + bw + int(12 * s)
                tag = ch.get("role") or (f"away {ch['away']}d" if ch.get("away") else "")
                tagw = d.textlength(tag, font=f["tag"]) + int(10 * s) if tag else 0
                room = x + colw - pad - nx - tagw
                sub = " ".join(p for p in (ch.get("spec"), ch.get("cls")) if p)
                if main:
                    d.text((nx, cy - int(1 * s)), _fit(d, ch["name"], f["main"], room), font=f["main"], fill=TEXT)
                    d.text((nx, cy + int(27 * s)), _fit(d, sub, f["mainsub"], room), font=f["mainsub"], fill=DIM)
                else:
                    name = _fit(d, ch["name"], f["alt"], room)
                    d.text((nx, cy + int(1 * s)), name, font=f["alt"], fill=SOFT)
                    nw = d.textlength(name, font=f["alt"]) + int(10 * s)
                    if nw + int(40 * s) < room:
                        d.text((nx + nw, cy + int(5 * s)), _fit(d, sub, f["altsub"], room - nw), font=f["altsub"], fill=(132, 125, 116))
                if tag:
                    d.text((x + colw - pad, cy + int((9 if main else 6) * s)), tag, font=f["tag"],
                           fill=ROLE_COLOR.get(tag, (150, 140, 130)), anchor="ra")
                cy += int((66 if main else 36) * s)
        y += rh + gap
    d.text((w // 2, h - int(30 * s)), "Main first, alts below", font=f["foot"], fill=(128, 118, 104), anchor="mm")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def render_professions(groups, stats, scale=1.0):
    """
    groups: [("Crafting", [("Alchemy", [("Pwanage", 271), ...]), ...]), ("Gathering", ...), ("Secondary", ...)]
    One row per profession: a colored label, then who has it, highest skill first. Returns PNG bytes.
    """
    s = scale
    f = _fonts(s)
    w = int(1200 * s)
    margin = int(56 * s)
    pad = int(22 * s)
    labelw = int(212 * s)
    line_h = int(30 * s)
    inner = w - 2 * margin - 2 * pad - labelw - int(14 * s)

    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))

    def wrap(people):
        lines, cur, cw = [], [], 0
        for name, skill in people:
            piece = [(name + " ", f["who"]), (str(skill), f["whob"])]
            pw = sum(probe.textlength(t, font=fo) for t, fo in piece)
            sep = probe.textlength("   ·   ", font=f["who"]) if cur else 0
            if cur and cw + sep + pw > inner:
                lines.append(cur)
                cur, cw, sep = [], 0, 0
            cur.append(piece)
            cw += sep + pw
        if cur:
            lines.append(cur)
        return lines or [[]]

    laid = [(g, [(p, wrap(people)) for p, people in profs]) for g, profs in groups if profs]
    body = 0
    for g, profs in laid:
        body += int(56 * s) + sum(len(l) * line_h + int(14 * s) for _, l in profs) + int(18 * s)
    h = int(208 * s) + body + int(50 * s)
    im, d = _frame(w, h)
    y = _header(d, w, s, f, "WORKSHOP", stats)
    for g, profs in laid:
        gh = int(56 * s) + sum(len(l) * line_h + int(14 * s) for _, l in profs)
        d.rounded_rectangle([margin, y, w - margin, y + gh], int(10 * s), fill=CARD, outline=EDGE, width=2)
        d.text((margin + pad, y + int(16 * s)), g.upper(), font=f["crew"], fill=GOLD)
        cy = y + int(56 * s)
        for prof, lines in profs:
            col = GROUP_COLOR.get(g, (120, 120, 120))
            d.rounded_rectangle([margin + pad, cy, margin + pad + labelw, cy + line_h - int(4 * s)], int(6 * s), fill=col)
            d.text((margin + pad + labelw / 2, cy + (line_h - int(4 * s)) / 2), prof, font=f["prof"], fill=(20, 18, 16), anchor="mm")
            for li, line in enumerate(lines):
                x = margin + pad + labelw + int(14 * s)
                ly = cy + li * line_h + (line_h - int(4 * s)) / 2
                for k, piece in enumerate(line):
                    if k:
                        d.text((x, ly), "   ·   ", font=f["who"], fill=(96, 88, 78), anchor="lm")
                        x += d.textlength("   ·   ", font=f["who"])
                    for t, fo in piece:
                        d.text((x, ly), t, font=fo, fill=TEXT if fo is f["whob"] else SOFT, anchor="lm")
                        x += d.textlength(t, font=fo)
            cy += len(lines) * line_h + int(14 * s)
        y += gh + int(18 * s)
    d.text((w // 2, h - int(30 * s)), "Highest skill first", font=f["foot"], fill=(128, 118, 104), anchor="mm")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()
