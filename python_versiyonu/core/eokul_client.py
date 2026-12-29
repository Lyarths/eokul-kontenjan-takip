# -*- coding: utf-8 -*-
"""
e-Okul Düz HTTP Kontenjan Sorgulama İstemcisi (Chromium / Tarayıcı Gerektirmez).

dadada.py içindeki saf HTTP + CookieJar + ASP.NET WebForms PostBack akışını
temel alır. Her adımda yalnızca sayfada gerçekten bulunan form alanlarını
geri gönderir ve sunucuyu yormamak için adımlar arasında kısa bekleme uygular.
"""

import html
import http.cookiejar
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, List, Optional, Tuple

from core.config import EOKUL_URLS, TUM_SINIFLAR, logger

DEFAULT_URL = "https://e-okul.meb.gov.tr/OrtaOgretim/OKL/OOK06006.aspx"
UA = "Mozilla/5.0 (eokul-kontenjan-test)"

SITE_KAPALI_ANAHTAR_KELIMELER = [
    "KAPATILMIŞTIR",
    "KAPATILMISTIR",
    "NAKİL ONAY",
    "NAKIL ONAY",
    "NAKİL KABUL",
    "NAKIL KABUL",
    "NAKİL BAŞVURU",
    "NAKIL BASVURU",
    "SİSTEMİ DUYURU",
    "SISTEMI DUYURU",
]

TC_KIMLIK_ANAHTAR_KELIMELER = [
    "T.C. KİMLİK",
    "TC KİMLİK",
    "T.C. KIMLIK",
    "TC KIMLIK",
]


def norm(s: Any) -> str:
    """Arama ve karşılaştırma için Türkçe karakter duyarsız normalizasyon."""
    s = str(s or "").replace("\xa0", " ")
    ceviri = str.maketrans(
        {
            "İ": "i",
            "I": "i",
            "ı": "i",
            "Ş": "s",
            "ş": "s",
            "Ğ": "g",
            "ğ": "g",
            "Ü": "u",
            "ü": "u",
            "Ö": "o",
            "ö": "o",
            "Ç": "c",
            "ç": "c",
        }
    )
    s = s.translate(ceviri)
    return re.sub(r"\s+", " ", s).strip().lower()


def temizle_buyuk(s: Any) -> str:
    return re.sub(r"\s+", " ", str(s or "").replace("\xa0", " ").strip()).upper()


def attr(tag: str, ad: str) -> Optional[str]:
    m = re.search(r"\b" + ad + r'\s*=\s*"([^"]*)"', tag, re.I)
    return html.unescape(m.group(1)) if m else None


def secenekler(sayfa: str, select_adi: str) -> List[Tuple[str, str, bool]]:
    """Verilen <select> içindeki (value, text, is_selected) listesini döndürür."""
    m = re.search(
        r'<select\b[^>]*name="%s"[^>]*>(.*?)</select>' % re.escape(select_adi),
        sayfa,
        re.I | re.S,
    )
    if not m:
        m = re.search(
            r'<select\b[^>]*id="%s"[^>]*>(.*?)</select>' % re.escape(select_adi),
            sayfa,
            re.I | re.S,
        )
    if not m:
        return []
    cikti: List[Tuple[str, str, bool]] = []
    for tag, metin in re.findall(
        r"(<option\b[^>]*>)(.*?)</option>", m.group(1), re.I | re.S
    ):
        deger = (attr(tag, "value") or "").strip()
        yazi = (
            html.unescape(re.sub(r"\s+", " ", metin)).replace("\xa0", " ").strip()
        )
        cikti.append((deger, yazi, "selected" in tag.lower()))
    return cikti


def gecerli_secenekler(sayfa: str, select_adi: str) -> List[Dict[str, str]]:
    """Boş veya '-1' olmayan geçerli seçenekleri [{'value': v, 'text': t}, ...] olarak döndürür."""
    sonuc = []
    for v, t, _ in secenekler(sayfa, select_adi):
        if v and v != "-1" and t and not t.startswith("Seçiniz"):
            sonuc.append({"value": v, "text": t})
    return sonuc


def secili_deger(sayfa: str, select_adi: str) -> str:
    s = secenekler(sayfa, select_adi)
    if not s:
        return ""
    for v, _, sel in s:
        if sel:
            return v
    return s[0][0]


def form_alanlari(sayfa: str) -> Dict[str, str]:
    """
    Tarayıcının göndereceği alanları sayfadan çıkarır:
    gizli/metin alanları + her select'in o an seçili değeri.
    Düğmeler dahil değildir.
    """
    alanlar: Dict[str, str] = {}
    for tag in re.findall(r"<input\b[^>]*>", sayfa, re.I):
        ad = attr(tag, "name")
        tip = (attr(tag, "type") or "text").lower()
        if not ad or tip in ("submit", "button", "image", "reset", "file"):
            continue
        if tip in ("checkbox", "radio") and "checked" not in tag.lower():
            continue
        alanlar[ad] = attr(tag, "value") or ""
    for ad in re.findall(r'<select\b[^>]*name="([^"]+)"', sayfa, re.I):
        alanlar[ad] = secili_deger(sayfa, ad)
    return alanlar


def bul(
    sayfa: str, select_adi: str, aranan: str
) -> Tuple[Optional[str], Optional[str], List[Tuple[str, str]]]:
    """
    <select> içinde aranan metni (veya okul kodunu) bulur.
    Önce tam eşleşme, sonra alt-dizi eşleşmesi, sonra parantez içi kurum kodu eşleşmesi dener.
    """
    adaylar = [
        (v, t) for v, t, _ in secenekler(sayfa, select_adi) if v and v != "-1"
    ]
    hedef = norm(aranan)
    if not hedef:
        return None, None, adaylar

    # 1. Tam eşleşme
    for v, t in adaylar:
        if hedef == norm(t) or str(aranan).strip() == v:
            return v, t, adaylar

    # 2. Kurum kodu eşleşmesi — örn. "(750922)"
    kod_eslesme = re.search(r"\((\d{5,8})\)", str(aranan))
    if kod_eslesme:
        kurum_kodu = kod_eslesme.group(1)
        for v, t in adaylar:
            if v == kurum_kodu or f"({kurum_kodu})" in t:
                return v, t, adaylar

    # 3. İçerme (substring) eşleşmesi
    for v, t in adaylar:
        nt = norm(t)
        if hedef in nt or (len(nt) > 3 and nt in hedef):
            return v, t, adaylar

    return None, None, adaylar


def hata_mi(sayfa: str) -> bool:
    return "images/hata.jpg" in sayfa


def dugme_etiketi(sayfa: str) -> Optional[str]:
    for tag in re.findall(r"<(?:input|button)\b[^>]*>", sayfa, re.I):
        if attr(tag, "id") == "btnGiris" or attr(tag, "name") == "btnGiris":
            return tag
    return None


def metin_cikar(html_icerik: str) -> str:
    temiz = re.sub(r"<script\b[^>]*>.*?</script>", " ", html_icerik, flags=re.I | re.S)
    temiz = re.sub(r"<style\b[^>]*>.*?</style>", " ", temiz, flags=re.I | re.S)
    temiz = re.sub(r"<[^>]+>", " ", temiz)
    temiz = html.unescape(temiz).replace("\xa0", " ")
    return re.sub(r"\s+", " ", temiz).strip()


def sayfa_kapali_mi(sayfa: str) -> Optional[str]:
    """
    Sayfada ddlTercihTuru yoksa ve nakil onay/başvuru/kabul günü duyurusu varsa
    duyuru metnini döndürür.
    """
    if re.search(r'name="ddlTercihTuru"|id="ddlTercihTuru"', sayfa, re.I):
        return None
    govde = metin_cikar(sayfa)
    buyuk = temizle_buyuk(govde)
    for anahtar in SITE_KAPALI_ANAHTAR_KELIMELER:
        if anahtar in buyuk:
            return govde[:400]
    return None


def tc_kimlik_isteniyor_mu(sayfa: str) -> bool:
    if re.search(
        r'<input\b[^>]*(?:id|name)="[^"]*(?:Kimlik|TCKN|TCNo)[^"]*"', sayfa, re.I
    ):
        return True
    buyuk = temizle_buyuk(metin_cikar(sayfa))
    return any(anahtar in buyuk for anahtar in TC_KIMLIK_ANAHTAR_KELIMELER)


def tablo_oku(sayfa: str) -> Optional[List[List[str]]]:
    """#dgListe tablosunu satır ve hücre listesi olarak okur."""
    m = re.search(r'<table\b[^>]*id="dgListe"[^>]*>(.*?)</table>', sayfa, re.I | re.S)
    if not m:
        return None
    satirlar: List[List[str]] = []
    for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", m.group(1), re.I | re.S):
        hucreler = re.findall(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", tr, re.I | re.S)
        temiz: List[str] = []
        for h in hucreler:
            metin = html.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")
            temiz.append(re.sub(r"\s+", " ", metin).strip())
        if temiz:
            satirlar.append(temiz)
    return satirlar if satirlar else None


def tablodan_kontenjan_ayristir(tablo: List[List[str]]) -> Dict[str, Any]:
    """
    tablo_oku() çıktısını uygulama veri yapısına dönüştürür:
    {
        "9": {"kontenjan": "0", "puan": ""},
        "10": {"kontenjan": "0", "puan": ""},
        "11": {"kontenjan": "0", "puan": ""},
        "12": {"kontenjan": "3", "puan": ""},
        "detay": {
            "okul_turu": "Anadolu Lisesi",
            "yabanci_dil": "İngilizce",
            "basliklar": [...],
            "satirlar": [[...], ...]
        }
    }
    """
    if not tablo or len(tablo) < 2:
        return {"hata": "Kontenjan tablosu boş döndü."}

    basliklar = tablo[0]
    veri_satirlari = tablo[1:]
    ilk_satir = veri_satirlari[0]

    norm_basliklar = [norm(b) for b in basliklar]

    sonuc: Dict[str, Any] = {}
    for s in TUM_SINIFLAR:
        k_idx = None
        p_idx = None
        for i, nb in enumerate(norm_basliklar):
            if f"{s}.sinif" in nb or f"{s}. sinif" in nb:
                if "puan" in nb:
                    p_idx = i
                elif "kontenjan" in nb or k_idx is None:
                    k_idx = i

        if k_idx is not None and k_idx < len(ilk_satir):
            # Birden fazla satır varsa (örn. farklı yabancı diller) sayısal toplamı veya ilk satırı al
            if len(veri_satirlari) == 1:
                k_val = ilk_satir[k_idx].strip()
            else:
                toplam = 0
                sayisal = True
                for vs in veri_satirlari:
                    hucre = vs[k_idx].strip() if k_idx < len(vs) else "0"
                    if hucre.isdigit():
                        toplam += int(hucre)
                    else:
                        sayisal = False
                k_val = str(toplam) if sayisal else ilk_satir[k_idx].strip()

            p_val = ""
            if p_idx is not None and p_idx < len(ilk_satir):
                p_val = ilk_satir[p_idx].strip()

            sonuc[s] = {"kontenjan": k_val, "puan": p_val}
        else:
            sonuc[s] = {"kontenjan": "?", "puan": ""}

    # Okul Türü ve Yabancı Dil sütunlarını bul
    okul_turu = ""
    yabanci_dil_listesi = []
    tur_idx = next((i for i, nb in enumerate(norm_basliklar) if "okul turu" in nb or "alan" in nb), None)
    dil_idx = next((i for i, nb in enumerate(norm_basliklar) if "yabanci dil" in nb or "dil" in nb), None)

    if tur_idx is not None and tur_idx < len(ilk_satir):
        okul_turu = ilk_satir[tur_idx].strip()
    if dil_idx is not None:
        for vs in veri_satirlari:
            if dil_idx < len(vs) and vs[dil_idx].strip():
                d = vs[dil_idx].strip()
                if d not in yabanci_dil_listesi:
                    yabanci_dil_listesi.append(d)

    sonuc["detay"] = {
        "okul_turu": okul_turu,
        "yabanci_dil": ", ".join(yabanci_dil_listesi),
        "basliklar": basliklar,
        "satirlar": veri_satirlari,
    }
    return sonuc


class EOkulHttpSession:
    """Tek bir e-Okul HTTP oturumu (CookieJar + Opener)."""

    def __init__(self, bekleme_suresi: float = 0.85):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )
        self.opener.addheaders = [
            ("User-Agent", UA),
            ("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"),
            ("Accept-Language", "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7"),
        ]
        self.aktif_url = DEFAULT_URL
        self.bekleme_suresi = bekleme_suresi

    def al(self, data: Optional[Dict[str, str]] = None, url: Optional[str] = None) -> Tuple[int, str]:
        hedef_url = url or self.aktif_url
        encoded = None
        if data is not None:
            encoded = urllib.parse.urlencode(data).encode("utf-8")
        with self.opener.open(hedef_url, encoded, timeout=30) as r:
            return r.status, r.read().decode("utf-8", errors="replace")

    def baslangic_sayfasi_ac(self) -> str:
        """T.C. kimlik istemeyen aktif sorgu sayfasını açar ve HTML'ini döndürür."""
        son_hata = None
        son_sayfa = ""
        for url in EOKUL_URLS:
            try:
                self.aktif_url = url
                _, sayfa = self.al(url=url)
                son_sayfa = sayfa
                if hata_mi(sayfa):
                    continue
                if not tc_kimlik_isteniyor_mu(sayfa):
                    return sayfa
                logger.info(f"{url} T.C. kimlik istiyor, yedek URL deneniyor...")
            except Exception as e:
                son_hata = e
                continue
        if son_sayfa:
            return son_sayfa
        if son_hata:
            raise son_hata
        raise RuntimeError("e-Okul sayfasına ulaşılamadı.")

    def postback(self, sayfa: str, select_adi: str, deger: str) -> str:
        form = form_alanlari(sayfa)
        form[select_adi] = deger
        form["__EVENTTARGET"] = select_adi
        form["__EVENTARGUMENT"] = ""
        if self.bekleme_suresi > 0:
            time.sleep(self.bekleme_suresi)
        return self.al(form)[1]


def kontenjan_cek(
    okul_bilgi: Dict[str, Any],
    adim_callback: Optional[Callable[[str], None]] = None,
) -> Dict[str, Any]:
    """
    dadada.py akışıyla tek bir okulun kontenjan tablosunu çeker.
    Chromium kullanmaz; doğrudan HTTP PostBack ile ~4-5 saniyede tamamlanır.
    """
    def bildir(mesaj: str) -> None:
        if adim_callback:
            try:
                adim_callback(mesaj)
            except Exception:
                pass

    try:
        oturum = EOkulHttpSession(bekleme_suresi=0.9)
        bildir("e-Okul sayfası açılıyor...")
        s = oturum.baslangic_sayfasi_ac()

        if hata_mi(s):
            return {"hata": "e-Okul sunucusu ilk açılışta hata sayfası döndürdü."}

        kapali_mesaj = sayfa_kapali_mi(s)
        if kapali_mesaj:
            logger.info(f"e-Okul kapalı görünüyor: {kapali_mesaj}")
            return {"hata": kapali_mesaj, "site_kapali": True}

        adimlar = [
            ("Genel Müdürlük", "ddlTercihTuru", okul_bilgi.get("gm", "")),
            ("İl", "ddlIl", okul_bilgi.get("il", "")),
            ("İlçe", "ddlIlce", okul_bilgi.get("ilce", "")),
        ]

        for ad, select_adi, aranan in adimlar:
            deger, yazi, adaylar = bul(s, select_adi, aranan)
            if deger is None:
                ornekler = ", ".join(t for _, t in adaylar[:5])
                return {
                    "hata": f"{ad} bulunamadı: '{aranan}'. (Mevcut seçenekler: {ornekler})"
                }
            bildir(f"{ad} seçiliyor: {yazi}...")
            s = oturum.postback(s, select_adi, deger)
            if hata_mi(s):
                return {"hata": f"Sunucu {ad} adımında hata sayfası döndürdü."}

        okul_aranan = okul_bilgi.get("okul", "")
        okul_deger, okul_yazi, adaylar = bul(s, "ddlOkul", okul_aranan)
        if okul_deger is None:
            return {"hata": f"Okul listede bulunamadı: '{okul_aranan}'"}

        tag = dugme_etiketi(s)
        if tag is None:
            return {"hata": "'btnGiris' sorgulama düğmesi sayfada bulunamadı."}

        form = form_alanlari(s)
        form["ddlOkul"] = okul_deger
        form["hdnKontrol"] = "evet"
        tip = (attr(tag, "type") or "submit").lower()
        if tip == "image":
            form["btnGiris.x"] = "5"
            form["btnGiris.y"] = "5"
        else:
            form["btnGiris"] = attr(tag, "value") or ""

        bildir("Kontenjan tablosu okunuyor...")
        time.sleep(0.9)
        _, s = oturum.al(form)

        if hata_mi(s):
            return {"hata": "Sunucu 'Giriş' adımında hata sayfası döndürdü."}

        tablo = tablo_oku(s)
        if tablo is None:
            return {"hata": "Kontenjan tablosu (dgListe) sayfada bulunamadı."}

        return tablodan_kontenjan_ayristir(tablo)

    except urllib.error.HTTPError as e:
        logger.error(f"HTTP hatası: {e.code} {e.reason}")
        return {"hata": f"HTTP Hatası ({e.code}): {e.reason}"}
    except urllib.error.URLError as e:
        logger.error(f"Bağlantı hatası: {e.reason}")
        return {"hata": f"İnternet / Bağlantı hatası: {e.reason}"}
    except Exception as e:
        logger.error(f"kontenjan_cek hatası: {e}", exc_info=True)
        return {"hata": str(e)}


class DropdownOturumu:
    """
    Okul Ekle panelindeki açılır listeler (Genel Müdürlük -> İl -> İlçe -> Okul)
    için ara sayfa durumlarını (ViewState + çerezler) bellekte tutan hızlı oturum.

    Bu sayede kullanıcı İl seçtiğinde baştan Genel Müdürlük seçmek yerine
    doğrudan mevcut sayfa durumu üzerinden TEK bir HTTP isteği (~0.8 sn) atılır.
    Oturum zaman aşımına uğramışsa otomatik olarak baştan tamamlar.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._oturum: Optional[EOkulHttpSession] = None
        self._sayfa_gm: Optional[str] = None
        self._secili_gm: Optional[str] = None
        self._sayfa_il: Optional[str] = None
        self._secili_il: Optional[str] = None
        self._sayfa_ilce: Optional[str] = None

    def sifirla(self) -> None:
        with self._lock:
            self._oturum = None
            self._sayfa_gm = None
            self._secili_gm = None
            self._sayfa_il = None
            self._secili_il = None
            self._sayfa_ilce = None

    def gm_yukle(self) -> Dict[str, Any]:
        with self._lock:
            sonuc: Dict[str, Any] = {"gm": []}
            try:
                self._oturum = EOkulHttpSession(bekleme_suresi=0.6)
                s = self._oturum.baslangic_sayfasi_ac()
                if hata_mi(s):
                    sonuc["hata"] = "e-Okul hata sayfası döndürdü."
                    return sonuc

                kapali = sayfa_kapali_mi(s)
                if kapali:
                    sonuc["hata"] = kapali
                    sonuc["site_kapali"] = True
                    return sonuc

                self._sayfa_gm = s
                self._secili_gm = None
                self._sayfa_il = None
                self._secili_il = None
                self._sayfa_ilce = None
                sonuc["gm"] = gecerli_secenekler(s, "ddlTercihTuru")
                return sonuc
            except Exception as e:
                logger.error(f"gm_yukle hatası: {e}")
                sonuc["hata"] = str(e)
                return sonuc

    def il_yukle(self, gm_metin: str) -> Dict[str, Any]:
        with self._lock:
            sonuc: Dict[str, Any] = {"il": []}
            try:
                if not self._oturum or not self._sayfa_gm:
                    self._oturum = EOkulHttpSession(bekleme_suresi=0.6)
                    self._sayfa_gm = self._oturum.baslangic_sayfasi_ac()

                deger, _, _ = bul(self._sayfa_gm, "ddlTercihTuru", gm_metin)
                if not deger:
                    # Oturum düşmüş olabilir, yeniden aç
                    self._oturum = EOkulHttpSession(bekleme_suresi=0.6)
                    self._sayfa_gm = self._oturum.baslangic_sayfasi_ac()
                    deger, _, _ = bul(self._sayfa_gm, "ddlTercihTuru", gm_metin)
                    if not deger:
                        sonuc["hata"] = f"Genel Müdürlük bulunamadı: {gm_metin}"
                        return sonuc

                s = self._oturum.postback(self._sayfa_gm, "ddlTercihTuru", deger)
                if hata_mi(s):
                    # Taze oturumla bir kez daha dene
                    self._oturum = EOkulHttpSession(bekleme_suresi=0.6)
                    self._sayfa_gm = self._oturum.baslangic_sayfasi_ac()
                    deger, _, _ = bul(self._sayfa_gm, "ddlTercihTuru", gm_metin)
                    s = self._oturum.postback(self._sayfa_gm, "ddlTercihTuru", deger)
                    if hata_mi(s):
                        sonuc["hata"] = "e-Okul sunucusu hata sayfası döndürdü."
                        return sonuc

                self._secili_gm = gm_metin
                self._sayfa_il = s
                self._secili_il = None
                self._sayfa_ilce = None
                sonuc["il"] = gecerli_secenekler(s, "ddlIl")
                return sonuc
            except Exception as e:
                logger.error(f"il_yukle hatası: {e}")
                sonuc["hata"] = str(e)
                return sonuc

    def ilce_yukle(self, gm_metin: str, il_metin: str) -> Dict[str, Any]:
        with self._lock:
            sonuc: Dict[str, Any] = {"ilce": []}
            try:
                if (
                    not self._oturum
                    or not self._sayfa_il
                    or self._secili_gm != gm_metin
                ):
                    # Önce GM adımını hazırla
                    self._lock.release()
                    try:
                        il_sonuc = self.il_yukle(gm_metin)
                    finally:
                        self._lock.acquire()
                    if "hata" in il_sonuc:
                        return {"ilce": [], "hata": il_sonuc["hata"]}

                assert self._oturum is not None and self._sayfa_il is not None
                deger, _, _ = bul(self._sayfa_il, "ddlIl", il_metin)
                if not deger:
                    sonuc["hata"] = f"İl bulunamadı: {il_metin}"
                    return sonuc

                s = self._oturum.postback(self._sayfa_il, "ddlIl", deger)
                if hata_mi(s):
                    sonuc["hata"] = "İlçeler yüklenirken sunucu hata sayfası döndürdü."
                    return sonuc

                self._secili_il = il_metin
                self._sayfa_ilce = s
                sonuc["ilce"] = gecerli_secenekler(s, "ddlIlce")
                return sonuc
            except Exception as e:
                logger.error(f"ilce_yukle hatası: {e}")
                sonuc["hata"] = str(e)
                return sonuc

    def okul_yukle(
        self, gm_metin: str, il_metin: str, ilce_metin: str
    ) -> Dict[str, Any]:
        with self._lock:
            sonuc: Dict[str, Any] = {"okul": []}
            try:
                if (
                    not self._oturum
                    or not self._sayfa_ilce
                    or self._secili_gm != gm_metin
                    or self._secili_il != il_metin
                ):
                    self._lock.release()
                    try:
                        ilce_sonuc = self.ilce_yukle(gm_metin, il_metin)
                    finally:
                        self._lock.acquire()
                    if "hata" in ilce_sonuc:
                        return {"okul": [], "hata": ilce_sonuc["hata"]}

                assert self._oturum is not None and self._sayfa_ilce is not None
                deger, _, _ = bul(self._sayfa_ilce, "ddlIlce", ilce_metin)
                if not deger:
                    sonuc["hata"] = f"İlçe bulunamadı: {ilce_metin}"
                    return sonuc

                s = self._oturum.postback(self._sayfa_ilce, "ddlIlce", deger)
                if hata_mi(s):
                    sonuc["hata"] = "Okullar yüklenirken sunucu hata sayfası döndürdü."
                    return sonuc

                sonuc["okul"] = gecerli_secenekler(s, "ddlOkul")
                return sonuc
            except Exception as e:
                logger.error(f"okul_yukle hatası: {e}")
                sonuc["hata"] = str(e)
                return sonuc
