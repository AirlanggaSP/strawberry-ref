#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validator data cuaca — pastikan data layak dipakai motor simulasi.

Aturan (flowchart: "Muat data kondisi optimal & threshold"):
  - jumlah hari harus ada (peringatan bila < target)
  - nilai numerik & dalam rentang fisik
  - nilai hilang -> diisi default fisiologis (tercatat sebagai peringatan)
Return (records_bersih, warnings).
"""
import math

RENTANG = {
    "suhu": (-10.0, 45.0),      # deg C
    "rh": (0.0, 100.0),         # %
    "peff": (0.0, 300.0),       # mm/hari
    "n_jam": (0.0, 24.0),       # jam penyinaran
}
DEFAULT_ISI = {"n_jam": 11.0}   # nilai fisiologis dataran tinggi bila hilang


def _to_float(v):
    if v is None:
        return None
    try:
        f = float(v)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def validate_weather(rows, target_hari=60):
    """Bersihkan & validasi list dict harian. Return (records, warnings)."""
    warnings = []
    clean = []
    for i, row in enumerate(rows, start=1):
        rec = dict(row)
        for k, (lo, hi) in RENTANG.items():
            v = _to_float(rec.get(k))
            if v is None:
                if k in DEFAULT_ISI:
                    warnings.append(f"hari {i}: '{k}' hilang -> diisi "
                                    f"{DEFAULT_ISI[k]}")
                    v = DEFAULT_ISI[k]
                else:
                    warnings.append(f"hari {i}: '{k}' hilang -> baris "
                                    "dibatalkan")
                    rec = None
                    break
            if not (lo <= v <= hi):
                warnings.append(f"hari {i}: '{k}'={v} di luar rentang "
                                f"[{lo}, {hi}] -> dipotong (clip)")
                v = min(max(v, lo), hi)
            rec[k] = float(v)
        if rec is not None:
            clean.append(rec)
    if len(clean) < target_hari:
        warnings.append(f"jumlah hari tervalidasi {len(clean)} < target "
                        f"{target_hari} — simulasi memakai {len(clean)} hari")
    return clean, warnings
