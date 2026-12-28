"""Camp Relay / R-03. Run with Python 3.10+ and Pillow 10.1+.
Dimensions in millimetres, +Y up, front +Z. No downloaded models or fonts.
"""
import io
import json
import random
import struct
from contextlib import contextmanager
from math import atan2, cos, sin, radians, pi, sqrt, tau
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

output = Path(__file__).with_suffix(".glb")
rng = random.Random(1978)
paper = "#ffedbd"
ink = "#201f1c"
glow = "#f9b24b"
red = "#e93c1d"
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
FRONT = X, Y, Z
BACK = (-1, 0, 0), Y, (0, 0, -1)
UP = X, (0, 0, -1), Y
SIDE = (0, 0, -1), Y, X
LEFT = Z, Y, (-1, 0, 0)


def unit(v):
    n = sqrt(sum(i*i for i in v))
    return tuple(i/n for i in v)


def turn(basis, angle):
    u, v, w = basis
    c, s = cos(angle), sin(angle)
    return (tuple(a*c + b*s for a, b in zip(u, v)),
            tuple(b*c - a*s for a, b in zip(u, v)), w)


def tilt(basis, angle):
    u, v, w = basis
    c, s = cos(angle), sin(angle)
    return (u, tuple(a*c - b*s for a, b in zip(v, w)),
            tuple(a*s + b*c for a, b in zip(v, w)))


def transform(o, b, p):
    x, y, z = p
    return tuple(o[i]+x*b[0][i]+y*b[1][i]+z*b[2][i] for i in range(3))


class Print:
    """Draw in physical XY, with a separate, edge-clamped UV island per plate."""
    def __init__(self, x, y, w, h, scale, base):
        self.left, self.top, self.scale = x-w/2, y+h/2, scale
        self.im = Image.new("RGB", (round(w*scale), round(h*scale)), base)
        self.pen = ImageDraw.Draw(self.im)

    def pt(self, x, y):
        return ((x-self.left)*self.scale, (self.top-y)*self.scale)

    def uv(self, x, y):
        return tuple(max(.0001, min(.9999, a/b))
                     for a, b in zip(self.pt(x, y), self.im.size))

    def line(self, pts, color, width=.2):
        self.pen.line([self.pt(*v) for v in pts], color, max(1, round(width*self.scale)))

    def poly(self, pts, color):
        self.pen.polygon([self.pt(*v) for v in pts], color)

    def dot(self, x, y, r, color):
        self.pen.ellipse([self.pt(x-r, y+r), self.pt(x+r, y-r)], color)

    def label(self, x, y, words, w, h, color=paper):
        # Pillow's internal type, used only for the small instrument legends.
        font = ImageFont.load_default(size=62)
        a, b, c, d = font.getbbox(words)
        stamp = Image.new("L", (c-a, d-b))
        ImageDraw.Draw(stamp).text((-a, -b), words, font=font, fill=255)
        size = round(w*self.scale), round(h*self.scale)
        self.im.paste(color, tuple(map(round, self.pt(x-w/2, y+h/2))),
                      stamp.resize(size, Image.Resampling.LANCZOS))

    def wear(self, x, y, length, angle, edge, core, width=.33):
        # Scrapes have a paint lip and a narrower, broken metal core.
        for _ in range(max(1, round(length*3))):
            d = rng.uniform(-.5, .5)*length
            a = x + cos(angle)*d + rng.uniform(-width, width)
            b = y + sin(angle)*d + rng.uniform(-width, width)
            l = rng.uniform(.06, .26)*length
            end = a + l*cos(angle), b + l*sin(angle)
            self.line([(a, b-.14), (end[0], end[1]-.14)], edge, width*.8)
            self.line([(a, b), end], core, width*.85)

    def specks(self, count, colors):
        for _ in range(count):
            x, y = [rng.randrange(n) for n in self.im.size]
            self.pen.line((x, y, x+rng.randrange(1, 4), y+rng.choice([-1, 0, 0, 1])),
                          rng.choice(colors))


def logotype(f):
    # A little tower in a stand of firs, and hand cut condensed slab capitals.
    f.dot(-89, 132.4, 7.1, paper)
    for a in (1.8, 3.15):
        for side in (-1, 1):
            f.line([(-89+side*a*cos(t*.09), 137+a*sin(t*.09))
                    for t in range(-9, 10)], red, .64)
    f.dot(-89, 137, .88, red)
    f.line([(-91.8, 122), (-89, 136.9), (-86.2, 122)], paper, .93)
    f.line([(-87.8, 129.6), (-91.2, 124.4), (-86.6, 124.4), (-90.2, 129.6),
            (-87.8, 129.6)], paper, .65)
    f.line([(-91.2, 125.6), (-89, 136.9), (-86.8, 125.6)], red, 1.13)
    f.line([(-87.8, 129.6), (-90.7, 125.7), (-87.2, 125.7), (-90.2, 129.6),
            (-87.8, 129.6)], red, .74)
    for x, top in [(-97, 133), (-81.1, 131.7)]:
        for k in range(3):
            r = 2.25+k*.78
            y = top-k*2.8
            f.poly([(x, y), (x-r, y-5), (x+r, y-5)], paper)
        f.line([(x, 126), (x, 122)], paper, 1.25)
        f.line([(x, top), (x+(3 if x < -89 else -3), top-5.9)], red, .5)
    f.line([(-100, 122), (-78, 122)], paper, .96)
    cap = [(0, 1.8), (1.7, 0), (6.2, 0), (8, 1.8), (8, 10.2), (6.2, 12), (1.7, 12), (0, 10.2)]
    glyphs = {
        "C": [cap, [(2.5, 2.2), (5.5, 2.2), (5.5, 4.4), (9, 4.4), (9, 7.6),
                    (5.5, 7.6), (5.5, 9.8), (2.5, 9.8)]],
        "A": [[(0, 0), (2.1, 12), (6.3, 12), (8.4, 0), (5.8, 0), (5.48, 2.4),
               (2.86, 2.4), (2.55, 0)], [(3.12, 4.6), (5.2, 4.6), (4.28, 10), (4.05, 10)]],
        "M": [[(0, 0), (0, 12), (3, 12), (4.45, 6.35), (5.95, 12), (8.95, 12), (8.95, 0),
               (6.5, 0), (6.5, 6), (5.05, 1.7), (3.95, 1.7), (2.4, 6), (2.4, 0)]],
        "P": [[(0, 0), (0, 12), (6.3, 12), (8, 10.25), (8, 5.7), (6.4, 4), (2.6, 4), (2.6, 0)],
              [(2.6, 6.15), (5.45, 6.15), (5.45, 9.75), (2.6, 9.75)]],
        "E": [[(0, 0), (0, 12), (7, 12), (7, 9.8), (2.5, 9.8), (2.5, 7.15), (6.4, 7.15),
               (6.4, 4.95), (2.5, 4.95), (2.5, 2.2), (7, 2.2), (7, 0)]],
        "L": [[(0, 0), (0, 12), (2.6, 12), (2.6, 2.25), (7, 2.25), (7, 0)]],
        "Y": [[(0, 12), (2.8, 12), (4.4, 7.4), (6, 12), (8.8, 12), (5.7, 4.55),
               (5.7, 0), (3, 0), (3, 4.55)]]}
    glyphs["R"] = [[(0, 0), (0, 12), (6.3, 12), (8, 10.25), (8, 5.7), (6.2, 4.1),
                    (8.5, 0), (5.5, 0), (3.5, 4), (2.6, 4), (2.6, 0)], glyphs["P"][1]]
    x = -74.5
    for ch in "CAMP RELAY":
        if ch == " ":
            x += 3.1
            continue
        for path, col in zip(glyphs[ch], [paper, red]):
            f.poly([(x+a*.918, 123+b*1.16) for a, b in path], col)
        x += max(v[0] for v in glyphs[ch][0])*.918 + 1.34


def face_paint():
    f = Print(0, 79, 224, 146, 5, red)
    logotype(f)
    f.label(-46, 15.1, "E M E R G E N C Y    R A D I O", 51, 2.4)
    for side in (-1, 1):
        f.line([(-46+side*29, 15.1), (-46+side*44, 15.1)], paper, .52)
    for x, y, size, a in [(-101, 142, 5, .5), (-104, 138, 2.8, 1.1), (52, 146, 4, .03),
                           (-38, 146, 10, .02), (-102, 23, 9, -.8), (-84, 12.3, 4, 0),
                           (90, 12.5, 7, .02), (100, 15.7, 4, .6), (105, 72, 6, 1.5),
                           (104, 126, 4, 1.43), (104, 123, 2, 1.43), (-84, 96, 4, -1.1),
                           (-93, 97, 7, -1.1), (-19, 49, 5, .42), (-99, 42, 6, .12)]:
        f.wear(x, y, size, a, "#ffa359", "#773729", .46)
        f.wear(x, y, size*.6, a, "#8f4030", "#dfae7e", .26)
    for i in range(130):
        x, y = rng.choice([(-105, rng.uniform(18, 138)), (105, rng.uniform(17, 138)),
                           (rng.uniform(-90, 90), 12), (rng.uniform(-90, 90), 146)])
        f.wear(x+rng.uniform(-1, 1), y+rng.uniform(-1, 1), rng.uniform(.25, 2), rng.random()*3,
               "#f88747", "#92331d", .16)
    f.specks(3100, [red, "#e13515", "#ef6237", "#af321a", "#ec552b"])
    return f


def panel_paint():
    p = Print(58, 79, 86, 126, 9, "#252926")
    # Marks for the potentiometer and twelve-position crystal switch.
    for x, r, label in [(38, 14, "VOL"), (76, 18.2, "CHANNEL")]:
        for j in range(23):
            a = radians(222-12*j)
            dx, dy = cos(a), sin(a)
            b = r+(2.7 if j % 2 == 0 else 1.2)
            color = "#ff6635" if j >= 20 else paper
            p.line([(x+r*dx, 68.6+r*dy), (x+b*dx, 68.6+b*dy)], color, .55 if j % 2 == 0 else .31)
        p.label(x, 47.43, label, 10.6 if x < 50 else 18.3, 2.45)
    p.label(58, 91.6, "F I E L D    T R A N S C E I V E R     /     R - 0 3", 49, 1.88, "#ebc988")
    for x, text, w in [(33, "POWER", 13), (57, "MON", 8.8), (82, "CALL", 10.4)]:
        p.label(x, 41, text, w, 2.47)
    for y in [21.2, 44.6]:
        p.line([(25, y), (91, y)], "#b8a67f", .31)
    for x in [45, 69.5]:
        p.line([(x, 24.7), (x, 40.9)], "#b8a67f", .26)
    for x, y, size, a in [(95, 83, 3, -1.5), (37, 137.8, 5, 0), (20, 28, 6, .31),
                           (52, 30, 4, -1.1), (32, 43, 10, .2), (91, 68, 9, 1.38)]:
        p.wear(x, y, size, a, "#232222", "#6b6757", .11)
    p.specks(1450, ["#40423f", "#222520", "#474842", "#5e5546"])
    return p


def meter_paint():
    p = Print(58, 116, 70, 33, 13, "#ffe3a0")
    # Faint falloff inside the amber scale and a shadow at the bezel.
    for y in range(p.im.height):
        t = y / p.im.height
        q = min(1, (t/.11)**.52) * .24 + .76
        tone = tuple(round(i*q) for i in [255, 211+22*sin(t*pi), 138+42*sin(t*pi)])
        p.pen.line((0, y, p.im.width, y), tone)
    # Band chart below the moving-coil indicator.
    for y, h, col in [(105.1, 10.25, "#282823"), (110.5, .7, "#b97d48")]:
        p.line([(21, y), (95, y)], col, h)
    for i in range(65):
        x = 27+i*.965
        p.line([(x, 109.6), (x, 107.1 if i % 8 == 0 else 108.25)], paper, .26)
    for i, n in enumerate(["1", "2", "3", "4", "5", "6", "7", "8", "9"]):
        p.label(27+i*7.72, 104.5, n, 1.65, 2.4)
    p.line([(42.44, 106.8), (42.44, 110.5)], "#ff6732", .85)
    p.poly([(41.31, 107.45), (43.57, 107.45), (42.44, 106.08)], "#ff6732")
    p.label(55.1, 119, "SIGNAL", 11.6, 2.55, ink)
    p.label(54.1, 115.5, "dB", 3.5, 1.96, ink)
    p.label(37.1, 114, "BATT", 8, 2.22, ink)
    p.label(78, 114.2, "QUIET", 10.6, 2.22, "#ac2d19")
    def arc(t, r=52):
        a = radians(32-64*t)
        return 58-r*sin(a), 70.7+r*cos(a)
    for lo, hi, color in [(0, 30, ink), (30, 40, "#d63019")]:
        p.line([arc(i/40) for i in range(lo, hi+1)], color, .66 if lo == 0 else 1.5)
        for i in range(lo, hi+1):
            p.line([arc(i/40), arc(i/40, 55 if i % 5 == 0 else 53.5)], color, .45 if i % 5 == 0 else .26)
    for i, n in enumerate(["0", "1", "3", "5", "7", "9", "+10", "+20", "+30"]):
        p.label(*arc(i/8, 57.6), n, 1.66*len(n), 2.51, ink if i < 6 else "#ae271b")
    return p


def hatch_paint():
    p = Print(0, 49, 155, 63, 5, "#222522")
    p.label(-42, 64, "CAMP RELAY", 42, 4.5)
    p.label(-42, 55, "R-03   /   4.5 V DC", 42, 3.1)
    p.label(-42, 43, "3 x 1.5 V   D CELL", 42, 3.1)
    p.line([(-64, 50), (-20, 50)], paper, .44)
    for i in range(3):
        y = 40+10*i
        s = -1 if i == 1 else 1
        p.line([(3, y), (43, y)], glow, 7)
        p.line([(23+20*s, y), (23+22*s, y)], "#eb3e1b", 4.5)
        p.line([(23-20*s, y), (23-16*s, y)], "#62635b", 7)
        p.label(23+26*s, y, "+", 3, 3.1)
        p.label(23-26*s, y, "-", 3, .67)
    p.specks(800, ["#555449", "#151a1b"])
    return p


def basket():
    p = Print(-46, 68, 100, 100, 4, "#100e0c")
    for y in range(0, 400, 4):
        for x in range((y//4) % 2 * 2, 400, 4):
            p.pen.line((x, y, x+1, y+1), rng.choice(["#363833", "#45413b", "#292824"]))
    return p


def spun(radius):
    # Swarf arcs, tool marks and fine edge wear on two separate nickel caps.
    p = Print(0, 0, radius*2, radius*2, 9, "#d9ceb2")
    for i in range(9, round(radius*9)):
        q = rng.choice(["#c7bca0", "#e1d9c9", "#d5cbbb", "#ebe5d1", "#a99c86"])
        a = rng.randrange(360)
        p.pen.arc([p.pt(-i/9, i/9), p.pt(i/9, -i/9)], a, a+rng.randrange(27, 282), q, 1)
    for _ in range(12):
        t = rng.random()*tau
        p.wear(radius*.72*cos(t), radius*.72*sin(t), rng.uniform(.47, 2.1),
               t+1.2, "#f4dbb1", "#988672", .11)
    return p


def linear(color):
    return [v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4
            for v in (c/255 for c in bytes.fromhex(color.strip("#")))]


class Model:
    def __init__(self):
        self.parts, self.materials, self.maps = {}, [], {}
        self.buf = bytearray()
        self.doc = dict(asset=dict(version="2.0", generator="Camp Relay / Field Works"),
                        scene=0, scenes=[dict(name="R-03", nodes=[])],
                        nodes=[], meshes=[], materials=self.materials, accessors=[],
                        bufferViews=[], images=[], textures=[],
                        samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])

    def block(self, blob, **fields):
        self.buf.extend(bytes(-len(self.buf) % 4))
        array = self.doc["bufferViews"]
        array.append(dict(buffer=0, byteOffset=len(self.buf), byteLength=len(blob), **fields))
        self.buf.extend(blob)
        return len(array)-1

    def mat(self, name, color, rough=.5, metal=0, texture=None, emission=None):
        idx = len(self.materials)
        pbr = dict(baseColorFactor=linear(color)+[1], metallicFactor=metal, roughnessFactor=rough)
        if texture:
            image = io.BytesIO()
            texture.im.save(image, format="PNG", compress_level=7)
            tex = len(self.maps)
            self.maps[idx] = texture
            self.doc["images"].append(dict(name=name, mimeType="image/png",
                                           bufferView=self.block(image.getvalue())))
            self.doc["textures"].append(dict(sampler=0, source=tex))
            pbr["baseColorTexture"] = dict(index=tex)
        row = dict(name=name, pbrMetallicRoughness=pbr)
        if emission:
            row["emissiveFactor"] = linear(emission)
        self.materials.append(row)
        return idx

    def vertex(self, material, pos, normal, local):
        part = self.parts.setdefault(group, {})
        cache, _ = part.setdefault(material, ({}, []))
        coords = tuple(round(i*.001, 9) for i in pos) + tuple(round(i, 7) for i in unit(normal))
        if material in self.maps:
            coords += self.maps[material].uv(*local[:2])
        return cache.setdefault(coords, len(cache))

    def primitive(self, mat, vertices, indices):
        assert len(vertices) < 65536
        def accessor(data, size, kind, **info):
            form = {"H": 5123, "f": 5126}[kind]
            b = self.block(struct.pack(f"<{len(data)}{kind}", *data),
                           target=34963 if kind == "H" else 34962)
            refs = self.doc["accessors"]
            refs.append(dict(bufferView=b, componentType=form, count=len(data)//size,
                             type={1: "SCALAR", 2: "VEC2", 3: "VEC3"}[size], **info))
            return len(refs)-1
        attrs = {}
        for attr, start, dim in [("POSITION", 0, 3), ("NORMAL", 3, 3), ("TEXCOORD_0", 6, 2)]:
            if attr == "TEXCOORD_0" and mat not in self.maps:
                continue
            rows = [v[start:start+dim] for v in vertices]
            bounds = {}
            if attr == "POSITION":
                bounds = dict(min=list(map(min, zip(*rows))), max=list(map(max, zip(*rows))))
            attrs[attr] = accessor([v for row in rows for v in row], dim, "f", **bounds)
        return dict(attributes=attrs, material=mat, indices=accessor(indices, 1, "H"))

    def write(self):
        doc = self.doc
        for name, part in self.parts.items():
            primitives = [self.primitive(m, *data) for m, data in part.items()]
            doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
            doc["nodes"].append(dict(name=name, mesh=len(doc["meshes"])))
            doc["meshes"].append(dict(name=name, primitives=primitives))
        yaw, pitch = radians(27), radians(15)
        cx, sx, cy, sy = cos(pitch/2), -sin(pitch/2), cos(yaw/2), sin(yaw/2)
        eye = sin(yaw)*cos(pitch), sin(pitch), cos(yaw)*cos(pitch)
        target = (.003, .115, 0)
        doc["cameras"] = [dict(name="Three quarter", type="orthographic",
                               orthographic=dict(xmag=.149, ymag=.1413, znear=.01, zfar=2))]
        doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
        doc["nodes"].append(dict(name="Catalogue camera", camera=0,
                                 translation=[a+b*.72 for a, b in zip(target, eye)],
                                 rotation=[cy*sx, sy*cx, -sy*sx, cy*cx]))
        self.buf.extend(bytes(-len(self.buf) % 4))
        doc["buffers"] = [dict(byteLength=len(self.buf))]
        text = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
        text += b" " * (-len(text) % 4)
        output.write_bytes(struct.pack("<4sIII4s", b"glTF", 2, 28+len(text)+len(self.buf),
                                       len(text), b"JSON") + text +
                           struct.pack("<I4s", len(self.buf), b"BIN\x00") + self.buf)
        print(output.name, output.stat().st_size, "bytes;", len(doc["meshes"]), "assemblies;",
              sum(len(i)//3 for p in self.parts.values() for _, i in p.values()), "triangles")


model = Model()
enamel = model.mat("Signal red | enamel", red, .31, .13)
skin = model.mat("R-03 | silk screen", "#ffffff", .34, .1, face_paint())
panel = model.mat("Instrument markings", "#ffffff", .5, .15, panel_paint())
dial = model.mat("Backlit celluloid", "#ffffff", .24, 0, meter_paint(), "#3d2506")
hatch = model.mat("Battery chart", "#ffffff", .56, 0, hatch_paint())
cloth = model.mat("Speaker basket", "#ffffff", .94, 0, basket())
oxide = model.mat("Pressed steel | burnt red", "#b72914", .38, .21)
char = model.mat("Bakelite", "#222523", .43, .08)
rubber = model.mat("Moulded rubber", "#171a1b", .67)
ebony = model.mat("Blackened hardware", "#111210", .4, .25)
ivory = model.mat("Bone resin", paper, .32)
nickel = model.mat("Satin nickel", "#d7ceb5", .32, .7)
brass = model.mat("Old brass", "#e5ad56", .38, .63)
steel = model.mat("Oxidized alloy", "#777466", .48, .62)
amber = model.mat("Amber pilot lamp", "#ff9414", .18, .14, emission="#ff6204")
signal = model.mat("Signal needle", "#df2310", .27)
grain = model.mat("Leatherette", "#2b2825", .55)

group = ""
origin, axes = (0, 0, 0), FRONT


@contextmanager
def at(point, basis=FRONT):
    global origin, axes
    old = origin, axes
    origin = transform(origin, axes, point)
    axes = tuple(transform((0, 0, 0), axes, v) for v in basis)
    try:
        yield
    finally:
        origin, axes = old


def vertex(mat, p, normal):
    return model.vertex(mat, transform(origin, axes, p),
                        transform((0, 0, 0), axes, normal), p)


def face(mat, *ids):
    dest = model.parts[group][mat][1]
    for i in range(1, len(ids)-1):
        if len({ids[0], ids[i], ids[i+1]}) == 3:
            dest.extend((ids[0], ids[i], ids[i+1]))


def bridge(mat, a, b):
    assert len(a) == len(b)
    for i in range(len(a)):
        face(mat, a[i-1], a[i], b[i], b[i-1])


def rounded(x, y, w, h, r, n):
    # A single counterclockwise outline with analytical normals.
    for j, (dx, dy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        for k in range(n+1):
            t = (j+k/n)*pi/2
            yield (x+dx*(w/2-r), y+dy*(h/2-r), r, cos(t), sin(t))


def slab(mat, x, y, w, h, r, back, front, bevel, n=4):
    assert front > back and min(w, h) > 2*r
    b = min(bevel, r*.97, (front-back)*.49)
    border = list(rounded(x, y, w, h, r, n))
    low = []
    for height, tilt_sign in ((back+b, -1), (front-b, 1)):
        angles = [-pi/2, -pi/4, 0] if tilt_sign < 0 else [0, pi/4, pi/2]
        if n < 3:
            angles.pop(1)
        for a in angles:
            loop = [vertex(mat, (u+dx*(rr-b+b*cos(a)), v+dy*(rr-b+b*cos(a)), height+b*sin(a)),
                           (dx*cos(a), dy*cos(a), sin(a))) for u, v, rr, dx, dy in border]
            if low:
                bridge(mat, low, loop)
            else:
                face(mat, *reversed(loop))
            low = loop
    face(mat, *low)


def lathe(mat, x, y, path, n=32, teeth=0, hollow=False):
    """Turn a radius/depth cross section. Consecutive points may form a bevel."""
    def ring(r, z, dz, dr):
        if r == 0:
            return [vertex(mat, (x, y, z), (0, 0, -dr))] * n
        return [vertex(mat, (x+(r+off)*u, y+(r+off)*v, z), (dz*u, dz*v, -dr))
                for u, v, off in dirs]

    dirs = [(cos(i*tau/n), sin(i*tau/n), (-teeth if i % 2 else 0)) for i in range(n)]
    if hollow:
        path = [*path, path[0]]
    else:
        path = [(0, path[0][1]), *path, (0, path[-1][1])]
    for (r, z), (r1, z1) in zip(path, path[1:]):
        if teeth and z1 != z:
            for i, (u, v, off) in enumerate(dirs):
                u2, v2, h2 = dirs[i-1]
                dx, dy = (r+off)*u-(r+h2)*u2, (r+off)*v-(r+h2)*v2
                normal = dy*(z1-z), -dx*(z1-z), (r-r1)*(dy*u-dx*v)
                pts = [(x+(q+h)*c, y+(q+h)*s, d) for q, d, c, s, h in
                       [(r, z, u2, v2, h2), (r, z, u, v, off),
                        (r1, z1, u, v, off), (r1, z1, u2, v2, h2)]]
                face(mat, *(vertex(mat, p, normal) for p in pts))
        else:
            bridge(mat, ring(r, z, z1-z, r1-r), ring(r1, z1, z1-z, r1-r))


def disk(mat, x, y, r, lo, hi, b=.24, n=20):
    b = min(b, (hi-lo)*.46, r*.4)
    lathe(mat, x, y, [(r-b, lo), (r, lo+b), (r, hi-b), (r-b, hi)], n)


def rim(mat, x, y, r, w, z, thickness, n=48):
    b = min(.42*w, .45*thickness)
    lathe(mat, x, y, [(r, z), (r, z+thickness-b), (r-b, z+thickness),
                      (r-w+b, z+thickness), (r-w, z+thickness-b), (r-w, z)], n, hollow=True)


def screw(x, y, z, scale=1):
    with at((x, y, z), turn(FRONT, rng.uniform(-1.45, 1.45))):
        s = scale
        disk(ebony, 0, 0, 2.43*s, -.18, .25*s, .12, 12)
        disk(steel, 0, 0, 1.81*s, .19*s, .84*s, .25, 12)
        slab(ebony, 0, 0, 3.08*s, .49*s, .22*s, .82*s, .9*s, .02, 1)


def grille():
    # Thirteen through-cut slots. One strip per aperture, all joined at the
    # circular rim. A convex cap closes each end of the stack.
    x, y, radius, pitch, half = -46, 68, 48, 6.87, 1.81
    bottom, top = 34.62, 37.84
    mat = skin
    for row in range(-6, 7):
        d = row*pitch
        s = sqrt(44.95**2-d*d)-half
        a, b = [(radius**2-h*h)**.5 for h in (d-pitch/2, d+pitch/2)]
        alpha, beta = [atan2(h, w) for h, w in
                       [(d-pitch/2, a), (d+pitch/2, b)]]
        inner, outer = [], []
        for side in (1, -1):
            for k in range(9):
                t = k/8 if side > 0 else 1-k/8
                arc, cap = alpha+t*(beta-alpha), (t-.5)*pi
                outer.append((side*radius*cos(arc), radius*sin(arc)))
                inner.append((side*cos(cap), sin(cap), s*side))
        def cut(r, z, u, v):
            return [vertex(mat, (x+o+r*i, y+d+r*j, z), (-u*i, -u*j, v))
                    for i, j, o in inner]
        def edge(z, u, v):
            return [vertex(mat, (x+i, y+j, z), (i*u, j*u, v)) for i, j in outer]
        path = [edge(bottom, 0, -1), cut(half, bottom, 0, -1), cut(half, bottom, 1, 0),
                cut(half, top-.49, 1, 0), cut(half+.15, top-.14, .707, .707),
                cut(half+.5, top, 0, 1), edge(top, 0, 1)]
        for i in (0, 2, 3, 4, 5):
            bridge(mat, path[i+1], path[i])
        p, q = edge(bottom, 1, 0), edge(top, 1, 0)
        for i in range(1, 9):
            for j in (i, i+9):
                face(mat, p[j-1], p[j], q[j], q[j-1])
    for side in (1, -1):
        outline = [(side*radius*cos(beta+i*(pi-2*beta)/12),
                    side*radius*sin(beta+i*(pi-2*beta)/12)) for i in range(13)]
        top_face = [vertex(mat, (x+i, y+j, top), Z) for i, j in outline]
        low_face = [vertex(mat, (x+i, y+j, bottom), BACK[2]) for i, j in outline]
        face(mat, *top_face)
        face(mat, *reversed(low_face))
        p, q = [[vertex(mat, (x+i, y+j, z), (i, j, 0)) for i, j in outline]
                for z in (bottom, top)]
        for j in range(1, len(p)):
            face(mat, p[j-1], p[j], q[j], q[j-1])
    disk(cloth, x, y, 48.5, 34.19, 34.73, .08, 80)
    rim(oxide, x, y, 50.7, 3, 34.25, 2.21, 80)
    rim(ebony, x, y, 49.98, 2.18, 35.62, 1.81, 88)
    rim(brass, x, y, 49.65, 1.17, 36.91, 1.02, 88)


def cabinet():
    global group
    group = "01  /  Two-piece weather shell"
    slab(oxide, 0, 79, 222.4, 144.4, 17, -31, -8.6, 6.4, 9)
    slab(rubber, 0, 79, 222, 144, 16.7, -11.7, -4.5, 2.1, 9)
    slab(enamel, 0, 79, 224, 146, 17.5, -5.9, 33.7, 5.8, 10)
    slab(oxide, 0, 79, 214, 136, 13, 31.2, 33.99, 1.25, 8)
    slab(skin, 0, 79, 212.3, 134.3, 12.6, 33.6, 34.5, .34, 8)
    for y in [19, 139]:
        screw(-99, y, 34.47, 1.04)
    for x in (-80, 80):
        with at((x, 0, 0), UP):
            slab(rubber, 0, 0, 32, 48, 6, 0, 8, 2.32)
            slab(char, 0, 0, 33, 49, 6.2, 4.25, 7.44, 1.1)
    group = "02  /  Slotted speaker and basket"
    grille()
    group = "03  /  Rear hatch and latch"
    with at((0, 0, 0), BACK):
        slab(ebony, 0, 49, 157, 64, 8, 30, 32.2, 1)
        slab(hatch, 0, 49, 154.5, 61.6, 7.1, 31.9, 33.6, .84)
        slab(rubber, 62, 49, 15, 32, 4.2, 33.45, 34.8, .55)
        slab(steel, 62, 53, 12.5, 20, 2.2, 34.5, 36.23, .78)
        for i in range(5):
            slab(nickel, 62, 48+i*2, 8.5, 1.02, .28, 36.1, 36.94, .25, 1)
        for x in (-96, 96):
            for y in (23, 134):
                screw(x, y, 30.9, 1.4)
        for x in (-54, 0, 54):
            for i in range(4):
                slab(ebony, x, 103+i*6.75, 48.5, 3.6, 1.72, 30.7, 31.34, .24, 2)
                slab(enamel, x, 104.7+i*6.75, 48.66, 1.62, .79, 30.9, 32.59, .58, 2)
    group = "04  /  Side jack and grip"
    for s, basis in [(1, SIDE), (-1, LEFT)]:
        with at((0, 0, 0), basis):
            if s == 1:
                slab(rubber, -12, 75, 21, 41, 7, 111.5, 113.2, .63)
                for i, yy in enumerate([66, 84]):
                    disk(ebony, -12, yy, 7, 113, 114, n=16)
                    rim(nickel if i else brass, -12, yy, 6, 2.5, 113.86, 2, 8)
                    disk(rubber, -12, yy, 3.72, 113.99, 114.43, n=16)
            else:
                slab(ebony, 12, 78, 22, 46, 7, 111.3, 113.2, .74)
                slab(char, 12, 78, 18, 40, 6, 113, 116.52, 1.64)
                for y in range(69, 89, 3):
                    slab(rubber, 12, y, 13, 1.55, .63, 116.43, 117.44, .37, 2)
            for y in range(25, 49, 5):
                slab(oxide, -12*s, y, 24, 2.51, 1.24, 111.7, 113.8, .86, 3)


def instruments():
    global group
    group = "05  /  Flight of the needle"
    slab(oxide, 58, 79, 87, 125, 9, 34, 36.5, 1.18)
    slab(ebony, 58, 79, 85.8, 123.8, 8.2, 35.3, 38.3, 1.24)
    slab(nickel, 58, 79, 84.5, 122.5, 7.6, 37.5, 39.17, .81)
    slab(panel, 58, 79, 82.5, 120.5, 6.85, 38.71, 39.58, .39, 7)
    for x in (22.7, 93.3):
        for y in (24.5, 133.5):
            screw(x, y, 39.54, .76)
    # Dial bezel, recess, plate and moving needle.
    slab(ebony, 58, 116, 73, 37.5, 5, 39.4, 42.25, 1.11)
    slab(brass, 58, 116, 70, 35, 4.45, 41.9, 42.97, .41)
    slab(char, 58, 116, 68.66, 33.76, 4.02, 42.61, 43.33, .32)
    slab(dial, 58, 116, 66.7, 31.8, 3.42, 43, 43.72, .23)
    with at((58, 111.85, 43.77), turn(FRONT, -.69)):
        slab(signal, 0, 7.95, .88, 16.47, .21, -.13, .49, .09, 2)
    disk(char, 58, 111.92, 2, 43.64, 44.38, n=18)
    disk(brass, 58, 111.92, .91, 44.28, 44.8, .15, 16)
    # Collars and actual fluted shafts, not normal-map stripes.
    for x, radius, a, front, count, title in [(38, 11.9, .61, 54.3, 28, "Volume"),
                                              (76, 15.4, -.73, 55.7, 36, "Channel")]:
        group = "06  /  "+title
        y, r = 68.6, radius
        disk(ebony, x, y, r+1, 39.41, 40.9, .56, 48)
        disk(nickel, x, y, r+.45, 40.7, 41.74, .35, 48)
        disk(rubber, x, y, r-1.79, 41.45, front-2, .68, 36)
        lathe(char, x, y, [(r-.05, 42.46), (r-.35, front-2.3)], 2*count, 1.03)
        disk(char, x, y, r-.62, front-2.65, front, 1.02, 52)
        rim(steel, x, y, r-2.5, .71, front-.13, .52, 48)
        disk(ebony, x, y, r-3.11, front-.18, front+.32, .15, 48)
        cap = model.mat("Spun nickel | "+title, "#ffffff", .32, .61, spun(r-3.81))
        with at((x, y, front)):
            lathe(cap, 0, 0, [(r-3.81, .24), (r-3.81, .66), (r-4.16, .91),
                              (r-4.53, .91), (r-4.88, .65), (r-5.23, .65), (r-5.73, .89)], 40)
        with at((x, y, front), turn(FRONT, a)):
            slab(ebony, 0, r*.61, 2.64, r*.62, .63, -.18, 1.12, .12, 2)
            slab(signal if x > 50 else ivory, 0, r*.61, 1.61, r*.58, .42, .62, 1.38, .16, 2)
        for _ in range(10):
            # Tiny polished scars on the turned edge, sunk into the chamfer.
            with at((x, y, front), turn(FRONT, rng.uniform(0, tau))):
                slab(steel, 0, r-1.58, rng.uniform(.53, 2.03), .21, .09, -.45, .02, .03, 1)
    group = "07  /  Pilot and bat switches"
    disk(ebony, 33, 31.4, 6.89, 39.31, 41.78, .43)
    rim(nickel, 33, 31.4, 6.36, 1.86, 41.12, 2.52, 28)
    lathe(amber, 33, 31.4, [(4.72, 42.66), (4.49, 44.5), (3.6, 45.58), (2.4, 46.08)], 28)
    for x, a in [(57, .53), (82, -.53)]:
        disk(ebony, x, 31.4, 6.67, 39.49, 40.27, .28, 24)
        disk(nickel, x, 31.4, 6.17, 40, 42.39, .39, 6)
        disk(ebony, x, 31.4, 4.46, 42.12, 43, .3)
        rim(brass, x, 31.4, 4.28, .85, 42.8, 1.02, 24)
        with at((x, 31.4, 42.5), tilt(FRONT, a)):
            lathe(nickel, 0, 0, [(1.95, -1), (1.58, 4.78), (2.13, 10),
                                  (2.05, 11.31), (1.32, 12.23)], 16)


def handle():
    global group
    group = "08  /  Pivoting bail"
    for side, basis in [(1, SIDE), (-1, LEFT)]:
        with at((0, 0, 0), basis):
            disk(ebony, 6*side, 117, 13.52, 110, 116, .85, 32)
            disk(nickel, 6*side, 117, 12.41, 115, 117, .35, 32)
            disk(char, 6*side, 117, 11.86, 116.7, 124.35, 1.71, 36)
            disk(steel, 6*side, 117, 8.22, 124.14, 125.22, .41)
            disk(brass, 6*side, 117, 7.1, 125, 126.42, .38, 8)
            screw(6*side, 117, 126.4, 1.76)
    # Bend a continuous rounded rectangular extrusion over the shoulders.
    with at((0, 117, -6), tilt(FRONT, radians(8))):
        spine = [(-120, 0, 0)]
        for i in range(13):
            a = pi*i/24
            spine.append((-105-15*cos(a), 60+15*sin(a), a))
        for i in range(13):
            a = pi*(12+i)/24
            spine.append((105-15*cos(a), 60+15*sin(a), a))
        spine.append((120, 0, pi))
        def rail(mat, r, offset, z, w, depth):
            last = []
            for x, y, a in spine:
                loop = []
                cap = []
                for u, v, rr, dx, dy in rounded(offset, z, w, depth, r, 3 if w > 5 else 1):
                    q, h = u+rr*dx, v+rr*dy
                    loop.append(vertex(mat, (x-q*cos(a), y+q*sin(a), h),
                                       (-dx*cos(a), dx*sin(a), dy)))
                    if y == 0:
                        cap.append(vertex(mat, (x-q*cos(a), y+q*sin(a), h), (0, -1, 0)))
                if last:
                    bridge(mat, last, loop)
                else:
                    face(mat, *reversed(cap))
                last = loop
            face(mat, *cap)
        rail(char, 2.75, 0, 0, 7.12, 17.8)
        rail(nickel, .52, .22, 8.86, 2.12, 1.18)
        rail(steel, .37, 3.43, 0, 1.13, 6.58)
        with at((0, 75, 0), SIDE):
            slab(rubber, 0, 0, 23.7, 16.6, 7.34, -75, 75, 4.3)
            for s in (-1, 1):
                a, b = sorted([72*s, 78*s])
                slab(nickel, 0, 0, 23.55, 16.52, 7.31, a, b, 1.27)
            for i in range(-14, 15):
                slab(grain, 0, 0, 24.6, 17.58, 7.45, i*4.8-1.24, i*4.8+1.24, .84, 2)


def roof():
    global group
    group = "09  /  Whip antenna"
    with at((-83, 151, 14), UP):
        disk(ebony, 0, 0, 11.6, -1.1, 3.67, .79)
        disk(nickel, 0, 0, 10.48, 3.44, 7.34, .56, 6)
        disk(brass, 0, 0, 8.57, 7.24, 10.36, .48)
        disk(char, 0, 0, 7.83, 9.7, 15.52, 1.64, 28)
        with at((0, 0, 13.58), tilt(turn(FRONT, pi/2), radians(23))):
            disk(rubber, 0, 0, 7.04, -1.25, 21, 1.21)
            for i in range(5):
                disk(char, 0, 0, 8.07-.25*i, 2.6+i*3.72, 5.4+i*3.72, .58)
            lathe(rubber, 0, 0, [(6.38, 20), (5.29, 26), (4.36, 71), (4.28, 75.6),
                                    (3.86, 76.81), (2.22, 77.84)], 24)
            disk(oxide, 0, 0, 4.71, 68, 70.62, .24)
            disk(char, 0, 0, 4.68, 70.41, 75.86, .5)
    group = "10  /  Preset keys"
    with at((0, 151.4, 0), UP):
        slab(ebony, 58, -12.5, 75, 21, 5, -.41, 2.6, 1.18)
        for i, mat in enumerate([ivory, ivory, ivory, oxide]):
            x, h = 32.4+i*17, (6.6 if i == 2 else 10.1)
            slab(mat, x, -12.5, 15, 15, 2.11, 2.19, h, 1.6)
            for j in range(3):
                slab(mat, x, -15+j*2.5, 10, .93, .34, h-.13, h+.5, .25, 1)


if __name__ == "__main__":
    cabinet()
    instruments()
    handle()
    roof()
    model.write()
