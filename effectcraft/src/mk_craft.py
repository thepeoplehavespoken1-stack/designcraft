"""Builds the EffectCraft title templates for the studio (6 looks x 2 channels x 2 shapes) and a manifest.
Run: python3 mk_craft.py <effectcraft-cli> <outdir>"""
import json, os, subprocess, sys

EC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
PAL = {"tphs": {"dark": "#1B1030", "main": "#FFD400", "alt": "#FF5A6E", "white": "#FFFFFF"},
       "www": {"dark": "#12062B", "main": "#31E6FF", "alt": "#FF4FD8", "white": "#FFF6A0"}}
SHAPES = {"9x16": (1080, 1920), "16x9": (1920, 1080)}
DUR, FPS = 3.0, 30
IN0, IN1, OUT0, OUT1 = 0.0, 0.4, 2.55, 2.95


def ec(args):
    r = subprocess.run([EC] + args + ["--json"], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("effectcraft failed: " + " ".join(args)[:300] + "\n" + (r.stdout + r.stderr)[-800:])
    return json.loads(r.stdout)


def key(layer, path, t, v):
    return {"command": "prop.addKey", "params": {"layer": layer, "path": path, "time": t, "value": v}}


def build(ch, shape, v):
    W, H = SHAPES[shape]
    p = PAL[ch]
    cx, cy = W / 2.0, H * (0.105 if shape == "9x16" else 0.13)
    bw, bh = (W * 0.86, H * 0.105) if shape == "9x16" else (W * 0.62, H * 0.17)
    size = round(bh * 0.52)
    path = os.path.join(OUT, "%s_%s_%d.ecproj" % (ch, shape, v))
    if os.path.exists(path):
        os.remove(path)
    bar_fill = [p["dark"], p["dark"], p["alt"], None, p["dark"], p["main"]][v]
    txt_fill = [p["main"], p["white"], p["white"], p["main"], p["white"], p["dark"]][v]
    steps = [{"command": "comp.new", "params": {"name": "Title", "width": W, "height": H, "frameRate": FPS, "duration": DUR}}]
    n_shapes = 0
    if bar_fill:
        steps.append({"command": "layer.newShape", "params": {"kind": "rounded", "name": "Bar", "size": [bw, bh], "fill": bar_fill}})
        n_shapes += 1
    if v in (0, 3, 4):  # a thin accent line under the words
        steps.append({"command": "layer.newShape", "params": {"kind": "rect", "name": "Line", "size": [bw * 0.9, bh * 0.07], "fill": p["alt"]}})
        n_shapes += 1
    tp = {"text": "THE TITLE", "name": "Words", "size": size, "fill": txt_fill, "justify": "center", "font": "Inter", "style": "Black",
          "position": [cx, cy + size * 0.36]}
    if v == 3:
        tp.update({"stroke": p["dark"], "applyStroke": True, "strokeWidth": max(6, size * 0.12), "strokeOverFill": False})
    steps.append({"command": "layer.newText", "params": tp})
    res = ec(["run", "--commands", "-", "--empty", "--save-as", path]) if False else None
    r = subprocess.run([EC, "run", "--commands", "-", "--empty", "--save-as", path, "--json"], input=json.dumps(steps), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("build failed %s: %s" % (path, (r.stdout + r.stderr)[-800:]))
    ids = [x["result"].get("layer") for x in json.loads(r.stdout)["result"][1:]]
    names = (["Bar"] if bar_fill else []) + (["Line"] if v in (0, 3, 4) else []) + ["Words"]
    L = dict(zip(names, ids))
    ks = []
    pos = {"Bar": [cx, cy, 0], "Line": [cx, cy + bh * 0.62, 0], "Words": None}
    for n in ("Bar", "Line"):
        if n in L:
            ks.append({"command": "prop.set", "params": {}})  # placeholder, removed below
    ks = []
    sets = []
    for n in ("Bar", "Line"):
        if n in L:
            sets += ["set", "Title", str(L[n]), "transform/position", json.dumps(pos[n])]
    movers = [n for n in ("Bar", "Words", "Line") if n in L]
    wpos = [cx, cy + size * 0.36, 0]
    home = {"Bar": pos["Bar"], "Line": pos["Line"], "Words": wpos}
    # the way out: every look fades
    for n in movers:
        ks += [key(L[n], "transform/opacity", OUT0, 100), key(L[n], "transform/opacity", OUT1, 0)]
    if v == 0:  # bar wipes open, words fade up
        ks += [key(L["Bar"], "transform/scale", 0, [0, 100, 100]), key(L["Bar"], "transform/scale", 0.35, [100, 100, 100]),
               key(L["Line"], "transform/scale", 0.25, [0, 100, 100]), key(L["Line"], "transform/scale", 0.7, [100, 100, 100]),
               key(L["Words"], "transform/opacity", 0.2, 0), key(L["Words"], "transform/opacity", 0.55, 100),
               key(L["Words"], "transform/scale", 0.2, [80, 80, 100]), key(L["Words"], "transform/scale", 0.55, [100, 100, 100])]
    elif v == 1:  # slides in from the left, a little past, then settles
        for n in movers:
            h = home[n]
            ks += [key(L[n], "transform/position", 0, [h[0] - W, h[1], 0]), key(L[n], "transform/position", 0.32, [h[0] + W * 0.03, h[1], 0]),
                   key(L[n], "transform/position", 0.45, h), key(L[n], "transform/position", OUT0, h), key(L[n], "transform/position", OUT1, [h[0] + W, h[1], 0])]
    elif v == 2:  # pops up with a bounce
        for n in movers:
            ks += [key(L[n], "transform/scale", 0, [0, 0, 100]), key(L[n], "transform/scale", 0.22, [112, 112, 100]),
                   key(L[n], "transform/scale", 0.34, [96, 96, 100]), key(L[n], "transform/scale", 0.44, [100, 100, 100])]
    elif v == 3:  # words rise, the line grows under them
        h = home["Words"]
        ks += [key(L["Words"], "transform/position", 0, [h[0], h[1] + bh * 0.8, 0]), key(L["Words"], "transform/position", 0.4, h),
               key(L["Words"], "transform/opacity", 0, 0), key(L["Words"], "transform/opacity", 0.3, 100),
               key(L["Line"], "transform/scale", 0.3, [0, 100, 100]), key(L["Line"], "transform/scale", 0.75, [100, 100, 100])]
    elif v == 4:  # slams down like a stamp, a little crooked
        for n in movers:
            ks += [key(L[n], "transform/scale", 0, [240, 240, 100]), key(L[n], "transform/scale", 0.18, [94, 94, 100]),
                   key(L[n], "transform/scale", 0.28, [100, 100, 100]), key(L[n], "transform/opacity", 0, 0), key(L[n], "transform/opacity", 0.12, 100)]
    elif v == 5:  # drops in from the top, leaves upward
        for n in movers:
            h = home[n]
            ks += [key(L[n], "transform/position", 0, [h[0], -bh, 0]), key(L[n], "transform/position", 0.3, [h[0], h[1] + bh * 0.12, 0]),
                   key(L[n], "transform/position", 0.42, h), key(L[n], "transform/position", OUT0, h), key(L[n], "transform/position", OUT1, [h[0], -bh, 0])]
    if sets:
        for i in range(0, len(sets), 5):
            r = subprocess.run([EC] + sets[i:i + 5] + [path, "--save", "--json"], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit("set failed: " + (r.stdout + r.stderr)[-500:])
    r = subprocess.run([EC, "run", "--commands", "-", path, "--save", "--json"], input=json.dumps(ks), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("keys failed %s: %s" % (path, (r.stdout + r.stderr)[-800:]))
    if v == 4:
        for n in movers:
            subprocess.run([EC, "set", "Title", str(L[n]), "transform/rotation", "-4", path, "--save", "--json"], capture_output=True, text=True, check=True)
    return {"file": os.path.basename(path), "words": L["Words"], "size": size, "fit": round((bw * 0.90) if bar_fill else (W * 0.9)), "caps": True}


man = {"dur": DUR, "fps": FPS, "frames": int(DUR * FPS), "count": 6, "tpl": {}}
for ch in PAL:
    for shape in SHAPES:
        for v in range(6):
            man["tpl"]["%s_%s_%d" % (ch, shape, v)] = build(ch, shape, v)
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print("built", len(man["tpl"]))
