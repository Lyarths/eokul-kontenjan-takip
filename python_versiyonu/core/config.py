# -*- coding: utf-8 -*-
"""
Uygulama sabitleri, dosya yolları ve loglama yapılandırması.
Kullanıcı verileri %APPDATA%\\E-Okul Checker altında tutulur (eski sürümle %100 uyumludur).
"""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path

APP_NAME = "e-Okul Kontenjan Takip"
APP_VERSION = "2.1.0"

APPDATA_DIR = Path(os.environ.get("APPDATA", os.path.expanduser("~"))) / "E-Okul Checker"
LOCALAPPDATA_DIR = Path(os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))) / "E-Okul Checker"

try:
    APPDATA_DIR.mkdir(parents=True, exist_ok=True)
    LOCALAPPDATA_DIR.mkdir(parents=True, exist_ok=True)
except Exception:
    pass

# Playwright / Chromium yedek motoru için tarayıcı klasörü
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(LOCALAPPDATA_DIR / "chromium"))

BASE_DIR = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_FILE = APPDATA_DIR / "eokul_data.json"
AYARLAR_FILE = APPDATA_DIR / "ayarlar.json"
LOG_FILE = APPDATA_DIR / "uygulama.log"
CRASH_LOG_FILE = APPDATA_DIR / "hata_gunlugu.txt"

EOKUL_URLS = [
    "https://e-okul.meb.gov.tr/OrtaOgretim/OKL/OOK06006.aspx",
    "https://e-okul.meb.gov.tr/OrtaOgretim/OKL/OOK06011.aspx",
]

TUM_SINIFLAR = ["9", "10", "11", "12"]

KONTROL_ARALIKLARI = [
    (300, "5 Dakika"),
    (900, "15 Dakika"),
    (1800, "30 Dakika"),
    (3600, "1 Saat (Varsayılan)"),
    (7200, "2 Saat"),
]

VARSAYILAN_AYARLAR = {
    "tema": "acik",
    "sorgu_motoru": "http",      # "http" (Düz İstek / cURL - Varsayılan) veya "chromium" (Tarayıcı)
    "kontrol_araligi": 3600,
    "bildirim_windows": True,
    "bildirim_popup": False,
    "bildirim_flash": False,
    "eula_onaylandi": False,
}


def gm_kisa_baslik(tam_metin: str) -> dict:
    """
    MEB'in uzun ve birbirine benzeyen Genel Müdürlük isimlerini
    kullanıcının ilk bakışta ayırt edebileceği net başlık + alt başlığa dönüştürür.
    """
    ust = tam_metin.upper()
    if "ANADOLU LİSELERİ" in ust or "ANADOLU LISELERI" in ust:
        return {
            "kisa": "Anadolu Liseleri",
            "alt": "Ortaöğretim Genel Müdürlüğü",
            "tam": tam_metin,
        }
    if "FEN VE SOSYAL" in ust:
        return {
            "kisa": "Fen ve Sosyal Bilimler Liseleri",
            "alt": "Ortaöğretim Genel Müdürlüğü",
            "tam": tam_metin,
        }
    if "MESLEKİ" in ust or "MESLEKI" in ust:
        return {
            "kisa": "Mesleki ve Teknik Anadolu Liseleri",
            "alt": "Mesleki ve Teknik Eğitim GM",
            "tam": tam_metin,
        }
    if "İMAM HATİP" in ust or "IMAM HATIP" in ust or "DİN ÖĞRETİMİ" in ust:
        return {
            "kisa": "Anadolu İmam Hatip Liseleri",
            "alt": "Din Öğretimi Genel Müdürlüğü",
            "tam": tam_metin,
        }
    if "ÖZEL EĞİTİM" in ust or "OZEL EGITIM" in ust or "REHBERLİK" in ust:
        return {
            "kisa": "Özel Eğitim ve Rehberlik Okulları",
            "alt": "Özel Eğitim ve Rehberlik Hizmetleri GM",
            "tam": tam_metin,
        }
    if "GÜZEL SANATLAR" in ust or "SPOR" in ust:
        return {
            "kisa": "Güzel Sanatlar ve Spor Liseleri",
            "alt": "Ortaöğretim Genel Müdürlüğü",
            "tam": tam_metin,
        }
    return {
        "kisa": tam_metin.replace("Okul Listesi", "").strip(),
        "alt": "MEB e-Okul",
        "tam": tam_metin,
    }


def resource_path(rel_path: str) -> str:
    """PyInstaller (--onefile) veya doğrudan .py çalışırken doğru kaynak yolunu döndürür."""
    base = getattr(sys, "_MEIPASS", str(BASE_DIR))
    return os.path.join(base, rel_path)


LOGO_PNG = resource_path(os.path.join("assets", "logo.png"))
LOGO_ICO = resource_path(os.path.join("assets", "logo.ico"))



def _logger_kur() -> logging.Logger:
    lg = logging.getLogger("eOkul")
    if lg.handlers:
        return lg
    lg.setLevel(logging.DEBUG)
    try:
        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
        lg.addHandler(fh)
    except Exception:
        pass
    return lg


logger = _logger_kur()


def crash_log_yaz(hata_metni: str) -> str:
    """Beklenmeyen çökmeleri dosyaya yazar ve dosya yolunu döndürür."""
    try:
        with open(CRASH_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]\n")
            f.write(hata_metni)
            f.write("\n")
        return str(CRASH_LOG_FILE)
    except Exception:
        return ""
