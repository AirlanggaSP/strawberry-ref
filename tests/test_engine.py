#!/usr/bin/env python3
"""Tes motor simulasi (growth_factor + growth_model + normalization)."""
import pytest

from src.engine.growth_factor import (PARAMS, fase, f_co2, f_nut, f_photo,
                                      f_t, tt_hari)
from src.engine.growth_model import run_sim
from src.engine.normalization import normalize_inputs
from src.data_access.dummy_weather_loader import load_dummy_weather


@pytest.fixture(scope="module")
def data_dummy():
    return load_dummy_weather()


def test_tt_hari_tiga_bagian():
    P = PARAMS
    assert tt_hari(4.0, P) == 0.0          # di bawah Tb
    assert tt_hari(35.0, P) == 0.0         # di atas Tmax
    assert tt_hari(15.0, P) == 10.0        # Tb < T <= Topt: T - Tb
    assert 0.0 < tt_hari(30.0, P) < 15.0   # Topt < T < Tmax: menurun


def test_f_t_kurva_lonceng():
    assert f_t(20.0, PARAMS) == pytest.approx(1.0)  # Topt
    assert f_t(5.0, PARAMS) == 0.0 and f_t(34.0, PARAMS) == 0.0
    assert 0.0 < f_t(12.0, PARAMS) < 1.0


def test_f_photo_batas():
    assert f_photo(10.0) == 1.0
    assert f_photo(12.0) == 1.0
    assert f_photo(14.5) == 0.75
    assert 0.75 < f_photo(13.0) < 1.0     # interpolasi 12-14 jam


def test_f_co2_enrichment_menaikkan():
    assert f_co2(400.0, PARAMS) == pytest.approx(1.0)
    assert f_co2(1200.0, PARAMS) > 1.0    # CO2 greenhouse memacu asimilasi


def test_f_nut_mitscherlich_dan_softmin():
    fnut, fN, fP, fK = f_nut(63.6, 22.66, 46.28, PARAMS)
    assert fN == pytest.approx(0.9, abs=0.02)
    assert fP == pytest.approx(0.9, abs=0.02)
    assert fK == pytest.approx(0.9, abs=0.02)
    assert fnut <= min(fN, fP, fK) + 1e-9   # soft-min tak pernah > min


def test_fase_klasifikasi():
    assert fase(0.1) == "Adaptasi Akar (Lag)"
    assert fase(0.5) == "Pertumbuhan Daun Cepat"
    assert fase(0.8) == "Pembentukan Mahkota/Stolon"
    assert fase(0.95) == "Pematangan Kanopi / Siap Generatif"


def test_normalisasi_air_ml_ke_mm():
    n = normalize_inputs(20.0, 250.0, 1.5)
    assert n["irig_mm"] == pytest.approx(5.0)   # 250 ml / 50 ml-per-mm
    assert n["tavg_c"] == 20.0
    assert n["npk_scale"] == 1.5


def test_run_sim_60_hari(data_dummy):
    rows = run_sim(data_dummy, tavg=20.0, air_ml=250.0, npk_scale=1.0)
    assert len(rows) == 60
    for r in rows:
        assert 0.0 <= r["DVS"] <= 1.2
        assert PARAMS["H0"] <= r["tinggi"] <= PARAMS["Hmax"] + 1e-6
        assert 0.0 <= r["fT"] <= 1.0
        assert 0.0 <= r["Ks_sto"] <= 1.0 and 0.0 <= r["Ks_aer"] <= 1.0
        assert 0.0 <= r["fgrowth"] <= 2.0
        assert 0.0 <= r["Dr"] <= 1000 * (PARAMS["theta_FC"]
                                         - PARAMS["theta_WP"]) * PARAMS["Zr"]
    # kurva tumbuh S: hari akhir > hari awal, tinggi akhir masuk akal
    assert rows[-1]["tinggi"] > rows[9]["tinggi"]
    assert 15.0 <= rows[-1]["tinggi"] <= 25.0
    assert 20.0 <= rows[-1]["yield_g"] <= 80.0


def test_run_sim_stres_air_menurunkan_biomassa(data_dummy):
    """Tanpa irigasi: di hari tanpa hujan pupuk tak terlarut (fsal->0) dan
    pertumbuhan jauh lebih kecil dibanding irigasi cukup."""
    cukup = run_sim(data_dummy, tavg=20.0, air_ml=250.0)
    kurang = run_sim(data_dummy, tavg=20.0, air_ml=0.0)
    assert kurang[-1]["W_tajuk"] < cukup[-1]["W_tajuk"]
    assert any(r["fsal"] < 1.0 for r in kurang)   # pupuk tak terlarut
    assert sum(r["Dr"] for r in kurang) > sum(r["Dr"] for r in cukup)


def test_run_sim_tanpa_override_pakai_suhu_data(data_dummy):
    rows = run_sim(data_dummy)  # tavg None -> suhu harian CSV
    assert len(rows) == 60
    assert rows[0]["suhu"] == pytest.approx(float(data_dummy[0]["suhu"]))
