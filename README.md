# e-Okul Boş Kontenjan Takip Uygulaması

Lise nakil dönemlerinde MEB e-Okul sayfasındaki boş kontenjan bilgilerini belirli aralıklarla arka planda kontrol eden ve kontenjan açıldığında bildirim gönderen masaüstü uygulaması.

Ana sürüm **C# (.NET 9 WPF)** ile geliştirilmiştir; repoda ek olarak **Python (PyQt6)** sürümü de yer alır.

---

## Özellikler

- **Çift Sorgu Motoru:**
  - **Düz İstek (HTTP / ViewState) (Varsayılan):** Tarayıcı başlatmadan doğrudan MEB e-Okul form akışını sorgular.
  - **Chromium Tarayıcı Modu (İsteğe Bağlı):** Ayarlardan seçilebilir. Chromium ikilisi `%LOCALAPPDATA%\E-Okul Checker\chromium` klasörüne indirilebilir. Not: Bu mod arka planda Python ve `playwright` paketini çağırır.
- **Sınıf Bazlı Filtreleme:** Her okul için ayrı ayrı `9`, `10`, `11` ve `12. Sınıf` seçimi yapılabilir; yalnızca seçili sınıflarda kontenjan açıldığında uyarı verilir.
- **Bildirim Seçenekleri:** Windows sistem bildirimi, uygulama içi özet penceresi ve kapatılana kadar her 2,5 saniyede bir uyarı veren sesli/yanıp sönen alarm penceresi.
- **Sistem Tepsisi ve Tek Örnek (Single-Instance):** Pencere kapatıldığında uygulama sistem tepsisinde çalışmaya devam eder; yeniden açıldığında mevcut pencere öne getirilir.
- **Başlangıçta Çalıştırma (C#):** Etkinleştirildiğinde çalıştırılabilir dosyanın sabit bir kopyası `%LOCALAPPDATA%\E-Okul Checker\bin` altına alınır.
- **Tema ve Kayıtlar:** Açık/koyu tema geçişi ve dosyaya aktarılabilen işlem geçmişi.

---

## Kullanım

1. Uygulamayı açıp **Okul Ekle** sekmesine geçin.
2. Lise türü, il, ilçe ve okul seçimini yapın.
3. Takip etmek istediğiniz sınıfları işaretleyip okulu listeye ekleyin.
4. Kontrol aralığını ve bildirim tercihlerini **Ayarlar** bölümünden düzenleyin.

---

## Kurulum ve Derleme

### C# (.NET 9 WPF) - Ana Sürüm
Tek dosya (self-contained) Windows çalıştırılabilir dosyası üretmek için:

```powershell
cd csharp_versiyonu
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true
```

Chromium tarayıcı modunu kullanmak isterseniz sistemde Python ve `playwright` kurulu olmalıdır:

```powershell
pip install playwright
```

### Python (PyQt6) - Alternatif Sürüm

```powershell
cd python_versiyonu
pip install PyQt6 PyQt6-WebEngine
# İsteğe bağlı (Chromium modu için):
# pip install playwright
python main.py
```

---

## Proje Yapısı

```text
eokul-kontenjan-takip/
├── csharp_versiyonu/          # .NET 9 WPF ana masaüstü uygulaması
│   ├── Assets/                # Uygulama ve sistem tepsisi ikonları
│   ├── Models/                # Okul, sınıf kontenjanı ve ayar modelleri
│   ├── Services/              # HTTP/Chromium sorgu, indirme, depolama ve başlangıç servisleri
│   ├── AlertWindows.cs        # Alarm, EULA ve sıfırlama pencereleri
│   ├── MainWindow.xaml        # WPF arayüz tanımı
│   ├── MainWindow.xaml.cs     # Sistem tepsisi, zamanlayıcı ve etkileşim mantığı
│   └── UiIcons.cs             # Vektör ikon tanımları
└── python_versiyonu/          # Python + PyQt6 + PyQt6-WebEngine alternatif sürüm
    ├── assets/                # Uygulama ikonları
    ├── core/                  # HTTP/Chromium istemci, depolama, ayar ve başlangıç modülleri
    ├── ui/                    # PyQt6 ana pencere, diyaloglar ve tema dosyaları
    └── main.py                # Giriş noktası
```

---

## Yasal Uyarı

Bu yazılım yalnızca halka açık e-Okul kontenjan bilgilerinin kişisel takibini kolaylaştırmak için geliştirilmiştir. Milli Eğitim Bakanlığı (MEB) veya e-Okul ile resmi bir bağı yoktur.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.
