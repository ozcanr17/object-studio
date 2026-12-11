# Object Studio

Object Studio, projedeki bağımsız sentetik masaüstü fixture’larını erişilebilirlik üzerinden inceleyen ve okunabilir test şablonları üreten yerel bir Qt uygulamasıdır. Windows x64 üzerinde Qt ve Swing keşfi doğrulandı. Aynı kaynak ağacı Linux için AT-SPI adaptörü ve başlangıç komutu içerir. RHEL 8.10 ile CentOS masaüstü doğrulaması hedef VM’lerde yapılacak.

## Windows’ta açın

Hazırlanmış geliştirme klasöründe PowerShell veya Komut İstemi üzerinden `start.bat` çalıştırın.

```powershell
.\start.bat
```

Yeni ve çevrimdışı ortamlar için [kurulum belgesini](docs/offline_setup.md) kullanın. Uygulama Python kaynaklarından başlar. İsteğe bağlı Swing fixture’ını yeniden derlemek için JDK 11 ile `playground/java/build.ps1` veya `playground/java/build.sh` çalıştırılır.

1. **Qt Component Playground**’ı seçip **Launch**’a basın.
2. **Scan Window** ile açık pencereyi okuyun. **Pick Element**’ı seçip fixture’da bir kontrole tıklayın.
3. **Live Capture** açıkken fixture sekmelerinde gezinin. Uzun listenin görünür seçeneklerini toplamak için listeyi kaydırın. **Stop Capture** sonrasında gelen değişiklikleri inceleyip **Apply Merge**’e basın.
4. **Explorer**’da Ctrl veya Shift ile nesne seçin, **Inspector**’da alias’ı düzenleyin. **Export Selected** veya **Generate Project** ile kodu inceleyin. **Destination** ile diff alın ve **Save Export** ile onaylayın.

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
