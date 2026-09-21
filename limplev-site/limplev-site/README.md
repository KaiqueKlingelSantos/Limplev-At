# Site LIMPLEV

Site institucional da **LIMPLEV**, empresa de produtos de limpeza em Ourinhos/SP.
A página apresenta o **LIMPLEV 3 em 1** para pisos, pedras e telhados, nas embalagens de 2 L e 5 L,
com as embalagens em 3D (360°) e pedido pelo WhatsApp.

## O que tem aqui

| Pasta ou arquivo | Para que serve |
|---|---|
| `index.html` | **O site pronto.** É um arquivo único, com imagens, fontes e textos embutidos. É só ele que vai para a hospedagem. |
| `imagens/` | Logo e embalagens com fundo transparente, e as fotos de antes e depois, para usar em redes sociais. |
| `fonte/` | Arquivos para editar e gerar o `index.html` de novo (modelo da página, imagens e scripts). |
| `fonte/originais/` | Imagens originais recebidas da LIMPLEV. |

## Como publicar

**Opção 1: Netlify (grátis, recomendado)**
1. Crie uma conta em [netlify.com](https://www.netlify.com), de preferência com o e-mail da LIMPLEV.
2. Clique em **Add new site → Import an existing project → GitHub** e escolha este repositório.
3. Deixe o campo de build vazio e o diretório de publicação como a raiz (`/`).
4. A partir daí, toda alteração enviada para o GitHub é publicada sozinha.

**Opção 2: GitHub Pages**
1. No repositório, vá em **Settings → Pages**.
2. Em "Branch", escolha `main` e a pasta `/ (root)`, e salve.
3. No plano gratuito do GitHub, o repositório precisa ser **público** para usar o Pages.

**Domínio próprio (limplev.com.br):** registre no [Registro.br](https://registro.br) (cerca de R$ 40 por ano)
e aponte o domínio para o Netlify ou o GitHub Pages, seguindo as instruções da própria hospedagem.

## Como editar

- **Textos simples** (telefone, frases): dá para editar direto no `index.html` com qualquer editor de texto.
- **Mudanças maiores:** edite `fonte/template.html` e gere o site de novo.

```bash
cd fonte
pip install pillow numpy scipy opencv-python segno playwright   # só na primeira vez
python3 build.py        # gera ../index.html
```

Se trocar as fotos das embalagens, rode também `model_data.py` e `normalize_tex.py`,
que atualizam o modelo 3D, antes do `build.py`.

## Informações a confirmar com a LIMPLEV

- A foto do galão de 5 L mostra o rótulo antigo ("2 em 1"). Trocar por uma foto com o rótulo "3 em 1".
- No rótulo refeito do frasco de 2 L, confirmar o texto ao lado do "3 em 1", a frase
  "Revitalização garantida" e o destino do QR code (hoje ele abre o Instagram @limplevlimpeza).
- Confirmar se o modo de uso do site também vale para telhados.
- Quando houver domínio, preencher no `<head>` o link canônico e a imagem de prévia (`og:image`).

## Contato da empresa

WhatsApp (14) 99757-1844 · Instagram [@limplevlimpeza](https://www.instagram.com/limplevlimpeza/) ·
lmlprodutosdelimpeza@gmail.com · Rua Bernardino Landulfo, 415 — Vila Vilar, Ourinhos — SP
