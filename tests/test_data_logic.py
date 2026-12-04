#!/usr/bin/env python3
"""Tes lapisan data_access & logic: validator cuaca, input validator,
debounce cache, alert."""
from src.data_access.weather_validator import validate_weather
from src.data_access.dummy_weather_loader import load_dummy_weather
from src.logic.debounce_handler import DebounceCache
from src.logic.input_validator import cek_batas_aman
from src.interface.alert import build_alerts, out_of_bounds_items
from src.engine.result_processor import hitung_stres, fase_pertama

SAFE = {"tavg": [5.0, 34.0], "air": [30.0, 420.0], "npk": [0.2, 2.5]}


# ------------------------------------------------------------- cuaca
def test_dummy_loader_60_hari_kolom_lengkap():
    rows = load_dummy_weather()
    assert len(rows) == 60
    assert all(r["suhu"] is not None and r["rh"] is not None for r in rows)
    assert all(r["co2"] > 0 and r["n_mg"] > 0 for r in rows)
    assert rows[0]["tinggi_obs"] == 6.73 and rows[0]["bobot_obs"] == 4.55


def test_validator_menolak_nilai_ekstrem_dan_memberi_peringatan():
    rows = [
        {"tanggal": "2026-01-01", "suhu": 99.0, "rh": 80.0, "peff": 0.0,
         "n_jam": 11.0},
        {"tanggal": "2026-01-02", "suhu": 20.0, "rh": None, "peff": -5.0,
         "n_jam": 10.0},
    ]
    clean, warn = validate_weather(rows, target_hari=60)
    assert len(warn) >= 2                 # suhu di-clip, rh hilang, peff clip
    assert clean[0]["suhu"] == 45.0       # clip ke batas atas
    # rh hilang tanpa default -> baris dibatalkan, hanya 1 baris lolos
    assert len(clean) == 1
    assert clean[0]["tanggal"] == "2026-01-01"
    assert any("jumlah hari" in w for w in warn)


def test_validator_mengisi_penyinaran_hilang():
    rows = [{"tanggal": "2026-01-01", "suhu": 20.0, "rh": 90.0, "peff": 0.0,
             "n_jam": None}]
    clean, warn = validate_weather(rows)
    assert clean[0]["n_jam"] == 11.0
    assert any("n_jam" in w for w in warn)


# ------------------------------------------------------------- input
def test_batas_aman_amen():
    assert cek_batas_aman(20.0, 250.0, 1.0, SAFE) == []


def test_batas_aman_pelanggaran():
    bad = cek_batas_aman(38.0, 10.0, 3.0, SAFE)
    kunci = {b["kunci"] for b in bad}
    assert kunci == {"tavg", "air", "npk"}
    assert bad[0]["aman"] == [5.0, 34.0]


# ------------------------------------------------------------- debounce
def test_debounce_cache_hit_dan_ttl():
    cache = DebounceCache(ttl_detik=5)
    k = DebounceCache.kunci(20, 250, 1.0, "preview")
    assert cache.get(k) is None
    cache.put(k, {"hasil": 1})
    assert cache.get(k) == {"hasil": 1}
    # kunci berbeda (air beda) -> miss
    assert cache.get(DebounceCache.kunci(20, 300, 1.0, "preview")) is None
    # TTL habis
    cache.ttl = -0.001
    assert cache.get(k) is None


def test_debounce_kunci_antibulat():
    assert DebounceCache.kunci(20.001, 250.0, 1.0, "preview") == \
        DebounceCache.kunci(20.002, 250.0, 1.0, "preview")


# ------------------------------------------------------------- alert
def _stres_sample():
    rows = [{"fase": "Adaptasi Akar (Lag)", "hari": 1, "Ks_sto": 1.0,
             "Ks_aer": 1.0, "fsal": 1.0, "fT": 1.0}] * 5
    return hitung_stres(rows)


def test_alert_stres_kosong():
    alerts = build_alerts(_stres_sample())
    assert all(a["jenis"] == "fase" for a in alerts) or alerts == []


def test_alert_stres_kekeringan_dan_aerasi():
    stres = {"kekeringan": 3, "aerasi": 2, "salinitas": 0, "suhu_nol": 0,
             "fase_pertama_masuk": {}}
    alerts = build_alerts(stres)
    jenis = {a["jenis"]: a["level"] for a in alerts}
    assert jenis["kekeringan"] == "warning" and jenis["aerasi"] == "warning"
    assert all("hari" in a and "pesan" in a for a in alerts)


def test_out_of_bounds_items_format_modal():
    pelanggaran = cek_batas_aman(38.0, 250.0, 1.0, SAFE)
    items = out_of_bounds_items(pelanggaran)
    assert len(items) == 1
    assert "38.0" in items[0]["pesan"] and "Suhu rata-rata" in items[0]["pesan"]


def test_fase_pertama_masuk():
    rows = [{"fase": "A", "hari": 1}, {"fase": "A", "hari": 2},
            {"fase": "B", "hari": 3}]
    assert fase_pertama(rows) == {"A": 1, "B": 3}
