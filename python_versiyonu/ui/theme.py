# -*- coding: utf-8 -*-
"""
Modern-Klasik Tema Motoru (Koyu ve Açık Tema Paletleri + PyQt6 QSS Şablonu).
"""

from typing import Dict

TEMALAR: Dict[str, Dict[str, str]] = {
    "koyu": {
        "BG": "#12161F",           # Ana pencere arka planı (derin klasik lacivert/antrasit)
        "CARD_BG": "#1A202C",      # Panel / Kart yüzeyi
        "SURFACE": "#222B3A",      # Girdi / İkincil yüzey
        "HOVER": "#2B3648",        # Üzerine gelindiğinde / Seçili yüzey
        "BORDER": "#2E3A4E",       # Keskin 1px klasik çerçeve
        "BORDER_LIGHT": "#3B4A63", # Vurgulu çerçeve
        "FG": "#F1F5F9",           # Birincil metin
        "FG2": "#94A3B8",          # İkincil açıklama metni
        "FG3": "#64748B",          # Soluk metin
        "PRIMARY": "#2563EB",      # Klasik kurumsal mavi
        "PRIMARY_HOVER": "#3B82F6",
        "PRIMARY_PRESSED": "#1D4ED8",
        "PRIMARY_SOFT": "#1E3A8A",
        "GREEN": "#10B981",        # Boş kontenjan yeşili
        "GREEN_BG": "#063E2E",     # Boş kontenjan kart arka planı
        "GREEN_BORDER": "#059669",
        "RED": "#EF4444",          # Hata / Silme kırmızısı
        "RED_BG": "#3B1219",
        "RED_BORDER": "#DC2626",
        "AMBER": "#F59E0B",        # Uyarı kehribarı
        "AMBER_BG": "#3B2A10",
    },
    "acik": {
        "BG": "#EEF2F6",           # Ana pencere arka planı (klasik ferah gri-mavi)
        "CARD_BG": "#FFFFFF",      # Panel / Kart yüzeyi (temiz beyaz)
        "SURFACE": "#F8FAFC",      # Girdi / İkincil yüzey
        "HOVER": "#E2E8F0",        # Üzerine gelindiğinde / Seçili yüzey
        "BORDER": "#CBD5E1",       # Keskin 1px klasik çerçeve
        "BORDER_LIGHT": "#94A3B8",
        "FG": "#0F172A",           # Birincil metin (koyu arduvaz)
        "FG2": "#475569",          # İkincil açıklama metni
        "FG3": "#64748B",          # Soluk metin
        "PRIMARY": "#1D4ED8",      # Klasik kurumsal mavi
        "PRIMARY_HOVER": "#2563EB",
        "PRIMARY_PRESSED": "#1E40AF",
        "PRIMARY_SOFT": "#DBEAFE",
        "GREEN": "#15803D",        # Boş kontenjan yeşili
        "GREEN_BG": "#DCFCE7",     # Boş kontenjan kart arka planı
        "GREEN_BORDER": "#16A34A",
        "RED": "#DC2626",          # Hata / Silme kırmızısı
        "RED_BG": "#FEE2E2",
        "RED_BORDER": "#EF4444",
        "AMBER": "#D97706",        # Uyarı kehribarı
        "AMBER_BG": "#FEF3C7",
    },
}


def tema_renkleri(tema_adi: str) -> Dict[str, str]:
    return TEMALAR.get(tema_adi, TEMALAR["koyu"])


def qss_olustur(tema_adi: str) -> str:
    t = tema_renkleri(tema_adi)
    return f"""
    /* Genel Pencere ve Widget Ayarları */
    QMainWindow, QDialog {{
        background-color: {t['BG']};
        color: {t['FG']};
        font-family: "Segoe UI", sans-serif;
        font-size: 10pt;
    }}

    QWidget {{
        color: {t['FG']};
        font-family: "Segoe UI", sans-serif;
        font-size: 9.5pt;
    }}

    /* Klasik Çerçeveli Kartlar */
    QFrame#CardFrame {{
        background-color: {t['CARD_BG']};
        border: 1px solid {t['BORDER']};
        border-radius: 8px;
    }}

    QFrame#HeaderBar {{
        background-color: {t['CARD_BG']};
        border-bottom: 1px solid {t['BORDER']};
    }}

    QFrame#SubPanel {{
        background-color: {t['SURFACE']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
    }}

    /* Sınıf Kontenjan Kartları */
    QFrame#GradeCardNormal {{
        background-color: {t['SURFACE']};
        border: 1px solid {t['BORDER']};
        border-radius: 8px;
    }}

    QFrame#GradeCardActive {{
        background-color: {t['GREEN_BG']};
        border: 2px solid {t['GREEN_BORDER']};
        border-radius: 8px;
    }}

    QFrame#GradeCardMuted {{
        background-color: {t['CARD_BG']};
        border: 1px dashed {t['BORDER']};
        border-radius: 8px;
    }}

    /* Başlıklar ve Etiketler */
    QLabel {{
        background: transparent;
        color: {t['FG']};
    }}

    QLabel#SectionTitle {{
        color: {t['FG']};
        font-size: 10.5pt;
        font-weight: 700;
        letter-spacing: 0.3px;
    }}

    QLabel#MutedLabel {{
        color: {t['FG2']};
        font-size: 9pt;
    }}

    QLabel#SmallMutedLabel {{
        color: {t['FG3']};
        font-size: 8.5pt;
    }}

    QLabel#StatusBadge {{
        background-color: {t['SURFACE']};
        color: {t['FG2']};
        border: 1px solid {t['BORDER']};
        border-radius: 5px;
        padding: 4px 10px;
        font-weight: 600;
        font-size: 9pt;
    }}

    QLabel#CountdownBadge {{
        background-color: {t['SURFACE']};
        color: {t['GREEN']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
        padding: 5px 12px;
        font-weight: 700;
        font-size: 9.5pt;
    }}

    /* Butonlar */
    QPushButton {{
        background-color: {t['SURFACE']};
        color: {t['FG']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
        padding: 6px 13px;
        font-weight: 600;
        font-size: 9.5pt;
    }}

    QPushButton:hover {{
        background-color: {t['HOVER']};
        border-color: {t['BORDER_LIGHT']};
    }}

    QPushButton:pressed {{
        background-color: {t['BORDER']};
    }}

    QPushButton:disabled {{
        background-color: {t['CARD_BG']};
        color: {t['FG3']};
        border-color: {t['BORDER']};
    }}

    QPushButton#PrimaryButton {{
        background-color: {t['PRIMARY']};
        color: #FFFFFF;
        border: 1px solid {t['PRIMARY_HOVER']};
        font-weight: 700;
    }}

    QPushButton#PrimaryButton:hover {{
        background-color: {t['PRIMARY_HOVER']};
    }}

    QPushButton#PrimaryButton:pressed {{
        background-color: {t['PRIMARY_PRESSED']};
    }}

    QPushButton#PrimaryButton:disabled {{
        background-color: {t['SURFACE']};
        color: {t['FG3']};
        border-color: {t['BORDER']};
    }}

    QPushButton#DangerButton {{
        background-color: {t['RED_BG']};
        color: {t['RED']};
        border: 1px solid {t['RED_BORDER']};
    }}

    QPushButton#DangerButton:hover {{
        background-color: {t['RED']};
        color: #FFFFFF;
    }}

    /* Girdi Kutuları ve Açılır Listeler */
    QLineEdit, QComboBox {{
        background-color: {t['SURFACE']};
        color: {t['FG']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
        padding: 6px 10px;
        min-height: 20px;
        selection-background-color: {t['PRIMARY']};
        selection-color: #FFFFFF;
    }}

    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {t['PRIMARY']};
    }}

    QComboBox:disabled, QLineEdit:disabled {{
        background-color: {t['CARD_BG']};
        color: {t['FG3']};
        border-color: {t['BORDER']};
    }}

    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 26px;
        border-left: 1px solid {t['BORDER']};
    }}

    QComboBox QAbstractItemView {{
        background-color: {t['CARD_BG']};
        color: {t['FG']};
        border: 1px solid {t['BORDER_LIGHT']};
        selection-background-color: {t['PRIMARY']};
        selection-color: #FFFFFF;
        outline: 0;
        padding: 4px;
    }}

    /* Takip Listesi (QListWidget) */
    QListWidget {{
        background-color: {t['SURFACE']};
        color: {t['FG']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
        padding: 4px;
        outline: 0;
    }}

    QListWidget::item {{
        border-bottom: 1px solid {t['BORDER']};
        border-radius: 5px;
        padding: 8px 10px;
        margin-bottom: 3px;
    }}

    QListWidget::item:hover {{
        background-color: {t['HOVER']};
    }}

    QListWidget::item:selected {{
        background-color: {t['PRIMARY']};
        color: #FFFFFF;
        border: 1px solid {t['PRIMARY_HOVER']};
    }}

    /* Tablo (QTableWidget) */
    QTableWidget {{
        background-color: {t['SURFACE']};
        color: {t['FG']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
        gridline-color: {t['BORDER']};
        selection-background-color: {t['HOVER']};
        selection-color: {t['FG']};
    }}

    QHeaderView::section {{
        background-color: {t['CARD_BG']};
        color: {t['FG2']};
        border: none;
        border-bottom: 1px solid {t['BORDER']};
        border-right: 1px solid {t['BORDER']};
        padding: 6px 8px;
        font-weight: 700;
        font-size: 8.5pt;
    }}

    /* CheckBox */
    QCheckBox {{
        spacing: 7px;
        color: {t['FG']};
        font-weight: 500;
    }}

    QCheckBox::indicator {{
        width: 17px;
        height: 17px;
        border-radius: 4px;
        border: 1px solid {t['BORDER_LIGHT']};
        background-color: {t['SURFACE']};
    }}

    QCheckBox::indicator:checked {{
        background-color: {t['PRIMARY']};
        border-color: {t['PRIMARY']};
    }}

    /* Olay Günlüğü Metin Kutusu */
    QPlainTextEdit, QTextEdit {{
        background-color: {t['SURFACE']};
        color: {t['FG']};
        border: 1px solid {t['BORDER']};
        border-radius: 6px;
        padding: 6px;
        font-family: "Consolas", "Courier New", monospace;
        font-size: 9pt;
    }}

    /* Kaydırma Çubukları (ScrollBar) */
    QScrollBar:vertical {{
        background: {t['CARD_BG']};
        width: 10px;
        margin: 2px;
        border-radius: 5px;
    }}
    QScrollBar::handle:vertical {{
        background: {t['BORDER_LIGHT']};
        min-height: 24px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background: {t['CARD_BG']};
        height: 10px;
        margin: 2px;
        border-radius: 5px;
    }}
    QScrollBar::handle:horizontal {{
        background: {t['BORDER_LIGHT']};
        min-width: 24px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    """
