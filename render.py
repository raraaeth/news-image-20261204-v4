"""Render 'The World in One Day - Friday 4 December 2026' as one 1024x1024 PNG.

Version 4 treatment: brighter paper, larger and bolder lead headlines,
larger and richer lead scenes, 24 stories total with a looser grid.
All scenes are drawn with PIL primitives - editorial illustrations,
not photographs. Deterministic: same input data, same bytes out.
"""

import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

NOTO = "/usr/share/fonts/truetype/noto/"
SERIF = NOTO + "NotoSerif-Regular.ttf"
SERIF_B = NOTO + "NotoSerif-Bold.ttf"
SERIF_X = NOTO + "NotoSerif-ExtraBold.ttf"
SERIF_I = NOTO + "NotoSerif-Italic.ttf"
SANS = NOTO + "NotoSans-Regular.ttf"
SANS_B = NOTO + "NotoSans-Bold.ttf"
SANS_SB = NOTO + "NotoSans-SemiBold.ttf"
SANS_X = NOTO + "NotoSans-ExtraBold.ttf"

_font_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


# palette - bright newspaper treatment
PAPER = (250, 245, 231)
CARD = (255, 254, 248)
CARD_LINE = (196, 178, 138)
INK = (24, 34, 46)
MUTE = (96, 104, 112)
NAVY = (23, 54, 88)
NAVY2 = (18, 42, 70)
GOLD = (201, 162, 39)
GOLD_L = (240, 214, 130)
RED = (178, 40, 32)
DARKRED = (128, 30, 26)
CREAM = (253, 246, 223)
CHIP = {
    "CONFIRMED": (24, 116, 62),
    "OFFICIAL": (44, 78, 110),
    "CLAIM": (178, 116, 20),
    "TODAY": (110, 70, 160),
}

_probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def tw(text, font):
    return _probe.textlength(text, font=font)


def wrap(text, font, width):
    """Greedy word wrap by pixel width."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(text, path, start, minimum, width):
    """Largest size <= start whose single line fits width."""
    size = start
    while size > minimum and tw(text, F(path, size)) > width:
        size -= 1
    return F(path, size)


def vgrad(size, top, bottom):
    """Vertical gradient image of (w, h)."""
    w, h = size
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(round(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(0, i), (w, i)], fill=c)
    return img


def hgrad(size, left, right):
    w, h = size
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    for i in range(w):
        t = i / max(1, w - 1)
        c = tuple(round(left[k] + (right[k] - left[k]) * t) for k in range(3))
        d.line([(i, 0), (i, h)], fill=c)
    return img


# ---------------------------------------------------------------- stories
# (num, badge, region, headline, deck, why, sources, status, scene key)
HEROES = [
    (1, "DAY OF MOURNING", "UKRAINE · WAR",
     "Kyiv holds Day of Mourning, Zelenskyy seeks interceptors",
     "Kyiv mourns Friday after three days of Russian strikes killed 13, "
     "including at an Obolon mall.",
     "Air-defence gaps leave cities exposed.",
     "BBC · AL JAZEERA · GUARDIAN", "CONFIRMED", "kyiv"),
    (2, "DAWN RETURN", "EAST ASIA · DIPLOMACY",
     "Kim Jong Un returns home after China state visit",
     "KCNA confirmed Kim crossed home by armoured train at dawn Friday, "
     "after Xi Jinping talks in Beijing.",
     "Closer Beijing\u2013Pyongyang ties rattle Seoul and Tokyo.",
     "KCNA · YONHAP", "OFFICIAL", "train"),
    (3, "HORMUZ LIVE", "IRAN · STRAIT OF HORMUZ",
     "Tehran claims more tankers hit sea mines in Hormuz",
     "IRGC claimed a tanker hit a naval mine on a covert exit and caught "
     "fire; monitors have not verified it.",
     "Risks a fifth of global seaborne oil under US blockade.",
     "AL JAZEERA · REUTERS", "CLAIM", "hormuz"),
]

GRID = [
    (4, "13:30 UTC", "UNITED STATES · ECONOMY",
     "Markets await US Nov jobs report",
     "~90k payrolls and 4.1% jobless forecast; Fed reads it last.",
     "The print steers the Fed decision.",
     "BLS · CNBC", "TODAY", "jobs"),
    (5, "24-HR STRIKE", "ITALY · LABOUR",
     "General strike halts rail, transit & schools",
     "Grassroots unions stage a nationwide Friday walkout.",
     "Pay and austerity anger boils over.",
     "ANSA · REUTERS", "CONFIRMED", "strike"),
    (6, "COURT RULING", "AUSTRALIA · COURTS",
     "Woolworths discounts ruled illusory",
     "Grocer hiked prices briefly before 'Prices Dropped' claims.",
     "A warning to every supermarket shelf.",
     "ABC · GUARDIAN", "OFFICIAL", "woolworths"),
    (7, "\u20ac112BN HIT", "EUROPE · CLIMATE",
     "Extreme weather to cost Europe \u20ac112bn",
     "ECB-linked study: heat and floods could cost \u20ac304bn by 2029.",
     "Climate losses now move economies.",
     "GUARDIAN · LE MONDE", "OFFICIAL", "weather"),
    (8, "3,834 IN BEDS", "UNITED KINGDOM · HEALTH",
     "England hits record early-Dec flu",
     "Flu patients averaged 3,834 a day, double last year.",
     "Winter pressure comes early.",
     "NHS · GUARDIAN", "OFFICIAL", "flu"),
    (9, "40\u201341\u00b0C PEAK", "AUSTRALIA · WEATHER",
     "Extreme heatwave bakes western Sydney",
     "BoM issues extreme heat and fire alerts across four states.",
     "Fire season opens at full force.",
     "BOM · GUARDIAN", "OFFICIAL", "heat"),
    (10, "SENTENCING", "UNITED STATES · JUSTICE",
     "Ex-NSA chief Bolton faces sentencing",
     "Prosecutors seek up to 5 years over Espionage Act charges.",
     "A landmark secrets case closes.",
     "DOJ · AL JAZEERA", "TODAY", "bolton"),
    (11, "AID SITE HIT", "SUDAN · AFRICA / UN",
     "UN condemns Darfur aid-house strike",
     "Guterres demands accountability for the CARE house strike.",
     "Aid workers are becoming targets.",
     "UN · AL JAZEERA", "CONFIRMED", "darfur"),
    (12, "EXILE ENDS", "VENEZUELA · AMERICAS",
     "Opposition leader Gonz\u00e1lez back home",
     "Returns to Caracas ending exile, despite arrest threats.",
     "Venezuela's standoff turns a page.",
     "AP · AL JAZEERA", "CONFIRMED", "gonzalez"),
    (13, "GAME 9 TODAY", "SWITZERLAND · CHESS",
     "Gukesh trails Sindarov 3\u20135 entering Game 9",
     "Challenger holds White and a two-point lead in Geneva.",
     "The champion must win twice.",
     "FIDE · GUARDIAN", "TODAY", "chess"),
]

BRIEFS = [
    (14, "NIGERIA", "Boko Haram kills nine travellers", "Reuters"),
    (15, "SPACE", "Falcon 9 radar-satellite launch today", "BarChart"),
    (16, "WEST BANK", "Israel razes six settler outposts", "Reuters"),
    (17, "WASHINGTON", "Rubio: Russia not serious on peace", "Reuters"),
    (18, "SPORT", "Villa hit six, Europe's biggest night", "BBC"),
    (20, "GLOBAL", "UNDP: human progress at new low", "UNDP"),
    (22, "AUSTRALIA", "Monash IVF hack steals patient data", "ABC"),
    (23, "S ASIA", "Bangladesh urges Ganga talks with India", "The Hindu"),
    (25, "INDIA", "Abhishek Sharma stars in India's win", "PTI"),
    (27, "UK", "Asylum hotel use almost halved", "Guardian"),
    (30, "LANGUAGE", "'Kaitiakitanga' named most beautiful", "RNZ"),
]

NUMBERS = [
    ("13", "DEAD IN KYIV IN TWO DAYS"),
    ("13:30 UTC", "US NOV JOBS REPORT DUE"),
    ("\u20ac112bn", "EUROPE 2026 WEATHER COST"),
    ("3,834", "DAILY FLU PATIENTS, ENGLAND"),
    ("40\u201341\u00b0C", "WESTERN SYDNEY HEAT PEAK"),
    ("5\u20133", "SINDAROV LEADS GUKESH, G9"),
]

LEAD_STRAP = ("Kyiv holds Day of Mourning \u00b7 Iran claims Hormuz mine hit \u00b7 "
              "Kim returns home \u00b7 US Nov jobs due \u00b7 Italy strike \u00b7 "
              "Sydney 40\u00b0C+")

TIMELINE = ("THE DAY IN UTC \u2014 DAWN Kim crosses home by train \u00b7 MORNING "
            "Italy strike halts trains \u00b7 13:30 UTC US jobs report due \u00b7 "
            "14:00 UTC Chess Game 9, Geneva \u00b7 AFTERNOON Bolton sentencing, "
            "Maryland")

DATE_CHECK = ("DATE CHECK \u2014 NOT 4 DECEMBER, LEFT OUT: Europa Clipper flyby "
              "(3 Dec) \u00b7 Nepal flood toll announced (3 Dec) \u00b7 T\u00fcrkiye "
              "5.5 quake (3 Dec) \u00b7 Kim's China visit ended (3 Dec) \u00b7 Kyiv "
              "mall strike (3 Dec) \u00b7 Papua unrest (2 Dec)")

FOOTER_1 = ("Every story above happened or was first reported on Friday 4 "
            "December 2026 (any time zone), or is scheduled for that day and "
            "marked TODAY. Scenes are editorial illustrations, not photographs.")
FOOTER_2 = ("CONFIRMED 2+ outlets \u00b7 CLAIM 1 side \u00b7 OFFICIAL statement / "
            "ruling \u00b7 TODAY scheduled")


# ----------------------------------------------------------------- scenes
# Each painter returns an RGB image of exactly (w, h).

def _sun(d, cx, cy, r, core=(255, 214, 90), glow=(255, 170, 60)):
    d.ellipse([cx - r * 2, cy - r * 2, cx + r * 2, cy + r * 2], fill=glow)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=core)


def sc_kyiv(w, h):
    img = vgrad((w, h), (16, 32, 74), (64, 92, 140))
    d = ImageDraw.Draw(img)
    rng = random.Random(41)
    for _ in range(46):  # stars
        x, y = rng.randrange(w), rng.randrange(h // 2)
        d.point((x, y), fill=(220, 230, 250))
    d.ellipse([w - 52, 8, w - 26, 34], fill=(238, 240, 220))  # moon
    d.ellipse([w - 58, 4, w - 34, 28], fill=(16, 32, 74))
    # skyline, three depth layers
    for base, col, hh in ((h - 34, (30, 44, 78), 52), (h - 30, (18, 28, 56), 72)):
        x = -4
        while x < w:
            bw = rng.randrange(22, 44)
            bh = rng.randrange(hh // 2, hh)
            d.rectangle([x, base - bh, x + bw, base], fill=col)
            for wy in range(base - bh + 5, base - 6, 9):
                for wx in range(x + 4, x + bw - 4, 8):
                    if rng.random() < 0.42:
                        d.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 205, 92))
            x += bw + rng.randrange(2, 7)
    # blue-yellow ribbon over the skyline base
    d.rectangle([0, h - 34, w, h - 27], fill=(38, 92, 178))
    d.rectangle([0, h - 27, w, h - 20], fill=(250, 205, 40))
    # row of memorial candles
    n = 13
    for i in range(n):
        cx = 14 + i * (w - 28) // (n - 1)
        d.polygon([(cx - 3, h - 12), (cx, h - 19), (cx + 3, h - 12)], fill=(255, 176, 66))
        d.ellipse([cx - 1, h - 15, cx + 1, h - 12], fill=(255, 240, 190))
        d.rectangle([cx - 2, h - 12, cx + 2, h - 3], fill=(245, 240, 228))
    return img


def sc_train(w, h):
    img = vgrad((w, h), (250, 176, 96), (252, 226, 168))
    d = ImageDraw.Draw(img)
    _sun(d, int(w * 0.72), int(h * 0.34), 15)
    # mountain layers
    d.polygon([(0, h - 52), (70, h - 92), (140, h - 58), (215, h - 96),
               (300, h - 60), (w, h - 88), (w, h - 40), (0, h - 40)],
              fill=(96, 110, 132))
    d.polygon([(0, h - 40), (90, h - 70), (180, h - 44), (260, h - 74),
               (w, h - 46), (w, h - 26), (0, h - 26)], fill=(66, 84, 104))
    d.rectangle([0, h - 26, w, h], fill=(52, 58, 50))
    d.rectangle([0, h - 24, w, h - 21], fill=(120, 120, 116))  # track bed
    # armoured green train
    ty, th = h - 58, 34
    d.rounded_rectangle([18, ty, w - 30, ty + th], 5, fill=(34, 92, 52))
    d.rounded_rectangle([18, ty, w - 30, ty + 9], 4, fill=(24, 70, 40))
    d.polygon([(w - 30, ty + 4), (w - 8, ty + 13), (w - 8, ty + th),
               (w - 30, ty + th)], fill=(28, 80, 46))
    for i in range(9):  # lit windows
        x = 30 + i * 30
        d.rounded_rectangle([x, ty + 13, x + 19, ty + 23], 2, fill=(255, 216, 110))
    d.rectangle([18, ty + th - 4, w - 30, ty + th], fill=(16, 48, 28))
    for i in range(7):  # wheels
        cx = 38 + i * 42
        d.ellipse([cx - 6, ty + th - 3, cx + 6, ty + th + 7], fill=(22, 22, 24))
    d.polygon([(26, ty - 12), (26, ty), (44, ty), (44, ty - 12)], fill=(178, 40, 32))
    return img


def sc_hormuz(w, h):
    img = vgrad((w, h), (252, 196, 120), (250, 226, 176))
    d = ImageDraw.Draw(img)
    _sun(d, int(w * 0.2), int(h * 0.3), 14)
    # Iranian coast mountains
    d.polygon([(w - 120, h - 62), (w - 70, h - 92), (w - 26, h - 66),
               (w, h - 84), (w, h - 40), (w - 120, h - 40)], fill=(128, 106, 88))
    sea_y = h - 58
    sea = vgrad((w, 58), (38, 116, 140), (20, 74, 104))
    img.paste(sea, (0, sea_y))
    d = ImageDraw.Draw(img)
    for i in range(9):  # wave glints
        x = (i * 53) % w
        d.line([(x, sea_y + 12 + (i % 3) * 13), (x + 22, sea_y + 12 + (i % 3) * 13)],
               fill=(150, 205, 225), width=2)
    # tanker: hull, deck, superstructure
    hx, hy = 34, sea_y - 16
    d.polygon([(hx, hy), (hx + 190, hy), (hx + 176, hy + 17), (hx + 16, hy + 17)],
              fill=(38, 42, 50))
    d.rectangle([hx + 8, hy - 4, hx + 182, hy], fill=(178, 60, 40))
    d.rectangle([hx + 128, hy - 20, hx + 158, hy - 4], fill=(232, 230, 224))
    d.rectangle([hx + 136, hy - 27, hx + 150, hy - 20], fill=(90, 96, 104))
    for i in range(4):
        d.rectangle([hx + 26 + i * 24, hy - 9, hx + 42 + i * 24, hy - 4],
                    fill=(120, 128, 138))
    # fire and smoke at the bow
    fx = hx + 168
    d.polygon([(fx - 9, hy - 6), (fx, hy - 30), (fx + 10, hy - 6)], fill=(244, 120, 30))
    d.polygon([(fx - 5, hy - 6), (fx, hy - 20), (fx + 6, hy - 6)], fill=(255, 196, 64))
    for r, col in ((16, (110, 108, 106)), (12, (140, 138, 134)), (8, (168, 166, 160))):
        d.ellipse([fx + 8, hy - 46 - r // 2, fx + 8 + r * 2, hy - 46 + r // 2], fill=col)
    # naval mine in the foreground water
    mx, my = int(w * 0.68), sea_y + 30
    d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(24, 26, 30))
    for dx, dy in ((-13, -6), (13, -6), (-13, 7), (13, 7), (0, -15), (0, 15)):
        d.line([(mx, my), (mx + dx, my + dy)], fill=(24, 26, 30), width=3)
    d.ellipse([mx - 3, my - 5, mx + 2, my], fill=(210, 60, 44))
    return img


def sc_jobs(w, h):
    img = Image.new("RGB", (w, h), (240, 246, 250))
    d = ImageDraw.Draw(img)
    base = h - 12
    bars = [0.34, 0.46, 0.42, 0.6, 0.55, 0.78]
    for i, t in enumerate(bars):
        x = 12 + i * 26
        bh = int((h - 30) * t)
        d.rectangle([x, base - bh, x + 17, base], fill=(44, 102, 172))
    pts = [(20 + i * 26, base - int((h - 30) * t) - 5) for i, t in enumerate(bars)]
    d.line(pts, fill=(200, 52, 40), width=3)
    for x, y in pts:
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 52, 40))
    # clock showing 13:30
    cx, cy, r = w - 34, 30, 21
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(24, 34, 46), width=3)
    d.line([(cx, cy), (cx + 4, cy - 13)], fill=(24, 34, 46), width=3)
    d.line([(cx, cy), (cx + 12, cy + 5)], fill=(24, 34, 46), width=3)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(200, 52, 40))
    return img


def sc_strike(w, h):
    img = vgrad((w, h), (214, 232, 244), (240, 246, 250))
    d = ImageDraw.Draw(img)
    d.rectangle([0, h - 14, w, h], fill=(120, 124, 128))
    d.rectangle([0, h - 14, w, h - 11], fill=(228, 230, 232))
    # high-speed train front, halted
    tx = w // 2
    d.rounded_rectangle([tx - 52, 10, tx + 52, h - 14], 14, fill=(196, 44, 38))
    d.rounded_rectangle([tx - 52, 26, tx + 52, 44], 6, fill=(240, 240, 238))
    d.rounded_rectangle([tx - 38, 30, tx - 6, 41], 3, fill=(40, 60, 84))
    d.rounded_rectangle([tx + 6, 30, tx + 38, 41], 3, fill=(40, 60, 84))
    d.ellipse([tx - 34, h - 30, tx - 22, h - 18], fill=(255, 226, 120))
    d.ellipse([tx + 22, h - 30, tx + 34, h - 18], fill=(255, 226, 120))
    # halt sign
    d.polygon([(14, 22), (30, 10), (46, 22), (46, 40), (30, 52), (14, 40)], fill=(196, 44, 38))
    d.rectangle([20, 27, 40, 35], fill=(255, 255, 255))
    return img


def sc_woolworths(w, h):
    img = Image.new("RGB", (w, h), (232, 244, 230))
    d = ImageDraw.Draw(img)
    for row, y in enumerate((8, 30)):
        d.rectangle([8, y + 12, w - 8, y + 16], fill=(90, 110, 96))
        for i in range(6):
            x = 12 + i * 28
            col = [(226, 120, 60), (70, 140, 90), (70, 110, 190),
                   (220, 180, 60), (180, 80, 120), (90, 170, 180)][(i + row) % 6]
            d.rectangle([x, y, x + 20, y + 12], fill=col)
    # price tags with % and a crossed-out higher price
    for x, y, old, new in ((w - 74, 6, "$4.50", "$4.00"), (w - 74, 32, "$7.00", "$6.30")):
        d.rounded_rectangle([x, y, x + 62, y + 20], 3, fill=(250, 214, 66),
                            outline=(150, 120, 20))
        d.text((x + 5, y + 4), old, font=F(SANS_B, 10), fill=(150, 40, 30))
        d.line([(x + 4, y + 9), (x + 34, y + 9)], fill=(150, 40, 30), width=2)
        d.text((x + 37, y + 4), new, font=F(SANS_B, 10), fill=(30, 90, 40))
    return img


def sc_weather(w, h):
    img = vgrad((w, h), (196, 224, 246), (238, 246, 252))
    d = ImageDraw.Draw(img)
    _sun(d, 30, 22, 11)
    for dx in range(-16, 20, 8):  # sun rays
        d.line([(30 + dx, 4), (30 + dx + 3, 10)], fill=(255, 176, 60), width=2)
    # storm cloud with rain
    d.ellipse([w - 92, 4, w - 34, 30], fill=(88, 102, 122))
    d.ellipse([w - 74, 0, w - 18, 26], fill=(104, 118, 138))
    for i in range(5):
        x = w - 84 + i * 16
        d.line([(x, 32), (x - 4, 44)], fill=(52, 110, 180), width=2)
    # flood water and rooftops
    d.rectangle([0, h - 16, w, h], fill=(52, 116, 168))
    for i in range(4):
        d.arc([6 + i * 44, h - 14, 38 + i * 44, h - 2], 0, 180, fill=(170, 216, 240), width=2)
    d.polygon([(16, h - 16), (34, h - 30), (52, h - 16)], fill=(168, 74, 52))
    d.polygon([(120, h - 16), (138, h - 29), (156, h - 16)], fill=(120, 96, 84))
    return img


def sc_flu(w, h):
    img = Image.new("RGB", (w, h), (228, 240, 250))
    d = ImageDraw.Draw(img)
    # red cross emblem
    d.ellipse([10, 6, 42, 38], fill=(255, 255, 255), outline=(190, 44, 40), width=2)
    d.rectangle([22, 13, 30, 31], fill=(200, 44, 40))
    d.rectangle([17, 18, 35, 26], fill=(200, 44, 40))
    # hospital bed with patient under blanket
    by = h - 18
    d.rectangle([52, by - 12, w - 44, by], fill=(250, 250, 248), outline=(140, 150, 160))
    d.rectangle([52, by, w - 44, by + 5], fill=(120, 130, 142))
    d.rectangle([58, by - 22, 84, by - 12], fill=(255, 255, 255), outline=(140, 150, 160))
    d.ellipse([62, by - 21, 74, by - 13], fill=(232, 178, 138))
    d.polygon([(84, by - 13), (w - 60, by - 13), (w - 48, by), (84, by)],
              fill=(64, 116, 186))
    # thermometer with high mercury
    tx = w - 30
    d.rounded_rectangle([tx, 6, tx + 9, 38], 4, fill=(255, 255, 255), outline=(120, 130, 140))
    d.rectangle([tx + 3, 12, tx + 6, 34], fill=(214, 48, 40))
    d.ellipse([tx - 2, 34, tx + 11, 47], fill=(214, 48, 40))
    return img


def sc_heat(w, h):
    img = vgrad((w, h), (252, 168, 64), (252, 216, 120))
    d = ImageDraw.Draw(img)
    _sun(d, int(w * 0.3), 26, 17, core=(255, 232, 130), glow=(255, 150, 50))
    for x0 in (w - 66, w - 44, w - 22):  # heat shimmer
        d.arc([x0, 6, x0 + 14, 34], 270, 90, fill=(240, 110, 40), width=2)
        d.arc([x0, 20, x0 + 14, 48], 90, 270, fill=(240, 110, 40), width=2)
    # skyline with opera-house sails
    base = h - 8
    d.rectangle([0, base - 16, 60, base], fill=(120, 62, 40))
    d.rectangle([120, base - 12, w, base], fill=(120, 62, 40))
    for i, sx in enumerate((66, 84, 102)):
        d.polygon([(sx, base), (sx + 8, base - 20 - i * 3), (sx + 17, base)],
                  fill=(250, 246, 238))
    d.rectangle([0, base, w, h], fill=(96, 48, 32))
    return img


def sc_bolton(w, h):
    img = vgrad((w, h), (206, 226, 242), (240, 246, 250))
    d = ImageDraw.Draw(img)
    # courthouse: pediment, columns, steps
    d.polygon([(w // 2 - 62, 16), (w // 2, 2), (w // 2 + 62, 16)], fill=(120, 130, 144))
    d.rectangle([w // 2 - 62, 16, w // 2 + 62, 21], fill=(104, 114, 128))
    for i in range(5):
        x = w // 2 - 52 + i * 26
        d.rectangle([x, 21, x + 9, h - 16], fill=(238, 238, 234))
        d.rectangle([x - 2, 21, x + 11, 25], fill=(200, 200, 196))
    d.rectangle([14, h - 16, w - 14, h - 11], fill=(150, 158, 168))
    d.rectangle([22, h - 11, w - 22, h - 6], fill=(132, 140, 152))
    # gavel
    d.rectangle([w - 52, 8, w - 26, 16], fill=(120, 78, 40))
    d.rectangle([w - 48, 4, w - 42, 20], fill=(96, 60, 30))
    d.rectangle([w - 36, 4, w - 30, 20], fill=(96, 60, 30))
    d.line([(w - 33, 15), (w - 16, 30)], fill=(120, 78, 40), width=4)
    return img


def sc_darfur(w, h):
    img = vgrad((w, h), (246, 214, 150), (250, 232, 190))
    d = ImageDraw.Draw(img)
    d.rectangle([0, h - 14, w, h], fill=(206, 164, 104))
    # aid house with cross flag
    hx, hy = 26, h - 40
    d.rectangle([hx, hy, hx + 74, h - 14], fill=(246, 242, 234))
    d.polygon([(hx - 5, hy), (hx + 37, hy - 15), (hx + 79, hy)], fill=(150, 84, 52))
    d.rectangle([hx + 28, hy + 8, hx + 46, h - 14], fill=(110, 84, 60))
    d.rectangle([hx + 56, hy - 30, hx + 58, hy - 6], fill=(90, 84, 78))
    d.rectangle([hx + 58, hy - 30, hx + 84, hy - 20], fill=(240, 240, 238),
                outline=(150, 150, 148))
    d.rectangle([hx + 67, hy - 28, hx + 75, hy - 22], fill=(200, 44, 40))
    d.rectangle([hx + 69, hy - 30, hx + 73, hy - 20], fill=(200, 44, 40))
    # drone silhouette
    dx, dy = w - 52, 14
    d.ellipse([dx - 7, dy - 4, dx + 7, dy + 4], fill=(52, 54, 60))
    for sx, sy in ((-16, -8), (16, -8), (-16, 8), (16, 8)):
        d.line([(dx, dy), (dx + sx, dy + sy)], fill=(52, 54, 60), width=2)
        d.ellipse([dx + sx - 4, dy + sy - 2, dx + sx + 4, dy + sy + 2],
                  outline=(52, 54, 60), width=2)
    # UN-blue band
    d.rectangle([w - 40, h - 14, w, h], fill=(38, 110, 190))
    return img


def sc_gonzalez(w, h):
    img = vgrad((w, h), (168, 208, 240), (238, 246, 252))
    d = ImageDraw.Draw(img)
    d.rectangle([0, h - 12, w, h], fill=(104, 108, 112))
    d.line([(10, h - 6), (w - 10, h - 6)], fill=(250, 220, 90), width=2)
    # descending plane
    px, py = int(w * 0.52), 20
    d.polygon([(px - 52, py + 8), (px + 30, py), (px + 52, py + 4),
               (px + 30, py + 12), (px - 40, py + 15)], fill=(238, 240, 244))
    d.polygon([(px + 34, py - 8), (px + 52, py + 3), (px + 36, py + 4)],
              fill=(196, 44, 38))
    d.polygon([(px - 6, py + 11), (px + 12, py + 24), (px + 22, py + 23),
               (px + 8, py + 10)], fill=(200, 204, 210))
    for i in range(5):
        d.ellipse([px - 30 + i * 13, py + 6, px - 25 + i * 13, py + 10],
                  fill=(52, 92, 140))
    # Venezuelan tricolor band
    d.rectangle([8, 6, 64, 13], fill=(250, 205, 40))
    d.rectangle([8, 13, 64, 20], fill=(38, 72, 160))
    d.rectangle([8, 20, 64, 27], fill=(196, 44, 38))
    for i in range(4):
        d.point((20 + i * 10, 16), fill=(255, 255, 255))
    return img


def sc_chess(w, h):
    img = vgrad((w, h), (186, 214, 236), (240, 246, 250))
    d = ImageDraw.Draw(img)
    # lake and mountain hint
    d.polygon([(0, 18), (36, 2), (70, 18)], fill=(140, 160, 180))
    d.polygon([(52, 18), (88, 4), (120, 18)], fill=(120, 144, 168))
    # board, slight perspective rows
    bx, by, bw = 14, 16, w - 28
    sq = bw // 8
    for r in range(3):
        for c in range(8):
            col = (240, 236, 224) if (r + c) % 2 == 0 else (84, 62, 48)
            d.rectangle([bx + c * sq, by + r * 13, bx + (c + 1) * sq, by + (r + 1) * 13],
                        fill=col)
    # two kings
    def king(cx, base, col, trim):
        d.polygon([(cx - 10, base), (cx - 6, base - 16), (cx + 6, base - 16),
                   (cx + 10, base)], fill=col)
        d.rectangle([cx - 7, base - 22, cx + 7, base - 16], fill=col)
        d.rectangle([cx - 2, base - 30, cx + 2, base - 22], fill=trim)
        d.rectangle([cx - 5, base - 27, cx + 5, base - 24], fill=trim)
    king(bx + sq * 3, by + 40, (246, 244, 238), (201, 162, 39))
    king(bx + sq * 5 + 4, by + 40, (30, 30, 34), (190, 60, 50))
    return img


SCENES = {
    "kyiv": sc_kyiv, "train": sc_train, "hormuz": sc_hormuz,
    "jobs": sc_jobs, "strike": sc_strike, "woolworths": sc_woolworths,
    "weather": sc_weather, "flu": sc_flu, "heat": sc_heat,
    "bolton": sc_bolton, "darfur": sc_darfur, "gonzalez": sc_gonzalez,
    "chess": sc_chess,
}


# ----------------------------------------------------------------- layout

def _chip(d, x_right, y, status):
    f = F(SANS_B, 10)
    label = status
    wdt = int(tw(label, f)) + 16
    d.rounded_rectangle([x_right - wdt, y, x_right, y + 17], 8, fill=CHIP[status])
    d.text((x_right - wdt + 8, y + 3), label, font=f, fill=(255, 255, 255))
    return wdt


def _badge(d, x_right, y, text, big):
    f = F(SANS_X, 12 if big else 9)
    wdt = int(tw(text, f)) + (16 if big else 10)
    hgt = 21 if big else 15
    d.rounded_rectangle([x_right - wdt, y, x_right, y + hgt], 4, fill=RED)
    d.text((x_right - wdt + (8 if big else 5), y + (4 if big else 2)), text,
           font=f, fill=(255, 255, 255))


def _numdot(d, cx, cy, r, num, fsize):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    f = F(SANS_X, fsize)
    d.text((cx, cy), str(num), font=f, fill=(255, 255, 255), anchor="mm")


def _card_frame(img, x, y, w, h):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=CARD, outline=CARD_LINE, width=1)
    return d


def hero_card(img, x, y, story):
    w, h = 328, 306
    d = _card_frame(img, x, y, w, h)
    num, badge, region, head, deck, why, sources, status, scene = story
    sc = SCENES[scene](306, 108)
    img.paste(sc, (x + 11, y + 10))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x + 11, y + 10, x + 317, y + 118], 4, outline=(120, 110, 88), width=1)
    _badge(d, x + 309, y + 16, badge, big=True)
    _numdot(d, x + 27, y + 26, 13, num, 14)
    ty = y + 124
    d.text((x + 12, ty), region, font=F(SANS_B, 12), fill=DARKRED)
    ty += 16
    hf = F(SERIF_X, 27)
    for line in wrap(head, hf, 304):
        d.text((x + 12, ty), line, font=hf, fill=INK)
        ty += 30
    ty += 4
    df = F(SERIF, 12)
    for line in wrap(deck, df, 304)[:2]:
        d.text((x + 12, ty), line, font=df, fill=(52, 60, 70))
        ty += 15
    why_txt = "WHY IT MATTERS \u2014 " + why
    wf = fit_font(why_txt, SANS_SB, 12, 9, 304)
    d.text((x + 12, y + 268), why_txt, font=wf, fill=DARKRED)
    d.text((x + 12, y + 284), sources, font=F(SANS_B, 10), fill=MUTE)
    _chip(d, x + w - 12, y + 282, status)


def grid_card(img, x, y, story):
    w, h = 194, 158
    d = _card_frame(img, x, y, w, h)
    num, badge, region, head, deck, why, sources, status, scene = story
    sc = SCENES[scene](178, 42)
    img.paste(sc, (x + 8, y + 7))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x + 8, y + 7, x + 186, y + 49], 3, outline=(120, 110, 88), width=1)
    _badge(d, x + 182, y + 10, badge, big=False)
    _numdot(d, x + 18, y + 17, 10, num, 11)
    ty = y + 53
    d.text((x + 9, ty), region, font=F(SANS_B, 9), fill=DARKRED)
    ty += 13
    hf = F(SERIF_B, 15)
    for line in wrap(head, hf, 176):
        d.text((x + 9, ty), line, font=hf, fill=INK)
        ty += 18
    ty += 1
    df = F(SERIF, 10)
    for line in wrap(deck, df, 176)[:2]:
        d.text((x + 9, ty), line, font=df, fill=(52, 60, 70))
        ty += 13
    why_txt = "WHY \u2014 " + why
    wf = fit_font(why_txt, SANS_SB, 10, 8, 176)
    d.text((x + 9, y + 131), why_txt, font=wf, fill=DARKRED)
    d.text((x + 9, y + 144), sources, font=F(SANS_B, 8), fill=MUTE)
    _chip(d, x + w - 9, y + 142, status)


# continent outlines in a 1000x340 space (lon/lat squashed), drawn scaled
CONTINENTS = [
    [(60, 90), (140, 50), (260, 40), (330, 60), (350, 110), (310, 150),
     (270, 160), (255, 200), (215, 235), (170, 215), (120, 190), (70, 150)],
    [(225, 225), (265, 215), (295, 255), (285, 320), (250, 338), (228, 285)],
    [(455, 80), (505, 60), (545, 75), (555, 110), (530, 140), (490, 148),
     (460, 125)],
    [(465, 160), (530, 150), (575, 185), (580, 255), (545, 305), (505, 320),
     (475, 260), (460, 205)],
    [(560, 55), (700, 35), (850, 50), (920, 95), (935, 150), (880, 195),
     (815, 182), (775, 214), (748, 176), (714, 234), (690, 188), (652, 176),
     (628, 150), (610, 172), (622, 198), (598, 224), (580, 202), (570, 164),
     (565, 110)],
    [(795, 265), (875, 255), (905, 285), (880, 320), (820, 318), (795, 295)],
]
ISLES = [(745, 238), (798, 250), (852, 242)]
PINS = {1: (560, 85), 2: (870, 105), 3: (638, 178), 4: (185, 120),
        5: (498, 118), 6: (845, 292), 7: (505, 95), 8: (472, 76),
        9: (892, 306), 10: (232, 128), 11: (528, 205), 12: (238, 232),
        13: (488, 106)}


def draw_map(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=(206, 228, 244),
                        outline=CARD_LINE)
    sx, sy = w / 1000.0, h / 340.0

    def T(px, py):
        return (x + px * sx, y + py * sy)

    for poly in CONTINENTS:
        d.polygon([T(px, py) for px, py in poly], fill=(96, 168, 92),
                  outline=(62, 128, 66))
    for px, py in ISLES:
        cx, cy = T(px, py)
        d.ellipse([cx - 9 * sx * 2, cy - 4, cx + 9 * sx * 2, cy + 4],
                  fill=(96, 168, 92), outline=(62, 128, 66))
    for num, (px, py) in PINS.items():
        cx, cy = T(px, py)
        _numdot(d, cx, cy, 8, num, 9)


def render(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header
    d.rectangle([0, 0, W, 116], fill=NAVY)
    d.rectangle([0, 112, W, 116], fill=GOLD)
    d.text((16, 14), "T H E   W O R L D   I N   O N E   D A Y", font=F(SANS_B, 15),
           fill=GOLD_L)
    right = "24 SOURCED STORIES \u00b7 ALL 6 CONTINENTS \u00b7 ALL TIMES UTC"
    d.text((W - 16 - tw(right, F(SANS_B, 12)), 16), right, font=F(SANS_B, 12),
           fill=(190, 210, 232))
    d.text((14, 36), "Friday 4 December 2026", font=F(SERIF_X, 62), fill=(255, 255, 255))

    # ---- lead strap
    d.rectangle([0, 116, W, 146], fill=CREAM)
    sf = F(SERIF_I, 17)
    d.text(((W - tw(LEAD_STRAP, sf)) / 2, 122), LEAD_STRAP, font=sf, fill=DARKRED)

    # ---- numbers strip
    d.rectangle([0, 146, W, 196], fill=NAVY2)
    d.text((16, 156), "FRIDAY IN", font=F(SANS_X, 13), fill=GOLD_L)
    d.text((16, 172), "NUMBERS", font=F(SANS_X, 13), fill=GOLD_L)
    colw = (W - 130) // 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = 118 + i * colw
        vf = fit_font(val, SANS_X, 27, 16, colw - 12)
        d.text((cx, 152), val, font=vf, fill=(255, 255, 255))
        lf = fit_font(lab, SANS_B, 9, 7, colw - 12)
        d.text((cx, 184), lab, font=lf, fill=(168, 192, 220))

    # ---- heroes
    for i, story in enumerate(HEROES):
        hero_card(img, 12 + i * 336, 202, story)
    d = ImageDraw.Draw(img)

    # ---- timeline
    d.rectangle([0, 514, W, 538], fill=(238, 228, 200))
    tf = fit_font(TIMELINE, SANS_SB, 12, 9, W - 32)
    d.text(((W - tw(TIMELINE, tf)) / 2, 520), TIMELINE, font=tf, fill=(70, 58, 30))

    # ---- grid 4-13
    for i, story in enumerate(GRID):
        row, col = divmod(i, 5)
        grid_card(img, 10 + col * 201, 544 + row * 164, story)
    d = ImageDraw.Draw(img)

    # ---- bottom: map + briefs
    by = 876
    d.text((12, by), "WHERE IT HAPPENED \u2014 PINS 1\u201313", font=F(SANS_B, 12),
           fill=NAVY)
    draw_map(d, 12, by + 18, 428, 66)
    d.text((20, by + 70), "All 6 continents mapped \u00b7 pins match stories 1\u201313",
           font=F(SANS_B, 9), fill=(40, 70, 100))
    bx = 462
    d.text((bx, by), "AND ALSO \u2014 STORIES 14\u201330 IN BRIEF", font=F(SANS_B, 12),
           fill=NAVY)
    col_w = 272
    for i, (num, region, text, src) in enumerate(BRIEFS):
        col, row = divmod(i, 6)
        x = bx + col * (col_w + 12)
        y = by + 19 + row * 13
        line = f"{region} \u2014 {text} \u00b7 {src}"
        lf = fit_font(line, SANS, 10, 8, col_w - 26)
        d.text((x, y), f"{num}", font=F(SANS_B, 10), fill=RED)
        d.text((x + 24, y), line, font=lf, fill=(52, 60, 70))

    # ---- date check
    d.rectangle([0, 962, W, 984], fill=(246, 226, 208))
    cf = fit_font(DATE_CHECK, SANS_SB, 11, 8, W - 24)
    d.text(((W - tw(DATE_CHECK, cf)) / 2, 967), DATE_CHECK, font=cf, fill=DARKRED)

    # ---- footer
    d.rectangle([0, 984, W, H], fill=NAVY)
    d.text((16, 990), FOOTER_1, font=F(SANS, 9), fill=(196, 212, 230))
    d.text((16, 1004), FOOTER_2, font=F(SANS_B, 9), fill=(196, 212, 230))
    brand = "THE WORLD IN ONE DAY"
    d.text((W - 16 - tw(brand, F(SANS_X, 13)), 996), brand, font=F(SANS_X, 13),
           fill=GOLD_L)

    img.save(path, format="PNG")
    return path
