#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Faktor pertumbuhan & parameter konstanta — fungsi murni dari rumus.md.

Pemetaan rumus.md -> fungsi di file ini:
  R1  Fenologi (TT_hari 3-bagian, fphoto, fase 4 tahap) -> tt_hari, f_photo, fase
  R3  Faktor CO2 (saturasi hiperbolik)                  -> f_co2
  R5  RUMUS INTI fgrowth = fT.fnut.Ks_sto.Ks_aer.fCO2.fsal -> f_growth
  R7  Respons suhu Wang & Engel (kurva lonceng)         -> f_t
  R9  Hara N-P-K (Mitscherlich + soft-min p=6)          -> f_nut
  R11 ET0 FAO-56 Penman-Monteith & Kcb(DVS)             -> et0_fao56, kcb_dvs
  Radiasi pendukung Ra (FAO-56 eq.21)                   -> ra_mj

Parameter: tabel "Parameter Khusus Tanaman Stroberi" rumus.md (keputusan
user 1a). Nilai yang tidak diberikan rumus.md diberi komentar ASUMSI dan
dikalibrasi terhadap data observasi (lihat docs/arsitektur.md).
"""
import math
from datetime import date

PARAMS = {
    # Suhu kardinal & fenologi
    "Tb": 5.0, "Topt": 20.0, "Tmax": 34.0, "TTveg": 900.0,
    # Cahaya & karbon
    "k_ext": 0.65, "RUE_net": 2.2, "C_ref": 400.0, "Kc_co2": 300.0,
    # Tanah & air
    "Zr": 0.25, "p_dep": 0.30,
    "theta_sat": 0.45, "theta_aer": 0.40, "theta_FC": 0.30, "theta_WP": 0.15,
    # Morfologi & hara
    "LAI0": 0.15, "SLA": 0.022,
    "H0": 5.0, "Hmax": 25.0,
    # ASUMSI (terkalibrasi, lihat docs): ch 0.04 generik membuat tinggi satur
    # jauh sebelum hari-60 -> 0.0103 agar cocok tinggi obs 21,15 cm hari-60.
    "ch": 0.0103,
    "DM": 0.18, "f_tajuk": 0.75,
    "EC_thresh": 1.0, "b_sal": 0.33,
    # ASUMSI: konstanta Mitscherlich c_i tak diberi nilai rumus.md ->
    # dikalibrasi agar dosis harian rata-rata data (N 63,6 / P 22,7 / K 46,3 mg)
    # menghasilkan f_i ~ 0,90.
    "c_N": 2.3026 / 63.60,
    "c_P": 2.3026 / 22.66,
    "c_K": 2.3026 / 46.28,
    # ASUMSI lingkungan rumah tanam (lokasi tidak diberikan datanya)
    "lat_deg": -6.82, "elev_m": 1218.0, "u2": 1.0,
    "angst_a": 0.21, "angst_b": 0.42,
    "PAR_frac": 0.48,
    # ASUMSI (terkalibrasi): transmisi radiasi plastik+naungan greenhouse
    # stroberi dataran tinggi; 0.45 overestimate biomassa ~4x vs observasi.
    "tau_gh": 0.25,
    # Basis tanaman: pot 25x20 cm = 500 cm2; W_tajuk g DM/m2 -> g per tanaman
    "pot_area_m2": 0.05, "plant_density": 20.0, "ml_per_mm_pot": 50.0,
    "start_date": date(2015, 9, 23),
}


def clip(x, lo, hi):
    return max(lo, min(hi, x))


# ---------------------------------------------------------------- R1 fenologi
def tt_hari(t_rata, P):
    """Satuan panas harian (rumus.md R1, 3 bagian)."""
    Tb, Topt, Tmax = P["Tb"], P["Topt"], P["Tmax"]
    if t_rata <= Tb or t_rata >= Tmax:
        return 0.0
    if t_rata <= Topt:
        return t_rata - Tb
    return (Topt - Tb) * (Tmax - t_rata) / (Tmax - Topt)


def f_photo(n_jam):
    """Faktor fotoperiode: 1.0 bila n<=12 jam; 0.75 bila n>14 jam; ASUMSI:
    12-14 jam diinterpolasi linear (rumus.md tidak menentukan)."""
    if n_jam <= 12.0:
        return 1.0
    if n_jam >= 14.0:
        return 0.75
    return 1.0 - 0.25 * (n_jam - 12.0) / 2.0


def fase(dvs):
    """Klasifikasi fase 4 tahap (rumus.md 3.1)."""
    if dvs < 0.25:
        return "Adaptasi Akar (Lag)"
    if dvs < 0.70:
        return "Pertumbuhan Daun Cepat"
    if dvs < 0.85:
        return "Pembentukan Mahkota/Stolon"
    return "Pematangan Kanopi / Siap Generatif"


# ---------------------------------------------------------------- R7 suhu
def f_t(t, P):
    Tb, Topt, Tmax = P["Tb"], P["Topt"], P["Tmax"]
    if t <= Tb or t >= Tmax:
        return 0.0
    b = (Topt - Tb) / (Tmax - Topt)
    return ((Tmax - t) / (Tmax - Topt)) * ((t - Tb) / (Topt - Tb)) ** b


# ---------------------------------------------------------------- R3 CO2
def f_co2(c_atm, P):
    kc = P["Kc_co2"]
    return (c_atm / (c_atm + kc)) / (P["C_ref"] / (P["C_ref"] + kc))


# ---------------------------------------------------------------- R9 hara
def f_nut(n_mg, p_mg, k_mg, P):
    """Mitscherlich + soft-min p=6 persis rumus.md R9."""
    fN = 1.0 - math.exp(-P["c_N"] * n_mg)
    fP = 1.0 - math.exp(-P["c_P"] * p_mg)
    fK = 1.0 - math.exp(-P["c_K"] * k_mg)
    s = (max(fN, 1e-6) ** -6 + max(fP, 1e-6) ** -6
         + max(fK, 1e-6) ** -6) / 3.0
    return s ** (-1.0 / 6.0), fN, fP, fK


# ---------------------------------------------------------------- R11 ET0
def ra_mj(doy, lat_deg):
    """Radiasi ekstraterrestrial FAO-56 eq.21 (MJ/m2/hari)."""
    phi = math.radians(lat_deg)
    dr = 1.0 + 0.033 * math.cos(2 * math.pi * doy / 365.0)
    dec = 0.409 * math.sin(2 * math.pi * doy / 365.0 - 1.39)
    x = max(-1.0, min(1.0, -math.tan(phi) * math.tan(dec)))
    ws = math.acos(x)
    return (24 * 60 / math.pi) * 0.0820 * dr * (
        ws * math.sin(phi) * math.sin(dec)
        + math.cos(phi) * math.cos(dec) * math.sin(ws))


def et0_fao56(tmean_c, rh_pct, rs_mj, ra, P):
    """ET0 harian (mm/hari) FAO-56 Penman-Monteith; RH & Rs dari data."""
    T = tmean_c
    es = 0.6108 * math.exp(17.27 * T / (T + 237.3))
    ea = es * rh_pct / 100.0
    delta = 4098.0 * es / ((T + 237.3) ** 2)
    p_atm = 101.3 * (1 - 0.000646 * P["elev_m"]) ** 5.26
    gamma = 0.665e-3 * p_atm
    rso = (0.75 + 2e-5 * P["elev_m"]) * ra
    rs_rso = clip(rs_mj / rso if rso > 0 else 1.0, 0.3, 1.0)
    rnl = 4.903e-9 * (T + 273.15) ** 4 * (0.34 - 0.14 * math.sqrt(max(ea, 1e-6))) \
        * (1.35 * rs_rso - 0.35)
    rn = (1 - 0.23) * rs_mj - max(rnl, 0.0)
    num = (0.408 * delta * rn
           + gamma * (900.0 / (T + 273.15)) * P["u2"] * (es - ea))
    den = delta + gamma * (1 + 0.34 * P["u2"])
    return max(num / den, 0.0)


def kcb_dvs(dvs):
    """Kcb bertahap (R11): 0.40 saat DVS<0.25; ASUMSI ramp linear ke 0.85
    pada DVS 0.25->0.70 (rumus.md: 'meningkat bertahap')."""
    if dvs < 0.25:
        return 0.40
    if dvs >= 0.70:
        return 0.85
    return 0.40 + (0.85 - 0.40) * (dvs - 0.25) / (0.70 - 0.25)


# ---------------------------------------------------------------- R5 inti
def f_growth(f_t_, f_nut_, ks_sto, ks_aer, f_co2_, f_sal_):
    return f_t_ * f_nut_ * ks_sto * ks_aer * f_co2_ * f_sal_
