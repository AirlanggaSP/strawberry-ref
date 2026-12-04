#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Alert — dua jenis (keputusan user 10: keduanya):

  1. Alert batas aman slider (blocking)  -> modal frontend
  2. Alert stres tanaman (non-blocking)  -> daftar peringatan hasil

Format pesan berbahasa Indonesia, siap dirender frontend.
"""


def out_of_bounds_items(pelanggaran):
    """Susun item modal dari hasil cek_batas_aman (logic.input_validator)."""
    return [
        {"variabel": p["variabel"],
         "pesan": f"{p['variabel']} = {p['nilai']} — rentang aman "
                  f"{p['aman'][0]} sampai {p['aman'][1]} {p['satuan']}"}
        for p in pelanggaran
    ]


def build_alerts(stres):
    """Alert stres tanaman dari hitung_stres(result_processor).

    stres: dict dengan kunci kekeringan/aerasi/salinitas/suhu_nol dan
    fase_pertama_masuk (dict fase -> hari pertama)."""
    alerts = []

    # perubahan fase (info)
    for fase_name, hari in stres.get("fase_pertama_masuk", {}).items():
        if hari and hari > 1:
            alerts.append({"hari": hari, "jenis": "fase", "level": "info",
                           "pesan": f"Hari ke-{hari}: tanaman memasuki fase "
                                    f"'{fase_name}'."})

    # stres harian agregat (warning)
    if stres.get("kekeringan"):
        alerts.append({"hari": None, "jenis": "kekeringan",
                       "level": "warning",
                       "pesan": f"{stres['kekeringan']} hari stres kekeringan "
                                "(Ks,sto < 0,5) — pertimbangkan menambah "
                                "volume irigasi."})
    if stres.get("aerasi"):
        alerts.append({"hari": None, "jenis": "aerasi", "level": "warning",
                       "pesan": f"{stres['aerasi']} hari stres genangan/"
                                "aerasi (Ks,aer < 0,5) — kurangi irigasi "
                                "atau perbaiki drainase."})
    if stres.get("salinitas"):
        alerts.append({"hari": None, "jenis": "salinitas", "level": "warning",
                       "pesan": f"{stres['salinitas']} hari stres salinitas "
                                "pupuk (fsal < 0,7) — dosis NPK terlalu "
                                "pekat."})
    if stres.get("suhu_nol"):
        alerts.append({"hari": None, "jenis": "suhu", "level": "warning",
                       "pesan": f"{stres['suhu_nol']} hari suhu di luar "
                                "rentang fisiologis aktif (fT = 0)."})
    return alerts
