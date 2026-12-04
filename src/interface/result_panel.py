#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Panel hasil — struktur data untuk KPI, kolom tabel 60 hari, dan butir
insight (dirender frontend). Flowchart TIDAK dirender di frontend — file
flowchart hanya referensi pembangunan (docs/flowchart.html).
"""


def build_kpis(summary, validation):
    """Kartu KPI untuk tab final. Observasi ditampilkan bila tersedia
    (mode dummy); mode API tanpa observasi."""
    v_t = validation.get("tinggi")
    v_b = validation.get("bobot")
    return [
        {"v": f"{summary['tinggi_akhir_cm']} cm",
         "l": "tinggi simulasi" + (f" (obs {v_t['obs_akhir']} cm)" if v_t else "")},
        {"v": f"{summary['yield_akhir_g']} g",
         "l": "bobot simulasi" + (f" (obs {v_b['obs_akhir']} g)" if v_b else "")},
        {"v": f"{summary['DVS_akhir']}", "l": "DVS akhir (0→1)"},
        {"v": f"{summary['LAI_akhir']}", "l": "LAI akhir"},
        {"v": f"{summary['total_dW']} g/m²", "l": "total ΔW biomassa"},
        {"v": f"{summary['DLI_mean']} mol/m²/d", "l": "DLI rata-rata"},
    ]


def build_kpis_preview(summary):
    return [
        {"v": f"{summary['tinggi_akhir_cm']} cm", "l": "tinggi akhir"},
        {"v": f"{summary['yield_akhir_g']} g", "l": "bobot segar"},
        {"v": f"{summary['DVS_akhir']}", "l": "DVS akhir"},
        {"v": summary["fase_akhir"][:18], "l": "fase akhir"},
    ]


KOLOM_TABEL = [
    ("hari", "Hari"), ("suhu", "Suhu °C"), ("peff", "Peff mm"),
    ("DVS", "DVS"), ("fase", "Fase"), ("fT", "fT"), ("fnut", "fnut"),
    ("Ks_sto", "Ks,sto"), ("Ks_aer", "Ks,aer"), ("fCO2", "fCO2"),
    ("fsal", "fsal"), ("dW", "ΔW"), ("W_tajuk", "W g/m²"),
    ("LAI_baru", "LAI"), ("tinggi", "Tinggi cm"), ("yield_g", "Bobot g"),
]


def table_columns():
    return [{"kunci": k, "judul": j} for k, j in KOLOM_TABEL]


CAPTION_GRAFIK = {
    "pertumbuhan": "Pertumbuhan sim vs observasi (tinggi & bobot)",
    "biomassa": "Biomassa tajuk, ΔW harian & LAI",
    "fenologi": "Fenologi DVS & satuan panas",
    "faktor": "Faktor pembatas (6 faktor + gabungan)",
    "neraca_air": "Neraca air zona akar",
    "prev_growth": "Preview: tinggi & bobot",
    "prev_factor": "Preview: faktor pembatas",
}


def build_insight_items(insight, summary):
    """Butir insight (9c): rata-rata faktor + hari stres + validasi."""
    items = []
    faktor = insight.get("faktor", {})
    hari = insight.get("faktor_hari_lt08", {})
    for label, val in sorted(faktor.items(), key=lambda kv: kv[1]):
        n = hari.get(label, 0)
        items.append(
            f"<b>{label}</b>: rata-rata {val:.2f} — {n} hari di bawah 0,8"
            + (" (pembatas kuat)" if val < 0.8 else ""))
    v = insight.get("validasi", {})
    if v.get("tinggi"):
        t = v["tinggi"]
        items.append(f"Validasi tinggi: RMSE {t['rmse']} cm, MAPE {t['mape']}% "
                     f"— simulasi {t['sim_akhir']} cm vs observasi "
                     f"{t['obs_akhir']} cm (60 hari).")
    if v.get("bobot"):
        b = v["bobot"]
        items.append(f"Validasi bobot: RMSE {b['rmse']} g, MAPE {b['mape']}% "
                     f"— simulasi {b['sim_akhir']} g vs observasi "
                     f"{b['obs_akhir']} g.")
    if summary.get("faktor_pembatas_utama"):
        items.append("Faktor pembatas utama: <b>"
                     f"{summary['faktor_pembatas_utama']}</b> — lihat grafik "
                     "faktor untuk pola harian.")
    return items
