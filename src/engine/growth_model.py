#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model pertumbuhan stroberi — loop hari 1..N (motor utama).

Implementasi blok rumus.md yang berinteraksi antar-hari:
  R1  DVS += (TT/TTveg) * fphoto
  R2  DLI -> PAR_MJ = DLI*0.2188 -> IPAR = PAR*(1-e^(-k*LAI)) -> dW = RUE*IPAR*fg
  R4  Neraca air: Dr = clip(Dr - (Peff+Irig) + ETc, 0, TAW); Ks,sto
  R6  W_tajuk += f_tajuk*dW; Tinggi alometrik; yield = W_tajuk/DM/density
  R8  LAI += f_tajuk*dW*SLA
  R10 Ks,aer dari theta_v (dengan genangan sementara sesuai catatan rumus.md)
  R12 theta_v = theta_FC - Dr/(1000*Zr)
Input tiap hari (skema data_access): suhu, rh, peff, n_jam, co2, n/p/k_mg,
  tinggi_obs/bobot_obs (opsional).
"""
import math

from src.engine.growth_factor import (PARAMS, clip, et0_fao56, f_co2, f_growth,
                                      f_nut, f_photo, f_t, fase, kcb_dvs,
                                      ra_mj, tt_hari)


def run_sim(daily, tavg=None, air_ml=None, npk_scale=1.0, params=None,
            kcal=1.0):
    """Jalankan simulasi. tavg=None -> pakai suhu harian data; air_ml=None ->
    tanpa irigasi; npk_scale = pengali dosis NPK harian. kcal = faktor
    kalibrasi biomassa (default 1 = rumus asli).

    Return list dict per hari (series mentah, belum dibulatkan)."""
    P = dict(PARAMS)
    if params:
        P.update(params)
    tau = P["tau_gh"]
    TAW = 1000.0 * (P["theta_FC"] - P["theta_WP"]) * P["Zr"]
    RAW = P["p_dep"] * TAW

    dvs, dr, lai, w_tajuk = 0.0, 0.0, P["LAI0"], 0.0
    prev_fase = fase(0.0)
    rows = []

    for i, d in enumerate(daily, start=1):
        doy = P["start_date"].timetuple().tm_yday + i - 1
        t = tavg if tavg is not None else float(d["suhu"])
        rh = float(d["rh"])
        co2 = float(d.get("co2") or P["C_ref"])
        peff = float(d["peff"])
        n_jam = float(d["n_jam"])
        n_mg = float(d.get("n_mg") or 0.0) * npk_scale
        p_mg = float(d.get("p_mg") or 0.0) * npk_scale
        k_mg = float(d.get("k_mg") or 0.0) * npk_scale
        irig_mm = (float(air_ml) / P["ml_per_mm_pot"]) if air_ml is not None \
            else 0.0

        # R1 fenologi
        tt = tt_hari(t, P)
        dvs += (tt / P["TTveg"]) * f_photo(n_jam)

        # R2 rantai radiasi: Ra -> Rs (Angstrom) -> dalam greenhouse -> DLI
        ra = ra_mj(doy, P["lat_deg"])
        dec = 0.409 * math.sin(2 * math.pi * doy / 365.0 - 1.39)
        n_max = 24 * math.acos(max(-1.0, min(1.0, -math.tan(
            math.radians(P["lat_deg"])) * math.tan(dec)))) / math.pi
        rs_open = (P["angst_a"] + P["angst_b"] * clip(n_jam / n_max, 0, 1)) * ra
        rs_in = tau * rs_open
        dli = P["PAR_frac"] * rs_in * 4.57            # mol/m2/hari
        par_mj = dli * 0.2188                          # rumus.md R2
        ipar = par_mj * (1 - math.exp(-P["k_ext"] * lai))

        # R11 ET0 & ETc
        et0 = et0_fao56(t, rh, rs_in, ra, P)
        etc = kcb_dvs(dvs) * et0

        # R4 neraca air & Ks,sto
        dr = clip(dr - (peff + irig_mm) + etc, 0.0, TAW)
        ks_sto = clip((TAW - dr) / (TAW - RAW), 0.0, 1.0)

        # R12 theta_v (+ genangan sementara, catatan rumus.md)
        excess = max(0.0, peff + irig_mm - etc - dr)
        theta_v = P["theta_FC"] - dr / (1000.0 * P["Zr"]) \
            + min(excess / (1000.0 * P["Zr"]),
                  P["theta_sat"] - P["theta_FC"])

        # R10 stres aerasi
        ks_aer = clip(1 - (theta_v - P["theta_aer"])
                      / (P["theta_sat"] - P["theta_aer"]), 0.0, 1.0)

        # R9 hara & salinitas (EC = pupuk terlarut dalam total air masuk)
        fnut, fn, fp, fk = f_nut(n_mg, p_mg, k_mg, P)
        water_l = max((irig_mm + peff) * P["pot_area_m2"] * 1000.0, 0.01)
        ec = ((n_mg + p_mg + k_mg) / water_l) / 640.0
        f_sal = clip(1 - P["b_sal"] * (ec - P["EC_thresh"]), 0.0, 1.0)

        # R3, R7, R5
        ft_ = f_t(t, P)
        fco2_ = f_co2(co2, P)
        fg = f_growth(ft_, fnut, ks_sto, ks_aer, fco2_, f_sal)

        # R2 biomassa + kalibrasi; R8 LAI; R6 W_tajuk, tinggi, yield
        dw = P["RUE_net"] * ipar * fg * kcal
        w_tajuk += P["f_tajuk"] * dw
        lai_baru = lai + P["f_tajuk"] * dw * P["SLA"]
        tinggi = P["H0"] + (P["Hmax"] - P["H0"]) \
            * (1 - math.exp(-P["ch"] * w_tajuk))
        yield_g = w_tajuk / P["DM"] / P["plant_density"]

        rows.append({
            "hari": i, "tanggal": d.get("tanggal", ""), "suhu": t, "rh": rh,
            "co2": co2, "peff": peff, "irig_mm": irig_mm, "n_jam": n_jam,
            "dli": dli, "par_mj": par_mj, "ipar": ipar, "TT": tt, "DVS": dvs,
            "fase": fase(dvs), "ET0": et0, "ETc": etc, "Dr": dr,
            "theta_v": theta_v, "fT": ft_, "fnut": fnut, "fN": fn, "fP": fp,
            "fK": fk, "Ks_sto": ks_sto, "Ks_aer": ks_aer, "fCO2": fco2_,
            "fsal": f_sal, "fgrowth": fg, "EC": ec, "dW": dw,
            "W_tajuk": w_tajuk, "LAI": lai, "LAI_baru": lai_baru,
            "tinggi": tinggi, "yield_g": yield_g,
            "tinggi_obs": d.get("tinggi_obs"), "bobot_obs": d.get("bobot_obs"),
        })
        lai = lai_baru
    return rows
