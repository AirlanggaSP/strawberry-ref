#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Panel input — bangun HTML 3 slider dari konfigurasi
(data/config/kondisi_optimal.json), sehingga rentang slider, batas aman,
dan nilai optimal dihalaman selalu sinkron dengan konfigurasi backend.
"""


def _pct(v, lo, hi):
    return round((v - lo) / (hi - lo) * 100, 2)


SLIDER_SPEC = [
    {
        "kunci": "tavg", "ikon": "🌡️", "judul": "Suhu rata-rata (°C)",
        "langkah": 0.5, "fmt": "v.toFixed(1) + ' °C'",
        "opt_label": "Optimal: 20 °C",
    },
    {
        "kunci": "air", "ikon": "💧", "judul": "Volume air irigasi (ml/hari)",
        "langkah": 5, "fmt": "Math.round(v) + ' ml'",
        "opt_label": "Default: 250 ml",
    },
    {
        "kunci": "npk", "ikon": "🧪", "judul": "Skala dosis NPK (×)",
        "langkah": 0.05, "fmt": "v.toFixed(2) + '×'",
        "opt_label": "1× = dosis harian data",
    },
]


def build_input_panel(cfg):
    """HTML panel 3 slider. cfg = AppConfig (slider_range, safe_bounds,
    optimal, debounce_detik)."""
    bagian = []
    for spec in SLIDER_SPEC:
        k = spec["kunci"]
        lo, hi = cfg.slider_range[k]
        s1, s2 = cfg.safe_bounds[k]
        opt = cfg.optimal[k]
        bagian.append(f'''
    <div class="sl" id="sl-{k}">
      <div class="sl-head"><span>{spec["ikon"]} {spec["judul"]}</span>
        <span class="sl-val" id="v-{k}"></span></div>
      <input type="range" id="in-{k}" min="{lo}" max="{hi}"
             step="{spec["langkah"]}" value="{opt}">
      <div class="safebar" data-lo="{lo}" data-s1="{s1}" data-s2="{s2}"
           data-hi="{hi}"><i id="h-{k}"></i></div>
      <div class="sl-foot"><span>Batas aman: {s1}–{s2} {"°C" if k == "tavg" else ("ml" if k == "air" else "×")}</span>
        <span>{spec["opt_label"]}</span></div>
    </div>''')
    return "".join(bagian)


def slider_spec_json(cfg):
    """Spesifikasi slider utk JS frontend (angka saja — format nilai ada di
    peta FMT di dashboard)."""
    import json
    return json.dumps({
        s["kunci"]: {"min": cfg.slider_range[s["kunci"]][0],
                     "max": cfg.slider_range[s["kunci"]][1],
                     "safe": cfg.safe_bounds[s["kunci"]],
                     "optimal": cfg.optimal[s["kunci"]]}
        for s in SLIDER_SPEC
    }, ensure_ascii=False)
