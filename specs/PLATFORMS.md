# Windows + Linux mimarisi

Bu belge diğer dokümanlardaki yalnız Linux geliştirme varsayımlarını günceller. Kapsam: bağımsız sentetik masaüstü laboratuvarları.

## Ortak kaynak ağacı
```
main.py
start.ps1
start.sh
object_studio/
  ui/              # PyQt5, ortak temalar ve paneller
  model/           # component, scope, capability
  capture/         # fixture oturum yönetimi, snapshot/merge
  export/          # katalog, alias, preview, generated sections
  fixtures/        # yalnızca kendi fixture kayıtları
  platforms/       # platform seçimi ve fixture adaptörleri
playground/
  java/src/
  java/build.ps1
  java/build.sh
  qt/
  gtk/
requirements/
  windows.txt
  linux.txt
  offline.md
specs/
tools/
tests/unit/
tests/integration/
tests/gui/
docs/
```
Dizin öneridir, MVP'yi gereksiz dosyalarla şişirme.

## Platform matrisi
| Katman | Windows | RHEL 8.10 |
|---|---|---|
| Runtime | CPython 3.11.7 hedef | 3.6.8 taban, 3.11.7 ayrı test |
| UI | PyQt5 5.15.x, 5.15.0 API | PyQt5 5.15.0, kurulum doğrulanacak |
| Sentetik fixture erişimi | Windows UI Automation; Java Accessibility ayrı doğrulama | AT-SPI/PyAT-SPI; Java ATK Wrapper ayrı doğrulama |
| Fixture | Java 11 Swing, Qt | Java 11 Swing, Qt, isteğe bağlı GTK3 |
| Kalıcı format | JSON/SQLite, UTF-8 | Aynı şema |
| Export | Jython 2.7 uyumlu sentetik katalog | Aynı içerik |

Windows sürümü ve gerçek JDK/Python/Qt kurulumlarını ölç. PyQt5 sürümünün Windows wheel'i ve Python ABI uyumunu test et, sürümleri belgeye yaz. RHEL Python 3.6 için uygun RPM tercih et; 3.11 altında sistem paketlerinin çalışacağını varsayma. PyQt lisansının hedef kullanım için uygunluğu doğrulanmadan dağıtım kararı alma. Qt yoksa Linux'ta GTK3 ile yalnızca sınırlı PoC, ortak nihai UI yine Qt.

## Ayrımlar
- Ortak veride PID, pencere handle, accessibility object path, koordinat gibi geçici değerleri kalıcı kimlik olarak kullanma. Fixture referansları, scope ve label farklı alanlardır.
- Capability: destekleniyor / desteklenmiyor / bilinmiyor / hata. Windows ve Linux sonuçları eşit varsayılmayacak. Java Swing ile Qt erişilebilirliği ayrı ölçülür. Modeldeki renk ile ekrandaki renk ayrı.
- Fixture oturumu yalnız uygulamanın kendi başlattığı yerel test örnekleriyle sınırlı. Simülasyon ayrı işaretlenir. Kapsam dışı pencerelerin keşfi/etkileşimi yapılmaz.
- pathlib/os.path, UTF-8 ve platform bağımsız dosya işlemleri; Windows yol ayracı, satır sonu, dosya kilidi ve izinler için test. Alias Python 2.7 uyumlu olmalı.

## Doğrulama ve taşıma
Windows'ta GUI gerçekten açılıp test edilir. Ev VM'sine yalnızca proje kaynakları ve uygun bağımlılık manifestleri taşınır; gerekirse yerel paylaşımlı klasör veya manuel arşiv. Venv, __pycache__, gerçek ortam bilgileri ve gizli dosyaları pakete koyma. SSH zorunlu değil. Linux'ta GUI ve fixture erişim testleri yeniden çalıştırılır; VM erişimi yoksa NOT RUN. Her iki platformda offline smoke test ve ortak export byte/normalizasyon karşılaştırması. Gerçek özel sisteme kurulum veya entegrasyon bu planın konusu değildir.
