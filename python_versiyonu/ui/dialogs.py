# -*- coding: utf-8 -*-
"""
Uygulama İçi Diyalog Pencereleri:
- EulaDialog (İlk açılış bilgilendirme onayı)
- AyarlarDialog (Genel ayarlar, kontrol sıklığı, başlangıç ve bildirim tercihleri)
- SinifDuzenleDialog (Okula özel takip edilen sınıfları düzenleme)
- PopupAlertDialog (Uygulama içi sade bildirim penceresi)
- FlashAlertDialog (Kullanıcı kapatana kadar yanıp sönen ve ses çalan acil uyarı)
"""

import os
from typing import Any, Callable, Dict, List, Optional

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.config import KONTROL_ARALIKLARI, TUM_SINIFLAR
from core.startup import baslangica_ekle, baslangictan_kaldir, baslangicta_kayitli_mi
from core.storage import ayarlar_kaydet, ayarlar_yukle
from ui.theme import tema_renkleri


EULA_METNI = (
    "Bu program, Millî Eğitim Bakanlığı'nın resmi bir uygulaması DEĞİLDİR; "
    "bağımsız/kişisel bir yardımcı araçtır ve MEB ile herhangi bir kurumsal "
    "bağlantısı yoktur.\n\n"
    "Programı kullanmaya devam ederek aşağıdakileri okuyup anladığını "
    "kabul etmiş olursun:\n\n"
    "1) Bu program, belirlediğin sıklıkla (varsayılan: saatte bir) "
    "https://e-okul.meb.gov.tr adresindeki HERKESE AÇIK kontenjan sorgulama "
    "sayfasını doğrudan HTTP istekleriyle ziyaret eder ve seçtiğin "
    "okul(lar) için boş kontenjan bilgisini okur.\n\n"
    "2) Bu işlem için hiçbir kullanıcı adı, şifre, e-Devlet girişi ya da "
    "T.C. kimlik bilgisi kullanılmaz veya istenmez; yalnızca herkesin "
    "tarayıcıdan erişebildiği genel/herkese açık sayfa okunur.\n\n"
    "3) Eklediğin okullar ve okunan kontenjan sonuçları YALNIZCA kendi "
    "bilgisayarında (%APPDATA%\\E-Okul Checker klasöründe) saklanır; "
    "hiçbir veri üçüncü bir sunucuya, geliştiriciye ya da başka bir "
    "kişiye gönderilmez.\n\n"
    "4) e-Okul sunucusuna gönderilen otomatik isteklerin sonucundan ve "
    "kullanım şekillerinden doğabilecek her türlü sonuç kullanıcının "
    "kendi sorumluluğundadır.\n\n"
    "5) Program 'olduğu gibi', hiçbir garanti verilmeksizin sunulur. "
    "Kontenjan bilgisinin doğruluğu ve güncelliği için her zaman MEB'in "
    "resmi e-Okul sistemi esas alınmalıdır.\n\n"
    "Devam etmek için 'Kabul Ediyorum'a, programı kapatmak için "
    "'Reddet ve Çık'a bas."
)


class EulaDialog(QDialog):
    """İlk açılışta bir defalık gösterilen kullanım bilgilendirmesi penceresi."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Kullanım Bilgilendirmesi")
        self.setFixedSize(580, 500)
        self.setModal(True)
        self.setWindowFlags(
            Qt.WindowType.Dialog
            | Qt.WindowType.CustomizeWindowHint
            | Qt.WindowType.WindowTitleHint
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(20, 20, 20, 20)
        ana.setSpacing(12)

        baslik = QLabel("📄  Devam Etmeden Önce — Kullanım Bilgilendirmesi")
        baslik.setObjectName("SectionTitle")
        ana.addWidget(baslik)

        metin_kutusu = QTextEdit()
        metin_kutusu.setReadOnly(True)
        metin_kutusu.setPlainText(EULA_METNI)
        ana.addWidget(metin_kutusu, 1)

        alt = QHBoxLayout()
        reddet_btn = QPushButton("Reddet ve Çık")
        reddet_btn.setObjectName("DangerButton")
        reddet_btn.clicked.connect(self.reject)

        kabul_btn = QPushButton("✓  Okudum, Kabul Ediyorum")
        kabul_btn.setObjectName("PrimaryButton")
        kabul_btn.clicked.connect(self.accept)

        alt.addWidget(reddet_btn)
        alt.addStretch()
        alt.addWidget(kabul_btn)
        ana.addLayout(alt)


class PopupAlertDialog(QDialog):
    """Uygulama içi standart bildirim kutusu."""

    def __init__(
        self, parent: Optional[QWidget], baslik: str, mesaj: str
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Kontenjan Bildirimi")
        self.setFixedSize(400, 240)
        self.setWindowFlags(
            self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint
        )

        ana = QVBoxLayout(self)
        ana.setContentsMargins(22, 20, 22, 20)
        ana.setSpacing(10)

        ust = QLabel(f"🔔  {baslik}")
        ust.setObjectName("SectionTitle")
        ust.setWordWrap(True)
        ana.addWidget(ust)

        kart = QFrame()
        kart.setObjectName("SubPanel")
        kart_layout = QVBoxLayout(kart)
        kart_layout.setContentsMargins(14, 12, 14, 12)
        detay = QLabel(mesaj)
        detay.setWordWrap(True)
        detay.setStyleSheet("font-size: 10.5pt; font-weight: 600;")
        kart_layout.addWidget(detay)
        ana.addWidget(kart, 1)

        kapat_btn = QPushButton("Tamam")
        kapat_btn.setObjectName("PrimaryButton")
        kapat_btn.clicked.connect(self.accept)
        ana.addWidget(kapat_btn, alignment=Qt.AlignmentFlag.AlignRight)


class FlashAlertDialog(QDialog):
    """
    Kontenjan bulunduğunda ekranda beliren, kullanıcı kapatana kadar
    çerçevesi yanıp sönen ve düzenli aralıklarla ses çalan uyarı penceresi.
    """

    def __init__(
        self,
        parent: Optional[QWidget],
        baslik: str,
        mesaj: str,
        tema_adi: str = "koyu",
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("🚨 Kontenjan Bulundu!")
        self.setFixedSize(420, 270)
        self.setWindowFlags(
            self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint
        )
        self._tema = tema_renkleri(tema_adi)
        self._flash_durum = False

        ana = QVBoxLayout(self)
        ana.setContentsMargins(22, 20, 22, 20)
        ana.setSpacing(10)

        ikon_lbl = QLabel("🔔 BOŞ KONTENJAN UYARISI")
        ikon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ikon_lbl.setStyleSheet(
            f"font-size: 12pt; font-weight: 800; color: {self._tema['GREEN']};"
        )
        ana.addWidget(ikon_lbl)

        baslik_lbl = QLabel(baslik)
        baslik_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        baslik_lbl.setWordWrap(True)
        baslik_lbl.setStyleSheet("font-size: 10.5pt; font-weight: 700;")
        ana.addWidget(baslik_lbl)

        self._icerik_karti = QFrame()
        self._icerik_karti.setObjectName("GradeCardActive")
        k_layout = QVBoxLayout(self._icerik_karti)
        k_layout.setContentsMargins(14, 10, 14, 10)
        mesaj_lbl = QLabel(mesaj)
        mesaj_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mesaj_lbl.setWordWrap(True)
        mesaj_lbl.setStyleSheet("font-size: 10.5pt; font-weight: 700;")
        k_layout.addWidget(mesaj_lbl)
        ana.addWidget(self._icerik_karti, 1)

        kapat_btn = QPushButton("Uyarıyı Kapat")
        kapat_btn.setObjectName("PrimaryButton")
        kapat_btn.clicked.connect(self._kapat)
        ana.addWidget(kapat_btn)

        self._flash_timer = QTimer(self)
        self._flash_timer.timeout.connect(self._yanip_son)
        self._flash_timer.start(500)

        self._ses_timer = QTimer(self)
        self._ses_timer.timeout.connect(self._ses_cal)
        self._ses_timer.start(2800)
        self._ses_cal()

    def _yanip_son(self) -> None:
        self._flash_durum = not self._flash_durum
        if self._flash_durum:
            self.setStyleSheet(
                f"QDialog {{ background-color: {self._tema['GREEN_BG']}; "
                f"border: 3px solid {self._tema['GREEN']}; }}"
            )
        else:
            self.setStyleSheet(
                f"QDialog {{ background-color: {self._tema['CARD_BG']}; "
                f"border: 3px solid {self._tema['BORDER']}; }}"
            )

    def _ses_cal(self) -> None:
        try:
            if os.name == "nt":
                import winsound
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            pass

    def _kapat(self) -> None:
        self._flash_timer.stop()
        self._ses_timer.stop()
        self.accept()

    def closeEvent(self, event: Any) -> None:
        self._flash_timer.stop()
        self._ses_timer.stop()
        super().closeEvent(event)


class SinifDuzenleDialog(QDialog):
    """Seçili okul için takip edilen sınıfları (9, 10, 11, 12) düzenleme diyalogu."""

    def __init__(
        self,
        parent: Optional[QWidget],
        okul_adi: str,
        mevcut_siniflar: List[str],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Takip Edilen Sınıfları Düzenle")
        self.setFixedSize(410, 240)
        self.setModal(True)
        self.secilen_siniflar: List[str] = list(mevcut_siniflar)

        ana = QVBoxLayout(self)
        ana.setContentsMargins(20, 18, 20, 18)
        ana.setSpacing(12)

        okul_lbl = QLabel(okul_adi)
        okul_lbl.setObjectName("SectionTitle")
        okul_lbl.setWordWrap(True)
        ana.addWidget(okul_lbl)

        aciklama = QLabel(
            "Bu okulda hangi sınıfların kontenjanı değiştiğinde bildirim almak istiyorsunuz?"
        )
        aciklama.setObjectName("MutedLabel")
        aciklama.setWordWrap(True)
        ana.addWidget(aciklama)

        kutu = QFrame()
        kutu.setObjectName("SubPanel")
        kutu_layout = QHBoxLayout(kutu)
        kutu_layout.setContentsMargins(14, 12, 14, 12)

        self._cb_map: Dict[str, QCheckBox] = {}
        for s in TUM_SINIFLAR:
            cb = QCheckBox(f"{s}. Sınıf")
            cb.setChecked(s in mevcut_siniflar)
            self._cb_map[s] = cb
            kutu_layout.addWidget(cb)
        ana.addWidget(kutu)

        ana.addStretch()

        alt = QHBoxLayout()
        iptal_btn = QPushButton("İptal")
        iptal_btn.clicked.connect(self.reject)

        kaydet_btn = QPushButton("💾  Değişiklikleri Kaydet")
        kaydet_btn.setObjectName("PrimaryButton")
        kaydet_btn.clicked.connect(self._kaydet)

        alt.addStretch()
        alt.addWidget(iptal_btn)
        alt.addWidget(kaydet_btn)
        ana.addLayout(alt)

    def _kaydet(self) -> None:
        secilen = [s for s in TUM_SINIFLAR if self._cb_map[s].isChecked()]
        if not secilen:
            QMessageBox.warning(
                self, "Eksik Seçim", "En az bir sınıf seçmelisiniz."
            )
            return
        self.secilen_siniflar = secilen
        self.accept()


class AyarlarDialog(QDialog):
    """Genel uygulama ayarları, kontrol aralığı, başlangıç ve bildirim tercihleri."""

    def __init__(
        self,
        parent: Optional[QWidget],
        ana_betik_yolu: str,
        test_bildirim_cb: Callable[[], None],
        aralik_degisti_cb: Callable[[int], None],
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Uygulama Ayarları")
        self.setFixedSize(460, 440)
        self.setModal(True)
        self._ana_betik_yolu = ana_betik_yolu
        self._test_bildirim_cb = test_bildirim_cb
        self._aralik_degisti_cb = aralik_degisti_cb

        ayarlar = ayarlar_yukle()

        ana = QVBoxLayout(self)
        ana.setContentsMargins(20, 18, 20, 18)
        ana.setSpacing(14)

        # 1. Otomatik Kontrol Sıklığı
        zaman_baslik = QLabel("⏱  Otomatik Kontrol Sıklığı")
        zaman_baslik.setObjectName("SectionTitle")
        ana.addWidget(zaman_baslik)

        zaman_kutu = QFrame()
        zaman_kutu.setObjectName("SubPanel")
        z_layout = QHBoxLayout(zaman_kutu)
        z_layout.setContentsMargins(14, 10, 14, 10)
        z_layout.addWidget(QLabel("Kontrol Aralığı:"))

        self.aralik_cb = QComboBox()
        mevcut_aralik = int(ayarlar.get("kontrol_araligi", 3600))
        secili_index = 3
        for idx, (saniye, etiket) in enumerate(KONTROL_ARALIKLARI):
            self.aralik_cb.addItem(etiket, saniye)
            if saniye == mevcut_aralik:
                secili_index = idx
        self.aralik_cb.setCurrentIndex(secili_index)
        self.aralik_cb.currentIndexChanged.connect(self._aralik_guncelle)
        z_layout.addWidget(self.aralik_cb, 1)
        ana.addWidget(zaman_kutu)

        # 2. Sistem Başlangıcı
        genel_baslik = QLabel("⚙  Sistem ve Başlangıç")
        genel_baslik.setObjectName("SectionTitle")
        ana.addWidget(genel_baslik)

        genel_kutu = QFrame()
        genel_kutu.setObjectName("SubPanel")
        g_layout = QVBoxLayout(genel_kutu)
        g_layout.setContentsMargins(14, 10, 14, 10)
        g_layout.setSpacing(4)

        self.baslangic_cb = QCheckBox("🚀  Bilgisayar açılışında otomatik başlat")
        self.baslangic_cb.setChecked(baslangicta_kayitli_mi())
        self.baslangic_cb.toggled.connect(self._baslangic_degisti)
        if os.name != "nt":
            self.baslangic_cb.setEnabled(False)
        g_layout.addWidget(self.baslangic_cb)

        aciklama_lbl = QLabel("Windows Başlangıç (shell:startup) klasörüne kısayol ekler.")
        aciklama_lbl.setObjectName("SmallMutedLabel")
        g_layout.addWidget(aciklama_lbl)
        ana.addWidget(genel_kutu)

        # 3. Bildirim Yöntemleri
        bildirim_baslik = QLabel("🔔  Bildirim Yöntemleri")
        bildirim_baslik.setObjectName("SectionTitle")
        ana.addWidget(bildirim_baslik)

        bildirim_kutu = QFrame()
        bildirim_kutu.setObjectName("SubPanel")
        b_layout = QVBoxLayout(bildirim_kutu)
        b_layout.setContentsMargins(14, 10, 14, 10)
        b_layout.setSpacing(8)

        self.cb_win = QCheckBox("🖥  Windows Bildirimleri (Sistem tepsisi / Toast)")
        self.cb_win.setChecked(bool(ayarlar.get("bildirim_windows", True)))
        self.cb_win.toggled.connect(
            lambda v: self._ayar_kaydet("bildirim_windows", v)
        )

        self.cb_popup = QCheckBox("💬  Uygulama İçi Uyarı Penceresi (Mesaj kutusu)")
        self.cb_popup.setChecked(bool(ayarlar.get("bildirim_popup", False)))
        self.cb_popup.toggled.connect(
            lambda v: self._ayar_kaydet("bildirim_popup", v)
        )

        self.cb_flash = QCheckBox(
            "🚨  Ekranda Anlık Yanıp Sönen + Sesli Uyarı (Kapatana kadar)"
        )
        self.cb_flash.setChecked(bool(ayarlar.get("bildirim_flash", False)))
        self.cb_flash.toggled.connect(
            lambda v: self._ayar_kaydet("bildirim_flash", v)
        )

        b_layout.addWidget(self.cb_win)
        b_layout.addWidget(self.cb_popup)
        b_layout.addWidget(self.cb_flash)
        ana.addWidget(bildirim_kutu)

        ana.addStretch()

        # Alt Butonlar
        alt = QHBoxLayout()
        test_btn = QPushButton("🔔  Test Bildirimi Gönder")
        test_btn.clicked.connect(self._test_bildirim_cb)

        kapat_btn = QPushButton("Kapat")
        kapat_btn.setObjectName("PrimaryButton")
        kapat_btn.clicked.connect(self.accept)

        alt.addWidget(test_btn)
        alt.addStretch()
        alt.addWidget(kapat_btn)
        ana.addLayout(alt)

    def _ayar_kaydet(self, anahtar: str, deger: Any) -> None:
        a = ayarlar_yukle()
        a[anahtar] = deger
        ayarlar_kaydet(a)

    def _aralik_guncelle(self) -> None:
        saniye = int(self.aralik_cb.currentData() or 3600)
        self._ayar_kaydet("kontrol_araligi", saniye)
        self._aralik_degisti_cb(saniye)

    def _baslangic_degisti(self, secili: bool) -> None:
        if secili:
            if not baslangica_ekle(self._ana_betik_yolu):
                QMessageBox.warning(
                    self,
                    "Uyarı",
                    "Başlangıca eklenemedi. Bu özellik yalnızca Windows'ta çalışır.",
                )
                self.baslangic_cb.blockSignals(True)
                self.baslangic_cb.setChecked(False)
                self.baslangic_cb.blockSignals(False)
        else:
            if not baslangictan_kaldir():
                QMessageBox.warning(
                    self, "Uyarı", "Başlangıç kısayolu kaldırılamadı."
                )
                self.baslangic_cb.blockSignals(True)
                self.baslangic_cb.setChecked(True)
                self.baslangic_cb.blockSignals(False)
