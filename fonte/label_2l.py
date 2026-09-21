"""Refaz em alta resolução o rótulo do frasco de 2 L (a imagem original tem só 155x251 px).
O desenho segue o rótulo original: faixas azuis com losangos, fundo amarelo, pílula "3 em 1",
logo LIMPLEV (arquivo original da marca), texto do Instagram, QR code e "2 ℓ".
Gera assets/2l_full.png e assets/galao2l.webp."""
import base64, io, os, sys
import numpy as np, cv2, segno
from PIL import Image
from scipy import ndimage as ndi
from playwright.sync_api import sync_playwright

SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_previa"); os.makedirs(SP, exist_ok=True)
S = 8                       # escala de trabalho em relação à imagem original
C = (620, 1420); ANG = -4.5  # o rótulo na foto está girado ~4,5°
FINAL_H = 1400

# ---------------- base ampliada + recorte ----------------
src = cv2.imread("originais/frasco-2l.png")[:, :119]
up = cv2.resize(src, (src.shape[1] * S, src.shape[0] * S), interpolation=cv2.INTER_LANCZOS4)
blur = cv2.GaussianBlur(up, (0, 0), 4.4)
up = cv2.addWeighted(up, 1.45, blur, -0.45, 0)
im = cv2.cvtColor(up, cv2.COLOR_BGR2RGB).astype(float)
H, W, _ = im.shape
r, g, b = im[..., 0], im[..., 1], im[..., 2]
k = S / 4.0
bg_like = (r >= 238) & (b < 30) & (g > 200)
cut = int(467 * k)
bg_like[:, cut:] = True
lab, n = ndi.label(bg_like)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
fg = ndi.binary_opening(~bg, structure=np.ones((9, 9)))
l2, n2 = ndi.label(fg); fg = l2 == (1 + int(np.argmax(ndi.sum(fg, l2, range(1, n2 + 1)))))
fg = ndi.binary_fill_holes(fg)
small = cv2.resize(up, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
gc = np.full((H // 2, W // 2), cv2.GC_PR_BGD, np.uint8)
fgs = cv2.resize(fg.astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_NEAREST).astype(bool)
bgs = cv2.resize(bg.astype(np.uint8), (W // 2, H // 2), interpolation=cv2.INTER_NEAREST).astype(bool)
gc[fgs] = cv2.GC_PR_FGD; gc[ndi.binary_erosion(fgs, iterations=28)] = cv2.GC_FGD; gc[bgs] = cv2.GC_BGD; gc[:, cut // 2:] = cv2.GC_BGD
cv2.grabCut(small, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
fgs = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
l2, n2 = ndi.label(fgs); fgs = ndi.binary_fill_holes(l2 == (1 + int(np.argmax(ndi.sum(fgs, l2, range(1, n2 + 1))))))
fg = cv2.resize(fgs.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST).astype(bool)
holecol = (r > 205) & (g > 210) & (b < 60) & (np.abs(r - g) < 30)
holecol[int(480 * k):] = False
l3, n3 = ndi.label(holecol & fg)
for i in range(1, n3 + 1):
    ys, xs = np.where(l3 == i)
    if len(ys) > 800 * k * k:
        fg[ndi.binary_dilation(ndi.binary_fill_holes(l3 == i), iterations=2)] = False
fg = ndi.gaussian_filter(fg.astype(float), 6.0) > 0.5
alpha = ndi.gaussian_filter(ndi.binary_erosion(fg, iterations=2).astype(float), 1.6)

# ---------------- arte do rótulo (SVG) ----------------
def b64png(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()

def font(path):
    return "data:font/woff2;base64," + base64.b64encode(open(path, "rb").read()).decode()

BALOO = font("fonts/baloo-2-latin-wght-normal.woff2")
FIG = font("fonts/figtree-latin-wght-normal.woff2")
LOGO = b64png("assets/logo_full.png")

YEL, BAND, DIAM, EDGE, NAVY, TEAL = "#DFE72A", "#26489F", "#1A3480", "#122462", "#1B2A78", "#5ED3B6"
SPARK = "M12 1.5c.9 5.9 4.6 9.6 10.5 10.5-5.9.9-9.6 4.6-10.5 10.5C11.1 16.6 7.4 12.9 1.5 12 7.4 11.1 11.1 7.4 12 1.5Z"

def spark(x, y, s, col):
    return f'<path d="{SPARK}" fill="{col}" transform="translate({x - s/2} {y - s/2}) scale({s/24})"/>'

top_band = ("M293 1027 H948 V1077 C925 1075 870 1073 818 1079 C780 1084 772 1136 700 1139 "
            "C640 1141 612 1109 560 1101 C500 1095 420 1099 360 1103 C325 1105 305 1106 293 1107 Z")
bot_band = ("M293 1708 H948 V1605 C925 1612 895 1628 860 1648 C820 1668 785 1688 735 1690 "
            "C690 1692 650 1672 610 1655 C575 1641 545 1637 512 1640 C470 1645 430 1660 392 1660 "
            "C352 1660 332 1652 320 1637 C312 1624 304 1600 293 1596 Z")

qr = segno.make("https://www.instagram.com/limplevlimpeza/", error="h")
mat = [list(row) for row in qr.matrix]
nq = len(mat)
QX, QY, QS = 668, 1536, 170         # caixa branca do QR
pad = 12; cell = (QS - 2 * pad) / nq
qrects = []
for yy, row in enumerate(mat):
    for xx, v in enumerate(row):
        if v:
            qrects.append(f'<rect x="{QX+pad+xx*cell:.2f}" y="{QY+pad+yy*cell:.2f}" width="{cell+0.35:.2f}" height="{cell+0.35:.2f}"/>')
cx, cy = QX + QS / 2, QY + QS / 2
insta = (f'<circle cx="{cx}" cy="{cy}" r="17" fill="#fff"/>'
         f'<rect x="{cx-11}" y="{cy-11}" width="22" height="22" rx="7" fill="none" stroke="{NAVY}" stroke-width="3.2"/>'
         f'<circle cx="{cx}" cy="{cy}" r="5.2" fill="none" stroke="{NAVY}" stroke-width="3.2"/>'
         f'<circle cx="{cx+6.2}" cy="{cy-6.2}" r="1.8" fill="{NAVY}"/>')

ell = "M0 34 C8 26 17 12 16 5 C15 -1 8 0 8 12 L8 30 C8 37 13 39 19 34"   # "ℓ" cursivo

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="250 980 750 820" width="{750*1.5}" height="{820*1.5}">
<defs>
<style>
@font-face{{font-family:B;src:url({BALOO}) format("woff2");font-weight:400 800}}
@font-face{{font-family:F;src:url({FIG}) format("woff2");font-weight:300 900}}
</style>
<pattern id="diam" patternUnits="userSpaceOnUse" width="64" height="64" patternTransform="rotate(8)">
<rect width="64" height="64" fill="{BAND}"/>
<rect x="10" y="10" width="22" height="22" rx="5" fill="{DIAM}" transform="rotate(45 21 21)"/>
<rect x="42" y="42" width="22" height="22" rx="5" fill="{DIAM}" transform="rotate(45 53 53)"/>
</pattern>
<clipPath id="lbl"><rect x="293" y="1027" width="655" height="681" rx="6"/></clipPath>
</defs>
<g clip-path="url(#lbl)">
<rect x="293" y="1027" width="655" height="681" fill="{YEL}"/>
<path d="{top_band}" fill="url(#diam)" stroke="{EDGE}" stroke-width="3.5"/>
<path d="{bot_band}" fill="url(#diam)" stroke="{EDGE}" stroke-width="3.5"/>
</g>
<!-- pílula 3 em 1 -->
<rect x="386" y="1194" width="360" height="64" rx="32" fill="{NAVY}" stroke="#3E63D6" stroke-width="3"/>
<text x="414" y="1248" font-family="B" font-weight="800" font-size="56" fill="#fff">3</text>
<text x="446" y="1247" font-family="B" font-weight="800" font-size="19" fill="#fff" letter-spacing="0.5">EM</text>
<text x="478" y="1248" font-family="B" font-weight="800" font-size="56" fill="#fff">1</text>
{spark(461, 1213, 16, "#E7EB0B")}
<g font-family="F" font-weight="800" font-size="13.5" fill="#fff" letter-spacing="0.6">
<text x="522" y="1217">LIMPA</text>
<text x="522" y="1232">PISOS, PEDRAS</text>
<text x="522" y="1247">E TELHADOS</text>
</g>
{spark(716, 1211, 18, "#E7EB0B")}
{spark(728, 1241, 11, "#E7EB0B")}
<!-- logo original -->
<image href="{LOGO}" x="417" y="1258" width="400" height="{400*379/779:.1f}"/>
{spark(448, 1291, 20, TEAL)}
{spark(846, 1372, 22, TEAL)}
{spark(726, 1462, 17, TEAL)}
{spark(918, 1318, 24, TEAL)}
{spark(936, 1384, 18, TEAL)}
<!-- linha abaixo da logo -->
<text x="0" y="0" font-family="F" font-weight="800" font-size="19.5" fill="{NAVY}" letter-spacing="0.8" transform="translate(440 1478) rotate(-6.5)">REVITALIZAÇÃO GARANTIDA</text>
<!-- Instagram -->
<g font-family="F" font-weight="800" font-size="24.5" fill="{NAVY}" letter-spacing="0.2">
<text x="353" y="1580">Acompanhe nosso</text>
<text x="353" y="1609">trabalho no Instagram</text>
</g>
<rect x="{QX}" y="{QY}" width="{QS}" height="{QS}" rx="12" fill="#fff" stroke="#DADDE8" stroke-width="2"/>
<g fill="{NAVY}">{''.join(qrects)}</g>
{insta}
<!-- conteúdo 2 ℓ -->
<text x="450" y="1652" font-family="F" font-weight="800" font-size="10.5" fill="#fff" letter-spacing="1">CONTEÚDO</text>
<text x="444" y="1696" font-family="B" font-weight="800" font-size="54" fill="#fff">2</text>
<path d="{ell}" transform="translate(478 1655) scale(1.12)" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""
open(f"{SP}/label2l.svg", "w").write(svg)

with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": 1125, "height": 1230})
    pg.set_content(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
    pg.wait_for_timeout(400)
    png = pg.screenshot(omit_background=True, clip={"x": 0, "y": 0, "width": 1125, "height": 1230})
    br.close()
art = Image.open(io.BytesIO(png)).convert("RGBA").resize((750, 820), Image.LANCZOS)
art = np.array(art).astype(float)

# arte no quadro "desentortado" do tamanho da imagem ampliada
canvas = np.zeros((H, W, 4))
x0, y0 = 250, 980
ya, yb = y0, min(H, y0 + 820); xa, xb = x0, min(W, x0 + 750)
canvas[ya:yb, xa:xb] = art[: yb - ya, : xb - xa]

# sombreamento suave do frasco (tirado do amarelo da foto original)
M = cv2.getRotationMatrix2D(C, ANG, 1.0)
rot = cv2.warpAffine(up, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=(0, 242, 254))
rr = cv2.cvtColor(rot, cv2.COLOR_BGR2RGB).astype(float)
L = rr.mean(-1)
ymask = (rr[..., 1] > 150) & (rr[..., 2] < 110) & (rr[..., 0] < 238)
ymask[:1150] = False; ymask[1650:] = False; ymask[:, :300] = False; ymask[:, 940:] = False
wgt = ymask.astype(float)
low = ndi.gaussian_filter(L * wgt, 40) / np.maximum(ndi.gaussian_filter(wgt, 40), 1e-3)
ref = np.percentile(L[ymask], 92)
shade = np.clip(low / ref, 0.7, 1.05)
shade = 1 - (1 - shade) * 0.55
canvas[..., :3] *= shade[..., None]

# volta para a inclinação da foto
Minv = cv2.getRotationMatrix2D(C, -ANG, 1.0)
back = np.dstack([cv2.warpAffine(canvas[..., c], Minv, (W, H), flags=cv2.INTER_CUBIC) for c in range(4)])
a = np.clip(back[..., 3] / 255.0, 0, 1)[..., None]
out = im * (1 - a) + back[..., :3] * a

# comparação lado a lado (antes/depois) para conferência
rgba = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
img = Image.fromarray(rgba, "RGBA")
bbox = img.getbbox()
img = img.crop(bbox)
fh = FINAL_H; fw = round(img.width * fh / img.height)
img = img.resize((fw, fh), Image.LANCZOS)
img.save("assets/2l_full.png")
img.save("assets/galao2l.webp", "WEBP", quality=90, alpha_quality=95, method=6)
print("2L novo", img.size, os.path.getsize("assets/galao2l.webp") // 1024, "KB")
orig = Image.fromarray(np.dstack([im.clip(0, 255), alpha * 255]).astype(np.uint8), "RGBA").crop(bbox).resize((fw, fh), Image.LANCZOS)
cmp_ = Image.new("RGB", (fw * 2 + 20, fh), (20, 53, 244))
cmp_.paste(orig, (0, 0), orig); cmp_.paste(img, (fw + 20, 0), img)
cmp_.save(f"{SP}/cmp2l.png")
