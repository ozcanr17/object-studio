# Object Studio devir notu

Güncel durum 12 Aralık 2026. Önce [README.md](../README.md), ardından değiştireceğiniz katman için [mimari](architecture.md) veya [veri sözleşmesi](objects_format.md). Önceki teslimlerin ayrıntılı test kayıtları Git geçmişinde ve yerel `.evidence/` klasöründe bulunur.

## Amaç ve kapsam

Object Studio, kendi başlattığı sentetik masaüstü örneklerini inceleyen, çevrimdışı çalışabilen bir PyQt5 uygulamasıdır. Windows’ta Qt için UI Automation, Swing ve AWT için Java Access Bridge, Linux’ta AT-SPI kullanır. Qt ve Swing test işlemleri, tekil seçici doğrulaması ve geçici yerel örnek oturumu üzerinden yürür. AWT keşif ve okuma kapsamındadır. [Çevrimdışı AI ve geliştirici notu](offline_ai_handoff.md)

## Kullanım

- Windows’ta `start.bat`, Linux grafik oturumunda `./start.sh`. Çevrimdışı arşivler hazır çalışma ortamı ve derlenmiş Java örnekleri içerir. [Paketler](offline_packages.md)
- **Örneği Aç** ile başlayın. Ctrl+1 tek bileşen, Ctrl+2 canlı tarama, F1 yardım. **Ayarlar → Dil** ile Türkçe veya İngilizce seçilir. Kaynak etiketleri ve değerleri özgün dilinde kalır.
- Sol alttaki düğme ağaç ve tabloyu değiştirir. Tablo ilk açılışta %60, ayrıntılar %40 yer kaplar. Görünümlerin en son ayırıcı konumları ayrı saklanır.
- Çıktıda her bileşen bir Python değişkenidir. Alanlar ve uzun listeler girintili satırlara ayrılır. Dosyanın sonundaki `OBJECTS["components"]` bu değişkenlere başvurur. Önizlemede ada göre bileşene gidilebilir. Kaydetme tamamlandığında dosya yolu ve klasör açma düğmesi görünür. [Alanlar ve çakışma davranışı](objects_format.md)
- **Dışa Aktar → Alan kapsamı**, varsayılan olarak **Temel alanlar** ile 25 alan veya alan grubu taşır. Teknik seçici, kimlik adayları, anlık adres, görsel sıra ve mevcut kontrol durumu dahildir. **Tüm alanlar** ayrıntılı katalog üretir. **Alanları seç → Alanları Düzenle…** ile tam seçenekler, tablo hücreleri, Apply doğrulaması veya ham sağlayıcı alanları eklenebilir. Temel ve tam profiller katalog olarak tekrar açılır. [Alan sözleşmesi](objects_format.md)
- **Kaydırılabilir açılır liste**, popup kaydırma davranışı doğrulanmış Qt ve Swing örneklerinde ayrı tür olarak filtrelenebilir. Teknik rol `combobox` kalır. Python 2.7/Jython istemcisi güncel seçenekleri çalışırken okuyabilir.
- **İşlem Geçmişi → Karşılaştırma** altında mevcut veya kayıtlı bir kataloğu referans alın. İşlem ve tekrar okuma sonrasında **Karşılaştır** ile farkı inceleyin. Gözlem durumları ile önceki ve sonraki değerler JSON raporuna girer.
- Qt **Graphics** sekmesindeki **Geometry canvas**, çizim yüzeyinden dört renk değeri sağlar. Daire rengini değiştirip yeniden okuyarak kontrol edin. **Reset Shapes** başlangıç görüntüsünü geri getirir. Panel içindeki şekiller ayrı erişilebilirlik düğümleri değildir.

## Doğrulama

| Kontrol | Durum ve kanıt |
|---|---|
| Windows Qt ve Swing gerçek masaüstü | PASS. Tarama ve seçim, tablo ayırıcı oranı ve kayıt, dil değiştirme, canlı işlemler, 64 seçenek, tam tablo, vurgu ve 84 bileşenli dışa aktarım ve geri açma. [GUI günlüğü](../.evidence/windows-bilingual-awt.log) · [İngilizce Inspector](../.evidence/windows-inspector-english.png) |
| Windows standart AWT | PASS. Proje içi JDK 11 ile sentetik AWT penceresi Java Access Bridge üzerinden keşfedildi. `Name` alanından `Sample` okundu. `Choice` seçenekleri ve Canvas içindeki çizim bu gözlemde desteklenmedi. [AWT ekranı](../.evidence/windows-inspector-awt.png) |
| Katalog ve çizim farkı | PASS. Gerçek Qt fixture’ında dondurulan referansa göre daire rengi `#2c63cf` → `#ee923e` tek kaynak farkı olarak bulundu. Sıfırlama ve yeniden okuma başlangıç rengini doğruladı. JSON raporu kopyalandı. 84 bileşenli kayıt tekrar açıldı ve kendisiyle karşılaştırıldığında sıfır fark verdi. [Masaüstü günlüğü](../.evidence/windows-catalog-comparison.log) · [Önce ve sonra](../.evidence/windows-fixture-comparison.png) |
| Seçimli dışa aktarma | PASS. Gerçek Qt örneğinden etiket, seçenekler ve tek bir UIA alanı seçilerek kaydedildi. Dosya içeriği seçilen üç yolla bire bir eşleşti. Dil ipuçları, klavyeyle ve aramayla seçim ile %150’de kaydırma doğrulandı. Dört alanlı Unicode örneği CPython 2.7 ve SikuliX Jython ile okundu. [Windows](../.evidence/windows-selective-export.log) · [%150](../.evidence/windows-selective-export-150.log) · [Örnek modül](../.evidence/selective-export-demo/inventory_fields_objects.sikuli/inventory_fields_objects.py) |
| Temel katalog ve kaydırılabilir açılır liste | PASS. Windows masaüstünde varsayılan profil, kayıt ve yeniden açma doğrulandı. Qt ve Swing’in yerel popup kaydırması doğrulandı. 84 bileşenli temel katalog 193.320 bayt, aynı gözlemin tam kataloğu 2.083.142 bayt. Yeniden açılan katalogda seçiciler, kimlik adayları ve görsel sıra korundu. [GUI günlüğü](../.evidence/windows-core-profile.log) · [Önizleme ekranı](../.evidence/windows-export-readable-preview.png) · [Temel katalog](../.evidence/core-export-demo/playground_objects.sikuli/playground_objects.py) |
| Okunabilir dışa aktarma | PASS. Gerçek Windows masaüstünde önizleme, bileşene atlama, diff ve kayıt doğrulandı. 84 bileşenli tam çıktıda en uzun satır 100 karakterdi. Tam ve seçimli çıktılar CPython 2.7 ve SikuliX Jython ile okundu. %150’de eski dosyanın aynı konuma yeniden yazıldığı, eski kopyanın yedeklendiği ve yönetilen bölüm dışındaki notun korunduğu doğrulandı. [Windows](../.evidence/windows-readable-export.log) · [%150 taşıma](../.evidence/windows-readable-export-migration.log) · [Kayıt ekranı](../.evidence/windows-readable-export-150.png) |
| Windows %150 | PASS. Ana pencere, yardım ve karşılaştırma paneli Qt yüksek DPI ortamında açıldı. [Ölçek günlüğü](../.evidence/windows-catalog-comparison-150.log) · [Koyu tema](../.evidence/windows-comparison-150.png) |
| Python ve katalog | CPython 3.6.8, 3.11.7 ve Ubuntu WSL’de 21 birim test geçti. Temel katalog seçici ve sıralamayı korudu. Seçimli çıktıda eksik anahtar, `False`, sağlayıcı hücre durumu ve eski katalog davranışı sınandı. Çok satırlı ve parçalı çıktıların Unicode, uzun dizeler, kaçışlar ve iç içe veriyle kayıpsız okunması doğrulandı. |
| Ekran görüntüsü gerektirmeyen betik | CPython 2.7 ve SikuliX Jython 2.7.2 ile gerçek Qt ve Swing örneklerinde metin yazma, okuma, aktarma, silme, onay durumu, liste, sekme, tablo hücresi ve ekran sınırı doğrulandı. [CPython](../.evidence/windows-fixture-operations-27.log) · [Jython](../.evidence/windows-fixture-operations-jython.log) |
| Temel katalog ile çalışan betik | CPython 2.7 ve SikuliX Jython 2.7.2, temel çıktının seçicilerini kullanarak sentetik Qt ve Swing’de metin değiştirdi ve sildi, onay kutusunu okudu ve değiştirdi, 64 güncel seçeneği okuyup sonuncusunu seçti, bir tablo hücresi okudu. [CPython](../.evidence/windows-core-profile-client-27.log) · [Jython](../.evidence/windows-core-profile-client-jython.log) |
| Çevrimdışı paketler | Windows paketindeki `start.bat` gerçek pencereyi açtı. Paket içi çalışma ortamıyla Qt metin yazma ve okuma çalıştı. Linux paketi Ubuntu WSL X11’de açıldı ve 84 kayıt okudu. Hedef RHEL 8.10 ve CentOS grafik oturumlarında AT-SPI doğrulanmadı. [Windows](../.evidence/windows-bilingual-package.log) · [Linux](../.evidence/linux-bilingual-package.log) |

Kaynak değişikliğinden sonra `python -m unittest discover -s tests -q` çalıştırın. Windows masaüstü için `python -m tests.windows_gui --objects-evidence` kullanın. Python 2.7/Jython istemcisi için `tests/fixture_27.py` Qt ve Swing örneklerine karşı çalışır. Java kaynakları değiştiyse önce `playground/java/build.ps1` veya `playground/java/build.sh` ile JDK 11 artefaktını oluşturun.

## Kalan doğrulama ve geliştirme

1. RHEL 8.10 ve CentOS üzerinde Qt başlangıcını, AT-SPI erişimini ve her Java/GTK örneğini ayrı doğrulayın. Bir köprü bulunmadığında bunu desteklenmeyen özellikten ayırın.
2. Standart AWT için kapsamı genişletirken uygulama değişikliğini ve erişilebilirlik değerini bir sentetik örnek üzerinde bağımsız gözlemlerle test edin. AWT yazma kanalı henüz yok. Özel çizim, tam piksel görünümü ve bir öğenin başka pencereyle kapanması erişilebilirlik verisinden kesin çıkarılamaz.
3. Yeni arayüz metinlerini aynı değişiklikte Türkçe ve İngilizce güncelleyin. Ham erişilebilirlik verileri, katalog adları ve kullanıcı açıklamaları kaynak dilde kalır.

