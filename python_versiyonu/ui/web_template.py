# -*- coding: utf-8 -*-
"""
Açık (Beyaz) varsayılan temalı, her açılır kutuda (İl, İlçe, Okul) dahili arama çubuğu
bulunan akıcı arayüz şablonu (Python sürümü).
"""

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>e-Okul Kontenjan Takip</title>
<script>/*__QWEBCHANNEL_JS__*/</script>
<style>
  :root {
    --bg: #0f141c;
    --bg-grad-1: rgba(37, 99, 235, 0.10);
    --bg-grad-2: rgba(16, 185, 129, 0.06);
    --surface: rgba(24, 32, 44, 0.85);
    --surface-hover: rgba(32, 43, 58, 0.95);
    --surface-solid: #18202c;
    --card-inner: rgba(15, 20, 28, 0.65);
    --border: rgba(255, 255, 255, 0.09);
    --border-hover: rgba(255, 255, 255, 0.18);
    --text: #f1f5f9;
    --text-sub: #94a3b8;
    --text-muted: #64748b;
    --accent: #3b82f6;
    --accent-hover: #2563eb;
    --accent-soft: rgba(59, 130, 246, 0.14);
    --green: #10b981;
    --green-soft: rgba(16, 185, 129, 0.14);
    --green-border: rgba(16, 185, 129, 0.45);
    --danger: #ef4444;
    --danger-soft: rgba(239, 68, 68, 0.12);
    --amber: #f59e0b;
    --amber-soft: rgba(245, 158, 11, 0.13);
    --shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
  }

  body.light {
    --bg: #f4f6f9;
    --bg-grad-1: rgba(37, 99, 235, 0.06);
    --bg-grad-2: rgba(16, 185, 129, 0.04);
    --surface: rgba(255, 255, 255, 0.92);
    --surface-hover: #ffffff;
    --surface-solid: #ffffff;
    --card-inner: #f8fafc;
    --border: rgba(15, 23, 42, 0.09);
    --border-hover: rgba(15, 23, 42, 0.18);
    --text: #0f172a;
    --text-sub: #475569;
    --text-muted: #94a3b8;
    --accent: #2563eb;
    --accent-hover: #1d4ed8;
    --accent-soft: rgba(37, 99, 235, 0.09);
    --green: #059669;
    --green-soft: rgba(5, 150, 105, 0.09);
    --green-border: rgba(5, 150, 105, 0.38);
    --danger: #dc2626;
    --danger-soft: rgba(220, 38, 38, 0.09);
    --amber: #d97706;
    --amber-soft: rgba(217, 119, 6, 0.10);
    --shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    user-select: none;
    -webkit-user-select: none;
  }

  body {
    font-family: "Segoe UI Variable Text", "Segoe UI", -apple-system, sans-serif;
    background-color: var(--bg);
    background-image:
      radial-gradient(circle at 12% 8%, var(--bg-grad-1), transparent 42%),
      radial-gradient(circle at 88% 90%, var(--bg-grad-2), transparent 42%);
    color: var(--text);
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    transition: background-color 0.2s ease, color 0.2s ease;
  }

  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 24px;
    background: var(--surface);
    backdrop-filter: blur(18px);
    border-bottom: 1px solid var(--border);
    z-index: 20;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .brand-logo {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--accent-soft);
    border: 1px solid rgba(59, 130, 246, 0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--accent);
    font-weight: 800;
    font-size: 14px;
    overflow: hidden;
  }

  .brand-logo img {
    width: 100%;
    height: 100%;
    object-fit: contain;
  }

  .brand-title {
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.2px;
  }

  .brand-sub {
    font-size: 11.5px;
    color: var(--text-sub);
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 1px;
  }

  .engine-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--green);
    display: inline-block;
  }

  .nav-tabs {
    display: flex;
    background: var(--card-inner);
    padding: 4px;
    border-radius: 10px;
    border: 1px solid var(--border);
    gap: 4px;
  }

  .tab-btn {
    border: none;
    background: transparent;
    color: var(--text-sub);
    padding: 7px 16px;
    border-radius: 7px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 7px;
    transition: all 0.18s ease;
    font-family: inherit;
  }

  .tab-btn:hover { color: var(--text); }
  .tab-btn.active {
    background: var(--surface-solid);
    color: var(--text);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
  }

  .badge-count {
    background: var(--accent-soft);
    color: var(--accent);
    padding: 1px 7px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 700;
  }

  .top-actions {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .timer-pill {
    font-size: 12.5px;
    color: var(--text-sub);
    background: var(--card-inner);
    border: 1px solid var(--border);
    padding: 6px 12px;
    border-radius: 8px;
    font-variant-numeric: tabular-nums;
    font-weight: 600;
  }

  .btn {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    padding: 7px 14px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    transition: all 0.16s ease;
    font-family: inherit;
  }

  .btn:hover:not(:disabled) {
    background: var(--surface-hover);
    border-color: var(--border-hover);
  }

  .btn:disabled { opacity: 0.5; cursor: default; }

  .btn-primary {
    background: var(--accent);
    border-color: var(--accent);
    color: #ffffff;
  }

  .btn-primary:hover:not(:disabled) {
    background: var(--accent-hover);
    border-color: var(--accent-hover);
  }

  .btn-icon { padding: 7px 9px; }

  .main-area {
    flex: 1;
    overflow-y: auto;
    padding: 22px 28px 64px 28px;
  }

  .container {
    max-width: 900px;
    margin: 0 auto;
  }

  .view-panel {
    display: none;
    animation: fadeIn 0.18s ease;
  }
  .view-panel.active { display: block; }

  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* Okul Kartları */
  .school-list {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .school-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 18px 20px;
    box-shadow: var(--shadow);
    transition: border-color 0.18s ease;
  }

  .school-card:hover { border-color: var(--border-hover); }
  .school-card.has-quota { border-color: var(--green-border); }

  .card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
    margin-bottom: 14px;
  }

  .school-name {
    font-size: 15px;
    font-weight: 700;
    color: var(--text);
  }

  .school-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-top: 5px;
    font-size: 12px;
    color: var(--text-sub);
  }

  .meta-pill {
    background: var(--card-inner);
    border: 1px solid var(--border);
    padding: 2px 9px;
    border-radius: 6px;
    font-size: 11.5px;
    font-weight: 600;
  }

  .meta-pill.green {
    background: var(--green-soft);
    border-color: var(--green-border);
    color: var(--green);
  }

  .card-actions { display: flex; gap: 6px; flex-shrink: 0; }
  .btn-sm { padding: 5px 10px; font-size: 12px; border-radius: 7px; }
  .btn-danger-ghost { color: var(--text-sub); background: transparent; border-color: transparent; }
  .btn-danger-ghost:hover { color: var(--danger); background: var(--danger-soft); }

  .grades-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
  }

  .grade-box {
    background: var(--card-inner);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 11px 13px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .grade-box:hover { border-color: var(--border-hover); }
  .grade-box.untracked { opacity: 0.42; border-style: dashed; }
  .grade-box.available { background: var(--green-soft); border-color: var(--green-border); }

  .grade-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 700;
    color: var(--text-sub);
  }
  .grade-box.available .grade-head { color: var(--green); }
  .track-tag { font-size: 10px; font-weight: 600; padding: 1px 6px; border-radius: 4px; background: rgba(128,128,128,0.1); }
  .grade-val { font-size: 22px; font-weight: 800; margin: 6px 0 2px 0; color: var(--text); }
  .grade-box.available .grade-val { color: var(--green); }
  .grade-sub { font-size: 11px; color: var(--text-muted); }

  .empty-state {
    background: var(--surface);
    border: 1px dashed var(--border-hover);
    border-radius: 16px;
    padding: 48px 24px;
    text-align: center;
  }
  .empty-title { font-size: 16px; font-weight: 700; margin-bottom: 6px; }
  .empty-desc { font-size: 13.5px; color: var(--text-sub); margin-bottom: 18px; }

  /* Form ve Arama Çubuklu Özel Açılır Kutular (Searchable Select) */
  .form-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 22px 24px;
    box-shadow: var(--shadow);
  }

  .section-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
  }
  .section-title { font-size: 16px; font-weight: 700; }
  .section-sub { font-size: 12.5px; color: var(--text-sub); margin-top: 2px; }
  .field-label { font-size: 12.5px; font-weight: 600; color: var(--text-sub); margin-bottom: 7px; display: block; }

  .gm-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    margin-bottom: 18px;
  }
  .gm-card {
    background: var(--card-inner);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 11px 14px;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .gm-card:hover { border-color: var(--border-hover); background: var(--surface-hover); }
  .gm-card.selected { background: var(--accent-soft); border-color: var(--accent); }
  .gm-title { font-size: 13.5px; font-weight: 700; color: var(--text); }
  .gm-card.selected .gm-title { color: var(--accent); }
  .gm-sub { font-size: 11.5px; color: var(--text-sub); margin-top: 2px; }

  .form-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-bottom: 16px;
  }

  /* Özel Arama Çubuklu Dropdown (Searchable Dropdown) */
  .sdrop {
    position: relative;
    width: 100%;
  }

  .sdrop-trigger {
    width: 100%;
    background: var(--card-inner);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 10px 13px;
    font-size: 13.5px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    cursor: pointer;
    transition: border-color 0.15s ease;
    min-height: 41px;
  }

  .sdrop-trigger:hover:not(.disabled) {
    border-color: var(--border-hover);
  }

  .sdrop-trigger.disabled {
    opacity: 0.48;
    cursor: not-allowed;
  }

  .sdrop-trigger-text {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    padding-right: 8px;
  }

  .sdrop-menu {
    display: none;
    position: absolute;
    top: calc(100% + 5px);
    left: 0;
    right: 0;
    background: var(--surface-solid);
    border: 1px solid var(--border-hover);
    border-radius: 10px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22);
    z-index: 100;
    overflow: hidden;
  }

  .sdrop.open .sdrop-menu {
    display: block;
    animation: fadeIn 0.14s ease;
  }

  .sdrop-search-wrap {
    padding: 8px;
    border-bottom: 1px solid var(--border);
    background: var(--card-inner);
  }

  .sdrop-search {
    width: 100%;
    background: var(--surface-solid);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 7px;
    padding: 7px 10px;
    font-size: 13px;
    font-family: inherit;
    outline: none;
  }

  .sdrop-search:focus {
    border-color: var(--accent);
  }

  .sdrop-list {
    max-height: 220px;
    overflow-y: auto;
    padding: 4px;
  }

  .sdrop-item {
    padding: 8px 10px;
    border-radius: 6px;
    font-size: 13px;
    cursor: pointer;
    color: var(--text);
    transition: background 0.1s ease;
  }

  .sdrop-item:hover {
    background: var(--accent-soft);
    color: var(--accent);
  }

  .sdrop-item.selected {
    background: var(--accent);
    color: #ffffff;
    font-weight: 600;
  }

  .sdrop-empty {
    padding: 14px 10px;
    text-align: center;
    font-size: 12.5px;
    color: var(--text-muted);
  }

  .class-pills { display: flex; gap: 10px; margin-bottom: 20px; }
  .class-pill {
    flex: 1; text-align: center; padding: 9px 12px; border-radius: 9px;
    background: var(--card-inner); border: 1px solid var(--border);
    font-size: 13px; font-weight: 600; color: var(--text-sub); cursor: pointer;
  }
  .class-pill.active { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }

  .status-banner {
    padding: 10px 14px; border-radius: 9px; font-size: 12.5px; font-weight: 500;
    margin-bottom: 16px; background: var(--card-inner); border: 1px solid var(--border); color: var(--text-sub);
  }
  .status-banner.warn { background: var(--amber-soft); border-color: rgba(245, 158, 11, 0.35); color: var(--amber); }
  .status-banner.error { background: var(--danger-soft); border-color: rgba(239, 68, 68, 0.35); color: var(--danger); }

  /* Ayarlar */
  .settings-group {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 14px; padding: 20px 22px; margin-bottom: 16px; box-shadow: var(--shadow);
  }
  .engine-options { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 12px; }
  .engine-card {
    background: var(--card-inner); border: 1.5px solid var(--border);
    border-radius: 11px; padding: 14px 16px; cursor: pointer; transition: all 0.16s ease;
  }
  .engine-card.selected { background: var(--accent-soft); border-color: var(--accent); }
  .engine-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }
  .engine-name { font-size: 14px; font-weight: 700; }
  .engine-tag { font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 99px; background: var(--green-soft); color: var(--green); }
  .engine-desc { font-size: 12px; color: var(--text-sub); line-height: 1.45; }

  .setting-row { display: flex; align-items: center; justify-content: space-between; padding: 11px 0; border-bottom: 1px solid var(--border); }
  .setting-row:last-child { border-bottom: none; padding-bottom: 0; }
  .setting-title { font-size: 13.5px; font-weight: 600; }
  .setting-sub { font-size: 12px; color: var(--text-sub); margin-top: 2px; }

  select.simple-select {
    background: var(--card-inner); color: var(--text); border: 1px solid var(--border);
    border-radius: 8px; padding: 8px 12px; font-size: 13px; font-family: inherit; outline: none;
  }

  .switch {
    position: relative; width: 42px; height: 24px; background: var(--card-inner);
    border: 1px solid var(--border-hover); border-radius: 99px; cursor: pointer; transition: all 0.2s ease;
  }
  .switch::after {
    content: ""; position: absolute; top: 3px; left: 3px; width: 16px; height: 16px;
    border-radius: 50%; background: var(--text-sub); transition: all 0.2s ease;
  }
  .switch.on { background: var(--accent); border-color: var(--accent); }
  .switch.on::after { left: 21px; background: #ffffff; }

  .bottom-bar {
    position: fixed; bottom: 0; left: 0; right: 0; height: 36px;
    background: var(--surface); backdrop-filter: blur(16px); border-top: 1px solid var(--border);
    padding: 0 20px; display: flex; align-items: center; justify-content: space-between;
    font-size: 12px; color: var(--text-sub); z-index: 30;
  }
  .log-drawer {
    position: fixed; bottom: 36px; left: 0; right: 0; height: 190px;
    background: var(--surface-solid); border-top: 1px solid var(--border-hover);
    display: flex; flex-direction: column; transform: translateY(100%);
    transition: transform 0.2s ease; z-index: 25;
  }
  .log-drawer.open { transform: translateY(0); }
  .log-header { display: flex; align-items: center; justify-content: space-between; padding: 7px 20px; border-bottom: 1px solid var(--border); font-size: 12px; font-weight: 600; }
  .log-body { flex: 1; overflow-y: auto; padding: 10px 20px; font-family: "Consolas", monospace; font-size: 12px; line-height: 1.55; user-select: text; -webkit-user-select: text; }
  .log-line { margin-bottom: 2px; }
  .log-time { color: var(--text-muted); margin-right: 6px; }
  .log-basari { color: var(--green); }
  .log-uyari { color: var(--amber); }
  .log-hata { color: var(--danger); }
  .log-bilgi { color: var(--text-sub); }

  @keyframes spin { to { transform: rotate(360deg); } }
  .spin { animation: spin 0.9s linear infinite; }
</style>
</head>
<body class="light">

  <header class="topbar">
    <div class="brand">
      <div class="brand-logo" id="logoBox">eO</div>
      <div>
        <div class="brand-title">e-Okul Kontenjan Takip</div>
        <div class="brand-sub">
          <span class="engine-dot"></span>
          <span id="activeEngineLabel">Düz İstek (HTTP)</span>
        </div>
      </div>
    </div>

    <nav class="nav-tabs">
      <button class="tab-btn active" onclick="switchTab('list')" id="tab-list">
        Okullarım <span class="badge-count" id="schoolCountBadge">0</span>
      </button>
      <button class="tab-btn" onclick="switchTab('add')" id="tab-add">
        Okul Ekle
      </button>
      <button class="tab-btn" onclick="switchTab('settings')" id="tab-settings">
        Ayarlar
      </button>
    </nav>

    <div class="top-actions">
      <div class="timer-pill" id="timerText">59:59</div>
      <button class="btn btn-primary" id="refreshAllBtn" onclick="refreshAll()">
        <svg id="refreshIcon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></svg>
        <span id="refreshBtnText">Şimdi Yenile</span>
      </button>
      <button class="btn btn-icon" onclick="toggleTheme()" title="Açık / Koyu Tema">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>
      </button>
    </div>
  </header>

  <main class="main-area">
    <div class="container">

      <!-- SEKME 1: OKULLARIM -->
      <section class="view-panel active" id="view-list">
        <div id="schoolListContainer" class="school-list"></div>
      </section>

      <!-- SEKME 2: OKUL EKLE -->
      <section class="view-panel" id="view-add">
        <div class="form-card">
          <div class="section-head">
            <div>
              <div class="section-title">Takip Listesine Okul Ekle</div>
              <div class="section-sub">Açılır kutulara tıkladığınızda içinde doğrudan arama yapabilirsiniz.</div>
            </div>
            <button class="btn btn-sm" onclick="reloadGm()">Listeyi Yenile</button>
          </div>

          <div class="status-banner" id="addStatusBanner">
            Okul türleri yükleniyor...
          </div>

          <label class="field-label">1. Okul Türü (Genel Müdürlük)</label>
          <div class="gm-grid" id="gmGrid"></div>

          <div class="form-row">
            <div>
              <label class="field-label">2. İl</label>
              <div class="sdrop" id="sdrop-il">
                <div class="sdrop-trigger disabled" id="trig-il" onclick="toggleSdrop('il')">
                  <span class="sdrop-trigger-text" id="text-il">Önce okul türü seçin</span>
                  <span>▾</span>
                </div>
                <div class="sdrop-menu">
                  <div class="sdrop-search-wrap">
                    <input type="text" class="sdrop-search" id="search-il" placeholder="İl ara..." oninput="filterSdrop('il')">
                  </div>
                  <div class="sdrop-list" id="list-il"></div>
                </div>
              </div>
            </div>

            <div>
              <label class="field-label">3. İlçe</label>
              <div class="sdrop" id="sdrop-ilce">
                <div class="sdrop-trigger disabled" id="trig-ilce" onclick="toggleSdrop('ilce')">
                  <span class="sdrop-trigger-text" id="text-ilce">Önce il seçin</span>
                  <span>▾</span>
                </div>
                <div class="sdrop-menu">
                  <div class="sdrop-search-wrap">
                    <input type="text" class="sdrop-search" id="search-ilce" placeholder="İlçe ara..." oninput="filterSdrop('ilce')">
                  </div>
                  <div class="sdrop-list" id="list-ilce"></div>
                </div>
              </div>
            </div>
          </div>

          <div style="margin-bottom: 18px;">
            <label class="field-label">4. Okul Seçimi</label>
            <div class="sdrop" id="sdrop-okul">
              <div class="sdrop-trigger disabled" id="trig-okul" onclick="toggleSdrop('okul')">
                <span class="sdrop-trigger-text" id="text-okul">Önce ilçe seçin</span>
                <span>▾</span>
              </div>
              <div class="sdrop-menu">
                <div class="sdrop-search-wrap">
                  <input type="text" class="sdrop-search" id="search-okul" placeholder="Okul adı veya kurum kodu ara..." oninput="filterSdrop('okul')">
                </div>
                <div class="sdrop-list" id="list-okul"></div>
              </div>
            </div>
          </div>

          <label class="field-label">5. Bildirim Alınacak Sınıflar</label>
          <div class="class-pills" id="addClassPills">
            <div class="class-pill active" data-grade="9" onclick="toggleAddGrade('9')">9. Sınıf</div>
            <div class="class-pill active" data-grade="10" onclick="toggleAddGrade('10')">10. Sınıf</div>
            <div class="class-pill active" data-grade="11" onclick="toggleAddGrade('11')">11. Sınıf</div>
            <div class="class-pill active" data-grade="12" onclick="toggleAddGrade('12')">12. Sınıf</div>
          </div>

          <button class="btn btn-primary" style="width: 100%; justify-content: center; padding: 11px;" onclick="submitAddSchool()">
            Takip Listesine Ekle ve Şimdi Sorgula
          </button>
        </div>
      </section>

      <!-- SEKME 3: AYARLAR -->
      <section class="view-panel" id="view-settings">

        <div class="settings-group">
          <div class="section-title">Sorgu Yöntemi</div>
          <div class="section-sub">e-Okul kontenjan bilgilerinin hangi yöntemle kontrol edileceğini seçin.</div>

          <div class="engine-options">
            <div class="engine-card selected" id="engineCardHttp" onclick="selectEngine('http')">
              <div class="engine-head">
                <span class="engine-name">Düz İstek (HTTP / cURL)</span>
                <span class="engine-tag">Varsayılan • Önerilen</span>
              </div>
              <div class="engine-desc">
                Tarayıcı açmadan doğrudan e-Okul sunucusuna hafif HTTP paketleri gönderir. Çok hızlıdır (~3 sn), RAM tüketmez ve ek kurulum gerektirmez.
              </div>
            </div>

            <div class="engine-card" id="engineCardChromium" onclick="selectEngine('chromium')">
              <div class="engine-head">
                <span class="engine-name">Chromium Tarayıcı</span>
                <span class="engine-tag" style="background: rgba(148,163,184,0.16); color: var(--text-sub);">Yedek Yöntem</span>
              </div>
              <div class="engine-desc">
                Arka planda gizli bir Chromium tarayıcısı başlatarak sayfayı gerçek bir kullanıcı gibi tıklar. Daha yavaştır ancak yedek olarak kullanılabilir.
              </div>
            </div>
          </div>
        </div>

        <div class="settings-group">
          <div class="section-title" style="margin-bottom: 8px;">Kontrol ve Bildirim Ayarları</div>

          <div class="setting-row">
            <div>
              <div class="setting-title">Otomatik Kontrol Sıklığı</div>
              <div class="setting-sub">Arka planda okulların ne sıklıkla otomatik sorgulanacağı</div>
            </div>
            <select id="intervalSelect" class="simple-select" style="width: 190px;" onchange="changeInterval()">
              <option value="300">5 Dakika</option>
              <option value="900">15 Dakika</option>
              <option value="1800">30 Dakika</option>
              <option value="3600">1 Saat (Varsayılan)</option>
              <option value="7200">2 Saat</option>
            </select>
          </div>

          <div class="setting-row">
            <div>
              <div class="setting-title">Windows Bildirimleri</div>
              <div class="setting-sub">Kontenjan değiştiğinde sağ altta sistem bildirimi göster</div>
            </div>
            <div class="switch on" id="swWin" onclick="toggleSetting('bildirim_windows', 'swWin')"></div>
          </div>

          <div class="setting-row">
            <div>
              <div class="setting-title">Uygulama İçi Uyarı Penceresi</div>
              <div class="setting-sub">Kontenjan açıldığında ekranda mesaj kutusu aç</div>
            </div>
            <div class="switch" id="swPopup" onclick="toggleSetting('bildirim_popup', 'swPopup')"></div>
          </div>

          <div class="setting-row">
            <div>
              <div class="setting-title">Sesli ve Yanıp Sönen Acil Uyarı</div>
              <div class="setting-sub">Sen kapatana kadar ekranda yanıp söner ve uyarı sesi çalar</div>
            </div>
            <div class="switch" id="swFlash" onclick="toggleSetting('bildirim_flash', 'swFlash')"></div>
          </div>

          <div class="setting-row">
            <div>
              <div class="setting-title">Bilgisayar Açılışında Otomatik Başlat</div>
              <div class="setting-sub">Windows açıldığında sistem tepsisinde hazır başlar</div>
            </div>
            <div class="switch" id="swStartup" onclick="toggleStartup()"></div>
          </div>

          <div style="margin-top: 14px; display: flex; justify-content: flex-end;">
            <button class="btn btn-sm" onclick="sendTestNotification()">Test Bildirimi Gönder</button>
          </div>
        </div>

      </section>

    </div>
  </main>

  <div class="log-drawer" id="logDrawer">
    <div class="log-header">
      <span>İşlem Kayıtları</span>
      <div style="display:flex; gap:8px;">
        <button class="btn btn-sm" onclick="exportLogs()">Dosyaya Kaydet</button>
        <button class="btn btn-sm" onclick="clearLogs()">Temizle</button>
        <button class="btn btn-sm" onclick="toggleLogs()">Kapat</button>
      </div>
    </div>
    <div class="log-body" id="logBody"></div>
  </div>

  <footer class="bottom-bar">
    <div id="bottomStatusText">Hazır</div>
    <button class="btn btn-sm" style="padding: 2px 10px; font-size: 11.5px; border:none; background:transparent;" onclick="toggleLogs()">
      İşlem Kayıtları ▲
    </button>
  </footer>

<script>
  let bridge = null;
  let appState = {
    schools: [],
    results: {},
    activeChecks: [],
    settings: {},
    gmOptions: [],
    selectedGm: "",
    sdropData: {
      il: { options: [], value: "" },
      ilce: { options: [], value: "" },
      okul: { options: [], value: "" }
    },
    addGrades: ["9", "10", "11", "12"]
  };

  new QWebChannel(qt.webChannelTransport, function(channel) {
    bridge = channel.objects.bridge;
    bridge.js_ready();
  });

  document.addEventListener('click', function(e) {
    ['il', 'ilce', 'okul'].forEach(key => {
      const box = document.getElementById('sdrop-' + key);
      if (box && !box.contains(e.target)) {
        box.classList.remove('open');
      }
    });
  });

  function switchTab(tab) {
    ['list', 'add', 'settings'].forEach(t => {
      document.getElementById('tab-' + t).classList.toggle('active', t === tab);
      document.getElementById('view-' + t).classList.toggle('active', t === tab);
    });
  }

  function setLogoBase64(b64) {
    if (!b64) return;
    document.getElementById('logoBox').innerHTML = `<img src="data:image/png;base64,${b64}">`;
  }

  function updateState(jsonStr) {
    const data = JSON.parse(jsonStr);
    appState.schools = data.okullar || [];
    appState.results = data.sonuclar || {};
    appState.activeChecks = data.aktif_kontroller || [];
    appState.settings = data.ayarlar || {};

    document.body.classList.toggle('light', appState.settings.tema !== 'koyu');
    document.getElementById('schoolCountBadge').textContent = appState.schools.length;

    const motor = appState.settings.sorgu_motoru || 'http';
    document.getElementById('activeEngineLabel').textContent =
      motor === 'chromium' ? 'Chromium Tarayıcı' : 'Düz İstek (HTTP)';
    document.getElementById('engineCardHttp').classList.toggle('selected', motor !== 'chromium');
    document.getElementById('engineCardChromium').classList.toggle('selected', motor === 'chromium');

    document.getElementById('intervalSelect').value = String(appState.settings.kontrol_araligi || 3600);
    document.getElementById('swWin').classList.toggle('on', !!appState.settings.bildirim_windows);
    document.getElementById('swPopup').classList.toggle('on', !!appState.settings.bildirim_popup);
    document.getElementById('swFlash').classList.toggle('on', !!appState.settings.bildirim_flash);
    document.getElementById('swStartup').classList.toggle('on', !!data.baslangic_aktif);

    const refreshing = !!data.yenileniyor;
    document.getElementById('refreshAllBtn').disabled = refreshing;
    document.getElementById('refreshIcon').classList.toggle('spin', refreshing);
    document.getElementById('refreshBtnText').textContent = refreshing ? 'Sorgulanıyor...' : 'Şimdi Yenile';

    renderSchoolList();
  }

  function updateTimer(text) {
    document.getElementById('timerText').textContent = text;
  }

  function escapeHtml(s) {
    return String(s || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* Arama Çubuklu Özel Açılır Kutu (Searchable Dropdown) Yönetimi */
  function resetSdrop(key, placeholder, disabled) {
    appState.sdropData[key] = { options: [], value: "" };
    document.getElementById('text-' + key).textContent = placeholder;
    document.getElementById('trig-' + key).classList.toggle('disabled', !!disabled);
    document.getElementById('sdrop-' + key).classList.remove('open');
    document.getElementById('search-' + key).value = '';
    document.getElementById('list-' + key).innerHTML = '';
  }

  function populateSdrop(key, options, placeholder) {
    appState.sdropData[key] = { options: options || [], value: "" };
    const hasOpts = options && options.length > 0;
    document.getElementById('text-' + key).textContent = hasOpts ? placeholder : 'Seçenek bulunamadı';
    document.getElementById('trig-' + key).classList.toggle('disabled', !hasOpts);
    document.getElementById('search-' + key).value = '';
    renderSdropItems(key, options || []);
  }

  function toggleSdrop(key) {
    const trig = document.getElementById('trig-' + key);
    if (trig.classList.contains('disabled')) return;
    const box = document.getElementById('sdrop-' + key);
    const willOpen = !box.classList.contains('open');
    ['il', 'ilce', 'okul'].forEach(k => document.getElementById('sdrop-' + k).classList.remove('open'));
    if (willOpen) {
      box.classList.add('open');
      const inp = document.getElementById('search-' + key);
      inp.value = '';
      renderSdropItems(key, appState.sdropData[key].options);
      setTimeout(() => inp.focus(), 30);
    }
  }

  function filterSdrop(key) {
    const q = document.getElementById('search-' + key).value.toLocaleLowerCase('tr-TR').trim();
    const all = appState.sdropData[key].options;
    const filtered = !q ? all : all.filter(item => item.toLocaleLowerCase('tr-TR').includes(q));
    renderSdropItems(key, filtered);
  }

  function renderSdropItems(key, list) {
    const container = document.getElementById('list-' + key);
    if (!list.length) {
      container.innerHTML = `<div class="sdrop-empty">Sonuç bulunamadı</div>`;
      return;
    }
    const curr = appState.sdropData[key].value;
    container.innerHTML = list.map((item, idx) => `
      <div class="sdrop-item ${item === curr ? 'selected' : ''}" data-val="${escapeHtml(item)}" onclick="selectSdropItem('${key}', this.getAttribute('data-val'))">
        ${escapeHtml(item)}
      </div>
    `).join('');
  }

  function selectSdropItem(key, val) {
    appState.sdropData[key].value = val;
    document.getElementById('text-' + key).textContent = val;
    document.getElementById('sdrop-' + key).classList.remove('open');

    if (key === 'il') {
      resetSdrop('ilce', 'Yükleniyor...', true);
      resetSdrop('okul', 'Önce ilçe seçin', true);
      if (bridge) bridge.sec_il(val);
    } else if (key === 'ilce') {
      resetSdrop('okul', 'Okullar yükleniyor...', true);
      if (bridge) bridge.sec_ilce(val);
    }
  }

  function renderSchoolList() {
    const container = document.getElementById('schoolListContainer');
    if (!appState.schools.length) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-title">Henüz takip edilen okul yok</div>
          <div class="empty-desc">Takip etmek istediğiniz liseyi ekleyerek boş kontenjanları otomatik izleyebilirsiniz.</div>
          <button class="btn btn-primary" onclick="switchTab('add')">Okul Ekle</button>
        </div>
      `;
      return;
    }

    let html = '';
    appState.schools.forEach((okul, idx) => {
      const key = `${okul.okul} / ${okul.ilce}`;
      const res = appState.results[key] || {};
      const k = res.kontenjan || {};
      const tracked = okul.siniflar || ['9', '10', '11', '12'];
      const isChecking = appState.activeChecks.includes(key);

      let hasQuota = false;
      ['9', '10', '11', '12'].forEach(g => {
        if (tracked.includes(g) && k[g]) {
          const val = typeof k[g] === 'object' ? k[g].kontenjan : k[g];
          if (val && !['0', '?', '-', ''].includes(String(val).trim())) {
            hasQuota = true;
          }
        }
      });

      const detay = k.detay || {};
      let metaBadges = `<span class="meta-pill">${escapeHtml(okul.ilce)} / ${escapeHtml(okul.il)}</span>`;
      if (detay.okul_turu) metaBadges += `<span class="meta-pill">${escapeHtml(detay.okul_turu)}</span>`;
      if (detay.yabanci_dil) metaBadges += `<span class="meta-pill">${escapeHtml(detay.yabanci_dil)}</span>`;
      if (hasQuota) metaBadges += `<span class="meta-pill green">Boş Kontenjan Var</span>`;
      if (res.son_kontrol) metaBadges += `<span style="color:var(--text-muted); font-size:11.5px;">Son kontrol: ${escapeHtml(res.son_kontrol)}</span>`;

      let gradesHtml = '';
      if (k.hata && !res.site_kapali) {
        gradesHtml = `<div class="status-banner error" style="margin-bottom:0;">${escapeHtml(k.hata)}</div>`;
      } else {
        gradesHtml = `<div class="grades-grid">`;
        ['9', '10', '11', '12'].forEach(g => {
          const isTracked = tracked.includes(g);
          const gData = k[g] || {};
          const kon = typeof gData === 'object' ? (gData.kontenjan ?? '-') : gData;
          const puan = typeof gData === 'object' ? (gData.puan || '') : '';
          const konClean = String(kon).trim();
          const avail = isTracked && !['0', '?', '-', ''].includes(konClean);

          const cls = `grade-box ${!isTracked ? 'untracked' : ''} ${avail ? 'available' : ''}`;
          const subText = puan ? `Puan: ${escapeHtml(puan)}` : (avail ? 'Boş kontenjan açık' : 'Kontenjan');
          gradesHtml += `
            <div class="${cls}" onclick="toggleSchoolGrade(${idx}, '${g}')" title="Bu sınıfın bildirim takibini aç/kapatmak için tıklayın">
              <div class="grade-head">
                <span>${g}. Sınıf</span>
                <span class="track-tag">${isTracked ? 'Takipte' : 'Kapalı'}</span>
              </div>
              <div class="grade-val">${isChecking ? '...' : escapeHtml(konClean)}</div>
              <div class="grade-sub">${subText}</div>
            </div>
          `;
        });
        gradesHtml += `</div>`;
      }

      html += `
        <div class="school-card ${hasQuota ? 'has-quota' : ''}">
          <div class="card-top">
            <div>
              <div class="school-name">${escapeHtml(okul.okul)}</div>
              <div class="school-meta">${metaBadges}</div>
            </div>
            <div class="card-actions">
              <button class="btn btn-sm" onclick="refreshSingle(${idx})" ${isChecking ? 'disabled' : ''}>
                ${isChecking ? 'Sorgulanıyor...' : 'Yenile'}
              </button>
              <button class="btn btn-sm btn-danger-ghost" onclick="deleteSchool(${idx})">
                Kaldır
              </button>
            </div>
          </div>
          ${gradesHtml}
        </div>
      `;
    });

    container.innerHTML = html;
  }

  function setAddStatus(msg, level) {
    const el = document.getElementById('addStatusBanner');
    el.className = 'status-banner ' + (level || '');
    el.textContent = msg;
  }

  function setGmOptions(jsonStr) {
    const items = JSON.parse(jsonStr);
    appState.gmOptions = items;
    const grid = document.getElementById('gmGrid');
    grid.innerHTML = items.map((item, i) => `
      <div class="gm-card ${appState.selectedGm === item.tam ? 'selected' : ''}" onclick="selectGm(${i})">
        <div class="gm-title">${escapeHtml(item.kisa)}</div>
        <div class="gm-sub">${escapeHtml(item.alt)}</div>
      </div>
    `).join('');
  }

  function selectGm(idx) {
    const item = appState.gmOptions[idx];
    if (!item) return;
    appState.selectedGm = item.tam;
    setGmOptions(JSON.stringify(appState.gmOptions));

    resetSdrop('il', 'Yükleniyor...', true);
    resetSdrop('ilce', 'Önce il seçin', true);
    resetSdrop('okul', 'Önce ilçe seçin', true);

    if (bridge) bridge.sec_gm(item.tam);
  }

  function setIlOptions(jsonStr) {
    const list = JSON.parse(jsonStr);
    populateSdrop('il', list, 'İl seçin (Aramak için tıklayın)...');
  }

  function setIlceOptions(jsonStr) {
    const list = JSON.parse(jsonStr);
    populateSdrop('ilce', list, 'İlçe seçin (Aramak için tıklayın)...');
  }

  function setOkulOptions(jsonStr) {
    const list = JSON.parse(jsonStr);
    populateSdrop('okul', list, 'Okul seçin (Aramak için tıklayın)...');
  }

  function toggleAddGrade(g) {
    const idx = appState.addGrades.indexOf(g);
    if (idx >= 0) {
      if (appState.addGrades.length <= 1) return;
      appState.addGrades.splice(idx, 1);
    } else {
      appState.addGrades.push(g);
      appState.addGrades.sort((a, b) => Number(a) - Number(b));
    }
    document.querySelectorAll('#addClassPills .class-pill').forEach(el => {
      el.classList.toggle('active', appState.addGrades.includes(el.dataset.grade));
    });
  }

  function submitAddSchool() {
    const gm = appState.selectedGm;
    const il = appState.sdropData.il.value;
    const ilce = appState.sdropData.ilce.value;
    const okul = appState.sdropData.okul.value;
    if (!gm) { setAddStatus('Lütfen önce 1. adımdan bir Okul Türü (örn. Anadolu Liseleri) seçin.', 'warn'); return; }
    if (!il) { setAddStatus('Lütfen İl seçin.', 'warn'); return; }
    if (!ilce) { setAddStatus('Lütfen İlçe seçin.', 'warn'); return; }
    if (!okul) { setAddStatus('Lütfen Okul seçin.', 'warn'); return; }
    if (bridge) {
      bridge.okul_ekle(gm, il, ilce, okul, JSON.stringify(appState.addGrades));
      switchTab('list');
    }
  }

  function reloadGm() { if (bridge) bridge.gm_yenile(); }
  function refreshAll() { if (bridge) bridge.tumunu_yenile(); }
  function refreshSingle(idx) { if (bridge) bridge.tek_okul_yenile(idx); }
  function deleteSchool(idx) { if (bridge) bridge.okul_sil(idx); }
  function toggleSchoolGrade(idx, grade) { if (bridge) bridge.sinif_toggle(idx, grade); }
  function toggleTheme() { if (bridge) bridge.tema_degistir(); }
  function selectEngine(motor) { if (bridge) bridge.motor_degistir(motor); }
  function changeInterval() {
    const v = parseInt(document.getElementById('intervalSelect').value, 10);
    if (bridge) bridge.aralik_degistir(v);
  }
  function toggleSetting(key, elId) {
    const isOn = !document.getElementById(elId).classList.contains('on');
    if (bridge) bridge.ayar_degistir(key, isOn);
  }
  function toggleStartup() { if (bridge) bridge.baslangic_toggle(); }
  function sendTestNotification() { if (bridge) bridge.test_bildirimi(); }

  function toggleLogs() { document.getElementById('logDrawer').classList.toggle('open'); }
  function appendLog(timeStr, msg, level) {
    const body = document.getElementById('logBody');
    const div = document.createElement('div');
    div.className = 'log-line';
    div.innerHTML = `<span class="log-time">[${escapeHtml(timeStr)}]</span><span class="log-${level}">${escapeHtml(msg)}</span>`;
    body.appendChild(div);
    body.scrollTop = body.scrollHeight;
    document.getElementById('bottomStatusText').textContent = msg;
  }
  function clearLogs() { document.getElementById('logBody').innerHTML = ''; }
  function exportLogs() {
    const text = document.getElementById('logBody').innerText;
    if (bridge) bridge.gunluk_kaydet(text);
  }
</script>
</body>
</html>
"""
