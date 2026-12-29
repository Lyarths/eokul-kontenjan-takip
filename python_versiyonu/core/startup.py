# -*- coding: utf-8 -*-
"""
Windows başlangıçta otomatik çalıştırma (shell:startup kısayol yönetimi).
"""

import os
import subprocess
import sys
from pathlib import Path

from core.config import LOGO_ICO, logger

try:
    import winreg
    WINREG_OK = os.name == "nt"
except Exception:
    WINREG_OK = False

STARTUP_FOLDER = (
    Path(os.environ.get("APPDATA", os.path.expanduser("~")))
    / "Microsoft"
    / "Windows"
    / "Start Menu"
    / "Programs"
    / "Startup"
)
STARTUP_LNK_ADI = "eOkulKontenjanTakip.lnk"

_ESKI_STARTUP_VBS_ADI = "eOkulKontenjanTakip.vbs"
_ESKI_STARTUP_REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
_ESKI_STARTUP_APPROVED_PATH = (
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApprovedRun"
)
_ESKI_STARTUP_NAME = "eOkulKontenjanTakip"


def _startup_dosya_yolu() -> Path:
    return STARTUP_FOLDER / STARTUP_LNK_ADI


def _eski_izleri_temizle() -> None:
    try:
        eski_vbs = STARTUP_FOLDER / _ESKI_STARTUP_VBS_ADI
        if eski_vbs.exists():
            eski_vbs.unlink()
    except Exception:
        pass
    if WINREG_OK:
        for reg_path in (_ESKI_STARTUP_REG_PATH, _ESKI_STARTUP_APPROVED_PATH):
            try:
                with winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE
                ) as key:
                    winreg.DeleteValue(key, _ESKI_STARTUP_NAME)
            except Exception:
                pass


def _lnk_alan_kacisla(deger: str) -> str:
    return str(deger).replace('"', '""')


def _lnk_olustur(
    lnk_yolu: Path, hedef: str, argumanlar: str, calisma_dizini: str, ikon: str
) -> bool:
    gecici = STARTUP_FOLDER / "_lnk_olustur_gecici.vbs"
    try:
        icerik = (
            'Set oWS = WScript.CreateObject("WScript.Shell")\n'
            f'Set oLink = oWS.CreateShortcut("{_lnk_alan_kacisla(str(lnk_yolu))}")\n'
            f'oLink.TargetPath = "{_lnk_alan_kacisla(hedef)}"\n'
            f'oLink.Arguments = "{_lnk_alan_kacisla(argumanlar)}"\n'
            f'oLink.WorkingDirectory = "{_lnk_alan_kacisla(calisma_dizini)}"\n'
            f'oLink.IconLocation = "{_lnk_alan_kacisla(ikon)}"\n'
            'oLink.Description = "e-Okul Kontenjan Takip - Bilgisayar acilisinda baslat"\n'
            "oLink.Save\n"
        )
        with open(gecici, "w", encoding="utf-8") as f:
            f.write(icerik)
        cf = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        sonuc = subprocess.run(
            ["cscript", "//nologo", str(gecici)],
            capture_output=True,
            text=True,
            timeout=15,
            creationflags=cf,
        )
        basarili = (sonuc.returncode == 0) and lnk_yolu.exists()
        if not basarili:
            logger.warning(
                f"_lnk_olustur başarısız: rc={sonuc.returncode}, stderr={sonuc.stderr!r}"
            )
        return basarili
    except Exception as e:
        logger.warning(f"_lnk_olustur hatası: {e}")
        return False
    finally:
        try:
            if gecici.exists():
                gecici.unlink()
        except Exception:
            pass


def baslangicta_kayitli_mi() -> bool:
    if os.name != "nt":
        return False
    return _startup_dosya_yolu().exists()


def baslangica_ekle(ana_betik_yolu: str) -> bool:
    if os.name != "nt":
        return False
    try:
        STARTUP_FOLDER.mkdir(parents=True, exist_ok=True)
        if getattr(sys, "frozen", False):
            hedef = sys.executable
            argumanlar = "--minimized"
            calisma_dizini = os.path.dirname(sys.executable)
            ikon = f"{hedef},0"
        else:
            pyw = sys.executable.replace("python.exe", "pythonw.exe")
            if not os.path.exists(pyw):
                pyw = sys.executable
            script = os.path.abspath(ana_betik_yolu)
            hedef = pyw
            argumanlar = f'"{script}" --minimized'
            calisma_dizini = os.path.dirname(script)
            ikon = LOGO_ICO if os.path.exists(LOGO_ICO) else f"{pyw},0"

        basarili = _lnk_olustur(
            _startup_dosya_yolu(), hedef, argumanlar, calisma_dizini, ikon
        )
        if basarili:
            _eski_izleri_temizle()
        return basarili
    except Exception as e:
        logger.warning(f"Başlangıç kısayolu oluşturulamadı: {e}")
        return False


def baslangictan_kaldir() -> bool:
    if os.name != "nt":
        return False
    try:
        p = _startup_dosya_yolu()
        if p.exists():
            p.unlink()
        _eski_izleri_temizle()
        return True
    except Exception as e:
        logger.warning(f"Başlangıç kısayolu silinemedi: {e}")
        return False
