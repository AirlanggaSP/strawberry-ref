# Arsitektur & Pemetaan Flowchart → Modul

File `docs/flowchart.html` adalah **referensi pembangunan proyek** (tidak
dirender di frontend — sesuai keputusan). Dokumen ini memetakan setiap node
flowchart ke implementasinya.

## Peta flowchart → kode

| Node flowchart | Implementasi | File |
|---|---|---|
| Muat data kondisi optimal & threshold (CSV/JSON) | `AppConfig` membaca `.env` + `kondisi_optimal.json`; data cuaca via `load_weather` | `src/integration/config.py`, `src/data_access/weather_loader.py` |
| Tampilkan UI (animasi + grafik optimal + 3 slider) | Dashboard merender panel slider dari konfigurasi + SVG tanaman awal | `src/interface/dashboard.py`, `input_panel.py`, `plant_animation.py` |
| Event listener slider digeser | JS `initSlider/upd` → `armDebounce` | `dashboard.py` (blok `<script>`) |
| Nilai dalam batas aman? → tidak: pop-up alert (blocking) | JS cek `CFG[k].safe` → modal; validasi ulang di server (422) | `dashboard.js`, `src/logic/input_validator.py`, `src/interface/alert.py` |
| Ya → Reset timer 5 detik | JS timer debounce + cache TTL di server | `dashboard.js`, `src/logic/debounce_handler.py` |
| Timer 5 detik selesai → kirim 3 nilai ke backend Python | `POST /api/preview` | `src/integration/app_service.py` |
| Normalisasi → faktor pertumbuhan → loop hari 1→60 → biomassa | `normalize_inputs` → `run_sim` (R1–R12) | `src/engine/normalization.py`, `growth_factor.py`, `growth_model.py` |
| Update frontend (grafik + animasi) | PNG matplotlib + SVG tanaman | `src/interface/chart.py`, `plant_animation.py` |
| Submit → kalkulasi FINAL (yield, tinggi, grafik lengkap) | `POST /api/simulate` (mode final: 5 PNG + series 60 hari + insight + alert) | `simulation_controller.py`, `result_panel.py` |
| Reset → set slider ke nilai optimal | JS pakai `CFG.optimal` dari server | `dashboard.js`, `input_panel.py` |

## Lapisan & tanggung jawab

```
app.py                    → entry point (create_app)
src/data_access/          → SUMBER DATA
  weather_api.py          → klien Open-Meteo / OpenWeatherMap (env)
  weather_loader.py       → orkestrasi API vs dummy + fallback
  weather_validator.py    → rentang fisik, isi default, peringatan
  dummy_weather_loader.py → CSV dummy (sementara, sebelum API aktif)
src/engine/               → MOTOR SIMULASI (murni, tanpa I/O)
  growth_factor.py        → fungsi rumus R1–R11 + parameter tabel rumus.md
  growth_model.py         → loop hari 1..N (R2, R4, R6, R8, R10, R12)
  normalization.py        → ml→mm, skala NPK, pembulatan payload
  result_processor.py     → summary, validasi vs observasi, faktor pembatas
src/logic/                → ATURAN MAIN
  input_validator.py      → batas aman slider (422 bila lolos)
  simulation_controller.py→ pipeline preview/final + cache data
  debounce_handler.py     → cache TTL 5 detik sisi server
src/interface/            → TAMPILAN & ARTEFAK
  dashboard.py            → template HTML halaman utama
  input_panel.py          → HTML 3 slider dari konfigurasi
  chart.py                → matplotlib PNG (2 preview + 5 final)
  plant_animation.py      → SVG tanaman stroberi (/api/plant)
  alert.py                → format alert (blocking + stres)
  result_panel.py         → struktur KPI/tabel/insight
src/integration/          → PENGHUBUNG
  config.py               → .env + kondisi_optimal.json → AppConfig
  app_service.py          → create_app, semua route Flask
```

## Data cuaca via API (env)

Salin `.env.example` → `.env`:

```
WEATHER_PROVIDER=open_meteo        # dummy | open_meteo | openweather
WEATHER_API_KEY=                   # wajib utk openweather
WEATHER_LAT=-6.82                  # lokasi rumah tanam
WEATHER_LON=107.63
WEATHER_DAYS=60
```

- **open_meteo**: arsip historis gratis (suhu, RH, hujan, lama penyinaran
  nyata) — sudah diuji jalan tanpa API key.
- **openweather**: One Call 3.0, butuh `WEATHER_API_KEY`; tidak menyediakan
  lama penyinaran → validator mengisi default 11 jam.
- **API gagal → fallback otomatis ke dummy** (tercatat sebagai peringatan di
  UI, badge "sumber data").
- API cuaca **tidak menyediakan CO2 & dosis pupuk NPK** → di mode API
  keduanya memakai konstanta `api_mode_defaults` di `kondisi_optimal.json`
  (CO2 420 ppm, N/P/K dosis rata-rata data). Kolom observasi juga tak ada di
  mode API → panel validasi sim-vs-observasi otomatis kosong.

## Asumsi model (rumus.md tidak memberi nilai)

Dokumentasi lengkap di `engine/growth_factor.py` (komentar ASUMSI) —
ringkasnya: transmisi greenhouse tau=0.25, alometri ch=0.0103,
Mitscherlich c_N/c_P/c_K dikalibrasi (f_i≈0,9 pada dosis rata-rata), EC =
TDS/640, batas aman Air 30–420 ml & NPK 0,2–2,5×, fphoto interpolasi linear
12–14 jam, Kcb ramp 0,40→0,85 pada DVS 0,25→0,70.

## Menjalankan tes

```
python3 -m pytest tests/ -q     # 33 tes
```
