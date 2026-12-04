#!/usr/bin/env python3
"""Tes endpoint Flask (integration) & interface (dashboard/plant/chart)."""
import pytest

from src.integration.app_service import create_app
from src.integration.config import AppConfig
from src.interface.plant_animation import plant_svg
from src.interface.input_panel import build_input_panel, slider_spec_json
from src.interface.dashboard import render_dashboard
from src.engine.result_processor import build_summary, build_insight
from src.engine.growth_model import run_sim
from src.data_access.dummy_weather_loader import load_dummy_weather


@pytest.fixture(scope="module")
def client():
    app = create_app(AppConfig())
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_dashboard_tanpa_flowchart(client):
    r = client.get("/")
    assert r.status_code == 200
    html = r.data.decode("utf-8")
    assert "in-tavg" in html and "in-air" in html and "in-npk" in html
    # flowchart TIDAK boleh dirender di frontend
    assert "iframe" not in html.lower()
    assert "flowchart" not in html.lower()
    assert "__INPUT_PANEL__" not in html and "__SLIDER_SPEC__" not in html


def test_meta(client):
    r = client.get("/api/meta")
    m = r.get_json()
    assert r.status_code == 200
    assert set(m["defaults"]) == {"tavg", "air", "npk"}
    assert m["data"]["n_hari"] == 60
    assert m["debounce_detik"] == 5


def test_plant_svg(client):
    r = client.get("/api/plant?tinggi=25&dvs=0.95")
    assert r.status_code == 200
    svg = r.data.decode("utf-8")
    assert svg.startswith("<svg") and "berry" in svg  # fase generatif: buah
    r2 = client.get("/api/plant?tinggi=abc")
    assert r2.status_code == 400


def test_preview_final_dan_cache(client):
    body = {"tavg": 20, "air": 250, "npk": 1}
    r1 = client.post("/api/preview", json=body)
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert set(d1["images"]) == {"prev_growth", "prev_factor"}
    r2 = client.post("/api/preview", json=body)
    assert r2.get_json().get("cached") is True       # debounce cache aktif

    rf = client.post("/api/simulate", json=body)
    assert rf.status_code == 200
    df = rf.get_json()
    assert len(df["series"]) == 60
    assert set(df["images"]) == {"pertumbuhan", "biomassa", "fenologi",
                                 "faktor", "neraca_air"}
    assert df["insight"]["validasi"]["tinggi"]["mape"] < 40


def test_out_of_bounds_422(client):
    r = client.post("/api/preview", json={"tavg": 38, "air": 250, "npk": 1})
    assert r.status_code == 422
    assert r.get_json()["error"] == "out_of_bounds"
    assert r.get_json()["detail"][0]["variabel"] == "Suhu rata-rata"


def test_input_bukan_angka(client):
    r = client.post("/api/preview", json={"tavg": "panas", "air": 250,
                                          "npk": 1})
    assert r.status_code == 400


def test_series_csv(client):
    r = client.get("/api/series-csv")
    assert r.status_code == 200
    assert b"suhu_rata_c" in r.data


def test_input_panel_html_dari_config():
    cfg = AppConfig()
    html = build_input_panel(cfg)
    spec = slider_spec_json(cfg)
    assert 'id="in-tavg"' in html and "Batas aman" in html
    assert '"optimal": 20.0' in spec


def test_dashboard_render_tanpa_placeholder_tersisa():
    cfg = AppConfig()
    html = render_dashboard(build_input_panel(cfg), slider_spec_json(cfg),
                            cfg.debounce_detik, plant_svg(5.0, 0.0))
    for token in ("__INPUT_PANEL__", "__SLIDER_SPEC__", "__DEBOUNCE__",
                  "__PLANT_SVG__"):
        assert token not in html


def test_plant_svg_tumbuh_mengikuti_dvs():
    kecil = plant_svg(6.0, 0.1)
    besar = plant_svg(24.0, 0.9)
    assert besar.count('class="leaf"') > kecil.count('class="leaf"')
    assert 'class="berry"' in besar and 'class="berry"' not in kecil


def test_summary_dan_insight_dari_rows():
    rows = run_sim(load_dummy_weather(), tavg=20.0, air_ml=250.0)
    s = build_summary(rows)
    ins = build_insight(rows, s)
    assert s["fase_akhir"] in ins["faktor"] or ins["faktor"]
    assert s["faktor_pembatas_utama"]
    assert 0 <= s["DVS_akhir"] <= 1.2
