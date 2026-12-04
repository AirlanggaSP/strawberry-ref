#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pengolah hasil simulasi -> summary, validasi vs observasi, insight
peringkat faktor pembatas (keputusan user 9c: keduanya).

Pemformatan alert dipisah ke src/interface/alert.py sesuai struktur folder.
"""
import math


def _mean(rows, key):
    return sum(r[key] for r in rows) / len(rows)


def build_summary(rows):
    """Ringkasan akhir simulasi untuk KPI & status."""
    return {
        "hari_terakhir": len(rows),
        "DVS_akhir": round(rows[-1]["DVS"], 3),
        "fase_akhir": rows[-1]["fase"],
        "tinggi_akhir_cm": round(rows[-1]["tinggi"], 2),
        "yield_akhir_g": round(rows[-1]["yield_g"], 2),
        "W_tajuk_akhir": round(rows[-1]["W_tajuk"], 1),
        "LAI_akhir": round(rows[-1]["LAI_baru"], 3),
        "total_IPAR_MJ": round(sum(r["ipar"] for r in rows), 1),
        "total_dW": round(sum(r["dW"] for r in rows), 1),
        "ET0_mean": round(_mean(rows, "ET0"), 2),
        "DLI_mean": round(_mean(rows, "dli"), 1),
    }


def build_validation(rows):
    """Metrik simulasi vs observasi (bila data observasi tersedia — hanya
    mode dummy). Return {} bila tidak ada observasi."""
    out = {}
    for sim_key, obs_key, nama in [("tinggi", "tinggi_obs", "tinggi"),
                                   ("yield_g", "bobot_obs", "bobot")]:
        pairs = [(r[sim_key], r[obs_key]) for r in rows
                 if r.get(obs_key) is not None]
        if not pairs:
            continue
        n = len(pairs)
        rmse = math.sqrt(sum((s - o) ** 2 for s, o in pairs) / n)
        sim_end, obs_end = pairs[-1]
        out[nama] = {
            "rmse": round(rmse, 3),
            "bias_akhir": round(sim_end - obs_end, 3),
            "sim_akhir": round(sim_end, 2),
            "obs_akhir": round(obs_end, 2),
            "mape": round(sum(abs(s - o) / o for s, o in pairs) / n * 100, 1),
        }
    return out


FAKTOR_LABEL = {
    "fT": "fT (suhu)", "fnut": "fnut (hara NPK)", "Ks_sto": "Ks,sto (air)",
    "Ks_aer": "Ks,aer (aerasi)", "fCO2": "fCO2", "fsal": "fsal (salinitas)",
}


def build_insight(rows, summary):
    """Insight sederhana: rata-rata tiap faktor + peringkat pembatas
    (terkecil = paling membatasi) + hitungan hari di bawah 0,8."""
    faktor = {label: round(_mean(rows, key), 3)
              for key, label in FAKTOR_LABEL.items()}
    peringkat = sorted(faktor.items(), key=lambda kv: kv[1])
    hari_lt = {label: sum(1 for r in rows if r[key] < 0.8)
               for key, label in FAKTOR_LABEL.items()}
    summary["faktor_mean"] = faktor
    summary["urutan_faktor_pembatas"] = [k for k, _ in peringkat]
    summary["faktor_pembatas_utama"] = peringkat[0][0]
    return {"faktor": faktor, "faktor_hari_lt08": hari_lt,
            "validasi": build_validation(rows)}


def hitung_stres(rows):
    """Hitung hari stres untuk alert (dipakai interface/alert.py)."""
    return {
        "kekeringan": sum(1 for r in rows if r["Ks_sto"] < 0.5),
        "aerasi": sum(1 for r in rows if r["Ks_aer"] < 0.5),
        "salinitas": sum(1 for r in rows if r["fsal"] < 0.7),
        "suhu_nol": sum(1 for r in rows if r["fT"] <= 1e-9),
        "fase_pertama_masuk": fase_pertama(rows),
    }


def fase_pertama(rows):
    """Hari pertama tiap fase muncul (untuk alert perubahan fase)."""
    seen, order = {}, []
    for r in rows:
        if r["fase"] not in seen:
            seen[r["fase"]] = r["hari"]
            order.append(r["fase"])
    return {f: seen[f] for f in order}
