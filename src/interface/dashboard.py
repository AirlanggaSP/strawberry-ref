#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dashboard — halaman utama web (single-page, inline CSS/JS).

Placeholder yang diisi app_service:
  __INPUT_PANEL__  -> HTML 3 slider (input_panel.build_input_panel)
  __SLIDER_SPEC__  -> JSON spesifikasi slider utk JS
  __DEBOUNCE__     -> detik debounce dari config
  __PLANT_SVG__    -> SVG tanaman awal (plant_animation.plant_svg)

CATATAN: flowchart TIDAK ditampilkan di frontend — file flowchart hanya
referensi pembangunan proyek (docs/flowchart.html).
"""

PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Simulasi Pertumbuhan Stroberi — 60 Hari</title>
<style>
:root{
  --bg:#f8fafc; --card:#ffffff; --ink:#111827; --muted:#6b7280;
  --line:#e5e7eb; --prim:#d81b60; --prim2:#9d174d; --ok:#16a34a;
  --warn:#d97706; --danger:#dc2626; --info:#2563eb;
  --r:14px; --shadow:0 2px 10px rgba(17,24,39,.07);
}
@media (prefers-color-scheme:dark){:root{
  --bg:#0f172a; --card:#1e293b; --ink:#e5e7eb; --muted:#94a3b8;
  --line:#334155; --shadow:0 2px 10px rgba(0,0,0,.35);
}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:system-ui,-apple-system,"Segoe UI",Arial,sans-serif;
  padding:20px 14px 60px;line-height:1.55}
.wrap{max-width:1100px;margin:0 auto}
header{text-align:center;margin-bottom:18px}
h1{margin:0;font-size:clamp(1.4rem,4vw,2rem);color:var(--prim)}
header p{margin:6px 0 0;color:var(--muted);font-size:.9rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);
  box-shadow:var(--shadow);padding:18px;margin-bottom:18px}
.card h2{margin:0 0 10px;font-size:1.12rem;display:flex;align-items:center;gap:8px}
.card h2 .no{background:var(--prim);color:#fff;border-radius:50%;width:26px;height:26px;
  display:inline-flex;align-items:center;justify-content:center;font-size:.85rem;flex:none}
.sub{color:var(--muted);font-size:.86rem;margin:-6px 0 12px}
.sliders{display:grid;gap:16px}
.sl{display:grid;grid-template-columns:1fr;gap:6px}
.sl-head{display:flex;justify-content:space-between;align-items:baseline;font-size:.95rem}
.sl-val{font-variant-numeric:tabular-nums;font-weight:700;color:var(--prim)}
input[type=range]{width:100%;accent-color:var(--prim);cursor:pointer}
.safebar{height:6px;border-radius:3px;position:relative;margin-top:2px;
  background:linear-gradient(to right,#fca5a5 0%,#86efac var(--s1),#86efac var(--s2),#fca5a5 100%)}
.safebar i{position:absolute;top:-4px;width:12px;height:12px;border-radius:50%;
  background:var(--prim);border:2px solid var(--card);transform:translateX(-6px)}
.sl-foot{display:flex;justify-content:space-between;color:var(--muted);font-size:.78rem}
.btnrow{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
button{font:inherit;font-weight:600;border:none;border-radius:10px;cursor:pointer;
  padding:10px 22px;transition:filter .15s}
button:hover{filter:brightness(1.08)}
#btnSubmit{background:var(--prim);color:#fff}
#btnReset{background:var(--line);color:var(--ink)}
.timer{display:none;align-items:center;gap:10px;margin-top:14px;padding:10px 14px;
  border-radius:10px;background:color-mix(in srgb,var(--info) 12%,transparent);
  color:var(--info);font-size:.9rem}
.timer.show{display:flex}
.timer .bar{flex:1;height:8px;border-radius:4px;background:color-mix(in srgb,var(--info) 22%,transparent);overflow:hidden}
.timer .bar i{display:block;height:100%;background:var(--info);width:100%;transition:width 1s linear}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.55);display:none;
  align-items:center;justify-content:center;padding:16px;z-index:50}
.modal.show{display:flex}
.modal .box{background:var(--card);border-radius:var(--r);max-width:440px;width:100%;
  padding:22px;box-shadow:0 10px 40px rgba(0,0,0,.3);text-align:center}
.modal .icon{font-size:2.2rem}
.modal h3{margin:8px 0 6px;color:var(--danger)}
.modal p{color:var(--muted);font-size:.92rem;margin:0 0 8px;text-align:left}
.modal ul{text-align:left;color:var(--ink);font-size:.9rem;margin:0 0 14px;padding-left:20px}
.modal button{background:var(--danger);color:#fff;width:100%}
.plant{display:flex;justify-content:center;padding:8px 0 4px}
#plantBox svg{width:min(260px,70vw);height:auto;transition:transform .6s ease}
#plantBox.pop svg{transform:scale(1.04)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.kpi{border:1px solid var(--line);border-radius:12px;padding:14px;text-align:center}
.kpi .v{font-size:1.5rem;font-weight:800;color:var(--prim);font-variant-numeric:tabular-nums}
.kpi .l{font-size:.8rem;color:var(--muted)}
.alerts{display:grid;gap:8px;margin-top:14px}
.al{border-left:4px solid var(--info);background:color-mix(in srgb,var(--info) 8%,transparent);
  padding:10px 12px;border-radius:8px;font-size:.88rem}
.al.warning{border-color:var(--warn);background:color-mix(in srgb,var(--warn) 10%,transparent)}
.al.fase{border-color:var(--ok);background:color-mix(in srgb,var(--ok) 10%,transparent)}
.insight{margin:0;padding-left:20px;font-size:.9rem}
.insight li{margin-bottom:6px}
img.chart{width:100%;height:auto;border:1px solid var(--line);border-radius:10px;margin-top:10px}
.chartgrid{display:grid;gap:14px}
@media(min-width:800px){.chartgrid{grid-template-columns:1fr 1fr}}
.chartgrid img{width:100%}
figcaption{color:var(--muted);font-size:.8rem;text-align:center;margin-top:4px}
figure{margin:0}
table{border-collapse:collapse;width:100%;font-size:.85rem}
.tblwrap{overflow-x:auto;max-width:100%}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:center;font-variant-numeric:tabular-nums}
th{background:color-mix(in srgb,var(--prim) 10%,transparent)}
.loading{text-align:center;color:var(--muted);padding:26px;font-size:.9rem}
.dotflip{display:inline-block;animation:blink 1s infinite}
@keyframes blink{50%{opacity:.2}}
footer{text-align:center;color:var(--muted);font-size:.8rem;margin-top:8px}
.tabs{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}
.tab{flex:1 1 140px;text-align:center;padding:9px 6px;border-radius:10px;background:var(--line);
  color:var(--ink);cursor:pointer;font-weight:600;font-size:.88rem}
.tab.on{background:var(--prim);color:#fff}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:.75rem;
  background:color-mix(in srgb,var(--info) 12%,transparent);color:var(--info);font-weight:600}
.badge.warn{background:color-mix(in srgb,var(--warn) 14%,transparent);color:var(--warn)}
</style>
</head>
<body>
<div class="wrap">

<header>
  <h1>🍓 Simulasi Pertumbuhan Stroberi</h1>
  <p>Model process-based (DVS 0→1) · backend Python · data cuaca via API (env)
     dengan fallback data dummy · 3 variabel input, debounce 5 detik</p>
</header>

<!-- ======================= PANEL 1: INPUT ======================= -->
<div class="card">
  <h2><span class="no">1</span>Variabel Input (3 slider)</h2>
  <p class="sub">Geser slider — preview otomatis dihitung setelah 5 detik idle.
     Nilai di luar batas aman akan ditolak (pop-up peringatan).</p>
  <div class="sliders">__INPUT_PANEL__</div>
  <div class="timer" id="timer">
    <span>⏱️ Preview dalam</span><b id="cnt">5</b><span>detik…</span>
    <div class="bar"><i id="tbar"></i></div>
  </div>
  <div class="btnrow">
    <button id="btnSubmit">✔ Submit — Kalkulasi FINAL</button>
    <button id="btnReset">↺ Reset ke Nilai Optimal</button>
  </div>
</div>

<!-- ======================= PANEL 2: STATUS ======================= -->
<div class="card">
  <h2><span class="no">2</span>Status Tanaman</h2>
  <div class="plant" id="plantBox">__PLANT_SVG__</div>
  <div class="tblwrap" style="margin-top:10px">
  <table><tbody><tr>
    <td><b id="st-fase">Adaptasi Akar (Lag)</b><br><small style="color:var(--muted)">fase saat ini</small></td>
    <td><b id="st-dvs">0.00</b><br><small style="color:var(--muted)">DVS (0→1)</small></td>
    <td><b id="st-lai">0.15</b><br><small style="color:var(--muted)">LAI</small></td>
    <td><b id="st-w">0 g/m²</b><br><small style="color:var(--muted)">W tajuk</small></td>
    <td><b id="st-t">5.0 cm</b><br><small style="color:var(--muted)">tinggi</small></td>
    <td><b id="st-y">0 g</b><br><small style="color:var(--muted)">bobot segar</small></td>
  </tr></tbody></table>
  </div>
</div>

<!-- ======================= PANEL 3: HASIL ======================= -->
<div class="card" id="resultCard" style="display:none">
  <h2><span class="no">3</span>Hasil</h2>
  <div class="tabs">
    <div class="tab on" data-tab="final">Kalkulasi FINAL</div>
    <div class="tab" data-tab="preview">Preview (debounce)</div>
    <div class="tab" data-tab="insight">Insight</div>
    <div class="tab" data-tab="tabel">Tabel 60 hari</div>
  </div>

  <div id="tab-final">
    <div class="kpis" id="kpis"></div>
    <div class="alerts" id="fAlerts"></div>
    <div class="chartgrid" id="fCharts"></div>
    <p class="sub" style="margin-top:14px">Grafik server-side (matplotlib):
       simulasi vs observasi; validasi MAPE terhadap data pengamatan.</p>
  </div>

  <div id="tab-preview" style="display:none">
    <div><span class="badge" id="srcBadge">sumber data: …</span>
         <span class="badge warn" id="warnBadge" style="display:none"></span></div>
    <div class="kpis" id="pKpis" style="margin-top:10px"></div>
    <div class="chartgrid" id="pCharts"></div>
  </div>

  <div id="tab-insight" style="display:none">
    <ul class="insight" id="insList"></ul>
  </div>

  <div id="tab-tabel" style="display:none">
    <p class="sub">Tabel lengkap (variabel kunci). Unduh data: <a href="/api/series-csv" class="sub" style="color:var(--prim);font-weight:600">cuaca_harian.csv</a></p>
    <div class="tblwrap"><table id="tbl"><thead></thead><tbody></tbody></table></div>
  </div>
</div>

<footer>Simulasi Pertumbuhan Stroberi · Fragaria × ananassa · backend Python (Flask) ·
motor process-based DSSAT/WOFOST</footer>
</div>

<!-- ======================= MODAL ======================= -->
<div class="modal" id="modal">
  <div class="box">
    <div class="icon">⚠️</div>
    <h3>Variabel di Luar Batas Aman</h3>
    <p>Nilai berikut berada di luar rentang aman fisiologis stroberi dan ditolak sistem:</p>
    <ul id="modalList"></ul>
    <button id="modalOk">Mengerti — saya sesuaikan slider</button>
  </div>
</div>

<script>
"use strict";
/* ==================== state & konfigurasi dari server ==================== */
const $=id=>document.getElementById(id);
const S={};
const CFG=__SLIDER_SPEC__;
const DEBOUNCE=__DEBOUNCE__;
const FMT={
  tavg:v=>v.toFixed(1)+" °C",
  air:v=>Math.round(v)+" ml",
  npk:v=>v.toFixed(2)+"×"
};
const NAMA={tavg:"Suhu rata-rata",air:"Volume air",npk:"Skala NPK"};
let timerId=null,tleft=DEBOUNCE;

/* ==================== animasi stroberi (SVG dari server) ==================== */
function renderPlant(tinggi,dvs,pop){
  fetch("/api/plant?tinggi="+tinggi+"&dvs="+dvs)
    .then(r=>r.ok?r.text():Promise.reject())
    .then(svg=>{
      const box=$("plantBox");
      box.innerHTML=svg;
      if(pop){box.classList.add("pop");setTimeout(()=>box.classList.remove("pop"),700);}
    })
    .catch(()=>{ /* SVG awal dari server tetap tampil */ });
}

/* ==================== slider logic ==================== */
function initSlider(key){
  const c=CFG[key], el=$("in-"+key), bar=$("sl-"+key).querySelector(".safebar");
  const [s1,s2]=c.safe, span=c.max-c.min;
  bar.style.setProperty("--s1",((s1-c.min)/span*100)+"%");
  bar.style.setProperty("--s2",((s2-c.min)/span*100)+"%");
  const upd=()=>{
    const v=+el.value;
    S[key]=v;
    $("v-"+key).textContent=FMT[key](v);
    $("h-"+key).style.left=((v-c.min)/span*100)+"%";
    armDebounce();
  };
  el.addEventListener("input",upd);
  el.value=c.optimal;
  upd();
}
function armDebounce(){
  const unsafe=Object.keys(S).filter(k=>{
    const v=S[k],[a,b]=CFG[k].safe;return v<a||v>b;
  });
  if(unsafe.length){
    showModal(unsafe.map(k=>{
      const [a,b]=CFG[k].safe;
      return NAMA[k]+" = "+FMT[k](S[k])+" — rentang aman "+FMT[k](a)+" sampai "+FMT[k](b);
    }));
    return;
  }
  clearTimeout(timerId);tleft=DEBOUNCE;
  $("timer").classList.add("show");$("cnt").textContent=tleft;
  $("tbar").style.width="100%";
  const tick=()=>{
    tleft--;
    if(tleft<=0){$("timer").classList.remove("show");clearTimeout(timerId);callPreview();return;}
    $("cnt").textContent=tleft;
    $("tbar").style.width=(tleft/DEBOUNCE*100)+"%";
    timerId=setTimeout(tick,1000);
  };
  timerId=setTimeout(tick,1000);
}
function showModal(items){
  $("modalList").innerHTML=items.map(t=>"<li>"+t+"</li>").join("");
  $("modal").classList.add("show");
}
$("modalOk").onclick=()=>$("modal").classList.remove("show");

/* ==================== API ==================== */
function tampilkanErrorOOB(detail){
  showModal(detail.map(d=>d.pesan));
}
async function callPreview(){
  $("resultCard").style.display="";
  $("tab-preview").innerHTML='<div class="loading">Menghitung preview<span class="dotflip">…</span></div>'
    +'<div id="srcWrap" style="margin-top:10px"></div>'
    +'<div class="kpis" id="pKpis"></div><div class="chartgrid" id="pCharts"></div>';
  try{
    const r=await fetch("/api/preview",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(S)});
    if(!r.ok){const j=await r.json().catch(()=>({}));
      if(j.detail)tampilkanErrorOOB(j.detail);return;}
    const data=await r.json();
    renderPreview(data);
    switchTab("preview");
  }catch(e){$("tab-preview").innerHTML='<div class="loading">Gagal menghubungi server 😢</div>';}
}
async function callFinal(){
  const b=$("btnSubmit");b.disabled=true;b.textContent="Menghitung…";
  try{
    const r=await fetch("/api/simulate",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(S)});
    if(!r.ok){const j=await r.json().catch(()=>({}));
      if(j.detail)tampilkanErrorOOB(j.detail);return;}
    renderFinal(await r.json());
    switchTab("final");
  }catch(e){alert("Gagal menghubungi server");}
  finally{b.disabled=false;b.textContent="✔ Submit — Kalkulasi FINAL";}
}

/* ==================== render hasil ==================== */
function kpiHtml(v,l){return '<div class="kpi"><div class="v">'+v+'</div><div class="l">'+l+'</div></div>';}
function renderMetaBadges(meta){
  const wrap=$("srcWrap");if(!wrap)return;
  let html='<span class="badge">sumber data: '+meta.sumber+' ('+meta.n_hari+' hari)</span>';
  if(meta.warnings&&meta.warnings.length)
    html+='<span class="badge warn" title="'+meta.warnings.join(" | ")+'">'
      +meta.warnings.length+' peringatan</span>';
  wrap.innerHTML=html;
}
function renderPreview(d){
  const s=d.summary;
  renderMetaBadges(d.data_meta||{sumber:"-",n_hari:0,warnings:[]});
  $("pKpis").innerHTML=[kpiHtml(s.tinggi_akhir_cm+" cm","tinggi akhir"),
    kpiHtml(s.yield_akhir_g+" g","bobot segar"),
    kpiHtml(s.DVS_akhir,"DVS akhir"),
    kpiHtml(s.fase_akhir.slice(0,18),"fase akhir")].join("");
  const cap={prev_growth:"Preview: tinggi & bobot",prev_factor:"Preview: faktor pembatas"};
  $("pCharts").innerHTML=Object.entries(d.images).map(([k,u])=>
    '<figure><img class="chart" src="'+u+'" alt="'+cap[k]+'"><figcaption>'+cap[k]+'</figcaption></figure>').join("");
  const last=d.seriesLast||{};
  $("st-fase").textContent=last.fase||s.fase_akhir;
  $("st-dvs").textContent=last.DVS!=null?last.DVS:s.DVS_akhir;
  renderPlant(s.tinggi_akhir_cm,s.DVS_akhir,true);
}
function renderFinal(d){
  const s=d.summary,v=d.insight.validasi||{};
  const vT=v.tinggi?v.tinggi.obs_akhir+" cm":"–";
  const vB=v.bobot?v.bobot.obs_akhir+" g":"–";
  $("kpis").innerHTML=[
    kpiHtml(s.tinggi_akhir_cm+" cm","tinggi simulasi (obs "+vT+")"),
    kpiHtml(s.yield_akhir_g+" g","bobot simulasi (obs "+vB+")"),
    kpiHtml(s.DVS_akhir,"DVS akhir (0→1)"),
    kpiHtml(s.LAI_akhir,"LAI akhir"),
    kpiHtml(s.total_dW+" g/m²","total ΔW biomassa"),
    kpiHtml(s.DLI_mean+" mol/m²/d","DLI rata-rata")].join("");
  $("fAlerts").innerHTML=d.alerts.map(a=>
    '<div class="al '+(a.level==="warning"?"warning":a.jenis==="fase"?"fase":"")+'">'+a.pesan+'</div>').join("");
  const cap={pertumbuhan:"Pertumbuhan sim vs observasi (tinggi & bobot)",
    biomassa:"Biomassa tajuk, ΔW harian & LAI",fenologi:"Fenologi DVS & satuan panas",
    faktor:"Faktor pembatas (6 faktor + gabungan)",neraca_air:"Neraca air zona akar"};
  $("fCharts").innerHTML=Object.entries(d.images).map(([k,u])=>
    '<figure><img class="chart" src="'+u+'" alt="'+cap[k]+'"><figcaption>'+cap[k]+'</figcaption></figure>').join("");
  renderInsight(d);
  renderTable(d.series);
  const r60=d.series[d.series.length-1];
  renderPlant(r60.tinggi,r60.DVS,true);
  $("st-fase").textContent=r60.fase;
  $("st-dvs").textContent=r60.DVS.toFixed(2);
  $("st-lai").textContent=r60.LAI_baru;
  $("st-w").textContent=r60.W_tajuk+" g/m²";
  $("st-t").textContent=r60.tinggi+" cm";
  $("st-y").textContent=r60.yield_g+" g";
}
function renderInsight(d){
  const f=d.insight.faktor||{},days=d.insight.faktor_hari_lt08||{},val=d.insight.validasi||{};
  const rows=Object.entries(f).sort((a,b)=>a[1]-b[1]);
  let li=rows.map(([k,v])=>'<li><b>'+k+'</b>: rata-rata '+(+v).toFixed(2)
    +' — '+(days[k]||0)+' hari di bawah 0,8'+(v<0.8?" (pembatas kuat)":"")+'</li>').join("");
  if(val.tinggi){const t=val.tinggi;
    li+='<li>Validasi tinggi: RMSE '+t.rmse+' cm, MAPE '+t.mape+'% — simulasi '+t.sim_akhir
      +' cm vs observasi '+t.obs_akhir+' cm.</li>';}
  if(val.bobot){const b=val.bobot;
    li+='<li>Validasi bobot: RMSE '+b.rmse+' g, MAPE '+b.mape+'% — simulasi '+b.sim_akhir
      +' g vs observasi '+b.obs_akhir+' g.</li>';}
  if(d.summary.faktor_pembatas_utama)
    li+='<li>Faktor pembatas utama: <b>'+d.summary.faktor_pembatas_utama+'</b> — lihat grafik faktor.</li>';
  $("insList").innerHTML=li;
}
function renderTable(series){
  const cols=[["hari","Hari"],["suhu","Suhu °C"],["peff","Peff mm"],["DVS","DVS"],["fase","Fase"],
    ["fT","fT"],["fnut","fnut"],["Ks_sto","Ks,sto"],["Ks_aer","Ks,aer"],["fCO2","fCO2"],["fsal","fsal"],
    ["dW","ΔW"],["W_tajuk","W g/m²"],["LAI_baru","LAI"],["tinggi","Tinggi cm"],["yield_g","Bobot g"]];
  document.querySelector("#tbl thead").innerHTML="<tr>"
    +cols.map(c=>"<th>"+c[1]+"</th>").join("")+"</tr>";
  document.querySelector("#tbl tbody").innerHTML=series.map(r=>"<tr>"
    +cols.map(c=>"<td>"+r[c[0]]+"</td>").join("")+"</tr>").join("");
}

/* ==================== tabs & init ==================== */
function switchTab(name){
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("on",t.dataset.tab===name));
  ["final","preview","insight","tabel"].forEach(t=>{
    $("tab-"+t).style.display=t===name?"":"none";});
}
function onTabClick(name){
  switchTab(name);
  if(name==="preview"){const pk=$("pKpis");if(pk&&!pk.firstChild)callPreview();}
}
document.querySelectorAll(".tab").forEach(t=>t.addEventListener("click",()=>onTabClick(t.dataset.tab)));
$("btnSubmit").addEventListener("click",callFinal);
$("btnReset").addEventListener("click",()=>{
  Object.keys(CFG).forEach(k=>{
    const el=$("in-"+k);el.value=CFG[k].optimal;
    el.dispatchEvent(new Event("input"));});
});
Object.keys(CFG).forEach(initSlider);
</script>
</body>
</html>
"""


def render_dashboard(input_panel_html, slider_spec_json, debounce_s, plant_svg):
    """Isi placeholder template -> HTML halaman utama."""
    return (PAGE
            .replace("__INPUT_PANEL__", input_panel_html)
            .replace("__SLIDER_SPEC__", slider_spec_json)
            .replace("__DEBOUNCE__", str(int(debounce_s)))
            .replace("__PLANT_SVG__", plant_svg))
