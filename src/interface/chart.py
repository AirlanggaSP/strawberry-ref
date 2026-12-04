#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Grafik server-side (matplotlib, keputusan user 8a).

  make_final_charts(rows, out_dir)   -> 5 PNG: pertumbuhan, biomassa,
                                        fenologi, faktor, neraca_air
  make_preview_charts(rows, out_dir) -> 2 PNG ringkas utk debounce
  verify_png(path)                   -> cek PNG tidak blank (PIL)

Setiap PNG direspons ke frontend via /static/charts/<nama>.png.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from pathlib import Path


def _register_fonts():
    """Registrasi font opsional, portabel Windows/macOS/Linux.

    Grafik memakai teks Latin/Indonesia, jadi cukup DejaVu Sans (bawaan
    matplotlib, selalu ada). Font tambahan didaftarkan HANYA bila filenya
    benar-benar ada — file yang tidak ada dilewati tanpa error.
    """
    kandidat = [
        # Linux
        "/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        # Windows
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "C:/Windows/Fonts/msyh.ttc",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in kandidat:
        if Path(path).exists():
            try:
                fm.fontManager.addfont(path)
            except Exception:
                pass  # font rusak/tak didukung -> pakai bawaan saja


_register_fonts()
plt.rcParams["font.sans-serif"] = [
    "DejaVu Sans", "Noto Sans SC", "Microsoft YaHei", "Arial", "Calibri",
]
plt.rcParams["axes.unicode_minus"] = False

C = {"sim": "#d81b60", "obs": "#1f2937", "dw": "#16a34a", "w": "#0d9488",
     "lai": "#7c3aed", "dvs": "#2563eb", "tt": "#f59e0b", "grid": "#e5e7eb",
     "ft": "#dc2626", "fnut": "#d97706", "ks": "#0891b2", "aer": "#db2777",
     "co2": "#65a30d", "sal": "#92400e", "fg": "#111827", "dr": "#0369a1",
     "theta": "#65a30d"}


def verify_png(path):
    """(bukan_blank, rasio_tinta) — rasio piksel non-putih."""
    from PIL import Image
    im = Image.open(path).convert("L")
    hist = im.histogram()
    ratio = 1 - hist[255] / sum(hist)
    return ratio > 0.02, ratio


def _ticks(n):
    """Tick dinamis sesuai jumlah hari."""
    marks = [1, 10, 20, 30, 40, 50, 60, 80, 100, 120]
    t = [m for m in marks if m <= n]
    if not t or t[-1] < n:
        t.append(n)
    return t


def _base(n, figsize=(9.5, 4.6)):
    fig, ax = plt.subplots(figsize=figsize, dpi=110, constrained_layout=True)
    ax.grid(axis="y", color=C["grid"], lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Hari ke-")
    ax.set_xticks(_ticks(n))
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def _fase_bands(ax, rows):
    """Pita fase (DVS) sebagai latar grafik."""
    if not rows:
        return
    start = 0
    prev = rows[0]["fase"]
    for i in range(1, len(rows) + 1):
        cur = rows[i]["fase"] if i < len(rows) else None
        if cur != prev:
            ax.axvspan(rows[start]["hari"], rows[i - 1]["hari"],
                       color="#f1f5f9" if start % 2 else "#f8fafc", zorder=0)
            start = i - 1
            prev = cur


def _legend(ax, ax2=None, ncol=2, fs=9):
    ln, lb = ax.get_legend_handles_labels()
    if ax2:
        ln2, lb2 = ax2.get_legend_handles_labels()
        ax.legend(ln + ln2, lb + lb2, loc="upper left",
                  bbox_to_anchor=(0, -0.14), ncol=ncol, fontsize=fs,
                  frameon=False)
    else:
        ax.legend(loc="upper left", bbox_to_anchor=(0, -0.14), ncol=ncol,
                  fontsize=fs, frameon=False)


def make_final_charts(rows, out_dir):
    """5 PNG final. Return list Path."""
    n = len(rows)
    h = [r["hari"] for r in rows]
    files = []

    # 1. pertumbuhan sim vs obs
    fig, ax = _base(n)
    ax2 = ax.twinx()
    ax2.spines[["top"]].set_visible(False)
    _fase_bands(ax, rows)
    ax.plot(h, [r["tinggi"] for r in rows], color=C["sim"], lw=2.4,
            label="Tinggi simulasi (cm)")
    obs_t = [r["tinggi_obs"] for r in rows if r["tinggi_obs"] is not None]
    if obs_t:
        ho = [r["hari"] for r in rows if r["tinggi_obs"] is not None]
        ax.plot(ho, obs_t, color=C["sim"], lw=1.4, ls="--", marker="o", ms=3,
                label="Tinggi observasi (cm)")
    ax2.plot(h, [r["yield_g"] for r in rows], color=C["w"], lw=2.4,
             label="Bobot simulasi (g)")
    obs_b = [r["bobot_obs"] for r in rows if r["bobot_obs"] is not None]
    if obs_b:
        hb = [r["hari"] for r in rows if r["bobot_obs"] is not None]
        ax2.plot(hb, obs_b, color=C["w"], lw=1.4, ls="--", marker="s", ms=3,
                 label="Bobot observasi (g)")
    ax.set_ylabel("Tinggi tanaman (cm)", color=C["sim"])
    ax2.set_ylabel("Bobot segar (g/tanaman)", color=C["w"])
    ax.set_title(f"Pertumbuhan simulasi vs observasi — akhir: tinggi "
                 f"{rows[-1]['tinggi']:.1f} cm, bobot {rows[-1]['yield_g']:.1f} g",
                 fontsize=11, fontweight="bold")
    _legend(ax, ax2, ncol=2)
    f = out_dir / "pertumbuhan.png"
    fig.savefig(f)
    plt.close(fig)
    files.append(f)

    # 2. biomassa
    fig, ax = _base(n)
    ax2 = ax.twinx()
    ax2.spines[["top"]].set_visible(False)
    ax.bar(h, [r["dW"] for r in rows], color=C["dw"], alpha=0.55,
           label="ΔW harian (g DM/m²/hari)")
    ax.plot(h, [r["W_tajuk"] for r in rows], color=C["w"], lw=2.4,
            label="W tajuk kumulatif (g DM/m²)")
    ax2.plot(h, [r["LAI_baru"] for r in rows], color=C["lai"], lw=2.0,
             ls="--", label="LAI (m²/m²)")
    ax.set_ylabel("Biomassa (g DM/m²)")
    ax2.set_ylabel("LAI (m²/m²)", color=C["lai"])
    ax.set_title("Akumulasi biomassa tajuk & luas daun",
                 fontsize=11, fontweight="bold")
    _legend(ax, ax2, ncol=3)
    f = out_dir / "biomassa.png"
    fig.savefig(f)
    plt.close(fig)
    files.append(f)

    # 3. fenologi
    fig, ax = _base(n)
    ax2 = ax.twinx()
    ax2.spines[["top"]].set_visible(False)
    _fase_bands(ax, rows)
    ax.plot(h, [r["DVS"] for r in rows], color=C["dvs"], lw=2.6,
            label="DVS (0→1)")
    ax2.bar(h, [r["TT"] for r in rows], color=C["tt"], alpha=0.5,
            label="TT harian (°C·hari)")
    ax.set_ylabel("DVS (Developmental Stage)")
    ax2.set_ylabel("TT harian (°C·hari)", color=C["tt"])
    for y, t in [(0.25, "0,25"), (0.70, "0,70"), (0.85, "0,85")]:
        ax.axhline(y, color="#9ca3af", lw=0.8, ls=":")
        ax.text(n + 0.5, y, t, fontsize=8, color="#6b7280", va="center")
    ax.set_title(f"Fenologi DVS & satuan panas harian — akhir DVS "
                 f"{rows[-1]['DVS']:.2f}", fontsize=11, fontweight="bold")
    _legend(ax, ax2, ncol=2)
    f = out_dir / "fenologi.png"
    fig.savefig(f)
    plt.close(fig)
    files.append(f)

    # 4. faktor pembatas
    fig, ax = _base(n, figsize=(9.5, 5.0))
    for key, col, lab in [("fT", C["ft"], "fT (suhu)"),
                          ("fnut", C["fnut"], "fnut (hara)"),
                          ("Ks_sto", C["ks"], "Ks,sto (air)"),
                          ("Ks_aer", C["aer"], "Ks,aer (aerasi)"),
                          ("fCO2", C["co2"], "fCO2"),
                          ("fsal", C["sal"], "fsal (salinitas)"),
                          ("fgrowth", C["fg"], "fgrowth (gabungan)")]:
        ax.plot(h, [r[key] for r in rows], color=col, lw=1.8, label=lab)
    ax.set_ylim(-0.05, 1.55)
    ax.set_ylabel("Nilai faktor (0–1)")
    ax.set_title("Faktor pembatas pertumbuhan (6 faktor + gabungan)",
                 fontsize=11, fontweight="bold")
    _legend(ax, ncol=4, fs=8.5)
    f = out_dir / "faktor.png"
    fig.savefig(f)
    plt.close(fig)
    files.append(f)

    # 5. neraca air
    fig, ax = _base(n)
    ax2 = ax.twinx()
    ax2.spines[["top"]].set_visible(False)
    ax.bar(h, [r["Dr"] for r in rows], color=C["dr"], alpha=0.5,
           label="Dr — deplesi air (mm)")
    ax.plot(h, [r["Ks_sto"] for r in rows], color=C["ks"], lw=2.0,
            label="Ks,sto (kekeringan)")
    ax.plot(h, [r["Ks_aer"] for r in rows], color=C["aer"], lw=2.0, ls="--",
            label="Ks,aer (aerasi)")
    ax.set_ylabel("Dr (mm) / faktor Ks")
    ax2.plot(h, [r["theta_v"] for r in rows], color=C["theta"], lw=1.8,
             label="θv (m³/m³)")
    ax2.set_ylabel("θv volumetrik (m³/m³)", color=C["theta"])
    ax2.set_ylim(0.0, 0.5)
    for y, t, cl in [(0.30, "θFC", "#0369a1"), (0.40, "θaer", "#db2777"),
                     (0.15, "θWP", "#94a3b8")]:
        ax2.axhline(y, color=cl, lw=0.8, ls=":")
        ax2.text(n + 0.5, y, t, fontsize=8, color=cl, va="center")
    ax.set_title("Neraca air zona akar: deplesi, stres & kelembapan tanah",
                 fontsize=11, fontweight="bold")
    _legend(ax, ax2, ncol=3)
    f = out_dir / "neraca_air.png"
    fig.savefig(f)
    plt.close(fig)
    files.append(f)
    return files


def make_preview_charts(rows, out_dir):
    """2 PNG ringkas utk preview debounce. Return list Path."""
    n = len(rows)
    h = [r["hari"] for r in rows]

    fig, ax = _base(n, (7.2, 3.4))
    ax2 = ax.twinx()
    ax2.spines[["top"]].set_visible(False)
    ax.plot(h, [r["tinggi"] for r in rows], color=C["sim"], lw=2.2,
            label="Tinggi (cm)")
    ax2.plot(h, [r["yield_g"] for r in rows], color=C["w"], lw=2.2,
             label="Bobot (g)")
    ax.set_ylabel("Tinggi (cm)", color=C["sim"])
    ax2.set_ylabel("Bobot (g)", color=C["w"])
    ax.set_title(f"Preview — akhir: {rows[-1]['tinggi']:.1f} cm, "
                 f"{rows[-1]['yield_g']:.1f} g", fontsize=10,
                 fontweight="bold")
    _legend(ax, ax2, ncol=2, fs=8.5)
    f = out_dir / "prev_growth.png"
    fig.savefig(f)
    plt.close(fig)

    fig, ax = _base(n, (7.2, 3.0))
    for key, lab in [("fT", "fT (suhu)"), ("fnut", "fnut (hara)"),
                     ("Ks_sto", "Ks,sto (air)"), ("Ks_aer", "Ks,aer"),
                     ("fsal", "fsal (salinitas)")]:
        ax.plot(h, [r[key] for r in rows], lw=1.8, label=lab)
    ax.set_ylim(-0.05, 1.55)
    ax.set_ylabel("Nilai faktor (0–1)")
    ax.set_title("Preview — faktor pembatas", fontsize=10, fontweight="bold")
    _legend(ax, ncol=3, fs=8.5)
    f2 = out_dir / "prev_factor.png"
    fig.savefig(f2)
    plt.close(fig)
    return [f, f2]
