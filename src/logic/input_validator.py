#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validasi input slider terhadap batas aman (flowchart: "Nilai dalam
batas aman?"). Batas aman berasal dari data/config/kondisi_optimal.json
(batas suhu = fisiologis rumus.md; Air & NPK = asumsi terdokumentasi).
"""


def cek_batas_aman(tavg, air, npk, safe_bounds):
    """Cek 3 slider. Return list pelanggaran (kosong = aman).

    safe_bounds: {"tavg": [lo,hi], "air": [lo,hi], "npk": [lo,hi]}"""
    spesifikasi = [
        ("tavg", "Suhu rata-rata", tavg, "°C"),
        ("air", "Volume air", air, "ml/hari"),
        ("npk", "Skala NPK", npk, "x"),
    ]
    pelanggaran = []
    for key, nama, nilai, satuan in spesifikasi:
        lo, hi = safe_bounds[key]
        if nilai is None or not (lo <= nilai <= hi):
            pelanggaran.append({
                "variabel": nama, "kunci": key, "nilai": nilai,
                "aman": [lo, hi], "satuan": satuan,
            })
    return pelanggaran


def parse_input(payload, defaults):
    """Ambil & konversi 3 nilai dari payload JSON -> (tavg, air, npk) atau
    raise ValueError bila bukan angka."""
    hasil = []
    for key in ("tavg", "air", "npk"):
        v = payload.get(key, defaults[key])
        try:
            hasil.append(float(v))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Input '{key}' bukan angka: {v!r}") from exc
    return tuple(hasil)
