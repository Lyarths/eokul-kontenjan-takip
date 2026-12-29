# -*- coding: utf-8 -*-
"""
Yedek Sorgu Motoru: Chromium (Playwright) Tabanlı e-Okul Sorgulayıcı.
Kullanıcı Ayarlar'dan "Chromium (Tarayıcı)" seçeneğini işaretlediğinde devreye girer.
Varsayılan motor her zaman Düz HTTP (cURL) motorudur.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.config import EOKUL_URLS, TUM_SINIFLAR, logger
from core.eokul_client import (
    SITE_KAPALI_ANAHTAR_KELIMELER,
    TC_KIMLIK_ANAHTAR_KELIMELER,
    norm,
    tablodan_kontenjan_ayristir,
    temizle_buyuk,
)

try:
    from playwright.sync_api import TimeoutError as PWTimeout
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_OK = True
except Exception:
    PLAYWRIGHT_OK = False
    PWTimeout = Exception


def _varsayilan_chromium_klasoru() -> Path:
    local_app = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return Path(local_app) / "E-Okul Checker" / "chromium"


def chromium_exe_bul() -> Optional[Path]:
    try:
        ortam_yolu = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "").strip()
        yol = Path(ortam_yolu) if ortam_yolu else _varsayilan_chromium_klasoru()
        if not yol.exists():
            return None
        for exe_adi in ("chrome-headless-shell.exe", "chrome.exe", "headless_shell.exe"):
            bulunanlar = list(yol.rglob(exe_adi))
            if bulunanlar:
                return bulunanlar[0]
        return None
    except Exception:
        return None


def chromium_kurulu_mu() -> bool:
    if not PLAYWRIGHT_OK:
        return False
    return chromium_exe_bul() is not None


def _dropdown_sec_pw(page: Any, select_id: str, aranan: str, timeout: int = 12000) -> bool:
    opts = page.eval_on_selector_all(
        f"#{select_id} option",
        "els => els.map(e => ({value: e.value, text: e.textContent}))",
    )
    hedef = norm(aranan)
    eslesme = next(
        (
            o
            for o in opts
            if o["value"]
            and o["value"] != "-1"
            and (hedef == norm(o["text"]) or hedef in norm(o["text"]))
        ),
        None,
    )
    if not eslesme:
        return False
    try:
        with page.expect_navigation(wait_until="networkidle", timeout=timeout):
            page.evaluate(
                "({id,val})=>{const e=document.getElementById(id);e.value=val;e.dispatchEvent(new Event('change',{bubbles:true}))}",
                {"id": select_id, "val": eslesme["value"]},
            )
    except Exception:
        page.wait_for_timeout(1500)
    return True


def _dropdown_listele_pw(page: Any, select_id: str) -> List[Dict[str, str]]:
    try:
        opts = page.eval_on_selector_all(
            f"#{select_id} option",
            "els => els.map(e => ({value: e.value, text: e.textContent.trim()}))",
        )
        return [
            o
            for o in opts
            if o["value"]
            and o["value"] != "-1"
            and o["text"]
            and not o["text"].startswith("Seçiniz")
        ]
    except Exception:
        return []


def _calisan_sayfaya_git_pw(pg: Any, timeout: int = 25000) -> str:
    for url in EOKUL_URLS:
        try:
            pg.goto(url, wait_until="networkidle", timeout=timeout)
            govde = temizle_buyuk(pg.inner_text("body") or "")
            if not any(k in govde for k in TC_KIMLIK_ANAHTAR_KELIMELER):
                return url
        except Exception:
            continue
    return pg.url


def kontenjan_cek_chromium(okul_bilgi: Dict[str, Any]) -> Dict[str, Any]:
    """Playwright Chromium ile tek okulun kontenjanını çeker."""
    if not PLAYWRIGHT_OK:
        return {"hata": "Playwright kütüphanesi kurulu değil. Lütfen Düz İstek (HTTP) modunu kullanın."}
    exe_yolu = chromium_exe_bul()
    if not exe_yolu:
        return {"hata": "Chromium tarayıcı dosyaları bulunamadı. Ayarlar > Chromium Tarayıcı bölümünden indirebilirsiniz."}

    try:
        with sync_playwright() as p:
            br = p.chromium.launch(headless=True, executable_path=str(exe_yolu))
            pg = br.new_page()
            _calisan_sayfaya_git_pw(pg)

            if not pg.query_selector("#ddlTercihTuru"):
                govde = re.sub(r"\s+", " ", pg.inner_text("body") or "").strip()
                buyuk = temizle_buyuk(govde)
                if any(k in buyuk for k in SITE_KAPALI_ANAHTAR_KELIMELER):
                    br.close()
                    return {"hata": govde[:400], "site_kapali": True}

            _dropdown_sec_pw(pg, "ddlTercihTuru", okul_bilgi["gm"])
            _dropdown_sec_pw(pg, "ddlIl", okul_bilgi["il"])
            _dropdown_sec_pw(pg, "ddlIlce", okul_bilgi["ilce"])
            _dropdown_sec_pw(pg, "ddlOkul", okul_bilgi["okul"])

            try:
                with pg.expect_navigation(wait_until="networkidle", timeout=10000):
                    pg.click("#btnGiris")
            except Exception:
                pg.wait_for_timeout(1500)

            pg.wait_for_selector("#dgListe", timeout=8000)
            satirlar_el = pg.locator("#dgListe tr").all()
            tablo: List[List[str]] = []
            for tr in satirlar_el:
                hucreler = [
                    re.sub(r"\s+", " ", h).strip()
                    for h in tr.locator("td,th").all_inner_texts()
                ]
                if hucreler:
                    tablo.append(hucreler)
            br.close()
            return tablodan_kontenjan_ayristir(tablo)
    except Exception as e:
        logger.error(f"kontenjan_cek_chromium hatası: {e}")
        return {"hata": str(e)}


def dropdown_cek_chromium(
    gm: Optional[str] = None,
    il: Optional[str] = None,
    ilce: Optional[str] = None,
) -> Dict[str, Any]:
    sonuc: Dict[str, Any] = {"gm": [], "il": [], "ilce": [], "okul": []}
    if not PLAYWRIGHT_OK or not chromium_kurulu_mu():
        sonuc["hata"] = "Chromium kurulu değil."
        return sonuc
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(headless=True)
            pg = br.new_page()
            _calisan_sayfaya_git_pw(pg)
            sonuc["gm"] = _dropdown_listele_pw(pg, "ddlTercihTuru")
            if gm:
                _dropdown_sec_pw(pg, "ddlTercihTuru", gm)
                sonuc["il"] = _dropdown_listele_pw(pg, "ddlIl")
            if gm and il:
                _dropdown_sec_pw(pg, "ddlIl", il)
                sonuc["ilce"] = _dropdown_listele_pw(pg, "ddlIlce")
            if gm and il and ilce:
                _dropdown_sec_pw(pg, "ddlIlce", ilce)
                sonuc["okul"] = _dropdown_listele_pw(pg, "ddlOkul")
            br.close()
    except Exception as e:
        sonuc["hata"] = str(e)
    return sonuc
