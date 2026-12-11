# Ürün gereksinimleri — Object Studio

Windows + Linux için `PLATFORMS.md` ekini uygula. Ortak PyQt5 UI ve ayrı platform fixture doğrulamaları bu sürümde zorunlu hedeflerdir.

## 1. Amaç
Bağımsız, offline, derlemesiz Python GUI aracı. Genel amaçlı sentetik masaüstü test uygulamalarında erişilebilir nesneleri keşfetme, inceleme, kataloglama ve okunabilir örnek test tanımları üretme. Bir IDE veya kapsamlı test orchestrator değildir. Bu plan özel sistem entegrasyonu içermez.

## 2. Arayüz / UI-UX
- Modern, sakin, profesyonel masaüstü görünümü; açık/koyu tema, okunabilir font, dengeli boşluk, yüksek kontrast, 4K ve DPI ölçekleme; 1280x720'de de erişilebilir temel işlemler.
- Üst toolbar: Fixture seç, Pick Element, Scan Window, Live Capture, Repository, Export Selected, Generate Project.
- Sol panel: pencere/sekme/panel/label/type hiyerarşisi; arama, rol filtresi, seçilebilir nesneler, çoklu seçim, keşif durumları.
- Orta panel: seçili sentetik pencerenin önizlemesi veya fixture görünümü; seçim vurgusu; erişilebilirlik bilgisi bulunmadığında açıklayıcı boş durum.
- Sağ panel: görünür label, rol, sınıf (backend sunuyorsa), değer, enabled/visible/selected, renk bilgisi (kaynağı ve sınırlaması belirtilmiş), seçenekler, locator doğrulaması, düzenlenebilir alias. Salt okunur ile düzenlenebilir alanlar farklı görünsün.
- Alt panel: kod önizleme, dosya değişiklikleri, capture log ve validation. Status bar: aktif backend, fixture, keşfedilen/seçilen nesne sayısı, çakışma sayısı.
- Klavye kısayolları, tooltip, seçili nesne highlight, hata mesajları, uzun işlemler için ilerleme/iptal. Gereksiz dialog ve görsel kalabalık yok. Splitter boyutları ve tema tercihleri yerel saklanabilir.

## 3. Capture akışları (yalnızca sentetik fixture)
- Pick Element: fixture'ın seçili bileşeninin inceleme görünümü; kapsam dışı pencereye geçildiğinde yakalamayı durdur.
- Scan Window: fixture'ın erişilebilir tüm mevcut bileşenlerini tek işlemde listele. Henüz yaratılmamış lazy tab bileşenlerine erişim garantisi yok.
- Live Capture: kullanıcı fixture sekmelerini/menülerini gezinirken yalnızca fixture kaynaklı erişilebilirlik değişikliklerini topla. Start/Stop, keşfedilen sekmeler ve birleştirme önizlemesi. Yinelenen kayıtları ayıkla. Hidden, visible, not-yet-discovered ve unavailable ayrı.
- Compare/Merge: yeni snapshot ile katalog arasındaki farkı göster; alias ve elle düzenlenen açıklamaları koru.

## 4. Bileşen modeli ve fixture doğrulaması
| Tür | Gösterilecek bilgiler ve laboratuvar davranışı |
|---|---|
| ComboBox | Tam çok kelimeli seçenekler, mevcut seçim, fixture'ın desteklediği seçimler |
| Textbox/TextArea | Mevcut metin, boş durum, düzenlenebilirlik, fixture içindeki yazma/silme davranışının doğrulanması |
| Button/Radio/Checkbox/Toggle | enabled, visible, selected (uygunsa), fixture test olayı |
| Kaydırılabilir liste | Görünen ve desteklenen tüm seçenekler, seçili değer, uzun/çok kelimeli seçenekler |
| Label / read-only | Görünen değer, salt okunur durumu |
| Liste / tablo | Satırlar, sütunlar, hücreler (backend destekliyorsa), arama/filtre ve fixture veri doğrulaması |
| Pasif alanlar | enabled/disabled, visible/showing ve selected farklı özellikler olarak |
| Renk | Foreground/background/border birbirinden ayrı; model rengi ve görünen piksel rengi farklı olabilir. Erişilebilirlik renk sunmuyorsa unknown; sentetik fixture beklenen değerleri karşılaştırma için sunabilir. |
| Custom canvas | Standart bileşen ağacında bulunmayan şekiller için dürüst unsupported durumu. Yalnızca geometrik çizim örneği; özel harita yok. |

## 5. Label-based repository
Kullanıcıya görünen label'ı değiştirmeden sakla. Birden fazla aynı label varsa pencere/sekme/panel kapsamıyla ayır. Label yoksa kullanıcı onaylı alias; otomatik tahmin kesin bilgi olarak gösterilmez. Türkçe/Unicode label ve çok kelimeli isimler korunur; Python alias deterministik, ASCII ve snake_case olabilir. Çakışma durumunda açık uyarı ve düzenleme. Kalıcı katalogda kaynak türü, fixture kimliği, pencere, sekme, bölüm, label, role, alias, keşif durumu, desteklenen özellikler ve gözlem zamanı. Geçici ID ayrı.

Örnek sentetik isimler:
- `ayarlar_gorunum_tema_combobox`
- `ayarlar_gorunum_tema_combobox_item_koyu_mod`
- `ayarlar_gorunum_uygula_button`

## 6. Export / Generate
Tek bileşen, seçili bileşenler, seçili seçenekler, tüm liste seçenekleri, pencere kataloğu, tüm sentetik proje, panoya kopyalama ve önizleme. Üretilen alias'lar geçerli Python tanımlayıcısı olmalı. JSON katalog ve Python/Jython 2.7 uyumlu **deklaratif fixture tanımları / örnek fonksiyon şablonları** üret. Bağlantı veya gerçek uygulama manipülasyon kodunu otomatik oluşturma; fixture testleri kendi açık test arayüzünde çalışır.

Örnek çıktı yapısı:
```
proje_adi/
  components_lib.sikuli/
    components_lib.py
    components.json
  examples/
    fixture_example.py
```
Var olan dosyalar için diff göster, generated bölümleri sınırla, alias çakışmalarını engelle, yedek oluştur, kullanıcı onayıyla atomik kaydet. Tekrar export aynı girdiyle kararlı sonuç üretmeli. Jython 2.7 sözdizimi için f-string, type annotation vb. kullanma. Gerçek Jython runtime yoksa yalnızca sınırlı doğrulama yapıldığını belirt.

## 7. Önerilen dizin yapısı
```
ObjectStudio/
  AGENTS.md
  START_CODEX.md
  README.md
  main.py
  start.sh
  object_studio/
    ui/                 # Qt veya GTK ekranları, tema
    model/              # component, catalog, capability
    capture/            # fixture kapsamlı keşif ve snapshot
    export/             # preview, isimlendirme, şablonlar
    fixtures/           # fixture kayıtları / güvenli kapsam kontrolü
  playground/
    java/src/
    java/build.sh
    gtk/
  specs/
  tools/
  tests/unit/
  tests/integration/
  tests/gui/
  docs/
```
Bu dizin öneridir; basit bir MVP için gerektiğinde daha az dosya kullan. Gerçek davranışa göre mimariyi belgeleyerek değiştir.
