#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Animasi tanaman stroberi — generator SVG sisi server.

Frontend memanggil GET /api/plant?tinggi=..&dvs=.. lalu menyuntikkan SVG ke
panel status. Tinggi kanopi (5..25 cm) menentukan skala batang; jumlah daun
& buah mengikuti fase DVS (0..1) — stroberi generatif menampilkan buah.
"""


def plant_svg(tinggi_cm=5.0, dvs=0.0):
    """SVG tanaman stroberi untuk state (tinggi cm, DVS 0..1)."""
    tinggi_cm = max(5.0, min(25.0, float(tinggi_cm)))
    dvs = max(0.0, min(1.0, float(dvs)))
    h = tinggi_cm * 6.0                      # skala px (25 cm -> 150 px)
    h = min(h, 110.0)
    if dvs < 0.25:
        leaves = 2
    elif dvs < 0.70:
        leaves = 4
    else:
        leaves = 6
    berries = 3 if dvs >= 0.85 else (1 if dvs >= 0.70 else 0)

    leaf = []
    for i in range(leaves):
        y = 118 - h * (0.35 + 0.13 * i)
        s = -1 if i % 2 else 1
        cx = 60 + s * (14 + 3 * i)
        leaf.append(
            f'<ellipse class="leaf" cx="{cx:.1f}" cy="{y:.1f}" '
            f'rx="{13 + 2 * i}" ry="{7 + i}" '
            f'transform="rotate({s * 28} {cx:.1f} {y:.1f})"/>')

    berry = []
    for i in range(berries):
        bx = 60 + (i - 1) * 22
        by = 118 - h * 0.22
        berry.append(
            f'<g class="berry"><circle cx="{bx}" cy="{by:.1f}" r="9"/>'
            f'<g class="seed">'
            f'<circle cx="{bx - 4}" cy="{by - 3:.1f}" r="1"/>'
            f'<circle cx="{bx}" cy="{by - 5:.1f}" r="1"/>'
            f'<circle cx="{bx + 4}" cy="{by - 3:.1f}" r="1"/>'
            f'<circle cx="{bx - 3}" cy="{by + 2:.1f}" r="1"/>'
            f'<circle cx="{bx + 3}" cy="{by + 2:.1f}" r="1"/></g>'
            f'<path d="M{bx - 9} {by - 4:.1f} L{bx} {by - 13:.1f} '
            f'L{bx + 9} {by - 4:.1f}" fill="#16a34a"/></g>')

    flower = ('<g class="flower"><circle cx="60" cy="30" r="5"/>'
              '<circle cx="52" cy="38" r="5"/><circle cx="68" cy="38" r="5"/>'
              '</g>') if dvs >= 0.85 else ""

    return (
        '<svg viewBox="0 0 120 140" xmlns="http://www.w3.org/2000/svg">'
        '<style>.st0{fill:none;stroke:#166534;stroke-width:6;'
        'stroke-linecap:round}.leaf{fill:#22c55e}.berry{fill:#e11d48}'
        '.seed{fill:#fff}.flower{fill:#fff}</style>'
        f'<path class="st0" d="M60 118 L60 {118 - h:.1f}"/>'
        + "".join(leaf) + flower + "".join(berry)
        + '<ellipse cx="60" cy="120" rx="34" ry="7" fill="#78350f" '
          'opacity=".7"/></svg>'
    )
