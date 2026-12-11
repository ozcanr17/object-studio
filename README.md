# Object Studio — Windows + Linux başlangıç paketi (v0.3)

Bu paket bir geliştirme görevi, ürün şartnamesi ve kontrol araçlarıdır; henüz çalışan Object Studio değildir. Tek kaynak ağacı, iki masaüstü platformu. Genel amaçlı, yalnızca kendi sentetik laboratuvar uygulamalarında geliştirme ve doğrulama; gerçek özel sistemlere entegrasyon kapsam dışıdır.

## Windows'ta başla
1. ZIP'i bir çalışma klasörüne çıkar. Codex'te bu klasörü proje olarak aç.
2. PowerShell'de isteğe bağlı `powershell -NoProfile -File .\tools\check_environment.ps1` çalıştır. Yerel yürütme politikası engellerse politikayı değiştirme; kontrol komutlarını ayrı ayrı çalıştır.
3. Codex'e `START_CODEX.md` dosyasını ana görev olarak ver. Tüm `specs/` ve `AGENTS.md` dosyalarını okumasını iste.
4. Codex önce Java Swing ve Qt sentetik fixture'larını ve ortak arayüzü geliştirir; gerçek erişim ve simülasyon ayrılır.
5. Evdeki RHEL/CentOS VM'ye kaynakları onaylı yerel yöntemle kopyala. `bash tools/check_environment.sh` ile ortamı ölç. VM testleri tamamlanmadan Linux uyumluluğu doğrulandı denmez.

## Hedef
Windows: Python 3.11.7, PyQt5 5.15.x (5.15.0 API tabanı), Java 11, Windows erişilebilirlik API'leri. RHEL: 8.10 x86_64, Python 3.6.8, alternatif 3.11.7, PyQt5 5.15.0 mevcut depoda; GTK3/PyAT-SPI mevcut referans ortamında. Ev VM ve Windows ayrıca doğrulanacak.

## Belgeler
- START_CODEX.md — ana görev
- AGENTS.md — kalıcı kurallar
- specs/PRODUCT_SPEC.md — özellikler, UI ve export
- specs/PLAYGROUND.md — sentetik test uygulamaları
- specs/PLATFORMS.md — ortak mimari ve iki platformda test
- specs/ACCEPTANCE.md — kabul kriterleri
- tools/check_environment.ps1 ve .sh — salt okunur geliştirme ortamı envanteri

Python kaynak kodu build gerektirmeyecek. Java test fixture'ının derlenmesi ayrıdır. Kurulum/bağımlılık izinleri gerekli olabilir. Windows ve Linux için ayrı bağımlılık setleri tutulacak; Windows venv'i Linux'a kopyalanmayacak. Bu pakette gerçek uygulama veya kurulmuş bağımlılıklar yoktur.
