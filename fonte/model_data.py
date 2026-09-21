import os
"""Gera os contornos das embalagens (a partir do recorte) para montar o modelo 3D no navegador."""
import json
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_previa"); os.makedirs(SP, exist_ok=True)


def contours(mask, eps=1.2):
    m = (mask * 255).astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hier = hier[0]
    # maior contorno externo + seus furos
    outers = [i for i, h in enumerate(hier) if h[3] == -1]
    main = max(outers, key=lambda i: cv2.contourArea(cs[i]))
    def simp(c):
        a = cv2.approxPolyDP(c, eps, True)[:, 0, :]
        return [[int(x), int(y)] for x, y in a]
    holes = [simp(cs[i]) for i, h in enumerate(hier) if h[3] == main and cv2.contourArea(cs[i]) > 200]
    return {"outer": simp(cs[main]), "holes": holes}


def build(name, path, cap_xmax, split_pad, body_depth_ratio, top_depth_ratio, caps):
    im = np.array(Image.open(path))
    a = im[..., 3] > 127
    a = ndi.binary_opening(a, structure=np.ones((3, 3)))
    H, W = a.shape
    cap_bottom = max(c['bottom'] for c in caps)
    top = min(c['top'] for c in caps)
    cx0 = min(c['x0'] for c in caps); cx1 = max(c['x1'] for c in caps)
    # furo da alça
    filled = ndi.binary_fill_holes(a)
    hole = filled & ~a
    hy = np.where(hole.any(1))[0]
    split = int(hy.max() + split_pad)
    nocap = a.copy()
    nocap[:cap_bottom, :cap_xmax] = False
    body = nocap.copy(); body[:split] = False
    topm = nocap.copy(); topm[split + 6:] = False
    data = {
        "W": W, "H": H,
        "cap": caps,
        "split": split,
        "bodyDepth": round(W * body_depth_ratio),
        "topDepth": round(W * top_depth_ratio),
        "body": contours(body),
        "top": contours(topm),
    }
    # cor do plástico: mediana dos pixels claros e pouco saturados
    rgb = im[..., :3].astype(int)
    sat = rgb.max(-1) - rgb.min(-1)
    pl = rgb[a & (sat < 18) & (rgb.mean(-1) > 150)]
    data["plastic"] = "#%02x%02x%02x" % tuple(np.median(pl, 0).astype(int))
    data.update(COLORS[name])  # cores medidas na própria foto (plástico da frente e tampa)
    print(name, "W,H", W, H, "cap", data["cap"], "split", split, "pts", len(data["body"]["outer"]), len(data["top"]["outer"]), "holes", len(data["top"]["holes"]), "plastic", data["plastic"])
    # prévia
    dbg = Image.open(path).convert("RGBA")
    bgim = Image.new("RGBA", dbg.size, (255, 0, 255, 255)); bgim.alpha_composite(dbg)
    d = ImageDraw.Draw(bgim)
    for part, col in (("body", (0, 200, 0)), ("top", (255, 120, 0))):
        d.line([tuple(p) for p in data[part]["outer"]] + [tuple(data[part]["outer"][0])], fill=col, width=3)
        for h in data[part]["holes"]:
            d.line([tuple(p) for p in h] + [tuple(h[0])], fill=(0, 255, 255), width=3)
    d.rectangle([cx0, top, cx1, cap_bottom], outline=(255, 0, 0), width=3)
    bgim.convert("RGB").save(f"{SP}/dbg_{name}.png")
    return data


COLORS = {"5": {"plastic": "#e2e0da", "capColor": "#e2e0da"},
          "2": {"plastic": "#d6d7d4", "capColor": "#d6d7d4"}}

models = {
    "5": build("5", "assets/galao_full.png", 200, 45, 0.42, 0.27,
               [{"top": 5, "bottom": 63, "x0": 32, "x1": 145}, {"top": 62, "bottom": 85, "x0": 26, "x1": 158}]),
    "2": build("2", "assets/2l_full.png", 370, 48, 0.52, 0.40,
               [{"top": 6, "bottom": 99, "x0": 114, "x1": 329}]),
}
json.dump(models, open("assets/models.json", "w"), separators=(",", ":"))
