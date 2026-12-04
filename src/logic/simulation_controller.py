#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Controller simulasi — orkestrasi alur flowchart di sisi server:

  parse input -> validasi batas aman (422 bila lolos) -> cek debounce cache
  -> muat data cuaca (data_access) -> normalisasi (engine.normalization)
  -> jalankan growth_model (loop hari 1..N) -> result_processor
  -> grafik + alert + payload JSON.

Mode:
  preview : 2 PNG ringkas, tanpa tabel 60 hari
  final   : 5 PNG lengkap + series penuh + insight + alert
"""
import json

from src.data_access.weather_loader import load_weather
from src.engine.growth_model import run_sim
from src.engine.normalization import bulatkan_series, normalize_inputs
from src.engine.result_processor import build_insight, build_summary, hitung_stres
from src.interface.alert import build_alerts, out_of_bounds_items
from src.interface.chart import make_final_charts, make_preview_charts, verify_png
from src.logic.debounce_handler import DebounceCache
from src.logic.input_validator import cek_batas_aman


class SimulationController:
    def __init__(self, cfg):
        self.cfg = cfg
        self.cache = DebounceCache(cfg.debounce_detik)
        self._records = None
        self._meta = None

    # ------------------------------------------------------------ data
    def data_cuaca(self):
        """Muat data cuaca sekali (cache in-process)."""
        if self._records is None:
            self._records, self._meta = load_weather(self.cfg)
        return self._records, self._meta

    def refresh_data(self):
        self.cache.invalidate()
        self._records = self._meta = None
        return self.data_cuaca()

    # -------------------------------------------------------- pipeline
    def jalankan(self, payload, mode):
        """mode: 'preview' | 'final'. Return (dict payload, int status)."""
        d = payload or {}
        try:
            tavg, air, npk = [None if d.get(k) is None else float(d[k])
                              for k in ("tavg", "air", "npk")]
        except (TypeError, ValueError):
            return {"error": "Input tidak valid"}, 400

        # 1. validasi batas aman -> blocking
        if None not in (tavg, air, npk):
            pelanggaran = cek_batas_aman(tavg, air, npk,
                                         self.cfg.safe_bounds)
            if pelanggaran:
                return {"error": "out_of_bounds",
                        "detail": out_of_bounds_items(pelanggaran)}, 422

        # 2. debounce cache
        key = DebounceCache.kunci(tavg if tavg is not None else -999,
                                  air if air is not None else -999,
                                  npk if npk is not None else -999, mode)
        cached = self.cache.get(key)
        if cached is not None:
            return {**cached, "cached": True}, 200

        # 3. muat data + jalankan motor
        records, meta = self.data_cuaca()
        nrm = normalize_inputs(tavg, air, npk)
        rows = run_sim(records, tavg=nrm["tavg_c"],
                       air_ml=None if air is None else air,
                       npk_scale=nrm["npk_scale"])

        # 4. olah hasil
        summary = build_summary(rows)
        insight = build_insight(rows, summary)
        stres = hitung_stres(rows)
        alerts = build_alerts(stres)
        try:
            if mode == "final":
                files = make_final_charts(rows, self.cfg.chart_dir)
            else:
                files = make_preview_charts(rows, self.cfg.chart_dir)
        except Exception as exc:  # noqa: BLE001 — grafik gagal = 500 jelas
            return {"error": f"Gagal membuat grafik: {exc}"}, 500
        images = {}
        for f in files:
            ok, _ = verify_png(f)
            if not ok:
                return {"error": f"Grafik blank: {f.name}"}, 500
            images[f.stem] = f"/static/charts/{f.name}"

        payload_out = {
            "summary": summary,
            "insight": insight,
            "alerts": alerts,
            "images": images,
            "data_meta": {"sumber": meta["sumber"],
                          "n_hari": meta["n_hari"],
                          "warnings": meta["warnings"]},
            "input": {"tavg": tavg, "air": air, "npk": npk},
        }
        if mode == "final":
            payload_out["series"] = bulatkan_series(rows)
        else:
            payload_out["seriesLast"] = {
                "tinggi": round(rows[-1]["tinggi"], 2),
                "DVS": round(rows[-1]["DVS"], 3),
                "fase": rows[-1]["fase"],
            }
        self.cache.put(key, payload_out)
        return payload_out, 200

    # -------------------------------------------------------- meta
    def meta(self):
        records, meta = self.data_cuaca()
        ringkas = {k: v for k, v in _ringkas(records).items()}
        return {
            "slider_range": self.cfg.slider_range,
            "safe_bounds": self.cfg.safe_bounds,
            "defaults": self.cfg.optimal,
            "debounce_detik": self.cfg.debounce_detik,
            "data": ringkas,
            "data_sumber": meta["sumber"],
            "data_warnings": meta["warnings"],
        }


def _ringkas(records):
    """Ringkasan seri untuk /api/meta."""
    return {
        "n_hari": len(records),
        "tanggal_mulai": records[0]["tanggal"] if records else None,
        "tanggal_akhir": records[-1]["tanggal"] if records else None,
        "suhu": [round(float(r["suhu"]), 1) for r in records],
        "peff": [round(float(r["peff"]), 1) for r in records],
        "obs_tinggi": [float(r["tinggi_obs"]) if r.get("tinggi_obs") is not
                       None else None for r in records],
        "obs_bobot": [float(r["bobot_obs"]) if r.get("bobot_obs") is not
                      None else None for r in records],
    }


def ke_json(data):
    """Helper dump JSON aman (non-ASCII tetap utuh)."""
    return json.dumps(data, ensure_ascii=False)
