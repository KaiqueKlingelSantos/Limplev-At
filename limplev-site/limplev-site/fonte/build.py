import base64, re, json, os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))

def b64(path, mime):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()

stripes = ("<svg xmlns='http://www.w3.org/2000/svg' width='360' height='110' viewBox='0 0 360 110'>"
           "<g stroke='white' stroke-width='22' stroke-linecap='round' fill='none'>"
           "<path d='M32 28H188M252 28H318M84 82H138M204 82H330'/></g></svg>")
swoosh = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 24' preserveAspectRatio='none'>"
          "<path d='M5 17C60 6 140 4 195 11' stroke='%2366DACD' stroke-width='7' fill='none' stroke-linecap='round'/></svg>")

rep = {
    "FONT_BALOO": b64(f"{ROOT}/fonts/baloo-2-latin-wght-normal.woff2", "font/woff2"),
    "FONT_FIGTREE": b64(f"{ROOT}/fonts/figtree-latin-wght-normal.woff2", "font/woff2"),
    "LOGO": b64(f"{ROOT}/assets/logo.webp", "image/webp"),
    "GALAO": b64(f"{ROOT}/assets/galao.webp", "image/webp"),
    "ANTES": b64(f"{ROOT}/assets/antes.webp", "image/webp"),
    "DEPOIS": b64(f"{ROOT}/assets/depois.webp", "image/webp"),
    "THUMB5": b64(f"{ROOT}/assets/thumb5.webp", "image/webp"),
    "THUMB2": b64(f"{ROOT}/assets/thumb2.webp", "image/webp"),
    "LOGO_SM": b64(f"{ROOT}/assets/logo_sm.webp", "image/webp"),
    "GALAO2L": b64(f"{ROOT}/assets/galao2l.webp", "image/webp"),
    "TEX5": b64(f"{ROOT}/assets/tex5.jpg", "image/jpeg"),
    "TEX2": b64(f"{ROOT}/assets/tex2.jpg", "image/jpeg"),
    "MODELS": open(f"{ROOT}/assets/models.json").read(),
    "THREE_SRC": os.environ.get("THREE_SRC", "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"),
    "SWOOSH": "data:image/svg+xml," + swoosh.replace("<", "%3C").replace(">", "%3E").replace("#", "%23"),
}
rep["STRIPES"] = "data:image/svg+xml," + stripes.replace("<", "%3C").replace(">", "%3E")

tpl = open(f"{ROOT}/template.html", encoding="utf-8").read()

WA = "https://wa.me/5514997571844?text="
def wa(m):
    return WA + quote(m.group(1), safe="")
tpl = re.sub(r"\{\{WA\|(.+?)\}\}", wa, tpl)
for k, v in rep.items():
    tpl = tpl.replace("{{" + k + "}}", v)
left = re.findall(r"\{\{[^}]+\}\}", tpl)
assert not left, left

# ---------- versão completa para hospedar (index.html) ----------
ld = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "LocalBusiness",
            "name": "LIMPLEV",
            "description": "Empresa de produtos de limpeza em Ourinhos/SP.",
            "telephone": "+55 14 99757-1844",
            "email": "lmlprodutosdelimpeza@gmail.com",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": "Rua Bernardino Landulfo, 415 - Vila Vilar",
                "addressLocality": "Ourinhos",
                "addressRegion": "SP",
                "addressCountry": "BR",
            },
            "sameAs": ["https://www.instagram.com/limplevlimpeza/"],
        },
        {
            "@type": "Product",
            "name": "LIMPLEV 3 em 1",
            "brand": {"@type": "Brand", "name": "LIMPLEV"},
            "description": "Limpador indicado para pisos, pedras e telhados. Embalagens de 2 litros e 5 litros.",
        },
    ],
}
head = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>LIMPLEV | Limpador 3 em 1 para pisos, pedras e telhados em Ourinhos/SP</title>
<meta name="description" content="LIMPLEV, empresa de produtos de limpeza em Ourinhos/SP. Conheça o LIMPLEV 3 em 1 para pisos, pedras e telhados, em embalagens de 2 e 5 litros. Peça pelo WhatsApp (14) 99757-1844.">
<meta name="theme-color" content="#1435F4">
<meta name="robots" content="index, follow">
<!-- Quando o site tiver domínio, preencha: <link rel="canonical" href="https://SEU-DOMINIO/"> e <meta property="og:url" ...> / <meta property="og:image" ...> -->
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="LIMPLEV">
<meta property="og:title" content="LIMPLEV | Produtos de limpeza em Ourinhos/SP">
<meta property="og:description" content="LIMPLEV 3 em 1 para pisos, pedras e telhados. Embalagens de 2 e 5 litros. Peça pelo WhatsApp.">
<meta name="geo.region" content="BR-SP">
<meta name="geo.placename" content="Ourinhos">
<link rel="icon" type="image/png" href="{b64(f'{ROOT}/assets/favicon.png', 'image/png')}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
"""
m = re.match(r"(<style>.*?</style>)\s*(.*)", tpl, re.S)
style, body = m.group(1), m.group(2)
head = head.replace("</head>", style + "\n</head>")
full = head + body + "\n</body>\n</html>\n"
out = os.path.join(ROOT, "..", "index.html")
open(out, "w", encoding="utf-8").write(full)
print("index.html gerado:", os.path.getsize(out) // 1024, "KB")
