#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Composition root — rakit semua lapisan menjadi aplikasi Flask.

Routes:
  GET  /                 -> dashboard (interface.dashboard)
  GET  /api/meta         -> konfigurasi slider + ringkasan data cuaca
  GET  /api/plant        -> SVG tanaman (interface.plant_animation)
  POST /api/preview      -> kalkulasi preview (logic.simulation_controller)
  POST /api/simulate     -> kalkulasi FINAL
  GET  /api/series-csv   -> unduh data cuaca harian (dummy)
  GET  /health           -> status
  /static/<path>         -> grafik PNG
"""
from flask import Flask, jsonify, request, send_from_directory

from src.interface import dashboard as ui_dashboard
from src.interface import input_panel, plant_animation
from src.logic.simulation_controller import SimulationController


def create_app(cfg=None):
    """Rakit Flask app dari AppConfig (default bila None)."""
    if cfg is None:
        from src.integration.config import AppConfig
        cfg = AppConfig()

    app = Flask(__name__, static_folder=str(cfg.static_dir),
                static_url_path="/static")
    app.config["JSON_AS_ASCII"] = False
    controller = SimulationController(cfg)

    # ---------------- halaman utama ----------------
    @app.get("/")
    def index():
        html = ui_dashboard.render_dashboard(
            input_panel_html=input_panel.build_input_panel(cfg),
            slider_spec_json=input_panel.slider_spec_json(cfg),
            debounce_s=cfg.debounce_detik,
            plant_svg=plant_animation.plant_svg(5.0, 0.0),
        )
        return app.response_class(html, mimetype="text/html")

    # ---------------- meta ----------------
    @app.get("/api/meta")
    def api_meta():
        m = controller.meta()
        m["app"] = cfg.meta_json()
        return jsonify(m)

    # ---------------- animasi tanaman ----------------
    @app.get("/api/plant")
    def api_plant():
        try:
            tinggi = float(request.args.get("tinggi", 5.0))
            dvs = float(request.args.get("dvs", 0.0))
        except (TypeError, ValueError):
            return jsonify({"error": "parameter tidak valid"}), 400
        svg = plant_animation.plant_svg(tinggi, dvs)
        return app.response_class(svg, mimetype="image/svg+xml")

    # ---------------- kalkulasi ----------------
    @app.post("/api/preview")
    def api_preview():
        payload, status = controller.jalankan(request.get_json(force=True)
                                              or {}, mode="preview")
        return jsonify(payload), status

    @app.post("/api/simulate")
    def api_simulate():
        payload, status = controller.jalankan(request.get_json(force=True)
                                              or {}, mode="final")
        return jsonify(payload), status

    # ---------------- unduhan & health ----------------
    @app.get("/api/series-csv")
    def api_series_csv():
        return send_from_directory(cfg.dummy_csv.parent, cfg.dummy_csv.name,
                                   as_attachment=True)

    @app.get("/health")
    def health():
        records, meta = controller.data_cuaca()
        return jsonify({"status": "ok", "data_days": meta["n_hari"],
                        "sumber": meta["sumber"]})

    return app
