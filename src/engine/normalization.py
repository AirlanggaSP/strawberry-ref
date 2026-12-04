#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Normalisasi input slider -> satuan model (flowchart: "normalisasi ->
faktor pertumbuhan").

  tavg  (deg C)      -> dipakai langsung (menggantikan suhu harian data)
  air   (ml/hari)    -> mm di atas pot: ml / ml_per_mm_pot (1 mm = 50 ml
                        pada pot 500 cm2)
  npk   (skala x)    -> pengali dosis harian N/P/K dari sumber data
"""
from src.engine.growth_factor import PARAMS


def normalize_inputs(tavg, air_ml, npk_scale, params=None):
    """Konversi 3 nilai slider ke satuan model. Tidak melempar error —
    validasi batas aman dilakukan logic.input_validator."""
    P = params or PARAMS
    return {
        "tavg_c": None if tavg is None else float(tavg),
        "irig_mm": None if air_ml is None
        else float(air_ml) / P["ml_per_mm_pot"],
        "npk_scale": 1.0 if npk_scale is None else float(npk_scale),
    }


def bulatkan_series(rows, nd=4):
    """Pembulatan ringan untuk payload JSON (menjaga ukuran respons)."""
    bulat = []
    for r in rows:
        rec = {"hari": r["hari"], "tanggal": r["tanggal"], "fase": r["fase"]}
        for k, v in r.items():
            if k in rec:
                continue
            if v is None:
                rec[k] = None
            elif isinstance(v, float):
                rec[k] = round(v, 2 if k in ("tinggi", "yield_g", "Dr",
                                             "peff", "suhu") else nd)
            else:
                rec[k] = v
        bulat.append(rec)
    return bulat
