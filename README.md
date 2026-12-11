# Object Studio

Object Studio, projedeki bağımsız sentetik masaüstü fixture’larını erişilebilirlik üzerinden inceleyen ve okunabilir test şablonları üreten yerel bir Qt uygulamasıdır. Windows x64 üzerinde Qt ve Swing keşfi doğrulandı. Aynı kaynak ağacı Linux için AT-SPI adaptörü ve başlangıç komutu içerir. RHEL 8.10 ile CentOS masaüstü doğrulaması hedef VM’lerde yapılacak.

## Windows’ta açın

Hazırlanmış geliştirme klasöründe PowerShell veya Komut İstemi üzerinden `start.bat` çalıştırın.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](docs/offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. İsteğe bağlı Swing fixture’ını yeniden derlemek için JDK 11 ile `playground/java/build.ps1` veya `playground/java/build.sh` çalıştırılır.

1. **Qt örnek uygulaması** için **Örneği Aç** ve ardından **Pencereyi Tara** düğmesine basın. Önceden kaydedilmiş bir liste için doğrudan **Katalog Aç** kullanılabilir.
2. **Bileşenler** tablosunda arayın, türe göre süzün veya sütun başlıklarıyla sıralayın. **Python adı** hücresine çift tıklayın ya da seçili satırda F2’ye basın. **Ayrıntılar** ile özellikler, seçenekler ve teknik seçici açılır.
3. **Tıklayarak Seç** ile örnek pencereden tek bir bileşeni bulun. **Canlı Tarama** açıkken sekmelerde gezinin veya listeyi kaydırın. Ardından **Taramayı Durdur** ve **Listeye Ekle** seçeneklerini kullanın.
4. Ctrl veya Shift ile satırları seçip **Seçilenleri Dışa Aktar** düğmesine basın. **Klasör Seç** ile değişiklikleri inceleyin ve **Dosyaları Kaydet** ile onaylayın.

Adım adım açıklamalar için **Yardım** sayfasını veya F1’i kullanın.

## Linux’ta açın

```bash
bash tools/check_environment.sh
OBJECT_STUDIO_PYTHON=python3.6 bash start.sh
```

Qt, Swing ve isteğe bağlı GTK fixture’ları için ilgili yorumlayıcı ve erişilebilirlik paketleri [Linux bağımlılıklarında](requirements/offline.md) listelenir.

## Doğrulayın

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui
```

Windows GUI testi etkileşimli masaüstü ve derlenmiş Swing fixture’ı gerektirir. Yalnız proje fixture’larını başlatır ve ekran görüntülerini yerel `.evidence/` klasörüne alır. Canlı erişim kanıtı ve platform durumları [handoff belgesinde](docs/handoff.md), mimari [architecture.md](docs/architecture.md) dosyasındadır.
