# -*- coding: utf-8 -*-
"""
Ana Uygulama Penceresi:
Windows 11 DWM Mica + Akıcı Web Arayüzü (QWebEngineView & QWebChannel Köprüsü)
Hem Düz HTTP İsteği (cURL mantığı - Varsayılan) hem de Chromium motorunu destekler.
"""

import base64
import ctypes
import json
import os
import subprocess
import threading
from datetime import datetime
from typing import Any, Dict, List, Optional

from PyQt6.QtCore import QFile, QIODevice, QObject, Qt, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QAction, QColor, QIcon
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMenu,
    QMessageBox,
    QSystemTrayIcon,
)

from core.chromium_client import dropdown_cek_chromium, kontenjan_cek_chromium
from core.config import (
    APPDATA_DIR,
    APP_NAME,
    LOGO_ICO,
    LOGO_PNG,
    TUM_SINIFLAR,
    gm_kisa_baslik,
    logger,
)
from core.eokul_client import DropdownOturumu, kontenjan_cek
from core.startup import baslangica_ekle, baslangictan_kaldir, baslangicta_kayitli_mi
from core.storage import (
    ayarlar_kaydet,
    ayarlar_yukle,
    degisen_siniflari_bul,
    herhangi_bildirim_acik_mi,
    okul_anahtari,
    veri_kaydet,
    veri_yukle,
)
from ui.dialogs import EulaDialog, FlashAlertDialog, PopupAlertDialog
from ui.theme import qss_olustur
from ui.web_template import HTML_TEMPLATE

try:
    from plyer import notification as plyer_notification
    PLYER_OK = True
except Exception:
    PLYER_OK = False


def win11_mica_uygula(hwnd: int, koyu_tema: bool = True) -> None:
    """Windows 11 DWM API ile pencere başlığına koyu/açık mod ve Mica efekti uygular."""
    if os.name != "nt":
        return
    try:
        dwm = ctypes.windll.dwmapi
        # DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        dark_val = ctypes.c_int(1 if koyu_tema else 0)
        dwm.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(dark_val), ctypes.sizeof(dark_val)
        )
        # DWMWA_SYSTEMBACKDROP_TYPE = 38 (2 = Mica, 4 = Mica Alt)
        mica_val = ctypes.c_int(2)
        dwm.DwmSetWindowAttribute(
            hwnd, 38, ctypes.byref(mica_val), ctypes.sizeof(mica_val)
        )
    except Exception:
        pass


class WebBridge(QObject):
    """HTML/JS arayüzü ile Python arka ucu arasındaki QWebChannel köprüsü."""

    def __init__(self, win: "MainWindow") -> None:
        super().__init__(win)
        self.win = win

    @pyqtSlot()
    def js_ready(self) -> None:
        self.win._on_js_ready()

    @pyqtSlot()
    def gm_yenile(self) -> None:
        self.win._gm_yukle_baslat()

    @pyqtSlot(str)
    def sec_gm(self, gm: str) -> None:
        self.win._il_yukle_baslat(gm)

    @pyqtSlot(str)
    def sec_il(self, il: str) -> None:
        self.win._ilce_yukle_baslat(il)

    @pyqtSlot(str)
    def sec_ilce(self, ilce: str) -> None:
        self.win._okul_yukle_baslat(ilce)

    @pyqtSlot(str, str, str, str, str)
    def okul_ekle(
        self, gm: str, il: str, ilce: str, okul: str, siniflar_json: str
    ) -> None:
        try:
            siniflar = json.loads(siniflar_json)
        except Exception:
            siniflar = list(TUM_SINIFLAR)
        self.win._okul_ekle(gm, il, ilce, okul, siniflar)

    @pyqtSlot()
    def tumunu_yenile(self) -> None:
        self.win._tumunu_yenile_baslat()

    @pyqtSlot(int)
    def tek_okul_yenile(self, idx: int) -> None:
        self.win._tek_okul_yenile_idx(idx)

    @pyqtSlot(int)
    def okul_sil(self, idx: int) -> None:
        self.win._okul_sil_idx(idx)

    @pyqtSlot(int, str)
    def sinif_toggle(self, idx: int, sinif: str) -> None:
        self.win._sinif_toggle_idx(idx, sinif)

    @pyqtSlot()
    def tema_degistir(self) -> None:
        self.win._tema_degistir()

    @pyqtSlot(str)
    def motor_degistir(self, motor: str) -> None:
        self.win._motor_degistir(motor)

    @pyqtSlot(int)
    def aralik_degistir(self, saniye: int) -> None:
        self.win._aralik_degistir(saniye)

    @pyqtSlot(str, bool)
    def ayar_degistir(self, anahtar: str, deger: bool) -> None:
        self.win._ayar_degistir(anahtar, deger)

    @pyqtSlot()
    def baslangic_toggle(self) -> None:
        self.win._baslangic_toggle()

    @pyqtSlot()
    def test_bildirimi(self) -> None:
        self.win._test_bildirimi_gonder()

    @pyqtSlot(str)
    def gunluk_kaydet(self, metin: str) -> None:
        self.win._gunluk_disa_aktar(metin)


class MainWindow(QMainWindow):
    sig_log = pyqtSignal(str, str)
    sig_add_status = pyqtSignal(str, str)
    sig_gm_yuklendi = pyqtSignal(dict)
    sig_il_yuklendi = pyqtSignal(dict)
    sig_ilce_yuklendi = pyqtSignal(dict)
    sig_okul_yuklendi = pyqtSignal(dict)
    sig_state_degisti = pyqtSignal()
    sig_kontrol_bitti = pyqtSignal(str, dict, object)
    sig_tum_kontrol_bitti = pyqtSignal()

    def __init__(self, ana_betik_yolu: str, baslangicta_gizli: bool = False) -> None:
        super().__init__()
        self._ana_betik_yolu = ana_betik_yolu
        self._baslangicta_gizli = baslangicta_gizli
        self._js_hazir = False

        self.veri = veri_yukle()
        self.ayarlar = ayarlar_yukle()
        self.tema = self.ayarlar.get("tema", "acik")
        self.kontrol_araligi = int(self.ayarlar.get("kontrol_araligi", 3600))
        self.geri_sayim = self.kontrol_araligi

        self._yenileniyor = False
        self._aktif_kontroller: set[str] = set()
        self._tepsi_bilgisi_gosterildi = False
        self._acik_uyari_pencereleri: List[Any] = []

        self._secili_gm = ""
        self._secili_il = ""
        self._secili_ilce = ""
        self._dropdown_oturumu = DropdownOturumu()

        # Sinyaller
        self.sig_log.connect(self._on_log)
        self.sig_add_status.connect(self._on_add_status)
        self.sig_gm_yuklendi.connect(self._on_gm_yuklendi)
        self.sig_il_yuklendi.connect(self._on_il_yuklendi)
        self.sig_ilce_yuklendi.connect(self._on_ilce_yuklendi)
        self.sig_okul_yuklendi.connect(self._on_okul_yuklendi)
        self.sig_state_degisti.connect(self._state_gonder)
        self.sig_kontrol_bitti.connect(self._on_kontrol_bitti)
        self.sig_tum_kontrol_bitti.connect(self._on_tum_kontrol_bitti)

        self._pencere_yapilandir()

        # İlk açılış EULA kontrolü
        if not self.ayarlar.get("eula_onaylandi", False):
            dlg = EulaDialog(self)
            dlg.setStyleSheet(qss_olustur(self.tema))
            if dlg.exec() != EulaDialog.DialogCode.Accepted:
                os._exit(0)
            self.ayarlar["eula_onaylandi"] = True
            ayarlar_kaydet(self.ayarlar)

        self._web_arayuz_kur()
        self._tepsi_olustur()

        # Geri sayım sayacı
        self._sayac_timer = QTimer(self)
        self._sayac_timer.timeout.connect(self._saniye_tik)
        self._sayac_timer.start(1000)

    def _uygulama_ikonu(self) -> QIcon:
        if os.path.exists(LOGO_ICO):
            return QIcon(LOGO_ICO)
        if os.path.exists(LOGO_PNG):
            return QIcon(LOGO_PNG)
        return self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon)

    def _pencere_yapilandir(self) -> None:
        self.setWindowTitle(APP_NAME)
        self.resize(980, 680)
        self.setMinimumSize(820, 560)
        self.setWindowIcon(self._uygulama_ikonu())
        win11_mica_uygula(int(self.winId()), self.tema == "koyu")

    def _web_arayuz_kur(self) -> None:
        self.webview = QWebEngineView(self)
        self.webview.page().setBackgroundColor(
            QColor("#0f141c" if self.tema == "koyu" else "#f1f5f9")
        )
        self.webview.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)

        self.channel = QWebChannel(self.webview.page())
        self.bridge = WebBridge(self)
        self.channel.registerObject("bridge", self.bridge)
        self.webview.page().setWebChannel(self.channel)

        qwc_js = ""
        qf = QFile(":/qtwebchannel/qwebchannel.js")
        if qf.open(QIODevice.OpenModeFlag.ReadOnly):
            qwc_js = bytes(qf.readAll()).decode("utf-8", errors="replace")
            qf.close()

        html_icerik = HTML_TEMPLATE.replace("/*__QWEBCHANNEL_JS__*/", qwc_js)
        self.webview.setHtml(html_icerik)
        self.setCentralWidget(self.webview)

    def _js_cagir(self, kod: str) -> None:
        if self._js_hazir and hasattr(self, "webview"):
            self.webview.page().runJavaScript(kod)

    def _on_js_ready(self) -> None:
        self._js_hazir = True
        if os.path.exists(LOGO_PNG):
            try:
                with open(LOGO_PNG, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                self._js_cagir(f"setLogoBase64({json.dumps(b64)});")
            except Exception:
                pass

        self._state_gonder()
        self._geri_sayim_gonder()
        motor_adi = (
            "Chromium Tarayıcı"
            if self.ayarlar.get("sorgu_motoru") == "chromium"
            else "Düz İstek (HTTP / cURL)"
        )
        self.konsol_yaz(f"Uygulama hazır ({motor_adi} aktif).", "basari")
        self._gm_yukle_baslat()

    def _state_gonder(self) -> None:
        paket = {
            "okullar": self.veri.get("okullar", []),
            "sonuclar": self.veri.get("sonuclar", {}),
            "aktif_kontroller": list(self._aktif_kontroller),
            "ayarlar": self.ayarlar,
            "baslangic_aktif": baslangicta_kayitli_mi(),
            "yenileniyor": self._yenileniyor,
        }
        js_arg = json.dumps(paket, ensure_ascii=False)
        self._js_cagir(f"updateState({json.dumps(js_arg)});")

    def konsol_yaz(self, mesaj: str, tur: str = "bilgi") -> None:
        logger.debug(f"KONSOL [{tur}]: {mesaj}")
        self.sig_log.emit(mesaj, tur)

    def _on_log(self, mesaj: str, tur: str) -> None:
        zaman = datetime.now().strftime("%H:%M:%S")
        self._js_cagir(
            f"appendLog({json.dumps(zaman)}, {json.dumps(mesaj)}, {json.dumps(tur)});"
        )

    def _on_add_status(self, mesaj: str, seviye: str) -> None:
        self._js_cagir(
            f"setAddStatus({json.dumps(mesaj)}, {json.dumps(seviye)});"
        )

    # ── SİSTEM TEPSİSİ (TRAY) ─────────────────────
    def _tepsi_olustur(self) -> None:
        self.tray: Optional[QSystemTrayIcon] = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self.tray = QSystemTrayIcon(self._uygulama_ikonu(), self)
        self.tray.setToolTip(APP_NAME)

        menu = QMenu()
        ac_act = QAction("Aç / Gizle", self)
        ac_act.triggered.connect(self._tepsi_ac_gizle)
        menu.addAction(ac_act)

        yenile_act = QAction("Şimdi Yenile", self)
        yenile_act.triggered.connect(self._tumunu_yenile_baslat)
        menu.addAction(yenile_act)

        menu.addSeparator()

        self.tray_baslangic_act = QAction("Bilgisayar Açılışında Başlat", self)
        self.tray_baslangic_act.setCheckable(True)
        self.tray_baslangic_act.setChecked(baslangicta_kayitli_mi())
        self.tray_baslangic_act.triggered.connect(self._tepsi_baslangic_secildi)
        menu.addAction(self.tray_baslangic_act)

        menu.addSeparator()

        cikis_act = QAction("Çıkış", self)
        cikis_act.triggered.connect(self._tamamen_cikis)
        menu.addAction(cikis_act)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._tepsi_tiklandi)
        self.tray.show()

    def _tepsi_tiklandi(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self._tepsi_ac_gizle()

    def _tepsi_ac_gizle(self) -> None:
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self.showNormal()
            self.activateWindow()
            self.raise_()

    def _tepsi_baslangic_secildi(self, checked: bool) -> None:
        if checked:
            baslangica_ekle(self._ana_betik_yolu)
        else:
            baslangictan_kaldir()
        self.tray_baslangic_act.setChecked(baslangicta_kayitli_mi())
        self._state_gonder()

    def closeEvent(self, event: Any) -> None:
        if self.tray and self.tray.isVisible():
            event.ignore()
            self.hide()
            if not self._tepsi_bilgisi_gosterildi:
                self._tepsi_bilgisi_gosterildi = True
                self.tray.showMessage(
                    APP_NAME,
                    "Uygulama arka planda (sistem tepsisinde) çalışmaya devam ediyor.",
                    QSystemTrayIcon.MessageIcon.Information,
                    3500,
                )
        else:
            self._tamamen_cikis()

    def _tamamen_cikis(self) -> None:
        if self.tray:
            self.tray.hide()
        QApplication.quit()
        os._exit(0)

    # ── OKUL EKLEME DROPDOWN AKIŞI ────────────────
    def _aktif_motor(self) -> str:
        return self.ayarlar.get("sorgu_motoru", "http")

    def _gm_yukle_baslat(self) -> None:
        self._secili_gm = ""
        self._secili_il = ""
        self._secili_ilce = ""
        self.sig_add_status.emit("Okul türleri (Genel Müdürlük) yükleniyor...", "")

        def calis() -> None:
            if self._aktif_motor() == "chromium":
                sonuc = dropdown_cek_chromium()
            else:
                sonuc = self._dropdown_oturumu.gm_yukle()
            self.sig_gm_yuklendi.emit(sonuc)

        threading.Thread(target=calis, daemon=True).start()

    def _on_gm_yuklendi(self, sonuc: Dict[str, Any]) -> None:
        opts = [o["text"] for o in sonuc.get("gm", [])]
        if sonuc.get("site_kapali"):
            self.sig_add_status.emit(
                f"e-Okul şu anda kapalı: {sonuc.get('hata', '')[:120]}", "warn"
            )
            return
        if sonuc.get("hata") or not opts:
            hata = sonuc.get("hata", "Okul türleri alınamadı.")
            self.sig_add_status.emit(f"Hata: {hata[:120]}", "error")
            return

        kartlar = [gm_kisa_baslik(tam) for tam in opts]
        self._js_cagir(f"setGmOptions({json.dumps(json.dumps(kartlar, ensure_ascii=False))});")
        self.sig_add_status.emit(
            "1. adımdan aradığınız lise türünü (örn. Anadolu Liseleri) seçin.", ""
        )

    def _il_yukle_baslat(self, gm: str) -> None:
        self._secili_gm = gm
        self._secili_il = ""
        self._secili_ilce = ""
        kisa = gm_kisa_baslik(gm)["kisa"]
        self.sig_add_status.emit(f"{kisa} için iller yükleniyor...", "")

        def calis() -> None:
            self.konsol_yaz(f"İller çekiliyor ({kisa})...")
            if self._aktif_motor() == "chromium":
                sonuc = dropdown_cek_chromium(gm=gm)
            else:
                sonuc = self._dropdown_oturumu.il_yukle(gm)
            self.sig_il_yuklendi.emit(sonuc)

        threading.Thread(target=calis, daemon=True).start()

    def _on_il_yuklendi(self, sonuc: Dict[str, Any]) -> None:
        opts = [o["text"] for o in sonuc.get("il", [])]
        if sonuc.get("hata") or not opts:
            self.sig_add_status.emit(
                sonuc.get("hata", "İller yüklenemedi."), "error"
            )
            return
        self._js_cagir(f"setIlOptions({json.dumps(json.dumps(opts, ensure_ascii=False))});")
        self.sig_add_status.emit(f"{len(opts)} il yüklendi. Şimdi 2. adımdan İl seçin.", "")

    def _ilce_yukle_baslat(self, il: str) -> None:
        self._secili_il = il
        self._secili_ilce = ""
        self.sig_add_status.emit(f"{il} ilçeleri yükleniyor...", "")

        def calis() -> None:
            self.konsol_yaz(f"İlçeler çekiliyor ({il})...")
            if self._aktif_motor() == "chromium":
                sonuc = dropdown_cek_chromium(gm=self._secili_gm, il=il)
            else:
                sonuc = self._dropdown_oturumu.ilce_yukle(self._secili_gm, il)
            self.sig_ilce_yuklendi.emit(sonuc)

        threading.Thread(target=calis, daemon=True).start()

    def _on_ilce_yuklendi(self, sonuc: Dict[str, Any]) -> None:
        opts = [o["text"] for o in sonuc.get("ilce", [])]
        if sonuc.get("hata") or not opts:
            self.sig_add_status.emit(
                sonuc.get("hata", "İlçeler yüklenemedi."), "error"
            )
            return
        self._js_cagir(f"setIlceOptions({json.dumps(json.dumps(opts, ensure_ascii=False))});")
        self.sig_add_status.emit(f"{len(opts)} ilçe yüklendi. Şimdi 3. adımdan İlçe seçin.", "")

    def _okul_yukle_baslat(self, ilce: str) -> None:
        self._secili_ilce = ilce
        self.sig_add_status.emit(f"{ilce} ilçesindeki okullar yükleniyor...", "")

        def calis() -> None:
            self.konsol_yaz(f"Okullar çekiliyor ({ilce} / {self._secili_il})...")
            if self._aktif_motor() == "chromium":
                sonuc = dropdown_cek_chromium(
                    gm=self._secili_gm, il=self._secili_il, ilce=ilce
                )
            else:
                sonuc = self._dropdown_oturumu.okul_yukle(
                    self._secili_gm, self._secili_il, ilce
                )
            self.sig_okul_yuklendi.emit(sonuc)

        threading.Thread(target=calis, daemon=True).start()

    def _on_okul_yuklendi(self, sonuc: Dict[str, Any]) -> None:
        opts = [o["text"] for o in sonuc.get("okul", [])]
        kisa_tur = gm_kisa_baslik(self._secili_gm)["kisa"]
        if sonuc.get("hata"):
            self.sig_add_status.emit(sonuc["hata"], "error")
            self._js_cagir(f"setOkulOptions({json.dumps('[]')});")
            return
        if not opts:
            uyari = (
                f"{self._secili_ilce} ilçesinde '{kisa_tur}' türünde kayıtlı okul bulunmuyor. "
                f"Farklı bir lise türü (örn. Anadolu Liseleri) arıyorsanız 1. adımdan değiştirebilirsiniz."
            )
            self.sig_add_status.emit(uyari, "warn")
            self.konsol_yaz(uyari, "uyari")
            self._js_cagir(f"setOkulOptions({json.dumps('[]')});")
            return

        self._js_cagir(f"setOkulOptions({json.dumps(json.dumps(opts, ensure_ascii=False))});")
        self.sig_add_status.emit(
            f"{self._secili_ilce} ilçesinde {len(opts)} okul bulundu. Okulu seçip ekleyebilirsiniz.",
            "",
        )
        self.konsol_yaz(f"{self._secili_ilce}: {len(opts)} okul yüklendi.", "basari")

    # ── OKUL EKLE / SİL / SINIF SEÇİMİ ────────────
    def _okul_ekle(
        self, gm: str, il: str, ilce: str, okul: str, siniflar: List[str]
    ) -> None:
        karsilastirma = {"gm": gm, "il": il, "ilce": ilce, "okul": okul}
        if any(
            {k: o.get(k) for k in ("gm", "il", "ilce", "okul")} == karsilastirma
            for o in self.veri["okullar"]
        ):
            self.konsol_yaz(f"Zaten listede: {okul}", "uyari")
            return

        kayit = {
            "gm": gm,
            "il": il,
            "ilce": ilce,
            "okul": okul,
            "siniflar": siniflar or list(TUM_SINIFLAR),
        }
        self.veri["okullar"].append(kayit)
        veri_kaydet(self.veri)
        self._state_gonder()
        self.konsol_yaz(f"Okul eklendi: {okul}", "basari")

        threading.Thread(
            target=self._tek_okul_kontrol_calistir,
            args=(kayit, False),
            daemon=True,
        ).start()

    def _okul_sil_idx(self, idx: int) -> None:
        if idx < 0 or idx >= len(self.veri["okullar"]):
            return
        okul = self.veri["okullar"][idx]
        anahtar = okul_anahtari(okul)
        self.veri["okullar"].pop(idx)
        self.veri["sonuclar"].pop(anahtar, None)
        veri_kaydet(self.veri)
        self.konsol_yaz(f"Okul kaldırıldı: {anahtar}", "uyari")
        self._state_gonder()

    def _sinif_toggle_idx(self, idx: int, sinif: str) -> None:
        if idx < 0 or idx >= len(self.veri["okullar"]):
            return
        okul = self.veri["okullar"][idx]
        mevcut = list(okul.get("siniflar") or TUM_SINIFLAR)
        if sinif in mevcut:
            if len(mevcut) <= 1:
                self.konsol_yaz("En az bir sınıf takipte kalmalıdır.", "uyari")
                return
            mevcut.remove(sinif)
        else:
            mevcut.append(sinif)
            mevcut.sort(key=lambda x: int(x))
        okul["siniflar"] = mevcut
        veri_kaydet(self.veri)
        self._state_gonder()
        self.konsol_yaz(
            f"{okul['okul']}: takip edilen sınıflar ({', '.join(mevcut)}. Sınıf) olarak güncellendi.",
            "bilgi",
        )

    # ── KONTENJAN SORGULAMA ───────────────────────
    def _tek_okul_yenile_idx(self, idx: int) -> None:
        if idx < 0 or idx >= len(self.veri["okullar"]):
            return
        okul = self.veri["okullar"][idx]
        threading.Thread(
            target=self._tek_okul_kontrol_calistir,
            args=(okul, True),
            daemon=True,
        ).start()

    def _tek_okul_kontrol_calistir(
        self, okul: Dict[str, Any], bildirim_kontrol: bool = True
    ) -> None:
        anahtar = okul_anahtari(okul)
        if anahtar in self._aktif_kontroller:
            return
        self._aktif_kontroller.add(anahtar)
        self.sig_state_degisti.emit()

        motor = self._aktif_motor()
        motor_etiket = "Chromium" if motor == "chromium" else "HTTP"
        self.konsol_yaz(f"{anahtar}: sorgulanıyor ({motor_etiket})...")

        eski_kayit = self.veri["sonuclar"].get(anahtar, {})
        eski_k = eski_kayit.get("kontenjan")

        if motor == "chromium":
            yeni_k = kontenjan_cek_chromium(okul)
        else:
            yeni_k = kontenjan_cek(okul)

        secili_siniflar = okul.get("siniflar") or TUM_SINIFLAR
        degisen = (
            degisen_siniflari_bul(eski_k, yeni_k, secili_siniflar)
            if bildirim_kontrol
            else None
        )

        self._aktif_kontroller.discard(anahtar)
        self.sig_kontrol_bitti.emit(anahtar, yeni_k, degisen)

    def _tumunu_yenile_baslat(self) -> None:
        if self._yenileniyor or not self.veri["okullar"]:
            return
        self._yenileniyor = True
        self.geri_sayim = self.kontrol_araligi
        self._state_gonder()

        def calis() -> None:
            okullar = list(self.veri["okullar"])
            self.konsol_yaz(f"Tüm okullar sorgulanıyor ({len(okullar)} okul)...")
            for okul in okullar:
                self._tek_okul_kontrol_calistir(okul, bildirim_kontrol=True)
            self.sig_tum_kontrol_bitti.emit()

        threading.Thread(target=calis, daemon=True).start()

    def _on_kontrol_bitti(
        self,
        anahtar: str,
        yeni_k: Dict[str, Any],
        degisen: Optional[Dict[str, Any]],
    ) -> None:
        eski_kayit = self.veri["sonuclar"].get(anahtar, {})
        simdi = datetime.now().strftime("%H:%M:%S")

        if isinstance(yeni_k, dict) and yeni_k.get("site_kapali"):
            self.konsol_yaz(f"{anahtar}: e-Okul kapalı, önceki veri korundu.", "uyari")
            self.veri["sonuclar"][anahtar] = {
                "kontenjan": eski_kayit.get("kontenjan", yeni_k),
                "son_kontrol": simdi,
                "site_kapali": True,
                "site_kapali_mesaji": yeni_k.get("hata", ""),
            }
        else:
            self.veri["sonuclar"][anahtar] = {
                "kontenjan": yeni_k,
                "son_kontrol": simdi,
                "site_kapali": False,
                "site_kapali_mesaji": "",
            }
            if isinstance(yeni_k, dict) and "hata" in yeni_k:
                self.konsol_yaz(f"{anahtar}: Hata — {yeni_k['hata']}", "hata")
            else:
                ozet = " | ".join(
                    f"{s}.Sınıf: {yeni_k[s].get('kontenjan', '?')}"
                    for s in TUM_SINIFLAR
                    if s in yeni_k and isinstance(yeni_k[s], dict)
                )
                self.konsol_yaz(f"{anahtar}: Tamamlandı ({ozet})", "basari")

            if degisen:
                self.konsol_yaz(f"{anahtar}: Kontenjan değişti! Bildirim gönderiliyor.", "basari")
                self._bildirim_gonder(anahtar, yeni_k, degisen)

        veri_kaydet(self.veri)
        self._state_gonder()

    def _on_tum_kontrol_bitti(self) -> None:
        self._yenileniyor = False
        self._state_gonder()
        self.konsol_yaz("Tüm okulların kontrolü tamamlandı.", "basari")

    # ── AYARLAR VE ZAMANLAYICI ────────────────────
    def _tema_degistir(self) -> None:
        self.tema = "acik" if self.tema == "koyu" else "koyu"
        self.ayarlar["tema"] = self.tema
        ayarlar_kaydet(self.ayarlar)
        win11_mica_uygula(int(self.winId()), self.tema == "koyu")
        self.webview.page().setBackgroundColor(
            QColor("#0f141c" if self.tema == "koyu" else "#f1f5f9")
        )
        self._state_gonder()

    def _motor_degistir(self, motor: str) -> None:
        motor = "chromium" if motor == "chromium" else "http"
        self.ayarlar["sorgu_motoru"] = motor
        ayarlar_kaydet(self.ayarlar)
        self._state_gonder()
        ad = "Chromium Tarayıcı" if motor == "chromium" else "Düz İstek (HTTP / cURL)"
        self.konsol_yaz(f"Sorgu yöntemi '{ad}' olarak değiştirildi.", "basari")

    def _aralik_degistir(self, saniye: int) -> None:
        self.kontrol_araligi = int(saniye)
        self.geri_sayim = self.kontrol_araligi
        self.ayarlar["kontrol_araligi"] = self.kontrol_araligi
        ayarlar_kaydet(self.ayarlar)
        self._geri_sayim_gonder()
        self._state_gonder()
        self.konsol_yaz(
            f"Otomatik kontrol sıklığı {self.kontrol_araligi // 60} dakika olarak ayarlandı.",
            "bilgi",
        )

    def _ayar_degistir(self, anahtar: str, deger: bool) -> None:
        self.ayarlar[anahtar] = bool(deger)
        ayarlar_kaydet(self.ayarlar)
        self._state_gonder()

    def _baslangic_toggle(self) -> None:
        if baslangicta_kayitli_mi():
            baslangictan_kaldir()
            self.konsol_yaz("Windows başlangıç kısayolu kaldırıldı.", "bilgi")
        else:
            baslangica_ekle(self._ana_betik_yolu)
            self.konsol_yaz("Windows açılışında otomatik başlatma etkinleştirildi.", "basari")
        if hasattr(self, "tray_baslangic_act"):
            self.tray_baslangic_act.setChecked(baslangicta_kayitli_mi())
        self._state_gonder()

    def _saniye_tik(self) -> None:
        if self._yenileniyor:
            return
        self.geri_sayim -= 1
        if self.geri_sayim <= 0:
            self.geri_sayim = self.kontrol_araligi
            if self.veri["okullar"]:
                self._tumunu_yenile_baslat()
        self._geri_sayim_gonder()

    def _geri_sayim_gonder(self) -> None:
        dk = max(0, self.geri_sayim) // 60
        sn = max(0, self.geri_sayim) % 60
        self._js_cagir(f"updateTimer('{dk:02d}:{sn:02d}');")

    def _gunluk_disa_aktar(self, metin: str) -> None:
        icerik = (metin or "").strip()
        if not icerik:
            return
        dosya_adi = f"olay_gunlugu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        hedef = APPDATA_DIR / dosya_adi
        try:
            with open(hedef, "w", encoding="utf-8") as f:
                f.write(icerik + "\n")
            self.konsol_yaz(f"Günlük kaydedildi: {hedef}", "basari")
            QMessageBox.information(
                self, "Kaydedildi", f"İşlem kayıtları şuraya kaydedildi:\n{hedef}"
            )
        except Exception as e:
            self.konsol_yaz(f"Günlük kaydedilemedi: {e}", "hata")

    # ── BİLDİRİM SİSTEMİ ──────────────────────────
    def _bildirim_gonder(
        self,
        isim: str,
        kontenjan: Dict[str, Any],
        degisen_siniflar: Optional[Dict[str, Any]] = None,
    ) -> None:
        ayarlar = ayarlar_yukle()
        if not herhangi_bildirim_acik_mi(ayarlar):
            return

        kaynak = degisen_siniflar if degisen_siniflar else kontenjan
        satirlar = []
        for s in TUM_SINIFLAR:
            if s not in kaynak:
                continue
            v = kaynak[s]
            if isinstance(v, dict):
                k_val = v.get("kontenjan", "")
                p_val = v.get("puan", "")
                satir = f"{k_val} Boş (Puan: {p_val})" if p_val else f"{k_val} Boş"
            else:
                satir = str(v)
            satirlar.append(f"{s}. Sınıf: {satir}")

        if not satirlar:
            return

        mesaj = "\n".join(satirlar)
        baslik = f"{isim} — Kontenjan Değişti!"

        if ayarlar.get("bildirim_windows", True):
            self._windows_bildirimi(baslik, mesaj)

        if ayarlar.get("bildirim_popup", False):
            dlg = PopupAlertDialog(self, baslik, mesaj)
            dlg.setStyleSheet(qss_olustur(self.tema))
            self._acik_uyari_pencereleri.append(dlg)
            dlg.show()

        if ayarlar.get("bildirim_flash", False):
            f_dlg = FlashAlertDialog(self, baslik, mesaj, self.tema)
            self._acik_uyari_pencereleri.append(f_dlg)
            f_dlg.show()

    def _windows_bildirimi(self, baslik: str, mesaj: str) -> None:
        if self.tray and self.tray.isVisible():
            try:
                self.tray.showMessage(
                    baslik, mesaj, QSystemTrayIcon.MessageIcon.Information, 7000
                )
                return
            except Exception:
                pass
        if PLYER_OK:
            try:
                plyer_notification.notify(title=baslik, message=mesaj, timeout=8)
                return
            except Exception:
                pass
        if os.name == "nt":
            try:
                b_kac = baslik.replace("'", "''")
                m_kac = mesaj.replace("'", "''").replace("\n", " ")
                ps_cmd = (
                    "[reflection.assembly]::loadwithpartialname('System.Windows.Forms') | Out-Null; "
                    "$n = New-Object System.Windows.Forms.NotifyIcon; "
                    "$n.Icon = [System.Drawing.SystemIcons]::Information; "
                    f"$n.BalloonTipTitle = '{b_kac}'; "
                    f"$n.BalloonTipText = '{m_kac}'; "
                    "$n.Visible = $true; "
                    "$n.ShowBalloonTip(5000); "
                    "Start-Sleep -Seconds 2; "
                    "$n.Dispose()"
                )
                cf = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                subprocess.Popen(
                    ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_cmd],
                    creationflags=cf,
                )
            except Exception:
                pass

    def _test_bildirimi_gonder(self) -> None:
        self._bildirim_gonder(
            "Örnek Anadolu Lisesi / İZMİR",
            {
                "9": {"kontenjan": "2", "puan": "432,1500"},
                "10": {"kontenjan": "1", "puan": ""},
            },
        )
        self.konsol_yaz("Test bildirimi gönderildi.", "basari")
