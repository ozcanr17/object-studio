# AGENTS.md — Object Studio

## Proje ve kapsam
Object Studio, RPA Studio'dan bağımsız, genel amaçlı masaüstü GUI inceleme ve okunabilir test şablonu hazırlama laboratuvar aracıdır. Yalnızca kendi sentetik Java/GTK fixture uygulamalarımızla çalıştırılıp doğrulanır. Gerçek özel sistemlere, özel uygulamalara, özel ekranlara veya özel süreçlere bağlanma, bunları analiz etme veya manipüle etme yoktur. İnternet ve bulut hizmeti çalışma zamanında gerekli değildir.

## Sabit teknik kurallar
- Referans: RHEL 8.10 x86_64, Python 3.6.8, alternatif 3.11.7, Java/Javac 11.0.13, X11, GTK 3.22.30, PyAT-SPI 2.26, AT-SPI Core 2.28; PyQt5 5.15.0 depoda mevcut fakat kurulum doğrulanmamış. Ev VM'sinin değerlerini ayrıca ölç.
- Python 3.6 sözdizimiyle uyumlu kal; Python 3.7+ özelliklerini zorunlu tutma. `dataclasses` gibi ek bağımlılık isteyen özelliklerden kaçın. 3.11 uyumluluğunu ayrı test et. İşletim sistemi Python paketlerini bozma.
- Önce PyQt5; mevcut değilse ve kurulumu onaylanmamışsa GTK3 ile ilerle. İki büyük arayüzü aynı anda yazma. UI ve iş mantığı ayrılmalı. Seçimi architecture.md içinde kaydet.
- Python kaynak kodu derlemesiz çalışmalı. Java fixture yalnızca gerektiğinde ayrı derlenir. Uyumlu hazır bağımlılık kullan; çalışma sırasında ağ erişimi, CDN, telemetri yok.
- Veriye erişim başarısızlığını boş değer veya başarı olarak gizleme. Unsupported, unknown, unavailable ve false birbirinden farklıdır.
- Nesneye ait görüntülenen label ile teknik locator ve Python alias ayrı alanlar. PID, koordinat veya geçici ID kalıcı kimlik değildir. Belirsizlik varsa kullanıcıya bildir, tahmin ederek ilk eşleşmeyi seçme.
- Export işlemi varsayılan olarak preview; kullanıcı onayı olmadan mevcut dosya üzerinde değişiklik yapma. Manuel kodu koru; atomik yazım, çakışma bildirimi ve yedek oluşturma kullan. Sentetik fixture şablonları dışındaki otomasyon entegrasyonları kapsam dışı.
- Arayüz iş parçacığını uzun taramalarla bloke etme; iptal, hata ve boş durumları tasarla. Gizli ve keşfedilmemiş nesneleri ayırt et.
- Test fixture dışında accessibility olayları toplama veya gözlemleme yok. JVM attach/instrumentation, özel uygulama incelemesi veya güvenlik ayarlarını gevşetme yok.

## Çapraz platform kuralları (v0.3)
- Windows geliştirme ve birinci sınıf hedef platformdur. Windows sürümü ve mimarisi envanterle doğrulanır. RHEL 8.10 ikinci hedef; CentOS uyumluluğu ayrıca test edilir, otomatik varsayılmaz.
- Ortak PyQt5 5.15.0 API alt kümesi. Windows Python 3.11 ile uyumlu hazır 5.15.x paketi seç; tam sürümleri platforma göre sabitle. RHEL için Python 3.6 uyumlu kod zorunlu. GTK3 sadece Linux fixture / gerektiğinde PoC, ikinci ürün UI'ı oluşturma.
- `specs/PLATFORMS.md` önceliklidir. İşletim sistemine özgü modüller sadece ilgili platformda yüklenir. UI, model, export ortak kalır.
- Windows'ta yalnızca harness tarafından başlatılan kendi Qt/Swing sentetik fixture'larında gerçek accessibility gözlemi yap. Windows Java erişilebilirliği ayrıca doğrulanır; mock sonuç gerçek keşif sayılmaz. Her platform ve fixture için ayrı capability/status.
- Örnek fonksiyon ve katalog çıktıları yalnızca sentetik fixture'lar içindir. Gerçek özel sistemler veya bunlara özgü uyumluluk ve manipülasyon kapsam dışıdır.
- Windows ve Linux için ayrı başlangıç komutu, test kanıtı ve offline bağımlılık manifesti üret. Windows bağımlılıklarını Linux'a taşınabilir varsayma.

## Çalışma disiplini
`specs/` belgeleri kabul kriterleridir. Her değişiklikte uygun testleri çalıştır. Gerçek test sonuçlarını `docs/handoff.md` dosyasına yaz. Gerekli onay olmadan sudo, paket kurulumu, git push, dış veri aktarımı yapma. Yeni özellik için gereksiz abstraction oluşturma. Kapsam değişikliklerini belgeye işle. Kullanıcıya son teslimde nasıl açıp doğrulayacağını kısa komutlarla anlat.
