#!/usr/bin/env python3
"""Gera o ícone do Nova Launcher (launcher/nova.ico) com o mesmo visual do logo do site.

Uso: python launcher/tools/gerar_icone.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "nova.ico"

S = 1024  # tamanho de trabalho (supersampling)


def cor_lerp(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))  # type: ignore[return-value]


def main() -> int:
    # Fundo: quadrado arredondado com gradiente diagonal #b6f34a -> #38bdf8
    n = 256
    grad = Image.new("RGB", (n, n))
    c1, c2 = (0xB6, 0xF3, 0x4A), (0x38, 0xBD, 0xF8)
    px = grad.load()
    for y in range(n):
        for x in range(n):
            t = (x + y) / (2 * (n - 1))
            px[x, y] = cor_lerp(c1, c2, t)
    grad = grad.resize((S, S), Image.Resampling.BICUBIC).convert("RGBA")

    mask = Image.new("L", (S, S), 0)
    m = ImageDraw.Draw(mask)
    margem = int(S * 2 / 32)
    raio = int(S * 8 / 32)
    m.rounded_rectangle([margem, margem, S - margem, S - margem], radius=raio, fill=255)

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)

    # Traço do "N" estilizado: M9 22V10l7 7V10M23 10v12l-4-4 (viewBox 32x32)
    k = S / 32.0
    pts_a = [(9 * k, 22 * k), (9 * k, 10 * k), (16 * k, 17 * k), (16 * k, 10 * k)]
    pts_b = [(23 * k, 10 * k), (23 * k, 22 * k), (19 * k, 18 * k)]
    traco = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(traco)
    cor = (6, 17, 11, 255)
    largura = int(round(2.6 * k))
    for pts in (pts_a, pts_b):
        d.line(pts, fill=cor, width=largura, joint="curve")
        r = largura // 2
        for (x, y) in (pts[0], pts[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=cor)
    img = Image.alpha_composite(img, traco)

    tamanhos = [16, 24, 32, 48, 64, 128, 256]
    base = img.resize((256, 256), Image.Resampling.LANCZOS)
    base.save(DESTINO, format="ICO", sizes=[(t, t) for t in tamanhos])
    # Prévia PNG para conferência
    previa = RAIZ / "build" / "nova_icone_previa.png"
    previa.parent.mkdir(parents=True, exist_ok=True)
    base.save(previa)
    print(f"{DESTINO} gerado ({DESTINO.stat().st_size} bytes) | prévia: {previa}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
