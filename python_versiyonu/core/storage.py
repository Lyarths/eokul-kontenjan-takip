# -*- coding: utf-8 -*-
"""
Kullanıcı verileri (okullar, son sonuçlar) ve uygulama ayarları için
atomik okuma/yazma işlemleri.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from core.config import (
    AYARLAR_FILE,
    DATA_FILE,
    TUM_SINIFLAR,
    VARSAYILAN_AYARLAR,
    logger,
)


def veri_yukle() -> Dict[str, Any]:
    """
    eokul_data.json dosyasını okur. Bozuksa yedeğini alıp varsayılan yapıyı döndürür.
    """
    varsayilan: Dict[str, Any] = {"okullar": [], "sonuclar": {}}

    if not DATA_FILE.exists():
        return varsayilan

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            icerik = f.read()

        if not icerik.strip():
            raise json.JSONDecodeError("Dosya boş", icerik, 0)

        veri = json.loads(icerik)
        if not isinstance(veri, dict):
            raise ValueError("Beklenmeyen veri formatı")

        veri.setdefault("okullar", [])
        veri.setdefault("sonuclar", {})
        return veri

    except (json.JSONDecodeError, ValueError, OSError) as e:
        logger.warning(f"Veri dosyası okunamadı, yedekleniyor: {e}")
        try:
            yedek = DATA_FILE.with_name(
                f"{DATA_FILE.name}.bozuk.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )
            if DATA_FILE.exists():
                DATA_FILE.replace(yedek)
        except Exception:
            pass
        return varsayilan


def veri_kaydet(d: Dict[str, Any]) -> None:
    """Atomik olarak eokul_data.json dosyasını kaydeder."""
    try:
        gecici = DATA_FILE.with_name(f"{DATA_FILE.name}.tmp")
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        gecici.replace(DATA_FILE)
    except Exception as e:
        logger.error(f"Veri kaydedilemedi: {e}")


def ayarlar_yukle() -> Dict[str, Any]:
    """Ayarları okur ve eksik anahtarları varsayılanlarla tamamlar."""
    sonuc = dict(VARSAYILAN_AYARLAR)
    if AYARLAR_FILE.exists():
        try:
            with open(AYARLAR_FILE, "r", encoding="utf-8") as f:
                okunan = json.load(f)
            if isinstance(okunan, dict):
                sonuc.update(okunan)
        except Exception as e:
            logger.warning(f"Ayarlar okunamadı: {e}")
    return sonuc


def ayarlar_kaydet(d: Dict[str, Any]) -> None:
    """Atomik olarak ayarlar.json dosyasını kaydeder."""
    try:
        gecici = AYARLAR_FILE.with_name(f"{AYARLAR_FILE.name}.tmp")
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        gecici.replace(AYARLAR_FILE)
    except Exception as e:
        logger.error(f"Ayarlar kaydedilemedi: {e}")


def herhangi_bildirim_acik_mi(a: Optional[Dict[str, Any]] = None) -> bool:
    a = a or ayarlar_yukle()
    return any(
        a.get(k, VARSAYILAN_AYARLAR[k])
        for k in ("bildirim_windows", "bildirim_popup", "bildirim_flash")
    )


def okul_anahtari(okul: Dict[str, Any]) -> str:
    """Sonuçlar sözlüğünde kullanılan benzersiz okul anahtarı."""
    return f"{okul['okul']} / {okul['ilce']}"


def bos_kontenjan_var_mi(
    kontenjan_dict: Any, secili_siniflar: Optional[List[str]] = None
) -> bool:
    """Seçili sınıflardan herhangi birinde 0'dan farklı geçerli bir boş kontenjan var mı?"""
    if not isinstance(kontenjan_dict, dict) or "hata" in kontenjan_dict:
        return False
    siniflar = secili_siniflar or TUM_SINIFLAR
    for s in siniflar:
        v = kontenjan_dict.get(s)
        if v is None:
            continue
        k_val = str(v.get("kontenjan", "") if isinstance(v, dict) else v).strip()
        if k_val not in ("0", "?", "", "-"):
            return True
    return False


def degisen_siniflari_bul(
    eski_k: Any, yeni_k: Any, secili_siniflar: Optional[List[str]]
) -> Optional[Dict[str, Any]]:
    """
    Sadece kullanıcının o okul için seçtiği sınıflara bakıp kontenjan değeri
    değişenleri döndürür. Değişiklik yoksa None döner.
    """
    if not isinstance(eski_k, dict) or not isinstance(yeni_k, dict):
        return None
    if "hata" in eski_k or "hata" in yeni_k:
        return None

    siniflar = secili_siniflar or TUM_SINIFLAR
    degisen: Dict[str, Any] = {}
    for s in siniflar:
        if s not in eski_k or s not in yeni_k:
            continue
        eski_deger = eski_k[s]
        yeni_deger = yeni_k[s]
        eski_kon = eski_deger.get("kontenjan") if isinstance(eski_deger, dict) else eski_deger
        yeni_kon = yeni_deger.get("kontenjan") if isinstance(yeni_deger, dict) else yeni_deger
        if str(eski_kon).strip() != str(yeni_kon).strip():
            degisen[s] = yeni_deger
    return degisen or None
