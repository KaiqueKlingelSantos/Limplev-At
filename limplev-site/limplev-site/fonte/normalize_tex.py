"""Textura do 3D: uniformiza o branco do plástico da foto (sem tocar no rótulo)
para ficar exatamente no mesmo tom das laterais do modelo."""
import numpy as np, cv2, os
from PIL import Image
from scipy import ndimage as ndi

SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_previa"); os.makedirs(SP, exist_ok=True)
TARGET = {"5": (226, 224, 218), "2": (214, 215, 212)}


def run(n, path):
    im = np.array(Image.open(path)).astype(float)
    rgb, a = im[..., :3], im[..., 3] / 255.0
    solid = a > 0.5
    sat = rgb.max(-1) - rgb.min(-1)
    # zona do rótulo: tudo que é colorido, dilatado e preenchido (inclui código de barras/lote)
    inner = ndi.binary_erosion(solid, iterations=12)  # ignora a franja azul da borda da silhueta
    lab = ndi.binary_dilation((sat > 85) & inner, iterations=4)
    lab = ndi.binary_fill_holes(lab)
    lab = ndi.binary_opening(lab, iterations=3)
    lbl, nl = ndi.label(lab)
    if nl > 1:
        sizes = ndi.sum(lab, lbl, range(1, nl + 1)); lab = lbl == (1 + int(np.argmax(sizes)))
    keep = ndi.gaussian_filter(lab.astype(float), 2.0)  # 1 = rótulo original, 0 = plástico
    plastic = solid & ~lab
    L = rgb.mean(-1)
    # iluminação de baixa frequência da foto (sombras largas) -> removida
    w = plastic.astype(float)
    low = ndi.gaussian_filter(L * w, 28) / np.maximum(ndi.gaussian_filter(w, 28), 1e-3)
    detail = np.clip(L / np.maximum(low, 1), 0.82, 1.06)
    detail = 1 + (detail - 1) * 0.75  # mantém relevo (letras em alto-relevo, bordas) mais suave
    tgt = np.array(TARGET[n], float)
    flat = tgt[None, None, :] * detail[..., None]
    out = rgb * keep[..., None] + flat * (1 - keep[..., None])
    out = np.clip(out, 0, 255).astype(np.uint8)
    # sangria das bordas (fora da silhueta) com a própria cor, para o 3D não pegar fundo
    bgr = cv2.cvtColor(out, cv2.COLOR_RGB2BGR)
    mask = (a < 0.9).astype(np.uint8) * 255
    bled = cv2.inpaint(bgr, mask, 9, cv2.INPAINT_TELEA)
    cv2.imwrite(f"assets/tex{n}.jpg", bled, [cv2.IMWRITE_JPEG_QUALITY, 84])
    print(n, "ok", os.path.getsize(f"assets/tex{n}.jpg") // 1024, "KB")
    prev = Image.new("RGB", (out.shape[1] * 2 + 10, out.shape[0]), (20, 53, 244))
    prev.paste(Image.fromarray(rgb.astype(np.uint8)), (0, 0))
    prev.paste(Image.fromarray(cv2.cvtColor(bled, cv2.COLOR_BGR2RGB)), (out.shape[1] + 10, 0))
    prev.save(f"{SP}/norm{n}.png")


run("5", "assets/galao_full.png")
run("2", "assets/2l_full.png")
