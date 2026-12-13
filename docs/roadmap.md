# Yol haritası

| Aşama | Teslim |
|---|---|
| Laboratuvar | Bağımsız Qt ve Swing fixture’ları, Java 11 hedefli build, GTK karşılaştırma fixture’ı |
| Ortak çekirdek | Platforma özgü erişim, kapsamlı katalog, alan bazlı gözlem durumu, UTF-8 JSON ve deklaratif kod |
| Masaüstü MVP | Pick, Scan, Live Capture, merge, Repository, seçenekler, önizleme ve açık/koyu temalı Qt UI |
| Windows doğrulaması | Gerçek Qt UIA ve Swing JAB, masaüstü akışları, 1280×720 ve %150 ölçekleme, Jython 2.7.4, kaynak başlatma |
| Hedef Linux doğrulaması | RHEL 8.10 ve CentOS VM’de envanter, Python 3.6 ve 3.11, AT-SPI, Swing köprüsü, GTK ve Qt masaüstü testleri |
| Ek kanıt | Fiziksel 4K ekran ve hedef VM’de Qt export karşılaştırması |


## Açık kaynak bakım planı

| Öncelik | Hedef | Tamamlanma ölçütü |
|---|---|---|
| 1 | Tekrar üretilebilir kaynak sürümü | Windows ve Linux birim testleri, sentetik örneklerle ilk çalıştırma rehberi ve doğrulanmış değişiklik notları |
| 2 | Erişilebilirlik uyumluluğu | Qt, JavaFX ve Swing için sürüm, sağlayıcı ve işlem bazında kanıt. AT-SPI ve sentetik model çıktıları ayrı |
| 3 | Katalog uyumluluğu | Python 3.6 ve SikuliX/Jython için bilinen katalogların yükleme ve dışa aktarma regresyonları |
| 4 | Topluluk geri bildirimi | Dış kullanıcıların tekrarlayabildiği hata raporları, herkese açık çözüm ve inceleme geçmişi |
| 5 | Çevrimdışı sürüm süreci | Dağıtılan bağımlılıklar için lisans bildirimleri, kaynak erişimi, manifest ve SHA-256 doğrulaması |

Pull request incelemeleri, hata sınıflandırması ve sürüm notları bakımın kayıtlarını oluşturur. Süreçte oluşan gerçek kullanım, uyumluluk raporları ve dış katkılar sonraki sürümlere yön verir.
