# 🍓 Simulasi Pertumbuhan Stroberi — Web Full-Running (Python)

Model process-based crop growth (adaptasi DSSAT-CROPGRO & WOFOST) fase
vegetatif stroberi (*Fragaria × ananassa*), DVS 0→1. Seluruh kalkulasi di
**backend Python (Flask)**; frontend single-page ringan.

```
strawberry-simulation/
├── app.py                  # entry point (python3 app.py)
├── requirements.txt
├── .env / .env.example     # konfigurasi API cuaca (provider, key, lokasi)
├── data/
│   ├── dummy/
│   │   └── cuaca_harian.csv     # data cuaca DUMMY sementara (60 hari)
│   └── config/
│       └── kondisi_optimal.json # batas aman slider, nilai optimal, default API
├── src/
│   ├── data_access/        # weather_api, weather_loader, weather_validator,
│   │                       # dummy_weather_loader
│   ├── engine/             # growth_model, growth_factor, normalization,
│   │                       # result_processor  (12 kelompok rumus)
│   ├── logic/              # input_validator, simulation_controller,
│   │                       # debounce_handler
│   ├── interface/          # dashboard, input_panel, chart, plant_animation,
│   │                       # alert, result_panel
│   └── integration/        # app_service (create_app), config
├── tests/                  # pytest (33 tes)
├── docs/                   # arsitektur.md, flowchart.html (referensi saja)
└── static/charts/          # PNG matplotlib (dihasilkan runtime)
```

## Menjalankan

```bash
pip install -r requirements.txt
python3 app.py            # http://localhost:5000
```

Tes: `python3 -m pytest tests/ -q`

## Data cuaca: API via env, dummy sementara

Konfigurasi di `.env` (salin dari `.env.example`):

| Variabel | Isi | Keterangan |
|---|---|---|
| `WEATHER_PROVIDER` | `dummy` / `open_meteo` / `openweather` | default `dummy` (CSV) |
| `WEATHER_API_KEY` | string | wajib untuk openweather |
| `WEATHER_LAT` / `WEATHER_LON` | angka | lokasi rumah tanam |
| `WEATHER_DAYS` | 60 | jumlah hari simulasi |

- `dummy` → membaca `data/dummy/cuaca_harian.csv` (dataset 2015 + kolom
  observasi untuk fitur validasi sim-vs-observasi).
- `open_meteo` → API historis gratis, **sudah diuji jalan** tanpa key.
- API gagal → **fallback otomatis ke dummy** + badge peringatan di UI.
- API tidak menyediakan CO2 & pupuk NPK → konstanta dari
  `kondisi_optimal.json` (`api_mode_defaults`).

## Alur pengguna

1. Geser salah satu dari 3 slider (Suhu, Air, NPK tunggal).
2. Nilai di luar batas aman → **modal blocking** (server ikut menolak, 422).
3. Setelah 5 detik idle (debounce) → preview otomatis (2 grafik + KPI).
4. **Submit** → kalkulasi FINAL: 5 grafik matplotlib, tabel 60 hari,
   insight (validasi sim vs observasi + peringkat faktor pembatas), alert
   stres tanaman (Ks<0,5, salinitas, fT=0, perubahan fase).
5. **Reset** → slider kembali ke nilai optimal.

## Hasil validasi (dummy dataset, slider optimal)

| Metrik | Tinggi | Bobot segar |
|---|---|---|
| Simulasi hari-60 | 21,31 cm | 45,61 g |
| Observasi hari-60 | 21,15 cm | 40,34 g |
| RMSE | 2,94 cm | 9,38 g |
| MAPE | 20,7 % | 50,2 % |

## Catatan

- Flowchart **tidak ditampilkan di frontend** — hanya referensi pembangunan
  (`docs/flowchart.html`), dengan pemetaan node→modul di `docs/arsitektur.md`.
- Asumsi parameter yang tidak diberikan rumus.md tercatat sebagai komentar
  `ASUMSI` di `src/engine/growth_factor.py` dan dirangkum di
  `docs/arsitektur.md`.
