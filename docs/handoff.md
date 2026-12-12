# Object Studio devir notu

Güncel durum 12 Aralık 2026. Önce [README.md](../README.md), ardından değiştireceğiniz katman için [mimari](architecture.md) veya [veri sözleşmesi](objects_format.md). Önceki teslimlerin ayrıntılı test kayıtları Git geçmişinde ve yerel `.evidence/` klasöründe bulunur.

## Amaç ve kapsam

Object Studio, kendi başlattığı sentetik masaüstü örneklerini inceleyen, çevrimdışı çalışabilen bir PyQt5 uygulamasıdır. Windows’ta Qt için UI Automation, Swing ve AWT için Java Access Bridge, Linux’ta AT-SPI kullanır. Qt ve Swing test işlemleri, tekil seçici doğrulaması ve geçici yerel örnek oturumu üzerinden yürür. AWT keşif ve okuma kapsamındadır. [Çevrimdışı AI ve geliştirici notu](offline_ai_handoff.md)

## Kullanım

- Windows’ta `start.bat`, Linux grafik oturumunda `./start.sh`. Çevrimdışı arşivler hazır çalışma ortamı ve derlenmiş Java örnekleri içerir. [Paketler](offline_packages.md)
- **Örneği Aç** ile başlayın. Ctrl+1 tek bileşen, Ctrl+2 canlı tarama, F1 yardım. **Ayarlar → Dil** ile Türkçe veya İngilizce seçilir. Kaynak etiketleri ve değerleri özgün dilinde kalır.
- Sol alttaki düğme ağaç ve tabloyu değiştirir. Tablo ilk açılışta %60, ayrıntılar %40 yer kaplar. Görünümlerin en son ayırıcı konumları ayrı saklanır.
- Çıktıda her bileşen tek satırlık bir Python değişkenidir. Dosyanın sonundaki `OBJECTS["components"]` bu değişkenlere başvurur. Eski Python ve JSON katalogları güvenli AST veya JSON yükleme yoluyla açılır. [Alanlar ve çakışma davranışı](objects_format.md)

## Doğrulama

| Kontrol | Durum ve kanıt |
|---|---|
| Windows Qt ve Swing gerçek masaüstü | PASS. Tarama ve seçim, tablo ayırıcı oranı ve kayıt, dil değiştirme, canlı işlemler, 64 seçenek, tam tablo, vurgu ve 84 bileşenli dışa aktarım ve geri açma. [GUI günlüğü](../.evidence/windows-bilingual-awt.log) · [İngilizce Inspector](../.evidence/windows-inspector-english.png) |
| Windows standart AWT | PASS. Proje içi JDK 11 ile sentetik AWT penceresi Java Access Bridge üzerinden keşfedildi. `Name` alanından `Sample` okundu. `Choice` seçenekleri ve Canvas içindeki çizim bu gözlemde desteklenmedi. [AWT ekranı](../.evidence/windows-inspector-awt.png) |
| Python ve katalog | CPython 3.6.8 ve 3.11.7 ile 15 birim test geçti. Katalog okuma testleri eski biçim, yinelenen değişken ve ifadenin veri olarak reddini kapsıyor. |
| Linux | Önceki çevrimdışı paket Ubuntu WSL X11’de açıldı. Hedef RHEL 8.10 ve CentOS grafik oturumlarında AT-SPI bu teslimde doğrulanmadı. [Ortam](environment.md) · [Kabul ölçütleri](../specs/ACCEPTANCE.md) |

Kaynak değişikliğinden sonra `python -m unittest discover -s tests -q` çalıştırın. Windows masaüstü için `python -m tests.windows_gui --objects-evidence` kullanın. Python 2.7/Jython istemcisi için `tests/fixture_27.py` Qt ve Swing örneklerine karşı çalışır. Java kaynakları değiştiyse önce `playground/java/build.ps1` veya `playground/java/build.sh` ile JDK 11 artefaktını oluşturun.

## Kalan doğrulama ve geliştirme

1. RHEL 8.10 ve CentOS üzerinde Qt başlangıcını, AT-SPI erişimini ve her Java/GTK örneğini ayrı doğrulayın. Bir köprü bulunmadığında bunu desteklenmeyen özellikten ayırın.
2. Standart AWT için kapsamı genişletirken uygulama değişikliğini ve erişilebilirlik değerini bir sentetik örnek üzerinde bağımsız gözlemlerle test edin. AWT yazma kanalı henüz yok. Özel çizim, tam piksel görünümü ve bir öğenin başka pencereyle kapanması erişilebilirlik verisinden kesin çıkarılamaz.
3. Yeni arayüz metinlerini aynı değişiklikte Türkçe ve İngilizce güncelleyin. Ham erişilebilirlik verileri, katalog adları ve kullanıcı açıklamaları kaynak dilde kalır.

Codex için proje talimatları, isteğe bağlı üç beceri, yerel keşif ve token ölçümü [geliştirme akışında](workflow.md) yer alır.
